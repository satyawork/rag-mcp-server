"""
Model management module
Handles lazy loading and initialization of ML models
"""

import logging
from sentence_transformers import SentenceTransformer, CrossEncoder
from rag_mcp_server.core.config import EMBEDDING_MODEL_NAME, RERANKER_MODEL_NAME

# Configure logging
logger = logging.getLogger(__name__)

# ============================================================================
# GLOBAL MODEL INSTANCES (Lazy loaded)
# ============================================================================
embedding_model = None
reranker = None


def get_embedding_model() -> SentenceTransformer:
    """
    Get or initialize the embedding model (lazy loading)
    
    Returns:
        SentenceTransformer: Embedding model instance
    """
    global embedding_model
    
    if embedding_model is None:
        logger.info(f"Loading embedding model: {EMBEDDING_MODEL_NAME}")
        try:
            embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {str(e)}")
            raise
    
    return embedding_model


def get_reranker() -> CrossEncoder:
    """
    Get or initialize the reranker model (lazy loading)
    
    Returns:
        CrossEncoder: Reranker model instance
    """
    global reranker
    
    if reranker is None:
        logger.info(f"Loading reranker model: {RERANKER_MODEL_NAME}")
        try:
            reranker = CrossEncoder(RERANKER_MODEL_NAME)
            logger.info("Reranker model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load reranker model: {str(e)}")
            raise
    
    return reranker
