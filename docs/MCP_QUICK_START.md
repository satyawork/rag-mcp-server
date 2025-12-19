# MCP Server Quick Start Guide

## Overview

Your RAG system has been successfully converted from FastAPI to **Model Context Protocol (MCP)** architecture. The MCP server is fully functional and tested.

## Architecture Overview

| Aspect | Before (FastAPI) | After (MCP) |
|--------|-----------------|------------|
| **Protocol** | HTTP REST | JSON-RPC 2.0 |
| **Transport** | HTTP endpoints | stdin/stdout pipes |
| **Port** | 9000 | stdin/stdout |
| **Structure** | Flat directory | Professional Python package |
| **Entry Point** | N/A | `python run_mcp_server.py` |

## Project Structure

```
RAG_PROJ/
├── src/rag_mcp_server/          # Main Python package
│   ├── server/                  # MCP server implementation
│   │   ├── rag_mcp_server.py   # Main MCP server (START HERE)
│   │   ├── mcp_server.py       # JSON-RPC 2.0 base
│   │   ├── mcp_tools.py        # Tool definitions
│   │   └── mcp_resources.py    # Resource definitions
│   ├── core/                    # Business logic
│   │   ├── config.py           # Configuration
│   │   ├── models.py           # ML models
│   │   ├── database.py         # Qdrant operations
│   │   ├── llm_client.py       # LLM API
│   │   └── utils.py            # Text processing
│   ├── handlers/                # Request handlers
│   │   ├── upload_handler.py   # Upload workflow
│   │   └── query_handler.py    # Query workflow
│   └── legacy/                  # Backwards compatibility
│       └── main.py             # FastAPI server
├── tests/
│   └── test_mcp_server.sh      # Test suite (6/6 passing ✓)
├── scripts/
│   └── run_rag.sh              # FastAPI startup script
├── data/                        # .gitignored
│   ├── uploads/                # Document uploads
│   └── qdrant_storage/         # Vector database
├── venv/                        # Virtual environment
├── run_mcp_server.py           # Main entry point
└── docker-compose.yml          # Qdrant service
```

## Setup

### 1. Install Dependencies

```bash
cd /home/crl/Downloads/RAG_PROJ
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Start External Services

```bash
docker-compose up -d  # Starts Qdrant
# Ensure Ollama is also running on localhost:11434
```

## Running the MCP Server

### Option 1: Interactive (from project root)

```bash
cd /home/crl/Downloads/RAG_PROJ
source venv/bin/activate
python run_mcp_server.py
```

The server listens on stdin and writes responses to stdout.

### Option 2: Single Request

```bash
echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}' | python run_mcp_server.py
```

### Option 3: Batch Processing

```bash
cat requests.json | python run_mcp_server.py > responses.json
```

## Quick Test Examples

### 1. Server Initialization

```bash
echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}' | python rag_mcp_server.py
```

**Expected Output**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "serverInfo": {
      "name": "RAG MCP Server",
      "version": "1.0.0"
    }
  }
}
```

### 2. List Available Tools

```bash
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}' | python rag_mcp_server.py
```

**Response**: Lists `upload_document` and `query_collection` tools with schemas

### 3. List Available Resources

```bash
echo '{"jsonrpc": "2.0", "id": 1, "method": "resources/list", "params": {}}' | python rag_mcp_server.py
```

**Response**: Lists `documents://collections` resource

### 4. Upload Document

```bash
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "upload_document", "arguments": {"file_path": "/path/to/document.pdf"}}}' | python rag_mcp_server.py
```

### 5. Query Collection

```bash
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "query_collection", "arguments": {"question": "What is this about?", "collection_name": "document"}}}' | python rag_mcp_server.py
```

### 6. Read Collections Resource

```bash
echo '{"jsonrpc": "2.0", "id": 1, "method": "resources/read", "params": {"uri": "documents://collections"}}' | python rag_mcp_server.py
```

## Run Full Test Suite

All tests are automated and currently passing:

```bash
bash tests/test_mcp_server.sh
```

**Test Coverage**:
- ✅ Initialize protocol
- ✅ List tools
- ✅ List resources
- ✅ Read resource
- ✅ Error handling (invalid method)
- ✅ Error handling (invalid JSON)
- **Status**: 6/6 PASS

## Logging

All operations are logged:

### File Logs
Located in `logs/` directory:
- View with: `tail -f logs/mcp_server.log`
- All requests/responses logged with timestamps
- Error details with full stack traces

### Log Levels
- **INFO**: Major operations
- **DEBUG**: Detailed data (schemas, arguments)
- **ERROR**: Failures and exceptions

## Available Tools

### Tool 1: upload_document

**Purpose**: Upload and index a document

