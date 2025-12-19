# Integration Guide - Using MCP Wrapper API with External Applications

## Overview

This guide explains how to integrate the RAG MCP Server with external applications using the REST/HTTP wrapper API.

## Two Ways to Access RAG System

### 1. Direct MCP (JSON-RPC over stdio)

**For**: Internal server-to-server communication, tool developers
**Protocol**: JSON-RPC 2.0 over stdin/stdout
**Entry Point**: `python run_mcp_server.py`
**Pros**: Lower latency, direct subprocess communication
**Cons**: Requires JSON-RPC knowledge, direct process management

### 2. REST API (HTTP)

**For**: Web applications, external UIs, third-party services
**Protocol**: HTTP/REST with JSON
**Entry Point**: `bash scripts/run_mcp_wrapper_api.sh`
**Pros**: Standard HTTP, easy to integrate, CORS support
**Cons**: Additional latency, extra process layer

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│ EXTERNAL APPLICATION (Web UI, Mobile App, Python Script, etc.)  │
└────────────────────────────┬──────────────────────────────────────┘
                             │
                    HTTP/REST (Port 8000)
                             │
              ┌──────────────▼──────────────┐
              │  MCP Wrapper API (FastAPI)  │
              │  • Process Management       │
              │  • Request/Response Mapping │
              │  • Error Handling           │
              │  • CORS Support             │
              └──────────────┬──────────────┘
                             │
                   JSON-RPC 2.0 (stdio)
                             │
              ┌──────────────▼──────────────┐
              │   MCP Server (Subprocess)   │
              │  • tools/list               │
              │  • tools/call               │
              │  • resources/list           │
              │  • resources/read           │
              └──────────────┬──────────────┘
                             │
            ┌────────────────┼────────────────┐
            │                │                │
          RAG Core      Qdrant DB       Ollama LLM
         (Processing)   (6333)         (11434)
```

## Integration Patterns

### Pattern 1: Web Application (React/Vue/Angular)

**Setup**: React app → calls HTTP endpoints → RAG system

```javascript
// api.service.ts
const API_BASE = 'http://localhost:8000';

export const ragApi = {
  async ask(question, collection = 'default') {
    const formData = new FormData();
    formData.append('question', question);
    formData.append('collection', collection);
    
    return fetch(`${API_BASE}/api/ask`, {
      method: 'POST',
      body: formData
    }).then(r => r.json());
  },
  
  async upload(filePath) {
    const formData = new FormData();
    formData.append('file_path', filePath);
    
    return fetch(`${API_BASE}/api/upload`, {
      method: 'POST',
      body: formData
    }).then(r => r.json());
  },
  
  async getCollections() {
    return fetch(`${API_BASE}/api/collections`).then(r => r.json());
  }
};

// ChatComponent.tsx
function ChatComponent() {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  
  const handleAsk = async () => {
    const result = await ragApi.ask(question);
    setAnswer(result.result.answer);
  };
  
  return (
    <div>
      <input value={question} onChange={e => setQuestion(e.target.value)} />
      <button onClick={handleAsk}>Ask</button>
      {answer && <p>{answer}</p>}
    </div>
  );
}
```

### Pattern 2: Python Application

**Setup**: Python app → requests library → HTTP endpoints → RAG system

```python
import requests

class RAGClient:
    def __init__(self, base_url='http://localhost:8000'):
        self.base_url = base_url
        self.session = requests.Session()
    
    def ask(self, question, collection='default'):
        """Ask a question to the RAG system"""
        response = self.session.post(
            f'{self.base_url}/api/ask',
            data={'question': question, 'collection': collection}
        )
        return response.json()
    
    def upload(self, file_path):
        """Upload a document"""
        response = self.session.post(
            f'{self.base_url}/api/upload',
            data={'file_path': file_path}
        )
        return response.json()
    
    def list_collections(self):
        """List all collections"""
        response = self.session.get(f'{self.base_url}/api/collections')
        return response.json()
    
    def call_tool(self, tool_name, **arguments):
        """Call any tool directly"""
        response = self.session.post(
            f'{self.base_url}/mcp/tools/call',
            json={'tool_name': tool_name, 'arguments': arguments}
        )
        return response.json()

