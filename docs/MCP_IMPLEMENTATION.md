# MCP Server Implementation Guide

## Overview

This RAG system has been converted from FastAPI REST to **Model Context Protocol (MCP)** architecture.

**Protocol**: JSON-RPC 2.0  
**Transport**: stdin/stdout  
**Version**: 2024-11-05

## File Structure

```
rag_server/
├── main.py                      # Original FastAPI app (still available for backwards compatibility)
├── mcp_server.py               # Base MCP server implementation (JSON-RPC 2.0)
├── mcp_tools.py                # Tool definitions with input schemas
├── mcp_resources.py            # Resource definitions
├── rag_mcp_server.py           # MCP server with RAG business logic
├── mcp_client_examples.py      # Client usage examples
├── config.py                   # Configuration constants
├── models.py                   # ML model loading (embeddings, reranker)
├── utils.py                    # Text extraction and chunking
├── database.py                 # Qdrant vector database operations
├── upload_handler.py           # File upload workflow (reused by MCP)
├── query_handler.py            # Question answering workflow (reused by MCP)
├── llm_client.py              # LLM API communication
└── rag_server.log             # Application logs
```

## Running the MCP Server

### Method 1: Direct Python (Interactive Testing)

```bash
cd /home/crl/Downloads/RAG_PROJ/rag_server
python rag_mcp_server.py
```

This starts the server listening on stdin and writes responses to stdout.

### Method 2: With Input/Output Files

```bash
# Send requests from file, capture responses
python rag_mcp_server.py < requests.json > responses.json
```

## Protocol: JSON-RPC 2.0

All communication follows the JSON-RPC 2.0 specification.

### Request Format

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "method_name",
  "params": { "param1": "value1" }
}
```

### Response Format (Success)

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": { "key": "value" }
}
```

### Response Format (Error)

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32600,
    "message": "Invalid Request",
    "data": { "details": "..." }
  }
}
```

## Core Methods

### 1. initialize

**Purpose**: Initialize server and get capabilities

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize"
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "capabilities": { ... },
    "serverInfo": {
      "name": "RAG MCP Server",
      "version": "1.0.0"
    }
  }
}
```

### 2. tools/list

**Purpose**: Get list of available tools

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {}
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": [
      {
        "name": "upload_document",
        "description": "Upload a document and index it...",
        "inputSchema": { ... }
      },
      {
        "name": "query_collection",
        "description": "Ask a question about a collection...",
        "inputSchema": { ... }
      }
    ]
  }
}
```

### 3. resources/list

**Purpose**: Get list of available resources

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "resources/list",
  "params": {}
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "resources": [
      {
        "uri": "documents://collections",
        "name": "Collections",
        "description": "List of indexed document collections",
        "mimeType": "application/json"
      }
    ]
  }
}
```

### 4. resources/read

**Purpose**: Read a specific resource

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "resources/read",
  "params": {
    "uri": "documents://collections"
  }
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "contents": [
      {
        "uri": "documents://collections",
        "mimeType": "application/json",
        "text": "{\"collections\": [\"doc1\", \"doc2\"], \"count\": 2}"
      }
    ]
  }
}
```

### 5. tools/call

**Purpose**: Execute a tool with arguments

**Request Pattern**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "tool_name",
    "arguments": { "arg1": "value1" }
  }
}
```

## Available Tools

### Tool: upload_document

**Purpose**: Upload a document and index it in the vector database

**Input Schema**:
```json
{
  "type": "object",
  "properties": {
    "file_path": {
      "type": "string",
      "description": "Path to the document file"
    },
    "file_content": {
      "type": "string",
      "description": "Optional: Base64-encoded file content"
    }
  },
  "required": ["file_path"]
}
```

**Request Example**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "upload_document",
    "arguments": {
      "file_path": "/home/crl/Downloads/RAG_PROJ/rag_server/uploads/document.pdf"
    }
  }
}
```

**Response Example**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"status\": \"success\", \"collection\": \"document\", \"chunks\": 45}"
      }
    ],
    "isError": false
  }
}
```

**Supported File Types**: PDF, DOCX, TXT, CSV, XLSX, MD

### Tool: query_collection

**Purpose**: Ask a question about a document collection

**Input Schema**:
```json
{
  "type": "object",
  "properties": {
    "question": {
      "type": "string",
      "description": "The question to answer"
    },
    "collection_name": {
      "type": "string",
      "description": "Name of the collection to search"
    }
  },
  "required": ["question", "collection_name"]
}
```

