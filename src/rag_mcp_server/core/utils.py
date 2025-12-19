"""
Utility functions module
Contains reusable helper functions for text processing
"""

import logging
import pdfplumber
import docx
import pandas as pd
from rag_mcp_server.core.config import CHUNK_MAX_WORDS, CHUNK_OVERLAP, MAX_PROMPT_TOKENS

# Configure logging
logger = logging.getLogger(__name__)


def chunk_text(text: str, max_words: int = CHUNK_MAX_WORDS, overlap: int = CHUNK_OVERLAP) -> list:
    """
    Split text into overlapping chunks based on word count
    
    Args:
        text (str): Input text to chunk
        max_words (int): Maximum words per chunk
        overlap (int): Number of overlapping words between chunks
    
    Returns:
        list: List of text chunks
    """
    logger.info(f"Chunking text with max_words={max_words}, overlap={overlap}")
    
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), max_words - overlap):
        chunk = " ".join(words[i:i+max_words])
        chunks.append(chunk)
    
    logger.info(f"Created {len(chunks)} chunks from {len(words)} words")
    return chunks


def extract_text_from_file(filepath: str, filename: str, content: bytes) -> str:
    """
    Extract text from various file formats
    
    Args:
        filepath (str): Path to the file
        filename (str): Name of the file (used for extension detection)
        content (bytes): File content in bytes
    
    Returns:
        str: Extracted text content
    
    Raises:
        ValueError: If file format is unsupported or encoding fails
    """
    logger.info(f"Extracting text from file: {filename}")
    text = ""
    ext = filename.lower()
    
    try:
        # PDF extraction
        if ext.endswith(".pdf"):
            logger.debug("Processing PDF file")
            with pdfplumber.open(filepath) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text() or ""
                    text += page_text
                    logger.debug(f"Extracted {len(page_text)} chars from page {page_num}")
        
        # Word document extraction
        elif ext.endswith(".docx"):
            logger.debug("Processing DOCX file")
            doc = docx.Document(filepath)
            paragraphs = [para.text for para in doc.paragraphs]
            text = "\n".join(paragraphs)
            logger.debug(f"Extracted {len(paragraphs)} paragraphs")
        
        # Excel extraction
        elif ext.endswith((".xlsx", ".xls")):
            logger.debug("Processing Excel file")
            df = pd.read_excel(filepath)
            text = df.astype(str).apply(lambda x: " ".join(x), axis=1).str.cat(sep="\n")
            logger.debug(f"Extracted {len(df)} rows from Excel")
        
        # CSV extraction
        elif ext.endswith(".csv"):
            logger.debug("Processing CSV file")
            df = pd.read_csv(filepath)
            text = df.astype(str).apply(lambda x: " ".join(x), axis=1).str.cat(sep="\n")
            logger.debug(f"Extracted {len(df)} rows from CSV")
        
        # Plain text extraction
        elif ext.endswith((".txt", ".md", ".rtf")):
            logger.debug("Processing text file")
            try:
                text = content.decode("utf-8")
            except Exception as decode_error:
                logger.error(f"Encoding error: {str(decode_error)}")
                raise ValueError("File encoding not supported. Use UTF-8 text files.")
        
        # Unsupported format
        else:
            logger.error(f"Unsupported file format: {ext}")
            raise ValueError("Unsupported file format. Upload PDF, DOCX, TXT, CSV, XLSX, or MD.")
        
        logger.info(f"Successfully extracted {len(text)} characters from {filename}")
        return text
    
    except Exception as e:
        logger.error(f"Error extracting text from {filename}: {str(e)}")
        raise


def truncate_context(question: str, hits: list, max_prompt_tokens: int = MAX_PROMPT_TOKENS) -> str:
    """
    Truncate context to fit within token limit
    
    Args:
        question (str): User question (not used in current implementation)
        hits (list): List of search hits with ScoredPoint objects
        max_prompt_tokens (int): Maximum tokens allowed in prompt
    
    Returns:
        str: Truncated context text
    """
    logger.info(f"Truncating context from {len(hits)} hits with max tokens={max_prompt_tokens}")
    
    context_parts = []
    total_words = 0
    
    for idx, hit in enumerate(hits):
        # Handle both old format (dict-like) and new format (ScoredPoint objects)
        if hasattr(hit, 'payload'):
            # New format: ScoredPoint object from query_points
            text = hit.payload.get("text", "")
        else:
            # Old format: dict-like object
            text = hit.get("payload", {}).get("text", "")
        
        if not text:
            logger.debug(f"Hit {idx} has no text, skipping")
            continue
            
        words = text.split()
        
        # Check if adding this chunk exceeds limit
        if total_words + len(words) > max_prompt_tokens:
            logger.debug(f"Stopped at hit {idx}: would exceed token limit")
            break
        
        context_parts.append(text)
        total_words += len(words)
    
    result = "\n".join(context_parts)
    logger.info(f"Context truncated to {total_words} words from {len(context_parts)} chunks")
    
    return result
