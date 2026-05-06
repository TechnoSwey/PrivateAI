"""Веб-интерфейс на Streamlit."""

import streamlit as st
from pathlib import Path

import config
from chat_history import ChatHistory
from document_loader import DocumentLoader
from rag_engine import RAGEngine


st.set_page_config(
    page_title="DocMind — Приватный AI",
    page_icon="🔒",
    layout="wide"
)

st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .stChatMessage { border-radius: 15px; padding: 10px; }
    .source-badge { 
        background: #1f2937; 
        padding: 2px 8px; 
        border-radius: 12px; 
        font-size: 0.8em;
        color: #9ca3af;
    }
</style>
""", unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = ChatHistory()
if "engine" not in st.session_state:
    st.session_state.engine = RAGEngine()


def sidebar():
    with st.sidebar:
        st.title("🔒 DocMind")
        st.markdown("Приватный AI-ассистент с RAG")
        st.divider()
        
        st.subheader("📁 Документы")
        uploaded_files = st.file_uploader(
            "Загрузи TXT, PDF, MD",
            type=["txt", "pdf", "md"],
            accept_multiple_files=True
        )
        
        if uploaded_files and st.button("📚 Индексировать"):
            with st.spinner("Обработка..."):
                for file in uploaded_files:
                    path = config.DATA_DIR / file.name
                    path.write_bytes(file.getvalue())
                
                loader = DocumentLoader(
                    chunk_size=config.CHUNK_SIZE,
                    overlap=config.CHUNK_OVERLAP
                )
                docs = loader.load_directory(config.DATA_DIR)
                st.session_state.engine.add_documents(docs)
                
                st.success(f"✅ Индексировано {len(docs)} чанков!")
        
        st.divider()
        if st.button("🗑️ Очистить историю"):
            st.session_state.history.clear()
            st.rerun()
        
        if st.button("🗑️ Очистить базу"):
            st.session_state.engine.clear()
            st.success("База очищена!")
        
        st.divider()
        st.caption(f"Модель: `{config.OLLAMA_MODEL}`")
        st.caption(f"Эмбеддинги: `{config.EMBEDDING_MODEL}`")


def chat_interface():
    st.subheader("💬 Чат")
    
    for msg in st.session_state.history.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    
    if prompt := st.chat_input("Задай вопрос по документам..."):
        st.session_state.history.add("user", prompt)
        
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Думаю..."):
                result = st.session_state.engine.chat(prompt)
            
            st.write(result["answer"])
            
            if result["sources"]:
                sources_html = " ".join([
                    f'<span class="source-badge">📄 {s}</span>'
                    for s in set(result["sources"])
                ])
                st.markdown(f"**Источники:** {sources_html}", unsafe_allow_html=True)
        
        st.session_state.history.add("assistant", result["answer"])


sidebar()
chat_interface()
