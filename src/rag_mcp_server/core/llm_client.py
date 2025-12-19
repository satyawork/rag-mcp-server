"""
LLM client module
Handles communication with Large Language Model API
"""

import logging
import requests
from rag_mcp_server.core.config import VLLM_API_URL, LLM_MODEL_NAME, MODEL_MAX_TOKENS, MIN_COMPLETION_TOKENS, MAX_COMPLETION_TOKENS

# Configure logging
logger = logging.getLogger(__name__)


def build_llm_payload(question: str, context: str) -> dict:
    """
    Build the payload for LLM API request
    
    Args:
        question (str): User's question
        context (str): Retrieved context from vector database
    
    Returns:
        dict: Formatted payload for LLM API
    """
    logger.info("Building LLM API payload")
    
    # Calculate token estimation (rough approximation)
    prompt_content = f"Context:\n{context}\n\nQuestion: {question}"
    prompt_tokens_est = len(prompt_content.split())
    
    # Calculate available tokens for completion
    available_for_completion = MODEL_MAX_TOKENS - prompt_tokens_est
    max_tokens = max(MIN_COMPLETION_TOKENS, min(MAX_COMPLETION_TOKENS, available_for_completion))
    
    logger.debug(f"Estimated prompt tokens: {prompt_tokens_est}")
    logger.debug(f"Max completion tokens: {max_tokens}")
    
    payload = {
        "model": LLM_MODEL_NAME,
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful AI assistant. Use the context below to answer factually and concisely."
            },
            {
                "role": "user",
                "content": prompt_content
            }
        ]
    }
    
    logger.info("LLM payload built successfully")
    return payload


def call_llm_api(question: str, context: str) -> dict:
    """
    Call the LLM API and get response
    
    Args:
        question (str): User's question
        context (str): Retrieved context from vector database
    
    Returns:
        dict: API response or error details
    """
    logger.info(f"Calling LLM API at {VLLM_API_URL}")
    
    # Build request payload
    payload = build_llm_payload(question, context)
    
    try:
        # Make POST request to LLM API
        logger.debug("Sending request to LLM API")
        response = requests.post(VLLM_API_URL, json=payload, timeout=60)
        
        # Check response status
        if response.status_code == 200:
            logger.info("LLM API call successful")
            return response.json()
        else:
            logger.error(f"LLM API returned error status: {response.status_code}")
            
            # Try to parse error details
            try:
                error_detail = response.json()
            except Exception:
                error_detail = response.text
            
            return {
                "error": "vLLM request failed",
                "status_code": response.status_code,
                "detail": error_detail
            }
    
    except requests.exceptions.Timeout:
        logger.error("LLM API request timed out")
        return {
            "error": "LLM API request timed out",
            "detail": "The request took too long to complete"
        }
    
    except requests.exceptions.ConnectionError as e:
        logger.error(f"Failed to connect to LLM API: {str(e)}")
        return {
            "error": "Failed to connect to LLM API",
            "detail": str(e)
        }
    
    except Exception as e:
        logger.error(f"Unexpected error during LLM API call: {str(e)}")
        return {
            "error": "Unexpected error during LLM API call",
            "detail": str(e)
        }
