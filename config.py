"""Конфигурация проекта."""

import os
from pathlib import Path

# Пути
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
VECTOR_STORE_DIR = BASE_DIR / "vector_store"
HISTORY_FILE = BASE_DIR / "chat_history.json"

# Создаём папки если нет
DATA_DIR.mkdir(exist_ok=True)
VECTOR_STORE_DIR.mkdir(exist_ok=True)

# Модели
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")

# RAG настройки
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_RESULTS = 3

# Системный промпт
SYSTEM_PROMPT = """Ты — DocMind, приватный AI-ассистент. 
Отвечай на основе предоставленных документов. 
Если ответа нет в документах — скажи честно."""