"""
Configuration file for RAG server
Contains all constants, settings, and environment configurations
"""

import os
from pathlib import Path

# ============================================================================
# PROJECT ROOT AND DIRECTORY CONFIGURATIONS
# ============================================================================
# Get project root (RAG_PROJ directory)
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent.absolute()

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
QDRANT_STORAGE_DIR = DATA_DIR / "qdrant_storage"

# Logs directory
LOGS_DIR = PROJECT_ROOT / "logs"

# Create directories if they don't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(QDRANT_STORAGE_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# ============================================================================
# QDRANT DATABASE CONFIGURATIONS
# ============================================================================
QDRANT_HOST = "localhost"
QDRANT_PORT = 6333
VECTOR_SIZE = 384  # Dimension size for all-MiniLM-L6-v2 model
VECTOR_DISTANCE = "COSINE"

# ============================================================================
# MODEL CONFIGURATIONS
# ============================================================================
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
RERANKER_MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# ============================================================================
# LLM API CONFIGURATIONS
# ============================================================================
VLLM_API_URL = "http://localhost:11434/api/chat"
LLM_MODEL_NAME = "phi4:14b"
MODEL_MAX_TOKENS = 4096

# ============================================================================
# TEXT PROCESSING CONFIGURATIONS
# ============================================================================
CHUNK_MAX_WORDS = 100
CHUNK_OVERLAP = 30
MAX_PROMPT_TOKENS = 1000
SEARCH_LIMIT = 15
TOP_RERANKED_RESULTS = 5

# ============================================================================
# RESPONSE CONFIGURATIONS
# ============================================================================
MIN_COMPLETION_TOKENS = 128
MAX_COMPLETION_TOKENS = 512

# ============================================================================
# CORS CONFIGURATIONS
# ============================================================================
CORS_ORIGINS = ["*"]
CORS_CREDENTIALS = True
CORS_METHODS = ["*"]
CORS_HEADERS = ["*"]

# ============================================================================
# SUPPORTED FILE FORMATS
# ============================================================================
SUPPORTED_EXTENSIONS = {
    "pdf": [".pdf"],
    "word": [".docx"],
    "excel": [".xlsx", ".xls"],
    "csv": [".csv"],
    "text": [".txt", ".md", ".rtf"]
}
