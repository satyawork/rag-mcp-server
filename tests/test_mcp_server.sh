#!/bin/bash

# ============================================================================
# MCP Server Test Script
# Tests all MCP methods with proper JSON-RPC 2.0 formatting
# ============================================================================

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}RAG MCP Server Test Suite${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Change to project root
cd "$(dirname "$0")/.."

# Activate virtual environment
source venv/bin/activate

# Add src to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"

# Test counter
TESTS_PASSED=0
TESTS_FAILED=0

# ============================================================================
# Test 1: Initialize
# ============================================================================
test_initialize() {
    echo -e "${BLUE}Test 1: Initialize${NC}"
    echo "Sending: initialize request"
    
    RESPONSE=$(echo '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}' | timeout 5 venv/bin/python run_mcp_server.py 2>/dev/null | grep '"jsonrpc"')
    
    if echo "$RESPONSE" | grep -q '"protocolVersion"'; then
        echo -e "${GREEN}✓ PASSED${NC}"
        echo "Response: $(echo "$RESPONSE" | head -c 150)..."
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo -e "${RED}✗ FAILED${NC}"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
    echo
}

# ============================================================================
# Test 2: List Tools
# ============================================================================
test_list_tools() {
    echo -e "${BLUE}Test 2: List Tools${NC}"
    echo "Sending: tools/list request"
    
    RESPONSE=$(echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}' | timeout 5 venv/bin/python run_mcp_server.py 2>/dev/null | grep '"jsonrpc"')
    
    if echo "$RESPONSE" | grep -q '"upload_document"' && echo "$RESPONSE" | grep -q '"query_collection"'; then
        echo -e "${GREEN}✓ PASSED${NC}"
        echo "Found 2 tools: upload_document, query_collection"
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo -e "${RED}✗ FAILED${NC}"
        echo "Response: $RESPONSE"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
    echo
}

# ============================================================================
# Test 3: List Resources
# ============================================================================
test_list_resources() {
    echo -e "${BLUE}Test 3: List Resources${NC}"
    echo "Sending: resources/list request"
    
    RESPONSE=$(echo '{"jsonrpc": "2.0", "id": 1, "method": "resources/list", "params": {}}' | timeout 5 venv/bin/python run_mcp_server.py 2>/dev/null | grep '"jsonrpc"')
    
    if echo "$RESPONSE" | grep -q '"documents://collections"'; then
        echo -e "${GREEN}✓ PASSED${NC}"
        echo "Found resource: documents://collections"
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo -e "${RED}✗ FAILED${NC}"
        echo "Response: $RESPONSE"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
    echo
}

# ============================================================================
# Test 4: Read Collections Resource
# ============================================================================
test_read_collections() {
    echo -e "${BLUE}Test 4: Read Collections Resource${NC}"
    echo "Sending: resources/read request"
    
    RESPONSE=$(echo '{"jsonrpc": "2.0", "id": 1, "method": "resources/read", "params": {"uri": "documents://collections"}}' | timeout 5 venv/bin/python run_mcp_server.py 2>/dev/null | grep '"jsonrpc"')
    
    if echo "$RESPONSE" | grep -q '"contents"'; then
        echo -e "${GREEN}✓ PASSED${NC}"
        echo "Successfully read collections resource"
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo -e "${RED}✗ FAILED${NC}"
        echo "Response: $RESPONSE"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
    echo
}

# ============================================================================
# Test 5: Invalid Method
# ============================================================================
test_invalid_method() {
    echo -e "${BLUE}Test 5: Invalid Method Error Handling${NC}"
    echo "Sending: non-existent method request"
    
    RESPONSE=$(echo '{"jsonrpc": "2.0", "id": 1, "method": "invalid/method"}' | timeout 5 venv/bin/python run_mcp_server.py 2>/dev/null | grep '"jsonrpc"')
    
    if echo "$RESPONSE" | grep -q '"error"' && echo "$RESPONSE" | grep -q 'Method not found'; then
        echo -e "${GREEN}✓ PASSED${NC}"
        echo "Correctly returned error for invalid method"
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo -e "${RED}✗ FAILED${NC}"
        echo "Response: $RESPONSE"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
    echo
}

# ============================================================================
# Test 6: Invalid JSON
# ============================================================================
test_invalid_json() {
    echo -e "${BLUE}Test 6: Invalid JSON Error Handling${NC}"
    echo "Sending: malformed JSON"
    
    RESPONSE=$(echo '{invalid json}' | timeout 5 venv/bin/python run_mcp_server.py 2>/dev/null | grep '"jsonrpc"')
    
    if echo "$RESPONSE" | grep -q '"error"' && echo "$RESPONSE" | grep -q 'Parse error'; then
        echo -e "${GREEN}✓ PASSED${NC}"
        echo "Correctly returned parse error"
        TESTS_PASSED=$((TESTS_PASSED + 1))
    else
        echo -e "${RED}✗ FAILED${NC}"
        echo "Response: $RESPONSE"
        TESTS_FAILED=$((TESTS_FAILED + 1))
    fi
    echo
}

# ============================================================================
# Run all tests
# ============================================================================
echo -e "${YELLOW}Running Protocol Tests...${NC}\n"

test_initialize
test_list_tools
test_list_resources
test_read_collections
test_invalid_method
test_invalid_json

# ============================================================================
# Summary
# ============================================================================
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Test Summary${NC}"
echo -e "${BLUE}========================================${NC}"
echo -e "Tests Passed: ${GREEN}${TESTS_PASSED}${NC}"
echo -e "Tests Failed: ${RED}${TESTS_FAILED}${NC}"
echo

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}All tests passed! ✓${NC}"
    exit 0
else
    echo -e "${RED}Some tests failed.${NC}"
    exit 1
fi
