"""
RAG Server - Main Application
FastAPI application for Retrieval Augmented Generation
Provides endpoints for document upload and question answering
"""

import logging
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

from rag_mcp_server.core.config import CORS_ORIGINS, CORS_CREDENTIALS, CORS_METHODS, CORS_HEADERS, LOGS_DIR
from rag_mcp_server.core.database import get_all_collections
from rag_mcp_server.handlers.upload_handler import handle_file_upload
from rag_mcp_server.handlers.query_handler import handle_question

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),  # Console output
        logging.FileHandler(LOGS_DIR / 'rag_server.log')  # File output
    ]
)

logger = logging.getLogger(__name__)

# ============================================================================
# FASTAPI APPLICATION INITIALIZATION
# ============================================================================
logger.info("Initializing FastAPI application")
app = FastAPI(
    title="RAG Server API",
    description="Retrieval Augmented Generation server for document Q&A",
    version="1.0.0"
)

# ============================================================================
# CORS MIDDLEWARE CONFIGURATION
# ============================================================================
logger.info("Configuring CORS middleware")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=CORS_CREDENTIALS,
    allow_methods=CORS_METHODS,
    allow_headers=CORS_HEADERS,
)

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """
    Root endpoint - API health check
    
    Returns:
        dict: API status and information
    """
    logger.info("Root endpoint accessed")
    return {
        "status": "online",
        "service": "RAG Server",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/upload",
            "ask": "/ask",
            "collections": "/collections"
        }
    }


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    """
    Upload and index a document
    
    Accepts various file formats (PDF, DOCX, TXT, CSV, XLSX, MD)
    Extracts text, chunks it, generates embeddings, and stores in Qdrant
    
    Args:
        file (UploadFile): File uploaded by the client
    
    Returns:
        dict: Upload status, collection name, and chunk count
    """
    logger.info(f"Upload endpoint called with file: {file.filename}")
    
    try:
        result = await handle_file_upload(file)
        logger.info(f"Upload completed for: {file.filename}")
        return result
    except Exception as e:
        logger.error(f"Unexpected error in upload endpoint: {str(e)}")
        return {"error": "Internal server error", "detail": str(e)}


@app.get("/collections")
def get_collections():
    """
    Get list of all available collections
    
    Returns:
        list: Names of all Qdrant collections
    """
    logger.info("Collections endpoint called")
    
    try:
        collections = get_all_collections()
        logger.info(f"Returned {len(collections)} collections")
        return collections
    except Exception as e:
        logger.error(f"Error fetching collections: {str(e)}")
        return {"error": "Failed to fetch collections", "detail": str(e)}


@app.post("/ask")
def ask_question(question: str = Form(...), collection: str = Form(...)):
    """
    Ask a question about a specific document collection
    
    Performs vector search, reranks results, and generates an answer using LLM
    
    Args:
        question (str): The question to answer
        collection (str): Name of the collection to search
    
    Returns:
        dict: LLM-generated answer based on relevant document chunks
    """
    logger.info(f"Ask endpoint called - Collection: {collection}, Question: {question[:100]}...")
    
    try:
        result = handle_question(question, collection)
        logger.info("Question answered successfully")
        return result
    except Exception as e:
        logger.error(f"Unexpected error in ask endpoint: {str(e)}")
        return {"error": "Internal server error", "detail": str(e)}


# ============================================================================
# APPLICATION STARTUP
# ============================================================================
@app.on_event("startup")
async def startup_event():
    """
    Runs when the application starts
    """
    logger.info("="*80)
    logger.info("RAG Server starting up")
    logger.info("="*80)


@app.on_event("shutdown")
async def shutdown_event():
    """
    Runs when the application shuts down
    """
    logger.info("="*80)
    logger.info("RAG Server shutting down")
    logger.info("="*80)


# ============================================================================
# RUN SERVER (for development)
# ============================================================================
if __name__ == "__main__":
    import uvicorn
    logger.info("Starting server in development mode")
    uvicorn.run(app, host="0.0.0.0", port=9000, reload=True)