# Usage
client = RAGClient()

# Ask a question
result = client.ask('What is machine learning?')
print(f"Answer: {result['result']['answer']}")

# Upload a document
upload_result = client.upload('/path/to/document.txt')
print(f"Uploaded: {upload_result['file']}")

# Get collections
collections = client.list_collections()
print(f"Collections: {[c['name'] for c in collections['collections']]}")
```

### Pattern 3: Command-Line Integration

**Setup**: Shell scripts → curl → HTTP endpoints → RAG system

```bash
#!/bin/bash

# rag-cli.sh - Command-line interface to RAG system

BASE_URL="http://localhost:8000"

function ask() {
    local question="$1"
    local collection="${2:-default}"
    
    curl -s -X POST "$BASE_URL/api/ask" \
        -d "question=$question" \
        -d "collection=$collection" | jq '.result.answer'
}

function upload() {
    local file_path="$1"
    
    curl -s -X POST "$BASE_URL/api/upload" \
        -d "file_path=$file_path" | jq '.result'
}

function collections() {
    curl -s "$BASE_URL/api/collections" | jq '.collections'
}

# Usage examples
case "${1:-help}" in
    ask)
        ask "${2:-}" "${3:-default}"
        ;;
    upload)
        upload "$2"
        ;;
    collections)
        collections
        ;;
    *)
        echo "Usage: rag-cli.sh {ask|upload|collections} [args]"
        echo "  ask <question> [collection]"
        echo "  upload <file_path>"
        echo "  collections"
        ;;
esac
```

Usage:
```bash
bash rag-cli.sh ask "What is RAG?"
bash rag-cli.sh upload "/path/to/doc.txt"
bash rag-cli.sh collections
```

### Pattern 4: Docker Container Integration

**Setup**: Docker app → HTTP → RAG wrapper on host

```dockerfile
# Dockerfile
FROM node:18

WORKDIR /app
COPY . .
RUN npm install

# Connect to RAG on host
ENV RAG_API_URL=http://host.docker.internal:8000

CMD ["npm", "start"]
```

```docker-compose
version: '3'
services:
  app:
    build: .
    ports:
      - "3000:3000"
    environment:
      RAG_API_URL: http://wrapper:8000
  
  wrapper:
    image: python:3.12
    working_dir: /app
    volumes:
      - ./RAG_PROJ:/app
    command: bash scripts/run_mcp_wrapper_api.sh
    ports:
      - "8000:8000"
```

### Pattern 5: Serverless/Lambda Integration

**Setup**: AWS Lambda → HTTP → RAG API → RAG system

```python
# lambda_handler.py
import requests
import json

RAG_API = 'http://<your-rag-server>:8000'

