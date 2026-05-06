"""Управление историей чата."""

import json
from datetime import datetime
from pathlib import Path

import config


class ChatHistory:
    """Сохраняет и загружает историю."""
    
    def __init__(self, file_path: Path = None):
        self.file_path = file_path or config.HISTORY_FILE
        self.messages = []
        self.load()
    
    def load(self):
        """Загружает историю из файла."""
        if self.file_path.exists():
            with open(self.file_path, "r", encoding="utf-8") as f:
                self.messages = json.load(f)
    
    def save(self):
        """Сохраняет историю."""
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=2)
    
    def add(self, role: str, content: str):
        """Добавляет сообщение."""
        self.messages.append({
            "role": role,
            "content": content,
            "time": datetime.now().isoformat()
        })
        self.save()
    
    def get_recent(self, n: int = 10) -> list:
        """Возвращает последние n сообщений."""
        return self.messages[-n:] if len(self.messages) > n else self.messages
    
    def clear(self):
        """Очищает историю."""
        self.messages = []
        self.file_path.unlink(missing_ok=True)
    
    def __len__(self):
        return len(self.messages)