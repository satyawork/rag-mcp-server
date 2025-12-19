"""
Upload handler module
Manages file uploads, text extraction, and vector indexing
"""

import logging
import os
import uuid
import aiofiles
from fastapi import UploadFile
from fastapi.responses import JSONResponse
from qdrant_client.models import PointStruct

from rag_mcp_server.core.config import UPLOAD_DIR
from rag_mcp_server.core.utils import extract_text_from_file, chunk_text
from rag_mcp_server.core.models import get_embedding_model
from rag_mcp_server.core.database import recreate_collection, upsert_points

# Configure logging
logger = logging.getLogger(__name__)


async def handle_file_upload(file: UploadFile) -> dict:
    """
    Handle complete file upload workflow:
    1. Save file to disk
    2. Extract text content
    3. Chunk the text
    4. Generate embeddings
    5. Store in Qdrant vector database
    
    Args:
        file (UploadFile): Uploaded file object from FastAPI
    
    Returns:
        dict: Response containing status message, collection name, and chunk count
        JSONResponse: Error response if any step fails
    """
    logger.info(f"Processing file upload: {file.filename}")
    
    # ========================================================================
    # STEP 1: Save uploaded file to disk
    # ========================================================================
    filepath = os.path.join(UPLOAD_DIR, file.filename)
    logger.debug(f"Saving file to: {filepath}")
    
    try:
        async with aiofiles.open(filepath, "wb") as f:
            content = await file.read()
            await f.write(content)
        logger.info(f"File saved successfully: {filepath}")
    except Exception as e:
        logger.error(f"Failed to save file: {str(e)}")
        return JSONResponse(status_code=500, content={"error": f"Failed to save file: {str(e)}"})
    
    # ========================================================================
    # STEP 2: Extract text from file
    # ========================================================================
    try:
        text = extract_text_from_file(filepath, file.filename, content)
    except ValueError as e:
        logger.warning(f"File format/encoding error: {str(e)}")
        return JSONResponse(status_code=400, content={"error": str(e)})
    except Exception as e:
        logger.error(f"Unexpected error during text extraction: {str(e)}")
        return JSONResponse(status_code=500, content={"error": f"Text extraction failed: {str(e)}"})
    
    # Validate extracted text
    if not text.strip():
        logger.warning(f"No extractable text found in file: {file.filename}")
        return JSONResponse(status_code=400, content={"error": "No extractable text found in file."})
    
    # ========================================================================
    # STEP 3: Chunk the extracted text
    # ========================================================================
    logger.info("Chunking extracted text")
    chunks = chunk_text(text)
    
    if not chunks:
        logger.warning("Text chunking resulted in zero chunks")
        return JSONResponse(status_code=400, content={"error": "Failed to create text chunks"})
    
    # ========================================================================
    # STEP 4: Prepare collection (delete old if exists, create new)
    # ========================================================================
    collection_name = file.filename.split(".")[0]  # Use filename without extension as collection name
    logger.info(f"Using collection name: {collection_name}")
    
    try:
        recreate_collection(collection_name)
    except Exception as e:
        logger.error(f"Failed to recreate collection: {str(e)}")
        return JSONResponse(status_code=500, content={"error": f"Database setup failed: {str(e)}"})
    
    # ========================================================================
    # STEP 5: Generate embeddings for all chunks
    # ========================================================================
    logger.info(f"Generating embeddings for {len(chunks)} chunks")
    try:
        embedding_model = get_embedding_model()
        embeddings = embedding_model.encode(chunks).tolist()
        logger.info(f"Generated {len(embeddings)} embeddings")
    except Exception as e:
        logger.error(f"Failed to generate embeddings: {str(e)}")
        return JSONResponse(status_code=500, content={"error": f"Embedding generation failed: {str(e)}"})
    
    # ========================================================================
    # STEP 6: Create Qdrant points with embeddings and metadata
    # ========================================================================
    logger.info("Creating Qdrant points")
    points = []
    
    for embedding, chunk in zip(embeddings, chunks):
        point = PointStruct(
            id=str(uuid.uuid4()),  # Generate unique ID for each chunk
            vector=embedding,       # The 384-dimensional embedding vector
            payload={
                "text": chunk,      # Store original text as metadata
                "source": file.filename  # Track which file this chunk came from
            }
        )
        points.append(point)
    
    logger.debug(f"Created {len(points)} points")
    
    # ========================================================================
    # STEP 7: Upsert points to Qdrant collection
    # ========================================================================
    try:
        upsert_points(collection_name, points)
    except Exception as e:
        logger.error(f"Failed to upsert points to Qdrant: {str(e)}")
        return JSONResponse(status_code=500, content={"error": f"Database insertion failed: {str(e)}"})
    
    # ========================================================================
    # STEP 8: Return success response
    # ========================================================================
    logger.info(f"File upload completed successfully: {file.filename}")
    
    return {
        "message": "Document uploaded and indexed successfully",
        "collection": collection_name,
        "chunks": len(chunks),
        "file": file.filename
    }
