"""CLI-интерфейс."""

import sys
from pathlib import Path

import config
from chat_history import ChatHistory
from document_loader import DocumentLoader
from rag_engine import RAGEngine


def print_banner():
    print("""
    ╔═══════════════════════════════════════╗
    ║     🔒 DOCMIND — Приватный AI         ║
    ║      Работает полностью локально      ║
    ╚═══════════════════════════════════════╝
    Команды: /index — индексировать документы
             /clear — очистить историю
             /quit  — выход
    """)


def main():
    print_banner()
    
    history = ChatHistory()
    engine = RAGEngine()
    loader = DocumentLoader(config.CHUNK_SIZE, config.CHUNK_OVERLAP)
    
    while True:
        try:
            user_input = input("\n🧑 Вы: ").strip()
            
            if not user_input:
                continue
            
            if user_input == "/quit":
                print("👋 До свидания!")
                break
            
            elif user_input == "/clear":
                history.clear()
                print("🗑️ История очищена.")
                continue
            
            elif user_input == "/index":
                print("📚 Индексация документов...")
                docs = loader.load_directory(config.DATA_DIR)
                engine.add_documents(docs)
                print(f"✅ Готово! Добавлено {len(docs)} чанков.")
                continue
            
            history.add("user", user_input)
            
            print("🤖 Бот: ", end="", flush=True)
            result = engine.chat(user_input)
            print(result["answer"])
            
            if result["sources"]:
                sources = ", ".join(set(result["sources"]))
                print(f"   📎 Источники: {sources}")
            
            history.add("assistant", result["answer"])
            
        except KeyboardInterrupt:
            print("\n👋 До свидания!")
            break
        except Exception as e:
            print(f"❌ Ошибка: {e}")


if __name__ == "__main__":
    main()
