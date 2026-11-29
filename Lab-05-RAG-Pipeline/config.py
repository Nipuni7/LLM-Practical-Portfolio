
"""Shared configuration for the university RAG assistant."""

import os
from pathlib import Path

from dotenv import load_dotenv


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent

load_dotenv(PROJECT_ROOT / ".env", override=False)
DOCUMENT_DIR = PROJECT_ROOT / "data" / "documents"
VECTOR_DB_DIR = PROJECT_ROOT / "data" / "vector_store"


# Local Ollama models
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.2:3b")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "qwen3-embedding:0.6b")


# Document processing settings
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


# Retrieval settings
COLLECTION_NAME = "university_knowledge"
TOP_K = 4


# Answer generation settings
TEMPERATURE = 0.0
