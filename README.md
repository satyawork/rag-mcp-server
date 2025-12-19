# RAG MCP Server

A Retrieval Augmented Generation (RAG) system with Model Context Protocol (MCP) support for document indexing and intelligent question answering.

## Project Structure

```
RAG_PROJ/
├── src/
│   └── rag_mcp_server/          # Main package
│       ├── server/              # MCP server implementation
│       │   ├── mcp_server.py
│       │   ├── mcp_tools.py
│       │   ├── mcp_resources.py
│       │   └── rag_mcp_server.py
│       ├── core/                # Business logic
│       │   ├── config.py
│       │   ├── models.py
│       │   ├── database.py
│       │   ├── llm_client.py
│       │   └── utils.py
│       ├── handlers/            # Request handlers
│       │   ├── upload_handler.py
│       │   └── query_handler.py
│       └── legacy/              # Legacy FastAPI server
│           └── main.py
├── tests/                       # Test files
│   └── test_mcp_server.sh
├── scripts/                     # Utility scripts
│   └── run_rag.sh
├── docs/                        # Documentation
│   ├── MCP_QUICK_START.md
│   ├── MCP_IMPLEMENTATION.md
│   └── FILE_GUIDE.md
├── examples/                    # Usage examples
│   └── mcp_client_examples.py
├── data/                        # Data storage (gitignored)
│   ├── uploads/
│   └── qdrant_storage/
├── logs/                        # Log files (gitignored)
├── venv/                        # Virtual environment (gitignored)
├── docker-compose.yml           # Docker configuration
├── requirements.txt             # Python dependencies
├── run_mcp_server.py            # Main entry point
└── README.md                    # This file
```

## Quick Start

### 1. Setup Environment

```bash
# Clone/navigate to project
cd /home/crl/Downloads/RAG_PROJ

# Create virtual environment (if needed)
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Start Services

```bash
# Start Qdrant (vector database)
docker-compose up -d

# Start Ollama (LLM service) - in separate terminal
ollama serve
```

### 3. Run MCP Server

```bash
# From project root
python run_mcp_server.py
```

### 4. Test Server

```bash
# In another terminal
cd tests
./test_mcp_server.sh
```

## Usage

### MCP Server (Primary)

```bash
# Send JSON-RPC request
echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}' | python run_mcp_server.py

# Upload document
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "upload_document", "arguments": {"file_path": "data/uploads/document.pdf"}}}' | python run_mcp_server.py

# Query collection
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "query_collection", "arguments": {"question": "What is this about?", "collection_name": "document"}}}' | python run_mcp_server.py
```

### Legacy FastAPI Server

```bash
# Run FastAPI server
cd src/rag_mcp_server/legacy
python -m uvicorn main:app --reload --host 0.0.0.0 --port 9000
```

## Features

- **MCP Protocol**: JSON-RPC 2.0 compliant Model Context Protocol server
- **Document Upload**: Support for PDF, DOCX, TXT, CSV, XLSX, MD files
- **Vector Search**: Efficient similarity search using Qdrant
- **Reranking**: Cross-encoder reranking for improved accuracy
- **LLM Integration**: Ollama integration for answer generation
- **Comprehensive Logging**: All operations tracked and logged

## Documentation

- **Quick Start**: [docs/MCP_QUICK_START.md](docs/MCP_QUICK_START.md)
- **Full Reference**: [docs/MCP_IMPLEMENTATION.md](docs/MCP_IMPLEMENTATION.md)
- **File Guide**: [docs/FILE_GUIDE.md](docs/FILE_GUIDE.md)

## Configuration

Edit `src/rag_mcp_server/core/config.py` to customize:

- Upload directory location
- Qdrant connection settings
- Model names and parameters
- Chunking settings
- LLM API endpoint

## Dependencies

- **Python**: 3.12+
- **Qdrant**: Vector database (localhost:6333)
- **Ollama**: LLM service (localhost:11434)

## Testing

```bash
# Run automated tests
cd tests
./test_mcp_server.sh

# All tests should pass (6/6)
```

## Development

### Project follows Python best practices:
- Modular package structure
- Proper imports using package names
- Configuration management
- Comprehensive logging
- Type hints
- Documentation strings

### Adding New Features:
1. Core logic → `src/rag_mcp_server/core/`
2. MCP tools → `src/rag_mcp_server/server/mcp_tools.py`
3. Request handlers → `src/rag_mcp_server/handlers/`
4. Tests → `tests/`
5. Documentation → `docs/`

## License

[Add your license here]

## Support

For detailed documentation, see the `docs/` directory.
