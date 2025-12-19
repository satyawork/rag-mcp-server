#!/bin/bash

# MCP Wrapper API Startup Script
# Starts the FastAPI wrapper that exposes MCP via REST endpoints

set -e

# Get project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"

# Activate virtual environment
echo "[INFO] Activating virtual environment..."
source "$PROJECT_ROOT/venv/bin/activate"

# Set Python path to include project root
export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"

# Log directory
LOG_DIR="$PROJECT_ROOT/logs"
mkdir -p "$LOG_DIR"

echo "[INFO] ============================================================"
echo "[INFO] MCP Wrapper API Startup"
echo "[INFO] ============================================================"
echo "[INFO] Project Root: $PROJECT_ROOT"
echo "[INFO] Python: $(which python)"
echo "[INFO] Virtual Env: $VIRTUAL_ENV"
echo "[INFO] Log Directory: $LOG_DIR"
echo "[INFO] ============================================================"
echo ""
echo "[INFO] Starting MCP Wrapper API on http://0.0.0.0:8000"
echo "[INFO] Available endpoints:"
echo "[INFO]   GET  /                    - Root/Health check"
echo "[INFO]   GET  /mcp/tools/list      - List MCP tools"
echo "[INFO]   GET  /mcp/resources/list  - List MCP resources"
echo "[INFO]   POST /mcp/tools/call      - Call MCP tool"
echo "[INFO]   GET  /mcp/resources/read  - Read MCP resource"
echo "[INFO]   POST /api/upload          - Upload document"
echo "[INFO]   POST /api/ask             - Ask question"
echo "[INFO]   GET  /api/collections     - List collections"
echo ""

# Start the wrapper API
python -m uvicorn \
    rag_mcp_server.server.mcp_wrapper_api:app \
    --host 0.0.0.0 \
    --port 8000 \
    --reload
