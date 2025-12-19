"""
RAG MCP Server Package
A Retrieval Augmented Generation system with Model Context Protocol support
"""

__version__ = "1.0.0"
__author__ = "RAG Project Team"
__description__ = "MCP-based RAG server for document indexing and querying"

from .server.rag_mcp_server import RAGMCPServer, run_mcp_server

__all__ = ["RAGMCPServer", "run_mcp_server"]
