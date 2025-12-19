"""
MCP Resources definitions for RAG Service
Defines readable resources accessible via MCP
"""

import logging

logger = logging.getLogger(__name__)


def get_collections_resource() -> dict:
    """
    Get resource definition for document collections
    
    Returns:
        dict: Resource schema with URI, name, and description
    """
    logger.info("Defining collections resource")
    
    resource = {
        "uri": "documents://collections",
        "name": "Collections",
        "description": "List of all indexed document collections in the RAG system",
        "mimeType": "application/json"
    }
    
    logger.debug(f"Resource schema: {resource}")
    return resource


def get_resource_schemas() -> dict:
    """
    Get all resource schemas
    
    Returns:
        dict: Dictionary mapping resource URIs to their schemas
    """
    logger.info("Gathering all resource schemas")
    
    schemas = {
        "documents://collections": get_collections_resource()
    }
    
    logger.info(f"Loaded {len(schemas)} resource schemas")
    return schemas
