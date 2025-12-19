"""
MCP Client Example - How to interact with RAG MCP Server
Demonstrates usage patterns and request/response examples
"""

import json
import sys
import subprocess
import asyncio
from typing import Dict, Any


class MCPClient:
    """
    Example MCP client for interacting with RAG MCP Server
    Uses JSON-RPC 2.0 protocol over stdin/stdout
    """
    
    def __init__(self, server_process=None):
        """
        Initialize MCP client
        
        Args:
            server_process: Optional subprocess.Popen instance for the MCP server
        """
        print("[Client] Initializing MCP Client")
        self.server_process = server_process
        self.request_id = 0
        print("[Client] Client initialized")
    
    def create_request(self, method: str, params: Dict[str, Any] = None) -> str:
        """
        Create a JSON-RPC 2.0 request
        
        Args:
            method (str): Method name (e.g., 'initialize', 'tools/call')
            params (Dict): Method parameters
        
        Returns:
            str: JSON-RPC formatted request
        """
        self.request_id += 1
        
        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method
        }
        
        if params:
            request["params"] = params
        
        json_str = json.dumps(request)
        print(f"[Client] Creating request #{self.request_id}: {method}")
        print(f"[Client] Request: {json_str[:100]}...")
        
        return json_str + "\n"
    
    def send_request(self, method: str, params: Dict[str, Any] = None) -> Dict:
        """
        Send request to server and get response
        
        Args:
            method (str): Method name
            params (Dict): Method parameters
        
        Returns:
            Dict: JSON-RPC response
        """
        if not self.server_process:
            raise RuntimeError("Server process not available")
        
        request = self.create_request(method, params)
        
        print(f"[Client] Sending to server...")
        try:
            # Send request
            self.server_process.stdin.write(request.encode())
            self.server_process.stdin.flush()
            
            # Read response
            response_line = self.server_process.stdout.readline().decode()
            response = json.loads(response_line)
            
            print(f"[Client] Received response:")
            print(f"[Client] {json.dumps(response, indent=2)[:200]}...")
            
            return response
        
        except Exception as e:
            print(f"[Client] Error communicating with server: {str(e)}")
            raise


# ============================================================================
# Example Usage Functions
# ============================================================================

def example_initialize(client: MCPClient) -> Dict:
    """
    Example: Initialize server and get capabilities
    
    Args:
        client (MCPClient): MCP client instance
    
    Returns:
        Dict: Server initialization response
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 1: Initialize Server")
    print("=" * 80)
    
    print("Request: Get server capabilities and protocol version")
    response = client.send_request("initialize")
    
    print(f"Response status: {'success' if 'result' in response else 'error'}")
    if "result" in response:
        result = response["result"]
        print(f"  - Protocol: {result.get('protocolVersion')}")
        print(f"  - Server: {result.get('serverInfo', {}).get('name')}")
        print(f"  - Version: {result.get('serverInfo', {}).get('version')}")
    
    return response


def example_list_tools(client: MCPClient) -> Dict:
    """
    Example: List available tools
    
    Args:
        client (MCPClient): MCP client instance
    
    Returns:
        Dict: Tools list response
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 2: List Available Tools")
    print("=" * 80)
    
    print("Request: Get list of callable tools")
    response = client.send_request("tools/list", {})
    
    print(f"Response status: {'success' if 'result' in response else 'error'}")
    if "result" in response:
        tools = response["result"].get("tools", [])
        print(f"Available tools ({len(tools)}):")
        for tool in tools:
            print(f"  - {tool['name']}: {tool['description'][:60]}...")
    
    return response


def example_list_resources(client: MCPClient) -> Dict:
    """
    Example: List available resources
    
    Args:
        client (MCPClient): MCP client instance
    
    Returns:
        Dict: Resources list response
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 3: List Available Resources")
    print("=" * 80)
    
    print("Request: Get list of readable resources")
    response = client.send_request("resources/list", {})
    
    print(f"Response status: {'success' if 'result' in response else 'error'}")
    if "result" in response:
        resources = response["result"].get("resources", [])
        print(f"Available resources ({len(resources)}):")
        for resource in resources:
            print(f"  - {resource['uri']}: {resource['description']}")
    
    return response


def example_upload_document(client: MCPClient) -> Dict:
    """
    Example: Upload and index a document
    
    Args:
        client (MCPClient): MCP client instance
    
    Returns:
        Dict: Upload response
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Upload Document")
    print("=" * 80)
    
    file_path = "/home/crl/Downloads/RAG_PROJ/rag_server/uploads/abctest.txt"
    print(f"Request: Upload document from {file_path}")
    
    params = {
        "file_path": file_path
    }
    
    response = client.send_request("tools/call", {
        "name": "upload_document",
        "arguments": params
    })
    
    print(f"Response status: {'success' if 'result' in response else 'error'}")
    if "result" in response:
        result = response["result"]
        print(f"Tool response: {result}")
    
    return response


def example_query_collection(client: MCPClient) -> Dict:
    """
    Example: Query a document collection
    
    Args:
        client (MCPClient): MCP client instance
    
    Returns:
        Dict: Query response
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 5: Query Collection")
    print("=" * 80)
    
    question = "What is the main topic?"
    collection = "abctest"
    
    print(f"Request: Query collection '{collection}' with question: '{question}'")
    
    params = {
        "question": question,
        "collection_name": collection
    }
    
    response = client.send_request("tools/call", {
        "name": "query_collection",
        "arguments": params
    })
    
    print(f"Response status: {'success' if 'result' in response else 'error'}")
    if "result" in response:
        result = response["result"]
        print(f"Tool response: {result}")
    
    return response


def example_read_collections_resource(client: MCPClient) -> Dict:
    """
    Example: Read collections resource
    
    Args:
        client (MCPClient): MCP client instance
    
    Returns:
        Dict: Resource response
    """
    print("\n" + "=" * 80)
    print("EXAMPLE 6: Read Collections Resource")
    print("=" * 80)
    
    print("Request: Read available collections")
    
    response = client.send_request("resources/read", {
        "uri": "documents://collections"
    })
    
    print(f"Response status: {'success' if 'result' in response else 'error'}")
    if "result" in response:
        result = response["result"]
        print(f"Resource response: {result}")
    
    return response


# ============================================================================
# Direct HTTP Curl Examples (for testing without subprocess)
# ============================================================================

CURL_EXAMPLES = """
# ============================================================================
# MCP Server Direct Testing with Curl
# ============================================================================
# The MCP server reads from stdin and writes to stdout.
# You can test it using echo and pipes:

# Initialize server
echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}' | python rag_mcp_server.py

# List available tools
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}' | python rag_mcp_server.py

# List available resources
echo '{"jsonrpc": "2.0", "id": 1, "method": "resources/list", "params": {}}' | python rag_mcp_server.py

# Upload a document
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "upload_document", "arguments": {"file_path": "/path/to/file.pdf"}}}' | python rag_mcp_server.py

# Query a collection
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "query_collection", "arguments": {"question": "What is this about?", "collection_name": "myfile"}}}' | python rag_mcp_server.py

# Read collections resource
echo '{"jsonrpc": "2.0", "id": 1, "method": "resources/read", "params": {"uri": "documents://collections"}}' | python rag_mcp_server.py
"""


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("MCP Client Examples")
    print("=" * 80)
    print(CURL_EXAMPLES)
    
    print("\n[Info] To use the MCPClient class with a running server:")
    print("[Info] 1. Start server: python rag_mcp_server.py")
    print("[Info] 2. In another terminal, create MCPClient instance")
    print("[Info] 3. Call example functions above")
