"""
MCP Wrapper API - REST interface for MCP Server
Exposes MCP tools and resources via FastAPI HTTP endpoints
Allows external UIs and applications to call MCP methods using REST
"""

import logging
import json
import subprocess
from typing import Dict, Any, Optional
from fastapi import FastAPI, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from rag_mcp_server.core.config import CORS_ORIGINS, CORS_CREDENTIALS, CORS_METHODS, CORS_HEADERS, LOGS_DIR

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOGS_DIR / 'mcp_wrapper_api.log')
    ]
)

logger = logging.getLogger(__name__)

# ============================================================================
# FASTAPI APPLICATION INITIALIZATION
# ============================================================================
logger.info("Initializing MCP Wrapper API")
app = FastAPI(
    title="MCP Wrapper API",
    description="REST wrapper for MCP Server - Call MCP tools and resources via HTTP",
    version="1.0.0"
)

# ============================================================================
# CORS MIDDLEWARE CONFIGURATION
# ============================================================================
logger.info("Configuring CORS middleware for MCP Wrapper")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=CORS_CREDENTIALS,
    allow_methods=CORS_METHODS,
    allow_headers=CORS_HEADERS,
)

# ============================================================================
# GLOBAL MCP SERVER PROCESS
# ============================================================================
mcp_process: Optional[subprocess.Popen] = None
request_id_counter = 0


def get_next_request_id() -> int:
    """Get next JSON-RPC request ID"""
    global request_id_counter
    request_id_counter += 1
    return request_id_counter


