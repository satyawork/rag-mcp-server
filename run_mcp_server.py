#!/usr/bin/env python3
"""
RAG MCP Server Entry Point
Run this script to start the MCP server
"""

import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

from rag_mcp_server import run_mcp_server
import asyncio

if __name__ == "__main__":
    asyncio.run(run_mcp_server())
