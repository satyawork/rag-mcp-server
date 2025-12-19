"""
Query handler module
Manages question answering workflow: search, rerank, and LLM generation
"""

import logging
from fastapi.responses import JSONResponse

from rag_mcp_server.core.config import SEARCH_LIMIT, TOP_RERANKED_RESULTS
from rag_mcp_server.core.models import get_embedding_model, get_reranker
from rag_mcp_server.core.database import search_vectors
from rag_mcp_server.core.utils import truncate_context
from rag_mcp_server.core.llm_client import call_llm_api

# Configure logging
logger = logging.getLogger(__name__)
# Load and run the model:
def handle_question(question: str, collection: str) -> dict:
    """
    Handle complete question answering workflow:
    1. Embed the question
    2. Search vector database
    3. Rerank results
    4. Generate LLM response
    
    Args:
        question (str): User's question
        collection (str): Name of the collection to search
    
    Returns:
        dict: LLM response or error message
        JSONResponse: Error response if any step fails
    """
    logger.info(f"Processing question for collection '{collection}': {question[:100]}...")
    
    # ========================================================================
    # STEP 1: Generate embedding for the question
    # ========================================================================
    logger.info("Generating question embedding")
    try:
        embedding_model = get_embedding_model()
        question_embedding = embedding_model.encode([question])[0].tolist()
        logger.debug(f"Question embedding generated with dimension: {len(question_embedding)}")
    except Exception as e:
        logger.error(f"Failed to generate question embedding: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to generate question embedding", "detail": str(e)}
        )
    
    # ========================================================================
    # STEP 2: Search vector database for similar chunks
    # ========================================================================
    logger.info(f"Searching collection '{collection}' for similar vectors")
    try:
        hits = search_vectors(collection, question_embedding, SEARCH_LIMIT)
    except Exception as e:
        logger.error(f"Vector search failed: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"error": "Vector search failed", "detail": str(e)}
        )
    
    # Check if any results were found
    if not hits:
        logger.warning(f"No relevant documents found in collection '{collection}'")
        return JSONResponse(
            status_code=404,
            content={"error": "No relevant documents found in the collection"}
        )
    
    logger.info(f"Found {len(hits)} initial search results")
    
    # ========================================================================
    # STEP 3: Rerank results using cross-encoder model
    # ========================================================================
    logger.info("Reranking search results")
    try:
        reranker = get_reranker()
        
        # Create pairs of (question, document) for reranking
        # hits now contains ScoredPoint objects from query_points
        pairs = [(question, hit.payload.get("text", "")) for hit in hits]
        logger.debug(f"Created {len(pairs)} question-document pairs")
        
        # Get reranking scores
        scores = reranker.predict(pairs)
        logger.debug(f"Reranking scores: {scores}")
        
        # Sort hits by reranking scores (descending)
        ranked_hits = [hit for _, hit in sorted(zip(scores, hits), key=lambda x: x[0], reverse=True)]
        logger.info(f"Reranking completed, top score: {max(scores):.4f}")
        
    except Exception as e:
        logger.warning(f"Reranking failed, falling back to vector similarity: {str(e)}")
        # Fallback: use original vector similarity scores
        ranked_hits = sorted(hits, key=lambda h: h.score, reverse=True)
    
    # ========================================================================
    # STEP 4: Select top results and truncate context
    # ========================================================================
    top_hits = ranked_hits[:TOP_RERANKED_RESULTS]
    logger.info(f"Selected top {len(top_hits)} results for context")
    
    try:
        context_text = truncate_context(question, top_hits)
        logger.debug(f"Context length: {len(context_text)} characters")
    except Exception as e:
        logger.error(f"Failed to truncate context: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to prepare context", "detail": str(e)}
        )
    
    # ========================================================================
    # STEP 5: Call LLM API to generate answer
    # ========================================================================
    logger.info("Calling LLM API for answer generation")
    try:
        llm_response = call_llm_api(question, context_text)
        
        # Check if LLM call was successful
        if "error" in llm_response:
            logger.error(f"LLM API error: {llm_response.get('error')}")
            return JSONResponse(
                status_code=llm_response.get("status_code", 500),
                content=llm_response
            )
        
        logger.info("Question answered successfully")
        return llm_response
    
    except Exception as e:
        logger.error(f"Unexpected error during LLM call: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to generate answer", "detail": str(e)}
        )