def start_mcp_server():
    """Start MCP server subprocess"""
    global mcp_process
    
    logger.info("Starting MCP server subprocess")
    try:
        # Start MCP server process
        mcp_process = subprocess.Popen(
            ["python", "-m", "rag_mcp_server.server.rag_mcp_server"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        logger.info("MCP server subprocess started successfully")
    except Exception as e:
        logger.error(f"Failed to start MCP server: {str(e)}")
        raise


def stop_mcp_server():
    """Stop MCP server subprocess"""
    global mcp_process
    
    if mcp_process:
        logger.info("Stopping MCP server subprocess")
        try:
            mcp_process.terminate()
            mcp_process.wait(timeout=5)
            logger.info("MCP server subprocess stopped")
        except subprocess.TimeoutExpired:
            logger.warning("MCP server did not stop gracefully, killing it")
            mcp_process.kill()
            mcp_process.wait()


def call_mcp_tool(method: str, params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Call MCP tool by sending JSON-RPC request
    
    Args:
        method (str): MCP method name (e.g., 'tools/call', 'resources/read')
        params (Dict): Method parameters
    
    Returns:
        Dict: JSON-RPC response from MCP server
    """
    global mcp_process
    
    if not mcp_process or mcp_process.poll() is not None:
        logger.warning("MCP process not running, restarting")
        start_mcp_server()
    
    try:
        # Create JSON-RPC request
        request = {
            "jsonrpc": "2.0",
            "id": get_next_request_id(),
            "method": method
        }
        
        if params:
            request["params"] = params
        
        request_json = json.dumps(request)
        logger.info(f"[MCP Call] Method: {method}, Request ID: {request['id']}")
        logger.debug(f"[MCP Call] Request: {request_json}")
        
        # Send request to MCP server
        mcp_process.stdin.write(request_json + "\n")
        mcp_process.stdin.flush()
        
        # Read response from MCP server
        response_line = mcp_process.stdout.readline()
        
        if not response_line:
            logger.error("MCP server returned empty response")
            raise Exception("MCP server returned empty response")
        
        response = json.loads(response_line)
        logger.info(f"[MCP Response] ID: {response.get('id')}, Has result: {'result' in response}, Has error: {'error' in response}")
        logger.debug(f"[MCP Response] {response}")
        
        return response
    
    except Exception as e:
        logger.error(f"Error calling MCP tool: {str(e)}")
        raise


# ============================================================================
# REST ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """
    Root endpoint - MCP Wrapper API health check
    
    Returns:
        dict: API status and available endpoints
    """
    logger.info("Root endpoint accessed")
    return {
        "status": "online",
        "service": "MCP Wrapper API",
        "version": "1.0.0",
        "description": "REST wrapper for MCP Server",
        "endpoints": {
            "tools_list": "/mcp/tools/list",
            "tools_call": "/mcp/tools/call",
            "resources_list": "/mcp/resources/list",
            "resources_read": "/mcp/resources/read",
            "upload_document": "/api/upload",
            "query_collection": "/api/ask",
            "list_collections": "/api/collections"
        }
    }


@app.get("/mcp/tools/list")
async def list_tools():
    """
    List all available MCP tools
    
    Returns:
        dict: List of available tools with schemas
    """
    logger.info("API: List tools called")
    
    try:
        response = call_mcp_tool("tools/list", {})
        
        if "error" in response:
            logger.error(f"MCP error: {response['error']}")
            raise HTTPException(status_code=500, detail=str(response.get("error")))
        
        logger.info(f"Successfully listed tools")
        return response.get("result", {})
    
    except Exception as e:
        logger.error(f"Error listing tools: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/mcp/resources/list")
async def list_resources():
    """
    List all available MCP resources
    
    Returns:
        dict: List of available resources with descriptions
    """
    logger.info("API: List resources called")
    
    try:
        response = call_mcp_tool("resources/list", {})
        
        if "error" in response:
            logger.error(f"MCP error: {response['error']}")
            raise HTTPException(status_code=500, detail=str(response.get("error")))
        
        logger.info(f"Successfully listed resources")
        return response.get("result", {})
    
    except Exception as e:
        logger.error(f"Error listing resources: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mcp/tools/call")
async def call_tool(tool_name: str = Form(...), **arguments):
    """
    Call an MCP tool with arguments
    
    Args:
        tool_name (str): Name of the tool to call
        **arguments: Tool-specific arguments passed as form data
    
    Returns:
        dict: Tool execution result
    """
    logger.info(f"API: Call tool '{tool_name}' with arguments: {list(arguments.keys())}")
    
    try:
        params = {
            "name": tool_name,
            "arguments": arguments
        }
        
        response = call_mcp_tool("tools/call", params)
        
        if "error" in response:
            logger.error(f"MCP error: {response['error']}")
            raise HTTPException(status_code=500, detail=str(response.get("error")))
        
        logger.info(f"Tool '{tool_name}' executed successfully")
        return response.get("result", {})
    
    except Exception as e:
        logger.error(f"Error calling tool: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/mcp/resources/read")
async def read_resource(uri: str):
    """
    Read an MCP resource by URI
    
    Args:
        uri (str): Resource URI (e.g., 'documents://collections')
    
    Returns:
        dict: Resource content
    """
    logger.info(f"API: Read resource '{uri}'")
    
    try:
        params = {"uri": uri}
        response = call_mcp_tool("resources/read", params)
        
        if "error" in response:
            logger.error(f"MCP error: {response['error']}")
            raise HTTPException(status_code=404, detail=str(response.get("error")))
        
        logger.info(f"Resource '{uri}' read successfully")
        return response.get("result", {})
    
    except Exception as e:
        logger.error(f"Error reading resource: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# CONVENIENCE ENDPOINTS (wrappers around tools/resources)
# ============================================================================

@app.post("/api/upload")
async def upload_document(file_path: str = Form(...)):
    """
    Upload a document (convenience endpoint)
    Calls MCP upload_document tool
    
    Args:
        file_path (str): Path to the file to upload
    
    Returns:
        dict: Upload result with collection name and chunk count
    """
    logger.info(f"API: Upload document from {file_path}")
    
    try:
        params = {
            "name": "upload_document",
            "arguments": {"file_path": file_path}
        }
        
        response = call_mcp_tool("tools/call", params)
        
        if "error" in response:
            logger.error(f"Upload failed: {response['error']}")
            raise HTTPException(status_code=400, detail=str(response.get("error")))
        
        logger.info(f"Document uploaded successfully")
        return response.get("result", {})
    
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/ask")
async def ask_question(question: str = Form(...), collection: str = Form(...)):
    """
    Ask a question about a collection (convenience endpoint)
    Calls MCP query_collection tool
    
    Args:
        question (str): Question to ask
        collection (str): Collection name to search
    
    Returns:
        dict: LLM-generated answer
    """
    logger.info(f"API: Ask question '{question[:50]}...' in collection '{collection}'")
    
    try:
        params = {
            "name": "query_collection",
            "arguments": {
                "question": question,
                "collection_name": collection
            }
        }
        
        response = call_mcp_tool("tools/call", params)
        
        if "error" in response:
            logger.error(f"Query failed: {response['error']}")
            raise HTTPException(status_code=400, detail=str(response.get("error")))
        
        logger.info(f"Question answered successfully")
        return response.get("result", {})
    
    except Exception as e:
        logger.error(f"Error answering question: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/collections")
async def get_collections():
    """
    Get all collections (convenience endpoint)
    Reads documents://collections resource
    
    Returns:
        list: Collection names
    """
    logger.info("API: Get collections")
    
    try:
        response = call_mcp_tool("resources/read", {"uri": "documents://collections"})
        
        if "error" in response:
            logger.error(f"Failed to get collections: {response['error']}")
            raise HTTPException(status_code=500, detail=str(response.get("error")))
        
        logger.info(f"Collections retrieved successfully")
        return response.get("result", {})
    
    except Exception as e:
        logger.error(f"Error getting collections: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# APPLICATION STARTUP AND SHUTDOWN
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize MCP server on startup"""
    logger.info("="*80)
    logger.info("MCP Wrapper API starting up")
    logger.info("="*80)
    start_mcp_server()


@app.on_event("shutdown")
async def shutdown_event():
    """Stop MCP server on shutdown"""
    logger.info("="*80)
    logger.info("MCP Wrapper API shutting down")
    logger.info("="*80)
    stop_mcp_server()


# ============================================================================
# RUN SERVER (for development)
# ============================================================================
if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting MCP Wrapper API in development mode")
    logger.info("Server will be available at http://0.0.0.0:8000")
    logger.info("")
    logger.info("Available endpoints:")
    logger.info("  GET  http://localhost:8000/                    - Root/Health check")
    logger.info("  GET  http://localhost:8000/mcp/tools/list      - List MCP tools")
    logger.info("  GET  http://localhost:8000/mcp/resources/list  - List MCP resources")
    logger.info("  POST http://localhost:8000/mcp/tools/call      - Call MCP tool")
    logger.info("  GET  http://localhost:8000/mcp/resources/read  - Read MCP resource")
    logger.info("  POST http://localhost:8000/api/upload          - Upload document")
    logger.info("  POST http://localhost:8000/api/ask             - Ask question")
    logger.info("  GET  http://localhost:8000/api/collections     - List collections")
    logger.info("")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
