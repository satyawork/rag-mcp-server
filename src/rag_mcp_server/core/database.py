"""
Database operations module
Handles all Qdrant vector database interactions
"""

import logging
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from rag_mcp_server.core.config import QDRANT_HOST, QDRANT_PORT, VECTOR_SIZE, VECTOR_DISTANCE, QDRANT_STORAGE_DIR

# Configure logging
logger = logging.getLogger(__name__)

# ============================================================================
# QDRANT CLIENT INITIALIZATION
# ============================================================================
logger.info(f"Initializing Qdrant client at {QDRANT_HOST}:{QDRANT_PORT}")
logger.info(f"Qdrant storage directory: {QDRANT_STORAGE_DIR}")
# Connect to external Qdrant via host/port. Local path mode is not combined with host.
qdrant = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)


def collection_exists(collection_name: str) -> bool:
    """
    Check if a collection exists in Qdrant
    
    Args:
        collection_name (str): Name of the collection
    
    Returns:
        bool: True if collection exists, False otherwise
    """
    try:
        exists = qdrant.collection_exists(collection_name)
        logger.debug(f"Collection '{collection_name}' exists: {exists}")
        return exists
    except Exception as e:
        logger.error(f"Error checking collection existence: {str(e)}")
        raise


def delete_collection(collection_name: str) -> None:
    """
    Delete a collection from Qdrant
    
    Args:
        collection_name (str): Name of the collection to delete
    """
    try:
        logger.info(f"Deleting collection: {collection_name}")
        qdrant.delete_collection(collection_name=collection_name)
        logger.info(f"Collection '{collection_name}' deleted successfully")
    except Exception as e:
        logger.error(f"Error deleting collection '{collection_name}': {str(e)}")
        raise


def create_collection(collection_name: str) -> None:
    """
    Create a new collection in Qdrant
    
    Args:
        collection_name (str): Name of the collection to create
    """
    try:
        logger.info(f"Creating collection: {collection_name}")
        
        # Map string distance to Distance enum
        distance_map = {
            "COSINE": Distance.COSINE,
            "EUCLIDEAN": Distance.EUCLID,
            "DOT": Distance.DOT
        }
        
        qdrant.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=distance_map.get(VECTOR_DISTANCE, Distance.COSINE)
            )
        )
        logger.info(f"Collection '{collection_name}' created successfully")
    except Exception as e:
        logger.error(f"Error creating collection '{collection_name}': {str(e)}")
        raise


def upsert_points(collection_name: str, points: list) -> None:
    """
    Insert or update points in a collection
    
    Args:
        collection_name (str): Name of the collection
        points (list): List of PointStruct objects to upsert
    """
    try:
        logger.info(f"Upserting {len(points)} points to collection '{collection_name}'")
        qdrant.upsert(collection_name=collection_name, points=points)
        logger.info(f"Successfully upserted {len(points)} points")
    except Exception as e:
        logger.error(f"Error upserting points to '{collection_name}': {str(e)}")
        raise


def search_vectors(collection_name: str, query_vector: list, limit: int) -> list:
    """
    Search for similar vectors in a collection using query_points method
    
    Args:
        collection_name (str): Name of the collection to search
        query_vector (list): Query embedding vector
        limit (int): Maximum number of results to return
    
    Returns:
        list: List of search results with payload and score
    """
    try:
        logger.info(f"Searching collection '{collection_name}' with limit={limit}")
        
        # Use query_points API instead of search
        results = qdrant.query_points(
            collection_name=collection_name,
            query=query_vector,
            limit=limit,
            score_threshold=None  # Return all results, no threshold
        )
        
        logger.info(f"Found {len(results.points)} results")
        
        # Convert results to hit-like objects with score and payload
        # qdrant returns ScoredPoint objects which have id, score, and payload
        return results.points
        
    except Exception as e:
        logger.error(f"Error searching collection '{collection_name}': {str(e)}")
        raise


def get_all_collections() -> list:
    """
    Get list of all collections in Qdrant
    
    Returns:
        list: List of collection names
    """
    try:
        logger.info("Fetching all collections")
        collections = qdrant.get_collections().collections
        collection_names = [c.name for c in collections]
        logger.info(f"Found {len(collection_names)} collections: {collection_names}")
        return collection_names
    except Exception as e:
        logger.error(f"Error fetching collections: {str(e)}")
        raise


def recreate_collection(collection_name: str) -> None:
    """
    Delete and recreate a collection (overwrites existing data)
    
    Args:
        collection_name (str): Name of the collection
    """
    logger.info(f"Recreating collection: {collection_name}")
    
    if collection_exists(collection_name):
        delete_collection(collection_name)
    
    create_collection(collection_name)
    logger.info(f"Collection '{collection_name}' recreated successfully")
