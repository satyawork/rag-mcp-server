"""
MCP Tools definitions for RAG Service
Defines callable tools accessible via MCP
"""

import logging

logger = logging.getLogger(__name__)


def get_upload_document_tool() -> dict:
    """
    Get tool definition for uploading and indexing documents
    
    Returns:
        dict: Tool schema with name, description, and input parameters
    """
    logger.info("Defining upload_document tool")
    
    tool = {
        "name": "upload_document",
        "description": "Upload a document and index it in the vector database for RAG. Supports PDF, DOCX, TXT, CSV, XLSX, and MD files.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the document file to upload and index"
                },
                "file_content": {
                    "type": "string",
                    "description": "Optional: Base64-encoded file content. If not provided, file_path is used."
                }
            },
            "required": ["file_path"]
        }
    }
    
    logger.debug(f"Tool schema: {tool}")
    return tool


def get_query_collection_tool() -> dict:
    """
    Get tool definition for querying a document collection
    
    Returns:
        dict: Tool schema with name, description, and input parameters
    """
    logger.info("Defining query_collection tool")
    
    tool = {
        "name": "query_collection",
        "description": "Ask a question about a specific document collection. The system will search for relevant documents, rerank them, and generate an answer using an LLM.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "The question to answer based on the document collection"
                },
                "collection_name": {
                    "type": "string",
                    "description": "Name of the collection to search (usually the filename without extension)"
                }
            },
            "required": ["question", "collection_name"]
        }
    }
    
    logger.debug(f"Tool schema: {tool}")
    return tool


def get_tool_schemas() -> dict:
    """
    Get all tool schemas
    
    Returns:
        dict: Dictionary mapping tool names to their schemas
    """
    logger.info("Gathering all tool schemas")
    
    schemas = {
        "upload_document": get_upload_document_tool(),
        "query_collection": get_query_collection_tool()
    }
    
    logger.info(f"Loaded {len(schemas)} tool schemas")
    return schemas
