"""
MCP Server Implementation with RAG Business Logic
Extends base MCP server with actual RAG functionality
"""

import logging
import asyncio
import os
import base64
import uuid
import json
from typing import Dict, Any, Optional
from io import BytesIO
from qdrant_client.models import PointStruct

from rag_mcp_server.server.mcp_server import MCPServer, parse_json_rpc_request, format_json_rpc_response
from rag_mcp_server.server.mcp_tools import get_tool_schemas
from rag_mcp_server.server.mcp_resources import get_resource_schemas
from rag_mcp_server.core.config import UPLOAD_DIR, CHUNK_MAX_WORDS, CHUNK_OVERLAP, SEARCH_LIMIT, TOP_RERANKED_RESULTS
from rag_mcp_server.core.models import get_embedding_model, get_reranker
from rag_mcp_server.core.utils import extract_text_from_file, chunk_text, truncate_context
from rag_mcp_server.core.database import recreate_collection, upsert_points, search_vectors, get_all_collections
from rag_mcp_server.core.llm_client import call_llm_api

# Configure logging
logger = logging.getLogger(__name__)


class RAGMCPServer(MCPServer):
    """
    RAG-specific MCP Server implementation
    Extends base MCP server with document upload and query functionality
    """
    
    def __init__(self):
        """Initialize RAG MCP Server"""
        super().__init__()
        
        logger.info("=" * 80)
        logger.info("Initializing RAG MCP Server")
        logger.info("=" * 80)
        
        # Register tools
        logger.info("Registering RAG tools")
        for tool_name, tool_schema in get_tool_schemas().items():
            self.register_tool(
                tool_schema["name"],
                tool_schema["description"],
                tool_schema["inputSchema"]
            )
        
        # Register resources
        logger.info("Registering RAG resources")
        for resource_uri, resource_schema in get_resource_schemas().items():
            self.register_resource(
                resource_schema["uri"],
                resource_schema["name"],
                resource_schema["description"],
                resource_schema["mimeType"]
            )
        
        logger.info("RAG MCP Server initialized successfully")
    
    async def handle_call_tool(self, params: Dict) -> Dict:
        """
        Handle tool calls for RAG operations
        
        Args:
            params (Dict): Tool name and arguments
        
        Returns:
            Dict: Tool execution result
        """
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        logger.info(f"Executing tool: {tool_name}")
        logger.debug(f"Arguments: {arguments}")
        
        try:
            if tool_name == "upload_document":
                logger.info("Processing document upload")
                result = await self._handle_upload_document(arguments)
            
            elif tool_name == "query_collection":
                logger.info("Processing collection query")
                result = await self._handle_query_collection(arguments)
            
            else:
                logger.error(f"Unknown tool: {tool_name}")
                raise ValueError(f"Unknown tool: {tool_name}")
            
            logger.info(f"Tool execution successful: {tool_name}")
            return {
                "content": [
                    {
                        "type": "text",
                        "text": str(result)
                    }
                ],
                "isError": False
            }
        
        except Exception as e:
            logger.error(f"Tool execution failed: {str(e)}", exc_info=True)
            return {
                "content": [
                    {
                        "type": "text",
                        "text": f"Error: {str(e)}"
                    }
                ],
                "isError": True
            }
    
    async def handle_read_resource(self, params: Dict) -> Dict:
        """
        Handle resource read requests
        
        Args:
            params (Dict): Resource URI
        
        Returns:
            Dict: Resource contents
        """
        uri = params.get("uri")
        logger.info(f"Reading resource: {uri}")
        
        try:
            if uri == "documents://collections":
                logger.info("Retrieving collections list")
                result = await self._handle_read_collections()
            else:
                logger.error(f"Unknown resource: {uri}")
                raise ValueError(f"Unknown resource: {uri}")
            
            logger.info(f"Resource read successful: {uri}")
            return result
        
        except Exception as e:
            logger.error(f"Resource read failed: {str(e)}", exc_info=True)
            raise
    
    async def _handle_upload_document(self, arguments: Dict) -> Dict:
        """
        Handle document upload and indexing
        
        Args:
            arguments (Dict): Must contain 'file_path' key
        
        Returns:
            Dict: Upload result with collection info
        """
        logger.info("=" * 80)
        logger.info("TOOL: upload_document")
        logger.info("=" * 80)
        
        file_path = arguments.get("file_path")
        file_content = arguments.get("file_content")
        
        logger.info(f"File path: {file_path}")
        
        if not file_path:
            logger.error("file_path is required")
            raise ValueError("file_path is required")
        
        # ====================================================================
        # Step 1: Read file content
        # ====================================================================
        logger.info("Step 1: Reading file content")
        
        if file_content:
            # Decode base64 content
            logger.info("Using provided base64 file content")
            try:
                content = base64.b64decode(file_content)
                logger.debug(f"Decoded {len(content)} bytes")
            except Exception as e:
                logger.error(f"Failed to decode base64 content: {str(e)}")
                raise ValueError(f"Invalid base64 encoding: {str(e)}")
        else:
            # Read from file path
            logger.info(f"Reading from file path: {file_path}")
            try:
                with open(file_path, "rb") as f:
                    content = f.read()
                logger.info(f"Read {len(content)} bytes from file")
            except FileNotFoundError:
                logger.error(f"File not found: {file_path}")
                raise FileNotFoundError(f"File not found: {file_path}")
            except Exception as e:
                logger.error(f"Failed to read file: {str(e)}")
                raise
        
        # ====================================================================
        # Step 2: Extract text from file
        # ====================================================================
        logger.info("Step 2: Extracting text content")
        filename = os.path.basename(file_path)
        
        try:
            text = extract_text_from_file(file_path, filename, content)
            logger.info(f"Extracted {len(text)} characters")
        except Exception as e:
            logger.error(f"Text extraction failed: {str(e)}")
            raise
        
        if not text.strip():
            logger.warning("No extractable text found")
            raise ValueError("No extractable text found in file")
        
        # ====================================================================
        # Step 3: Chunk the text
        # ====================================================================
        logger.info("Step 3: Chunking text")
        chunks = chunk_text(text, CHUNK_MAX_WORDS, CHUNK_OVERLAP)
        logger.info(f"Created {len(chunks)} chunks")
        
        # ====================================================================
        # Step 4: Generate embeddings
        # ====================================================================
        logger.info("Step 4: Generating embeddings")
        try:
            embedding_model = get_embedding_model()
            embeddings = embedding_model.encode(chunks).tolist()
            logger.info(f"Generated {len(embeddings)} embeddings")
        except Exception as e:
            logger.error(f"Embedding generation failed: {str(e)}")
            raise
        
        # ====================================================================
        # Step 5: Create and store points
        # ====================================================================
        logger.info("Step 5: Creating and storing vector points")
        collection_name = filename.split(".")[0]
        logger.info(f"Collection name: {collection_name}")
        
        points = []
        for embedding, chunk in zip(embeddings, chunks):
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "text": chunk,
                    "source": filename
                }
            )
            points.append(point)
        
        logger.info(f"Created {len(points)} points with metadata")
        
        # ====================================================================
        # Step 6: Store in Qdrant
        # ====================================================================
        logger.info("Step 6: Storing in Qdrant vector database")
        try:
            recreate_collection(collection_name)
            upsert_points(collection_name, points)
            logger.info(f"Successfully indexed collection: {collection_name}")
        except Exception as e:
            logger.error(f"Database operation failed: {str(e)}")
            raise
        
        result = {
            "status": "success",
            "message": "Document uploaded and indexed successfully",
            "collection": collection_name,
            "chunks": len(chunks),
            "file": filename
        }
        
        logger.info(f"Upload completed: {result}")
        return result
    
    async def _handle_query_collection(self, arguments: Dict) -> Dict:
        """
        Handle collection query and answer generation
        
        Args:
            arguments (Dict): Must contain 'question' and 'collection_name'
        
        Returns:
            Dict: Query result with LLM answer
        """
        logger.info("=" * 80)
        logger.info("TOOL: query_collection")
        logger.info("=" * 80)
        
        question = arguments.get("question")
        collection_name = arguments.get("collection_name")
        
        logger.info(f"Question: {question[:100]}...")
        logger.info(f"Collection: {collection_name}")
        
        if not question or not collection_name:
            logger.error("question and collection_name are required")
            raise ValueError("question and collection_name are required")
        
        # ====================================================================
        # Step 1: Generate question embedding
        # ====================================================================
        logger.info("Step 1: Generating question embedding")
        try:
            embedding_model = get_embedding_model()
            question_embedding = embedding_model.encode([question])[0].tolist()
            logger.info(f"Generated embedding with dimension: {len(question_embedding)}")
        except Exception as e:
            logger.error(f"Embedding generation failed: {str(e)}")
            raise
        
        # ====================================================================
        # Step 2: Search vector database
        # ====================================================================
        logger.info("Step 2: Searching vector database")
        try:
            hits = search_vectors(collection_name, question_embedding, SEARCH_LIMIT)
            logger.info(f"Found {len(hits)} initial search results")
        except Exception as e:
            logger.error(f"Vector search failed: {str(e)}")
            raise
        
        if not hits:
            logger.warning(f"No relevant documents found in collection: {collection_name}")
            return {
                "status": "error",
                "message": "No relevant documents found in the collection"
            }
        
        # ====================================================================
        # Step 3: Rerank results
        # ====================================================================
        logger.info("Step 3: Reranking search results")
        try:
            reranker = get_reranker()
            pairs = [(question, hit.payload.get("text", "")) for hit in hits]
            scores = reranker.predict(pairs)
            ranked_hits = [hit for _, hit in sorted(zip(scores, hits), key=lambda x: x[0], reverse=True)]
            logger.info(f"Reranking completed, top score: {max(scores):.4f}")
        except Exception as e:
            logger.warning(f"Reranking failed, using vector similarity: {str(e)}")
            ranked_hits = sorted(hits, key=lambda h: h.score, reverse=True)
        
        # ====================================================================
        # Step 4: Prepare context
        # ====================================================================
        logger.info("Step 4: Preparing context for LLM")
        top_hits = ranked_hits[:TOP_RERANKED_RESULTS]
        context_text = truncate_context(question, top_hits)
        logger.info(f"Context prepared: {len(context_text)} characters")
        
        # ====================================================================
        # Step 5: Call LLM for answer generation
        # ====================================================================
        logger.info("Step 5: Calling LLM for answer generation")
        try:
            llm_response = call_llm_api(question, context_text)
            logger.info("LLM answer generated successfully")
        except Exception as e:
            logger.error(f"LLM call failed: {str(e)}")
            raise
        
        result = {
            "status": "success",
            "question": question,
            "collection": collection_name,
            "documents_found": len(ranked_hits),
            "answer": llm_response
        }
        
        logger.info("Query completed successfully")
        return result
    
    async def _handle_read_collections(self) -> Dict:
        """
        Handle reading collections resource
        
        Returns:
            Dict: List of collections with metadata
        """
        logger.info("Retrieving all collections")
        try:
            collections = get_all_collections()
            logger.info(f"Found {len(collections)} collections: {collections}")
            
            return {
                "contents": [
                    {
                        "uri": "documents://collections",
                        "mimeType": "application/json",
                        "text": str({
                            "collections": collections,
                            "count": len(collections)
                        })
                    }
                ]
            }
        except Exception as e:
            logger.error(f"Failed to retrieve collections: {str(e)}")
            raise


