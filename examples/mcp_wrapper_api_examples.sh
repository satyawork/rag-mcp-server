#!/bin/bash

# MCP Wrapper API Examples - curl commands to test the REST endpoints
# 
# Start the wrapper API first:
#   bash scripts/run_mcp_wrapper_api.sh
#
# Then run these examples in another terminal:
#   bash examples/mcp_wrapper_api_examples.sh

echo "=========================================="
echo "MCP Wrapper API - curl Examples"
echo "=========================================="
echo ""

BASE_URL="http://localhost:8000"

# ============================================================================
# Health Check
# ============================================================================

echo "[1] Health Check"
echo "curl $BASE_URL/"
curl -s "$BASE_URL/" | jq '.'
echo ""

# ============================================================================
# List Tools
# ============================================================================

echo "[2] List Available MCP Tools"
echo "curl $BASE_URL/mcp/tools/list"
curl -s "$BASE_URL/mcp/tools/list" | jq '.'
echo ""

# ============================================================================
# List Resources
# ============================================================================

echo "[3] List Available MCP Resources"
echo "curl $BASE_URL/mcp/resources/list"
curl -s "$BASE_URL/mcp/resources/list" | jq '.'
echo ""

# ============================================================================
# List Collections
# ============================================================================

echo "[4] Get All Collections"
echo "curl $BASE_URL/api/collections"
curl -s "$BASE_URL/api/collections" | jq '.'
echo ""

# ============================================================================
# Upload Document
# ============================================================================

echo "[5] Upload Document"
echo "Note: Replace /path/to/document.txt with actual file path"
echo "curl -X POST $BASE_URL/api/upload -d 'file_path=/home/user/document.txt'"
# curl -s -X POST "$BASE_URL/api/upload" -d "file_path=/home/user/document.txt" | jq '.'
echo "(Skipped - requires valid file path)"
echo ""

# ============================================================================
# Ask Question
# ============================================================================

echo "[6] Ask Question"
echo "curl -X POST $BASE_URL/api/ask -d 'question=What is RAG?&collection=default'"
curl -s -X POST "$BASE_URL/api/ask" \
  -d "question=What is Retrieval Augmented Generation?" \
  -d "collection=default" | jq '.'
echo ""

# ============================================================================
# Call Tool Directly (JSON-RPC)
# ============================================================================

echo "[7] Call Tool Directly - using tools/call endpoint"
echo "curl -X POST $BASE_URL/mcp/tools/call -H 'Content-Type: application/json' -d '{...}'"

cat > /tmp/tool_call.json << 'EOF'
{
  "tool_name": "list_collections",
  "arguments": {}
}
EOF

curl -s -X POST "$BASE_URL/mcp/tools/call" \
  -H "Content-Type: application/json" \
  -d @/tmp/tool_call.json | jq '.'
echo ""

# ============================================================================
# Read Resource
# ============================================================================

echo "[8] Read Resource"
echo "curl '$BASE_URL/mcp/resources/read?uri=collections:///'"
curl -s "$BASE_URL/mcp/resources/read?uri=collections:///" | jq '.'
echo ""

echo "=========================================="
echo "Examples Complete"
echo "=========================================="
echo ""
echo "For more details, check the MCP Wrapper API documentation:"
echo "  - Swagger UI: http://localhost:8000/docs"
echo "  - ReDoc: http://localhost:8000/redoc"
echo "  - OpenAPI JSON: http://localhost:8000/openapi.json"
