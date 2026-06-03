"""Streamlit UI untuk RAG Chatbot Akademik.

Jalankan dari root project:
    streamlit run ui/streamlit_app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

# Pastikan import `app.*` bekerja saat dijalankan via `streamlit run`.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.rag import answer  # noqa: E402

st.set_page_config(
    page_title="RAG Chatbot Akademik",
    page_icon="🎓",
    layout="centered",
)

st.title("🎓 RAG Chatbot Akademik")
st.caption("Tanyakan apa pun tentang dokumen akademik kampus.")

with st.sidebar:
    st.header("Pengaturan")
    try:
        settings = get_settings()
        settings.validate()
        st.success("Konfigurasi valid.")
        st.write(f"**LLM provider:** `{settings.llm_provider}`")
        st.write(f"**LLM model:** `{settings.llm_model}`")
        st.write(f"**Embedding provider:** `{settings.embedding_provider}`")
        st.write(f"**Embedding model:** `{settings.embedding_model}`")
        st.write(f"**Top-K retrieval:** `{settings.top_k}`")
        st.write(f"**Folder data:** `{settings.data_dir.name}/`")
    except Exception as e:  # noqa: BLE001
        st.error(str(e))
        st.stop()

    st.divider()
    st.markdown(
        "**Cara pakai:**\n"
        "1. Letakkan PDF/DOCX/TXT di folder `data/raw/`.\n"
        "2. Jalankan `python -m app.ingest` di terminal.\n"
        "3. Mulai bertanya di sini."
    )
    if st.button("🧹 Bersihkan riwayat chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# State percakapan
if "messages" not in st.session_state:
    st.session_state.messages = []

# Tampilkan riwayat
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("sources"):
            with st.expander("📚 Sumber"):
                for s in msg["sources"]:
                    page = f" (hal. {s['page'] + 1})" if isinstance(s["page"], int) else ""
                    st.markdown(f"- **{s['source']}**{page}\n\n  > {s['snippet']}")

# Input pertanyaan
if user_input := st.chat_input("Tulis pertanyaan kamu di sini..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Mencari dokumen relevan & menyusun jawaban..."):
            try:
                # Kirim hanya pasangan turn sebelumnya (tanpa pesan user terakhir).
                history = st.session_state.messages[:-1]
                result = answer(user_input, history=history)
            except Exception as e:  # noqa: BLE001
                st.error(f"Terjadi kesalahan: {e}")
                st.stop()

        st.markdown(result.answer)
        if result.sources:
            with st.expander("📚 Sumber"):
                for s in result.sources:
                    page = f" (hal. {s['page'] + 1})" if isinstance(s["page"], int) else ""
                    st.markdown(f"- **{s['source']}**{page}\n\n  > {s['snippet']}")

    st.session_state.messages.append(
        {"role": "assistant", "content": result.answer, "sources": result.sources}
    )
