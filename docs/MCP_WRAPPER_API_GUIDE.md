# MCP Wrapper API Guide

## Overview

The **MCP Wrapper API** is a FastAPI-based REST/HTTP wrapper that exposes the Model Context Protocol (MCP) server via standard HTTP endpoints. This allows external applications, UIs, and services to interact with the RAG system without needing to understand JSON-RPC or manage subprocess communication.

## Key Features

- **Process Management**: Automatically starts, monitors, and restarts the MCP server
- **JSON-RPC Bridge**: Converts HTTP requests to JSON-RPC 2.0 calls
- **REST Endpoints**: 8 well-defined endpoints covering tools, resources, and convenience operations
- **CORS Enabled**: Supports cross-origin requests for web-based clients
- **Comprehensive Logging**: All operations logged to file and console
- **Error Handling**: Proper HTTP status codes and error messages

## Quick Start

### Start the Wrapper API

```bash
# Navigate to project directory
cd /home/crl/Downloads/RAG_PROJ

# Start the wrapper API (starts MCP server automatically)
bash scripts/run_mcp_wrapper_api.sh
```

The API will start on `http://localhost:8000` with:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Health Check

```bash
curl http://localhost:8000/
```

Response:
```json
{
  "status": "ok",
  "service": "MCP Wrapper API",
  "version": "1.0.0",
  "mcp_running": true
}
```

## REST API Endpoints

### 1. List Available Tools

**Endpoint**: `GET /mcp/tools/list`

Lists all MCP tools that can be called.

```bash
curl http://localhost:8000/mcp/tools/list
```

Response:
```json
{
  "tools": [
    {
      "name": "upload_document",
      "description": "Upload and process a document",
      "parameters": {
        "type": "object",
        "properties": {
          "file_path": {"type": "string", "description": "Path to file to upload"}
        },
        "required": ["file_path"]
      }
    },
    ...
  ]
}
```

### 2. List Available Resources

**Endpoint**: `GET /mcp/resources/list`

Lists all MCP resources that can be read.

```bash
curl http://localhost:8000/mcp/resources/list
```

Response:
```json
{
  "resources": [
    {
      "uri": "collections:///",
      "name": "Collections",
      "description": "All document collections"
    },
    ...
  ]
}
```

### 3. Call a Tool

**Endpoint**: `POST /mcp/tools/call`

Calls a specific tool with arguments.

```bash
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "list_collections",
    "arguments": {}
  }'
```

Response:
```json
{
  "result": {
    "collections": ["default", "documents", "papers"]
  }
}
```

### 4. Read a Resource

**Endpoint**: `GET /mcp/resources/read`

Reads a specific resource by URI.

```bash
curl 'http://localhost:8000/mcp/resources/read?uri=collections:///'
```

Response:
```json
{
  "result": {
    "collections": [
      {
        "name": "default",
        "documents": 5
      }
    ]
  }
}
```

### 5. Upload Document (Convenience)

**Endpoint**: `POST /api/upload`

Uploads a document to the knowledge base. This is a convenience wrapper around the `upload_document` tool.

```bash
curl -X POST http://localhost:8000/api/upload \
  -d "file_path=/path/to/document.txt"
```

Response:
```json
{
  "status": "success",
  "file": "/path/to/document.txt",
  "result": {
    "collection": "default",
    "document_id": "doc_123",
    "chunks": 15
  }
}
```

### 6. Ask Question (Convenience)

**Endpoint**: `POST /api/ask`

Asks a question to the RAG system. This is a convenience wrapper around the `query_collection` tool.

```bash
curl -X POST http://localhost:8000/api/ask \
  -d "question=What is Retrieval Augmented Generation?" \
  -d "collection=default"
```

Response:
```json
{
  "status": "success",
  "question": "What is Retrieval Augmented Generation?",
  "collection": "default",
  "result": {
    "answer": "RAG is a technique that combines...",
    "sources": [
      {
        "document": "doc_1",
        "page": 1,
        "relevance": 0.95
      }
    ]
  }
}
```

### 7. Get All Collections (Convenience)

**Endpoint**: `GET /api/collections`

Gets all available collections.

```bash
curl http://localhost:8000/api/collections
```

Response:
```json
{
  "status": "success",
  "collections": [
    {
      "name": "default",
      "documents": 10,
      "size_mb": 2.5
    },
    {
      "name": "papers",
      "documents": 5,
      "size_mb": 1.2
    }
  ]
}
```

## Examples

### Complete Workflow with curl

```bash
# 1. Check health
curl http://localhost:8000/

# 2. Upload a document
curl -X POST http://localhost:8000/api/upload \
  -d "file_path=/home/user/my_document.txt"

# 3. List collections to confirm upload
curl http://localhost:8000/api/collections

# 4. Ask a question
curl -X POST http://localhost:8000/api/ask \
  -d "question=What is mentioned about AI?" \
  -d "collection=default"
```

### Python Client Example

```python
import requests

BASE_URL = "http://localhost:8000"

# Check health
response = requests.get(f"{BASE_URL}/")
print(response.json())

# List tools
response = requests.get(f"{BASE_URL}/mcp/tools/list")
tools = response.json()
print(f"Available tools: {[t['name'] for t in tools['tools']]}")

# Upload document
response = requests.post(
    f"{BASE_URL}/api/upload",
    data={"file_path": "/path/to/document.txt"}
)
print(response.json())

# Ask question
response = requests.post(
    f"{BASE_URL}/api/ask",
    data={
        "question": "What is RAG?",
        "collection": "default"
    }
)
result = response.json()
print(f"Answer: {result['result']['answer']}")
```

### JavaScript/Node.js Client Example