def lambda_handler(event, context):
    """AWS Lambda function that queries RAG system"""
    
    # Extract question from API Gateway event
    body = json.loads(event.get('body', '{}'))
    question = body.get('question', '')
    
    if not question:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'Question required'})
        }
    
    try:
        # Call RAG API
        response = requests.post(
            f'{RAG_API}/api/ask',
            data={'question': question, 'collection': 'default'}
        )
        result = response.json()
        
        return {
            'statusCode': 200,
            'body': json.dumps(result)
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
```

## Deployment Options

### Option 1: Local Development

```bash
# Terminal 1: Start Qdrant
docker-compose -f docker-compose.yml up

# Terminal 2: Start Ollama (if not running)
ollama run mistral

# Terminal 3: Start wrapper API
bash scripts/run_mcp_wrapper_api.sh
```

Your app connects to `http://localhost:8000`

### Option 2: Same Server, Different Port

```bash
# Wrapper API on port 8000
bash scripts/run_mcp_wrapper_api.sh

# Your app connects to http://localhost:8000
```

### Option 3: Remote Server

```bash
# Deploy RAG system on remote server
# Update firewall rules to allow port 8000

# Your app connects to http://remote-server.com:8000

# Example with nginx reverse proxy
server {
    listen 443 ssl;
    server_name rag-api.example.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Option 4: Docker Deployment

```bash
# Build Docker image
docker build -t rag-mcp-server .

# Run wrapper API
docker run \
    -p 8000:8000 \
    -v /data/qdrant:/data/qdrant:ro \
    --network host \
    rag-mcp-server \
    bash scripts/run_mcp_wrapper_api.sh

# Your app connects to http://localhost:8000
```

### Option 5: Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rag-wrapper-api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: rag-wrapper-api
  template:
    metadata:
      labels:
        app: rag-wrapper-api
    spec:
      containers:
      - name: wrapper
        image: rag-mcp-server:latest
        ports:
        - containerPort: 8000
        env:
        - name: PYTHONUNBUFFERED
          value: "1"
        livenessProbe:
          httpGet:
            path: /
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: rag-wrapper-api
spec:
  selector:
    app: rag-wrapper-api
  ports:
  - protocol: TCP
    port: 8000
    targetPort: 8000
  type: LoadBalancer
```

## Performance Optimization

### 1. Connection Pooling (Python)

```python
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()

retry_strategy = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    method_whitelist=["POST", "GET"]
)

adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("http://", adapter)

response = session.post(f'{BASE_URL}/api/ask', data={...})
```

### 2. Async Requests (Python/aiohttp)

```python
import aiohttp

async def query_rag(question):
    async with aiohttp.ClientSession() as session:
        async with session.post(
            'http://localhost:8000/api/ask',
            data={'question': question}
        ) as response:
            return await response.json()

# Usage
import asyncio
result = asyncio.run(query_rag('What is AI?'))
```

### 3. Batch Processing

```python
import requests

questions = [
    'What is machine learning?',
    'What is deep learning?',
    'What is NLP?'
]

# Batch queries
responses = [
    requests.post('http://localhost:8000/api/ask', data={'question': q})
    for q in questions
]

results = [r.json() for r in responses]
```

## Error Handling

### Client-Side Error Handling

```python
import requests
from requests.exceptions import RequestException, Timeout

try:
    response = requests.post(
        'http://localhost:8000/api/ask',
        data={'question': question},
        timeout=30
    )
    response.raise_for_status()
    result = response.json()
    
except Timeout:
    print("Request timed out - server may be busy")
except ConnectionError:
    print("Connection failed - check if API is running")
except requests.HTTPError as e:
    print(f"HTTP error: {e.response.status_code} - {e.response.json()}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

### Retry Logic

```javascript
async function queryWithRetry(question, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      const response = await fetch('http://localhost:8000/api/ask', {
        method: 'POST',
        body: new FormData(Object.entries({question}))
      });
      
      if (response.ok) return response.json();
      if (response.status >= 500) throw new Error('Server error');
      
    } catch (error) {
      if (i === maxRetries - 1) throw error;
      await new Promise(r => setTimeout(r, 1000 * (i + 1))); // Exponential backoff
    }
  }
}
```

## Monitoring

### Health Check Endpoint

```bash
# Check if API is running
curl http://localhost:8000/

# Expected response
{"status": "ok", "service": "MCP Wrapper API", "mcp_running": true}
```

### Logging

```bash
# Follow API logs
tail -f logs/mcp_wrapper_api.log

# Filter for errors
tail -f logs/mcp_wrapper_api.log | grep ERROR

# Count requests per minute
tail -f logs/mcp_wrapper_api.log | grep "Sending JSON-RPC" | wc -l
```

### Metrics Collection

```python
from prometheus_client import Counter, Histogram, start_http_server

request_count = Counter('rag_requests_total', 'Total requests', ['endpoint', 'status'])
request_duration = Histogram('rag_request_duration_seconds', 'Request duration', ['endpoint'])

# In your application
@request_duration.labels(endpoint='/api/ask').time()
def make_request():
    # Your request code
    pass
```

## Next Steps

1. Choose your integration pattern based on your application
2. Test with curl examples provided
3. Implement error handling and retries
4. Monitor and log all interactions
5. Deploy and scale as needed

## Support

For issues or questions:
1. Check `logs/mcp_wrapper_api.log` for errors
2. Review the [MCP Wrapper API Guide](./MCP_WRAPPER_API_GUIDE.md)
3. Check [Project README](./README.md)
4. Review MCP server logs at `logs/rag_mcp_server.log`