**Parameters**:
- `file_path` (required): Path to document file
- `file_content` (optional): Base64-encoded file content

**Supported Files**: PDF, DOCX, TXT, CSV, XLSX, MD

**Response**:
```json
{
  "status": "success",
  "message": "Document uploaded and indexed",
  "collection": "filename",
  "chunks": 45,
  "file": "document.pdf"
}
```

### Tool 2: query_collection

**Purpose**: Ask a question about a document collection

**Parameters**:
- `question` (required): Question to answer
- `collection_name` (required): Name of collection to search

**Response**:
```json
{
  "status": "success",
  "question": "What is this about?",
  "collection": "document",
  "documents_found": 5,
  "answer": "The document discusses..."
}
```

## Available Resources

### Resource: documents://collections

**Purpose**: List all indexed document collections

**Method**: `resources/read`  
**URI**: `documents://collections`

**Response**:
```json
{
  "contents": [{
    "uri": "documents://collections",
    "mimeType": "application/json",
    "text": "{\"collections\": [\"doc1\", \"doc2\"], \"count\": 2}"
  }]
}
```

## JSON-RPC 2.0 Protocol

All requests follow the JSON-RPC 2.0 specification:

### Request Format
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "method_name",
  "params": { "key": "value" }
}
```

### Success Response
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": { "data": "value" }
}
```

### Error Response
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32600,
    "message": "Invalid Request"
  }
}
```

## Python Integration Example

```python
import subprocess
import json

# Start MCP server
server = subprocess.Popen(
    ["python", "rag_mcp_server.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)

# Send request
request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list",
    "params": {}
}

server.stdin.write(json.dumps(request) + "\n")
server.stdin.flush()

# Read response
response = json.loads(server.stdout.readline())
print(response)
```

## Integration Patterns

### Pattern 1: Request-Response Pipe

```bash
# One-off request
echo '[request]' | python rag_mcp_server.py
```

### Pattern 2: Batch Processing

```bash
# Process multiple requests
cat requests.json | python rag_mcp_server.py > responses.json
```

### Pattern 3: Long-Running Daemon

```bash
# Start server in background
python rag_mcp_server.py &
SERVER_PID=$!

# Send requests
echo '[request1]' | nc localhost 9000  # Requires wrapping in socket server

# Kill server
kill $SERVER_PID
```

### Pattern 4: AI Agent Integration

The MCP server is designed to be integrated with AI agents and models that support the MCP protocol:

- Claude Desktop (with MCP support)
- Custom AI agents
- LLM applications via MCP bridges
- Multi-agent systems

## Backwards Compatibility

The original FastAPI server is still available:

```bash
# Start FastAPI server on port 9000
bash scripts/run_rag.sh
```

Both can run simultaneously for gradual migration.

## Troubleshooting

### Issue: "ModuleNotFoundError"
**Solution**: Ensure PYTHONPATH is set correctly (handled by entry point)
```bash
python run_mcp_server.py  # Should work from project root
```

### Issue: Qdrant connection error
**Solution**: Verify Qdrant is running
```bash
curl http://localhost:6333/health
```

### Issue: LLM call fails
**Solution**: Ensure Ollama is running
```bash
curl http://localhost:11434/api/generate
```

### Issue: File not found during upload
**Solution**: Use absolute paths or relative to project root
```bash
# Correct
data/uploads/myfile.pdf

# Or absolute
/home/crl/Downloads/RAG_PROJ/data/uploads/myfile.pdf
```

## Performance Tips

1. **Batch Requests**: Send multiple requests in sequence rather than starting new server for each
2. **Reuse Connection**: Keep server running and pipe multiple requests
3. **Logging**: Logs are written to both stderr and file - level can be adjusted if needed
4. **Model Loading**: First tool call takes longer due to model initialization

## Next Steps

1. ✅ MCP server running and tested
2. ✅ All protocol methods working
3. Next: Integrate with your AI application or agent
4. See [MCP_IMPLEMENTATION.md](./MCP_IMPLEMENTATION.md) for full technical reference

## Documentation

- [MCP_IMPLEMENTATION.md](./MCP_IMPLEMENTATION.md) - Full protocol reference
- [MCP_CONVERSION_SUMMARY.md](./MCP_CONVERSION_SUMMARY.md) - How conversion was done
- [FILE_GUIDE.md](./FILE_GUIDE.md) - Complete file reference
- [examples/mcp_client_examples.py](../examples/mcp_client_examples.py) - Code examples

## Support

For issues:
1. Check logs: `tail -f logs/mcp_server.log`
2. Run tests: `bash tests/test_mcp_server.sh`
3. Verify services: Qdrant (6333), Ollama (11434)
