"""
MCP Server Implementation for RAG Service
Implements Model Context Protocol (JSON-RPC 2.0) server
"""

import json
import logging
import asyncio
from typing import Any, Dict, List, Optional
import sys
from pathlib import Path

from rag_mcp_server.core.config import LOGS_DIR

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stderr),
        logging.FileHandler(LOGS_DIR / 'mcp_server.log')
    ]
)

logger = logging.getLogger(__name__)


class MCPServer:
    """
    MCP Server implementation supporting JSON-RPC 2.0 protocol
    Manages tools, resources, and request/response handling
    """
    
    def __init__(self):
        """Initialize MCP server with tools and resources"""
        logger.info("=" * 80)
        logger.info("Initializing MCP Server for RAG Service")
        logger.info("=" * 80)
        
        self.tools: Dict[str, Dict] = {}
        self.resources: Dict[str, Dict] = {}
        self.request_counter = 0
        
        logger.info("MCP Server initialized successfully")
    
    def register_tool(self, name: str, description: str, input_schema: Dict) -> None:
        """
        Register a tool that can be called by clients
        
        Args:
            name (str): Unique tool name
            description (str): Human-readable description
            input_schema (Dict): JSON schema for input validation
        """
        logger.info(f"Registering tool: {name}")
        logger.debug(f"Tool schema: {json.dumps(input_schema, indent=2)}")
        
        self.tools[name] = {
            "name": name,
            "description": description,
            "inputSchema": input_schema
        }
        
        logger.info(f"Tool registered successfully: {name}")
    
    def register_resource(self, uri: str, name: str, description: str, mime_type: str = "application/json") -> None:
        """
        Register a resource that can be accessed by clients
        
        Args:
            uri (str): Resource URI (e.g., 'documents://collections')
            name (str): Resource name
            description (str): Human-readable description
            mime_type (str): MIME type of resource
        """
        logger.info(f"Registering resource: {uri}")
        
        self.resources[uri] = {
            "uri": uri,
            "name": name,
            "description": description,
            "mimeType": mime_type
        }
        
        logger.info(f"Resource registered: {uri}")
    
    def create_response(self, result: Any, request_id: Optional[int] = None) -> Dict:
        """
        Create a successful JSON-RPC 2.0 response
        
        Args:
            result (Any): Response data
            request_id (Optional[int]): Request ID for matching
        
        Returns:
            Dict: JSON-RPC 2.0 formatted response
        """
        response = {
            "jsonrpc": "2.0",
            "result": result
        }
        
        if request_id is not None:
            response["id"] = request_id
        
        logger.debug(f"Created response: {json.dumps(response)[:200]}...")
        return response
    
    def create_error_response(self, code: int, message: str, data: Optional[Dict] = None, request_id: Optional[int] = None) -> Dict:
        """
        Create a JSON-RPC 2.0 error response
        
        Args:
            code (int): Error code
            message (str): Error message
            data (Optional[Dict]): Additional error data
            request_id (Optional[int]): Request ID for matching
        
        Returns:
            Dict: JSON-RPC 2.0 formatted error response
        """
        error = {
            "code": code,
            "message": message
        }
        
        if data:
            error["data"] = data
        
        response = {
            "jsonrpc": "2.0",
            "error": error
        }
        
        if request_id is not None:
            response["id"] = request_id
        
        logger.warning(f"Created error response: {message} (code={code})")
        return response
    
    async def handle_request(self, request: Dict) -> Dict:
        """
        Handle incoming JSON-RPC 2.0 request
        
        Args:
            request (Dict): JSON-RPC 2.0 request object
        
        Returns:
            Dict: JSON-RPC 2.0 response object
        """
        self.request_counter += 1
        request_id = request.get("id")
        
        logger.info(f"\n{'='*80}")
        logger.info(f"[Request #{self.request_counter}] Processing JSON-RPC request")
        logger.debug(f"Request content: {json.dumps(request, indent=2)}")
        
        # Validate JSON-RPC format
        if request.get("jsonrpc") != "2.0":
            logger.error("Invalid JSON-RPC version")
            return self.create_error_response(
                -32600,
                "Invalid Request: jsonrpc must be '2.0'",
                request_id=request_id
            )
        
        method = request.get("method")
        params = request.get("params", {})
        
        logger.info(f"Method: {method}")
        logger.info(f"Parameters: {params}")
        
        # Route to appropriate handler
        if method == "initialize":
            logger.info("Handling initialize request")
            result = await self.handle_initialize()
        
        elif method == "resources/list":
            logger.info("Handling resources/list request")
            result = await self.handle_list_resources(params)
        
        elif method == "resources/read":
            logger.info("Handling resources/read request")
            result = await self.handle_read_resource(params)
        
        elif method == "tools/list":
            logger.info("Handling tools/list request")
            result = await self.handle_list_tools(params)
        
        elif method == "tools/call":
            logger.info(f"Handling tools/call request for tool: {params.get('name')}")
            result = await self.handle_call_tool(params)
        
        else:
            logger.error(f"Unknown method: {method}")
            return self.create_error_response(
                -32601,
                f"Method not found: {method}",
                request_id=request_id
            )
        
        logger.info(f"Request #{self.request_counter} processed successfully")
        logger.info("=" * 80)
        
        return self.create_response(result, request_id)
    
    async def handle_initialize(self) -> Dict:
        """
        Handle initialization request
        Returns server capabilities and info
        
        Returns:
            Dict: Server initialization data
        """
        logger.info("Server is initializing capabilities")
        
        init_data = {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {
                    "listChanged": False
                },
                "resources": {
                    "subscribe": False,
                    "listChanged": False
                },
                "logging": {}
            },
            "serverInfo": {
                "name": "RAG MCP Server",
                "version": "1.0.0",
                "description": "Retrieval Augmented Generation service via Model Context Protocol"
            }
        }
        
        logger.info(f"Initialization successful - Server info: {init_data['serverInfo']}")
        return init_data
    
    async def handle_list_resources(self, params: Dict) -> Dict:
        """
        Handle resources list request
        
        Args:
            params (Dict): Request parameters (may include cursor for pagination)
        
        Returns:
            Dict: List of available resources
        """
        logger.info(f"Listing resources (cursor: {params.get('cursor')})")
        logger.debug(f"Available resources: {list(self.resources.keys())}")
        
        resources_list = list(self.resources.values())
        logger.info(f"Returning {len(resources_list)} resources")
        
        return {
            "resources": resources_list
        }
    
    async def handle_read_resource(self, params: Dict) -> Dict:
        """
        Handle resource read request
        
        Args:
            params (Dict): Must contain 'uri' key
        
        Returns:
            Dict: Resource content
        """
        uri = params.get("uri")
        logger.info(f"Reading resource: {uri}")
        
        if uri not in self.resources:
            logger.error(f"Resource not found: {uri}")
            raise ValueError(f"Resource not found: {uri}")
        
        # This will be implemented by subclasses
        logger.warning(f"Resource read not implemented for: {uri}")
        return {"contents": []}
    
    async def handle_list_tools(self, params: Dict) -> Dict:
        """
        Handle tools list request
        
        Args:
            params (Dict): Request parameters
        
        Returns:
            Dict: List of available tools
        """
        logger.info(f"Listing tools (cursor: {params.get('cursor')})")
        logger.debug(f"Available tools: {list(self.tools.keys())}")
        
        tools_list = list(self.tools.values())
        logger.info(f"Returning {len(tools_list)} tools")
        
        return {
            "tools": tools_list
        }
    
    async def handle_call_tool(self, params: Dict) -> Dict:
        """
        Handle tool call request
        
        Args:
            params (Dict): Must contain 'name' and 'arguments' keys
        
        Returns:
            Dict: Tool execution result
        """
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        logger.info(f"Calling tool: {tool_name}")
        logger.debug(f"Tool arguments: {arguments}")
        
        # This will be implemented by subclasses
        logger.error(f"Tool call not implemented: {tool_name}")
        raise NotImplementedError(f"Tool not implemented: {tool_name}")


def parse_json_rpc_request(data: str) -> Dict:
    """
    Parse incoming JSON-RPC request from string
    
    Args:
        data (str): JSON string containing request
    
    Returns:
        Dict: Parsed request
    """
    logger.debug(f"Parsing JSON-RPC request: {data[:100]}...")
    
    try:
        request = json.loads(data)
        logger.debug("Successfully parsed request")
        return request
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON: {str(e)}")
        raise


def format_json_rpc_response(response: Dict) -> str:
    """
    Format response as JSON string
    
    Args:
        response (Dict): Response object
    
    Returns:
        str: JSON formatted response
    """
    logger.debug("Formatting JSON-RPC response")
    result = json.dumps(response) + "\n"
    logger.debug(f"Formatted response: {result[:100]}...")
    return result
