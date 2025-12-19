#!/bin/bash

# Run Legacy FastAPI Server
# Navigate to project root
cd "$(dirname "$0")/.."

# Activate virtual environment
source venv/bin/activate

# Add src to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"

# Run FastAPI server
cd src/rag_mcp_server/legacy
uvicorn main:app --reload --host 0.0.0.0 --port 9000