**Request Example**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "query_collection",
    "arguments": {
      "question": "What is the main topic?",
      "collection_name": "document"
    }
  }
}
```

**Response Example**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"status\": \"success\", \"answer\": \"The document discusses...\"}"
      }
    ],
    "isError": false
  }
}
```

## Testing with Echo/Pipe

```bash
# Test initialization
echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}' | python rag_mcp_server.py

# Test tool listing
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}' | python rag_mcp_server.py

# Test upload
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "upload_document", "arguments": {"file_path": "/path/to/file.txt"}}}' | python rag_mcp_server.py

# Test query
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "query_collection", "arguments": {"question": "What is this?", "collection_name": "myfile"}}}' | python rag_mcp_server.py
```

## Logging

All operations log to:
- **Console**: stderr for real-time monitoring
- **File**: `mcp_server.log` for persistent records

Log levels:
- `INFO`: Major operations (requests, tool execution, resource reads)
- `DEBUG`: Detailed data (schemas, arguments, responses)
- `ERROR`: Failures with full exception details
- `WARNING`: Issues that don't stop execution

### Log Format
```
[timestamp] - [module] - [level] - [message]
```

## Error Handling

JSON-RPC 2.0 error codes used:

| Code | Description |
|------|-------------|
| -32700 | Parse error (invalid JSON) |
| -32600 | Invalid Request (bad format) |
| -32601 | Method not found |
| -32602 | Invalid params |
| -32603 | Internal error |

## Architecture Comparison

### Before (FastAPI/REST)
- HTTP endpoints: `/upload`, `/ask`, `/collections`
- Request/response: Standard HTTP headers + JSON body
- Error handling: HTTP status codes + JSON error

### After (MCP/JSON-RPC 2.0)
- Methods: `tools/call`, `resources/read`, `tools/list`
- Request/response: JSON-RPC 2.0 envelope
- Error handling: JSON-RPC error object
- Transport: stdin/stdout (pipe-friendly)

### Advantages of MCP
✅ Standardized protocol (JSON-RPC 2.0)  
✅ Language-agnostic  
✅ Composable with other MCP servers  
✅ Structured tool/resource definitions  
✅ Better integration with AI models/agents  
✅ No HTTP overhead (stdin/stdout based)  

## Backwards Compatibility

The original FastAPI server (main.py) is still available:

```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 9000
```

Both servers can run simultaneously:
- **FastAPI**: Port 9000 (HTTP)
- **MCP**: stdin/stdout (pipe-based)

## Integration Examples

### Python Client
See `mcp_client_examples.py` for full implementation

```python
import subprocess
import json

# Start MCP server
server = subprocess.Popen(
    ["python", "rag_mcp_server.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

# Send request
request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize"
}

server.stdin.write(json.dumps(request) + "\n")
server.stdin.flush()

# Read response
response = json.loads(server.stdout.readline())
print(response)
```

### Bash Script
```bash
#!/bin/bash

# Upload document
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "upload_document", "arguments": {"file_path": "document.pdf"}}}' | python rag_mcp_server.py | jq '.result'

# Query collection
echo '{"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "query_collection", "arguments": {"question": "What is this?", "collection_name": "document"}}}' | python rag_mcp_server.py | jq '.result'
```

## Production Deployment

For production use, consider:

1. **Process Manager**: systemd, supervisord, or Kubernetes
2. **Logging**: Aggregate logs from `mcp_server.log`
3. **Monitoring**: Track request success rates and latencies
4. **Scaling**: Run multiple MCP server instances (one per worker)
5. **Load Balancing**: Router to distribute requests across instances

## Troubleshooting

**Issue**: Server doesn't respond
- **Solution**: Check that input is valid JSON-RPC 2.0 format
- **Debug**: Check `mcp_server.log` for parse errors

**Issue**: Tool returns error
- **Solution**: Verify tool arguments match schema
- **Debug**: Check console output for detailed error messages

**Issue**: LLM call fails
- **Solution**: Ensure Ollama is running on localhost:11434
- **Debug**: Test with `curl http://localhost:11434/api/generate`

## Next Steps

1. Run MCP server: `python rag_mcp_server.py`
2. In another terminal, test with examples: `python mcp_client_examples.py`
3. Integrate with your AI agent/model
4. Monitor logs: `tail -f mcp_server.log`
