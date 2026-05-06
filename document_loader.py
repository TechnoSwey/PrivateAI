"""Загрузка и парсинг документов."""

import re
from pathlib import Path
from typing import List

import PyPDF2


class DocumentLoader:
    """Загружает TXT, PDF и разбивает на чанки."""
    
    SUPPORTED = {".txt", ".pdf", ".md"}
    
    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def load_file(self, path: Path) -> str:
        """Читает файл в строку."""
        ext = path.suffix.lower()
        
        if ext == ".txt" or ext == ".md":
            return path.read_text(encoding="utf-8")
        
        elif ext == ".pdf":
            text = ""
            with open(path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() or ""
            return text
        
        else:
            raise ValueError(f"Неподдерживаемый формат: {ext}")
    
    def chunk_text(self, text: str) -> List[str]:
        """Разбивает текст на перекрывающиеся чанки."""
        text = re.sub(r'\s+', ' ', text).strip()
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            
            if end < len(text):
                match = re.search(r'[.!?]\s', chunk[::-1])
                if match:
                    split_point = len(chunk) - match.start() - 1
                    chunk = chunk[:split_point]
                    start += split_point + 1
                else:
                    start = end - self.overlap
            else:
                start = end
            
            if chunk.strip():
                chunks.append(chunk.strip())
        
        return chunks
    
    def load_directory(self, directory: Path) -> List[dict]:
        """Загружает все файлы из папки."""
        documents = []
        
        for file_path in directory.iterdir():
            if file_path.suffix.lower() in self.SUPPORTED:
                try:
                    text = self.load_file(file_path)
                    chunks = self.chunk_text(text)
                    
                    for i, chunk in enumerate(chunks):
                        documents.append({
                            "text": chunk,
                            "source": file_path.name,
                            "chunk_id": i
                        })
                    
                    print(f"✅ Загружен: {file_path.name} ({len(chunks)} чанков)")
                    
                except Exception as e:
                    print(f"❌ Ошибка с {file_path.name}: {e}")
        
        return documents