async def run_mcp_server():
    """
    Main function to run MCP server
    Reads from stdin and writes to stdout using JSON-RPC 2.0
    """
    logger.info("=" * 80)
    logger.info("Starting RAG MCP Server")
    logger.info("=" * 80)
    logger.info("Listening for JSON-RPC 2.0 requests on stdin")
    
    server = RAGMCPServer()
    
    try:
        while True:
            try:
                # Read request from stdin
                line = input()
                logger.debug(f"Received input: {line[:100]}...")
                
                # Parse and handle request
                request = parse_json_rpc_request(line)
                response = await server.handle_request(request)
                
                # Send response to stdout
                output = format_json_rpc_response(response)
                print(output, end='', flush=True)
                
            except EOFError:
                logger.info("EOF reached, shutting down server")
                break
            except json.JSONDecodeError as e:
                logger.error(f"JSON parsing error: {str(e)}")
                error_response = server.create_error_response(
                    -32700,
                    "Parse error"
                )
                print(format_json_rpc_response(error_response), end='', flush=True)
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}", exc_info=True)
    
    except KeyboardInterrupt:
        logger.info("Server interrupted by user")
    finally:
        logger.info("=" * 80)
        logger.info("RAG MCP Server shutdown complete")
        logger.info("=" * 80)


if __name__ == "__main__":
    import json
    asyncio.run(run_mcp_server())