```javascript
const BASE_URL = 'http://localhost:8000';

// Ask a question
async function askQuestion(question, collection = 'default') {
  const formData = new FormData();
  formData.append('question', question);
  formData.append('collection', collection);
  
  const response = await fetch(`${BASE_URL}/api/ask`, {
    method: 'POST',
    body: formData
  });
  
  return response.json();
}

// Usage
const result = await askQuestion('What is machine learning?');
console.log(result.result.answer);
```

### React Component Example

```jsx
import React, { useState } from 'react';

function RAGChat() {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  
  const handleAsk = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const formData = new FormData();
      formData.append('question', question);
      formData.append('collection', 'default');
      
      const response = await fetch('http://localhost:8000/api/ask', {
        method: 'POST',
        body: formData
      });
      
      const data = await response.json();
      setAnswer(data.result.answer);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div>
      <form onSubmit={handleAsk}>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question..."
        />
        <button type="submit" disabled={loading}>
          {loading ? 'Loading...' : 'Ask'}
        </button>
      </form>
      {answer && <div>{answer}</div>}
    </div>
  );
}

export default RAGChat;
```

## Process Management

### How It Works

1. **Startup**: When the API receives the first request, it starts the MCP server as a subprocess if not already running
2. **Communication**: Each HTTP request is converted to a JSON-RPC 2.0 call and sent to the MCP server via stdin
3. **Response**: The MCP server's response is read from stdout and returned as JSON to the HTTP client
4. **Health Check**: Before each call, the API checks if the MCP process is still alive
5. **Restart**: If the process has crashed, it's automatically restarted
6. **Cleanup**: On API shutdown, the MCP server is gracefully terminated

### Logs

All operations are logged to `logs/mcp_wrapper_api.log`:

```
2025-12-19 14:23:45,123 - rag_mcp_server.server.mcp_wrapper_api - INFO - API startup - initializing MCP server
2025-12-19 14:23:45,456 - rag_mcp_server.server.mcp_wrapper_api - INFO - Starting MCP server from /home/crl/Downloads/RAG_PROJ
2025-12-19 14:23:45,789 - rag_mcp_server.server.mcp_wrapper_api - INFO - MCP server started with PID 12345
2025-12-19 14:23:50,000 - rag_mcp_server.server.mcp_wrapper_api - DEBUG - Sending JSON-RPC request: {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
2025-12-19 14:23:50,100 - rag_mcp_server.server.mcp_wrapper_api - DEBUG - Received JSON-RPC response: {"jsonrpc": "2.0", "id": 1, "result": {...}}
```

## Error Handling

### HTTP Status Codes

- **200 OK**: Successful request
- **400 Bad Request**: Invalid request parameters
- **500 Internal Server Error**: MCP server error or communication failure

### Error Response Format

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| MCP server failed to start | Binary not found or permission denied | Check MCP server executable and permissions |
| Connection refused | API not running | Start with `bash scripts/run_mcp_wrapper_api.sh` |
| Invalid JSON response | Corrupted communication | Check logs, restart API |
| Tool not found | Tool name incorrect | Use `/mcp/tools/list` to see available tools |
| Missing required parameter | Tool called without needed arguments | Check tool definition via `/mcp/tools/list` |

## Integration Points

### With Your UI/Application

The wrapper API can be used by:

- **Web Applications**: via fetch/axios from JavaScript/React
- **Mobile Apps**: via HTTP libraries in Swift/Kotlin
- **CLI Tools**: via curl or httpx
- **Python Scripts**: via requests library
- **Cloud Services**: AWS Lambda, Google Cloud Functions, etc.

### Port Configuration

The wrapper API runs on port **8000** by default. To change:

Edit `scripts/run_mcp_wrapper_api.sh` and modify the `--port` parameter.

### CORS Configuration

CORS is enabled for all origins by default. To restrict:

Edit `src/rag_mcp_server/server/mcp_wrapper_api.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://example.com", "https://app.example.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Performance Considerations

- **Connection Pooling**: Each HTTP request opens a new JSON-RPC call (no pooling)
- **Concurrency**: MCP server runs synchronously, one request at a time
- **Timeouts**: No timeout configured; long-running operations may block
- **Memory**: MCP process includes all models loaded in memory

## Security Considerations

⚠️ **Warning**: The wrapper API is configured for development/testing. For production:

1. **Authentication**: Add API key or OAuth authentication
2. **CORS**: Restrict to known domains
3. **Rate Limiting**: Add rate limiting middleware
4. **HTTPS**: Deploy behind HTTPS reverse proxy
5. **Input Validation**: Validate and sanitize all inputs
6. **Logging**: Monitor and audit all requests

## Troubleshooting

### API starts but requests timeout

**Check**: 
- Is MCP server running? (check `logs/mcp_wrapper_api.log`)
- Are external services (Ollama, Qdrant) running?

### "MCP server closed connection" error

**Solution**:
- Restart the wrapper API
- Check if Ollama or Qdrant crashed
- Review MCP logs at `logs/rag_mcp_server.log`

### High memory usage

**Solution**:
- MCP loads all models on startup
- Reduce batch size for queries
- Consider running multiple API instances with load balancing

## Next Steps

1. **Integrate with your UI**: Use the provided Python/JavaScript examples
2. **Add authentication**: Implement API key middleware
3. **Deploy**: Host on AWS EC2, Docker container, or serverless platform
4. **Monitor**: Set up health checks and alerting
5. **Scale**: Add load balancing if needed

## See Also

- [MCP Quick Start Guide](./docs/MCP_QUICK_START.md)
- [Project README](./README.md)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [OpenAPI Specification](https://www.openapis.org/)
