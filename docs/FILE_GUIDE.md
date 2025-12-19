# RAG Server Project - Complete File Guide

## Project Status: ✅ MCP Conversion + Professional Restructure Complete (Dec 19, 2025)

This document provides a complete file reference for the RAG MCP Server project.

## 📋 Quick Navigation

### 🚀 Getting Started
1. Start here: [MCP_QUICK_START.md](./MCP_QUICK_START.md) - Quick start guide with examples
2. Then read: [MCP_IMPLEMENTATION.md](./MCP_IMPLEMENTATION.md) - Full protocol reference
3. Run tests: `bash tests/test_mcp_server.sh` - Validate everything works
4. View summary: [MCP_CONVERSION_SUMMARY.md](./MCP_CONVERSION_SUMMARY.md) - What was done

### 🔧 MCP Server Files

Located in `src/rag_mcp_server/server/`

| File | Purpose | Status |
|------|---------|--------|
| `rag_mcp_server.py` | Main MCP server with RAG logic | ✅ Working |
| `mcp_server.py` | JSON-RPC 2.0 base | ✅ Working |
| `mcp_tools.py` | Tool definitions | ✅ Working |
| `mcp_resources.py` | Resource definitions | ✅ Working |

### 📚 Documentation Files

| File | Purpose |
|------|---------|
| [MCP_QUICK_START.md](./MCP_QUICK_START.md) | Quick start with examples |
| [MCP_IMPLEMENTATION.md](./MCP_IMPLEMENTATION.md) | Full technical reference |
| [MCP_CONVERSION_SUMMARY.md](./MCP_CONVERSION_SUMMARY.md) | Conversion details |
| [FILE_GUIDE.md](./FILE_GUIDE.md) | This file |

### 💼 Business Logic Files

Located in `src/rag_mcp_server/core/` and `src/rag_mcp_server/handlers/`

| File | Purpose | Status |
|------|---------|--------|
| `config.py` | Configuration constants | ✅ Stable |
| `models.py` | ML model loading | ✅ Stable |
| `utils.py` | Text processing | ✅ Stable |
| `database.py` | Qdrant operations | ✅ Stable |
| `llm_client.py` | Ollama API | ✅ Stable |
| `upload_handler.py` | Upload workflow | ✅ Stable |
| `query_handler.py` | Query workflow | ✅ Stable |

### 🖥️ Application Files

| File | Purpose | Status |
|------|---------|--------|
| `src/rag_mcp_server/legacy/main.py` | FastAPI server | ✅ Available |
| `scripts/run_rag.sh` | Start FastAPI | ✅ Available |

### 📦 Directory Structure

```
RAG_PROJ/
├── src/rag_mcp_server/     # Main Python package
├── tests/                   # Test suite
├── scripts/                 # Helper scripts
├── docs/                    # Documentation
├── examples/                # Code examples
├── data/                    # Data (gitignored)
│   ├── uploads/            # Document uploads
│   └── qdrant_storage/     # Vector database
├── logs/                    # Log files (gitignored)
├── venv/                    # Virtual environment (gitignored)
├── run_mcp_server.py       # Main entry point
├── requirements.txt        # Dependencies
└── docker-compose.yml      # Qdrant service
```

## 🚀 Running the Application

### MCP Server (Recommended)
```bash
cd /home/crl/Downloads/RAG_PROJ
source venv/bin/activate
python run_mcp_server.py
```

### FastAPI Server (Legacy)
```bash
cd /home/crl/Downloads/RAG_PROJ
source venv/bin/activate
bash scripts/run_rag.sh
```

### Run Tests
```bash
cd /home/crl/Downloads/RAG_PROJ
bash tests/test_mcp_server.sh
```

## 📊 Metrics

### Test Coverage
- ✅ Initialize protocol
- ✅ List tools
- ✅ List resources
- ✅ Read resource
- ✅ Error handling (invalid method)
- ✅ Error handling (invalid JSON)
- **Status**: 6/6 PASS

### Directory Layout
```
src/rag_mcp_server/     # Main package
  ├── __init__.py
  ├── server/           # MCP server (4 files)
  ├── core/             # Business logic (7 files)
  ├── handlers/         # Handlers (2 files)
  └── legacy/           # FastAPI (1 file)

Supporting:
├── tests/              # Test suite
├── scripts/            # Helper scripts
├── docs/               # Documentation (4 files)
├── examples/           # Examples
├── data/               # Data (gitignored)
├── logs/               # Logs (gitignored)
└── venv/               # Environment (gitignored)
```

## 🔄 Architecture

### MCP Server Request Flow
```
Client (stdin)
  ↓
JSON-RPC Request
  ↓
src/rag_mcp_server/server/mcp_server.py (parsing)
  ↓
src/rag_mcp_server/server/rag_mcp_server.py (tool/resource handling)
  ↓
src/rag_mcp_server/core/* (business logic)
  ↓
Qdrant (port 6333) + Ollama (port 11434)
  ↓
JSON-RPC Response (stdout)
  ↓
Client
```

