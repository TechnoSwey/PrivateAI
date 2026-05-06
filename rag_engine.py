"""RAG: Retrieval-Augmented Generation."""

import ollama
import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

import config


class RAGEngine:
    """Движок поиска и генерации."""
    
    def __init__(self):
        self.client = chromadb.PersistentClient(path=str(config.VECTOR_STORE_DIR))
        
        self.embedding_fn = OllamaEmbeddingFunction(
            model_name=config.EMBEDDING_MODEL,
            url="http://localhost:11434/api/embeddings"
        )
        
        self.collection = self.client.get_or_create_collection(
            name="documents",
            embedding_function=self.embedding_fn
        )
    
    def add_documents(self, documents: list):
        """Добавляет документы в векторное хранилище."""
        if not documents:
            return
        
        texts = [doc["text"] for doc in documents]
        ids = [f"{doc['source']}_{doc['chunk_id']}" for doc in documents]
        metadatas = [{"source": doc["source"]} for doc in documents]
        
        self.collection.add(
            documents=texts,
            ids=ids,
            metadatas=metadatas
        )
        
        print(f"📚 Добавлено {len(documents)} чанков в базу")
    
    def search(self, query: str, top_k: int = None) -> list:
        """Ищет релевантные чанки."""
        top_k = top_k or config.TOP_K_RESULTS
        
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        return [
            {
                "text": doc,
                "source": meta["source"]
            }
            for doc, meta in zip(
                results["documents"][0],
                results["metadatas"][0]
            )
        ]
    
    def generate(self, query: str, context: list) -> str:
        """Генерирует ответ с учётом контекста."""
        context_text = "\n\n".join([
            f"[Из документа: {item['source']}]\n{item['text']}"
            for item in context
        ])
        
        prompt = f"""{config.SYSTEM_PROMPT}

Контекст из документов:
{context_text}

Вопрос пользователя: {query}

Ответь на основе контекста. Если информации недостаточно, скажи об этом честно."""

        response = ollama.chat(
            model=config.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        
        return response["message"]["content"]
    
    def chat(self, query: str) -> dict:
        """Полный цикл: поиск + генерация."""
        context = self.search(query)
        answer = self.generate(query, context)
        
        return {
            "answer": answer,
            "sources": [item["source"] for item in context]
        }
    
    def clear(self):
        """Очищает базу."""
        self.client.delete_collection("documents")
        self.collection = self.client.get_or_create_collection(
            name="documents",
            embedding_function=self.embedding_fn
        )