### Package Structure
```
src/rag_mcp_server/
  ├── server/          (JSON-RPC + MCP logic)
  ├── core/            (business logic - reused)
  ├── handlers/        (upload/query workflows - reused)
  └── legacy/          (FastAPI fallback)
```

## 🔐 External Dependencies

| Service | Port | Purpose |
|---------|------|---------|
| Qdrant | 6333 | Vector database (embedding storage/search) |
| Ollama | 11434 | LLM API (answer generation) |

## 📝 Configuration

Located in `src/rag_mcp_server/core/config.py`

Key settings:
- `QDRANT_HOST`: localhost (6333)
- `VLLM_API_URL`: http://localhost:11434
- `EMBEDDING_MODEL`: sentence-transformers/all-MiniLM-L6-v2
- `RERANKER_MODEL`: cross-encoder/ms-marco-MiniLM-L-6-v2
- `LLM_MODEL`: phi4:14b (Ollama)
- `CHUNK_MAX_WORDS`: 100
- `SEARCH_LIMIT`: 15

## 📚 Learning Path

1. Start: [MCP_QUICK_START.md](./MCP_QUICK_START.md) - Quick start guide
2. Reference: [MCP_IMPLEMENTATION.md](./MCP_IMPLEMENTATION.md) - Full protocol docs
3. History: [MCP_CONVERSION_SUMMARY.md](./MCP_CONVERSION_SUMMARY.md) - Conversion details
4. Examples: [examples/mcp_client_examples.py](../examples/mcp_client_examples.py) - Code samples
5. Test: `bash tests/test_mcp_server.sh` - Validate setup
6. Deploy: Integrate with your application

## 🐛 Debugging

### View Logs
```bash
# Real-time logs
tail -f logs/mcp_server.log

# Search for errors
grep ERROR logs/mcp_server.log

# Check specific operation
grep "upload_document" logs/mcp_server.log
```

### Test Methods
```bash
# Initialize
echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}' | python run_mcp_server.py

# List tools
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}' | python run_mcp_server.py

# List resources
echo '{"jsonrpc": "2.0", "id": 1, "method": "resources/list", "params": {}}' | python run_mcp_server.py
```

### Verify Services
```bash
# Qdrant health
curl http://localhost:6333/health

# Ollama health
curl http://localhost:11434/api/tags
```

## 📦 Environment

**Python**: 3.12.3  
**Virtual Env**: `venv`

**Key Packages** (see requirements.txt):
- FastAPI, Qdrant Client
- Sentence Transformers, Cross Encoders
- PyTorch, Uvicorn, Pydantic

## ✨ What's New (Dec 19, 2025)

**MCP Conversion** (Dec 18):
- ✅ Created MCP server implementation
- ✅ All protocol methods working
- ✅ Test suite: 6/6 passing
- ✅ Full documentation

**Professional Restructure** (Dec 19):
- ✅ Created `src/rag_mcp_server/` package structure
- ✅ Updated all imports to absolute package imports
- ✅ Created `data/` directory for uploads & vector DB
- ✅ Fixed Qdrant configuration and paths
- ✅ Created `logs/` directory for persistent logging
- ✅ Moved venv to project root (`venv/`)
- ✅ Created proper entry point (`run_mcp_server.py`)
- ✅ Added comprehensive `.gitignore`
- ✅ Updated docker-compose.yml with new paths
- ✅ All tests passing (6/6)

## 🎯 Backwards Compatibility

✅ **FastAPI server still available** - Use `scripts/run_rag.sh`  
✅ **Both servers can run simultaneously**  
✅ **No breaking changes to business logic**  
✅ **Easy migration** - See [MCP_QUICK_START.md](./MCP_QUICK_START.md)

## 📞 Support

For questions:
1. [MCP_QUICK_START.md](./MCP_QUICK_START.md) - Quick start
2. [MCP_IMPLEMENTATION.md](./MCP_IMPLEMENTATION.md) - Technical details
3. [examples/mcp_client_examples.py](../examples/mcp_client_examples.py) - Code
4. `bash tests/test_mcp_server.sh` - Run tests
5. `tail -f logs/mcp_server.log` - Debug logs

## 🚀 Quick Commands

```bash
# Activate environment
source venv/bin/activate

# Start MCP server
python run_mcp_server.py

# Run tests
bash tests/test_mcp_server.sh

# View logs
tail -f logs/mcp_server.log
python rag_mcp_server.py

# Run tests
./test_mcp_server.sh

# Start FastAPI server (original)
python -m uvicorn main:app --reload --host 0.0.0.0 --port 9000

# Test MCP server
echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}' | python rag_mcp_server.py

# View logs
tail -f mcp_server.log
```

## 📋 Checklist

- ✅ MCP server implemented and working
- ✅ All tests passing (6/6)
- ✅ Documentation complete
- ✅ Examples provided
- ✅ Logging configured
- ✅ Error handling implemented
- ✅ Business logic reused
- ✅ Backwards compatible
- ✅ Ready for deployment

---

**Status**: ✅ COMPLETE  
**Last Updated**: December 18, 2025  
**Next Step**: See [MCP_QUICK_START.md](./MCP_QUICK_START.md)
