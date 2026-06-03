"""Pipeline RAG: retrieval dari ChromaDB + generation dengan Gemini."""
from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.language_models import BaseChatModel

from app.config import Settings, get_settings
from app.prompts import QA_TEMPLATE, SYSTEM_PROMPT, format_context, format_history
from app.providers import get_embeddings, get_llm


@dataclass
class RAGAnswer:
    """Hasil akhir dari pipeline RAG."""

    question: str
    answer: str
    sources: list[dict[str, Any]]
    # Full chunk text dari retrieved docs (untuk evaluasi RAGAS).
    contexts: list[str] = field(default_factory=list)


@lru_cache(maxsize=1)
def _get_components() -> tuple[Settings, Chroma, BaseChatModel]:
    settings = get_settings()
    settings.validate()

    embeddings = get_embeddings(settings)
    vectorstore = Chroma(
        collection_name=settings.collection_name,
        embedding_function=embeddings,
        persist_directory=str(settings.vector_dir),
    )
    llm = get_llm(settings)
    return settings, vectorstore, llm


def retrieve(question: str, k: int | None = None) -> list[Document]:
    """Ambil top-k chunks paling relevan untuk pertanyaan."""
    settings, vectorstore, _ = _get_components()
    return vectorstore.similarity_search(question, k=k or settings.top_k)


def _docs_to_sources(docs: list[Document]) -> list[dict[str, Any]]:
    out = []
    for d in docs:
        out.append(
            {
                "source": d.metadata.get("source", "unknown"),
                "page": d.metadata.get("page"),
                "snippet": d.page_content[:240].strip().replace("\n", " ") + "...",
            }
        )
    return out


def answer(question: str, history: list[dict[str, str]] | None = None) -> RAGAnswer:
    """Eksekusi RAG end-to-end: retrieve -> susun prompt -> generate."""
    if not question or not question.strip():
        return RAGAnswer(question=question, answer="Silakan ketik pertanyaan terlebih dahulu.", sources=[])

    _, _, llm = _get_components()
    docs = retrieve(question)

    prompt = QA_TEMPLATE.format(
        system=SYSTEM_PROMPT,
        context=format_context(docs),
        history=format_history(history or []),
        question=question.strip(),
    )

    response = llm.invoke(prompt)
    text = response.content if hasattr(response, "content") else str(response)

    return RAGAnswer(
        question=question,
        answer=text.strip(),
        sources=_docs_to_sources(docs),
        contexts=[d.page_content for d in docs],
    )


if __name__ == "__main__":
    # Mode CLI sederhana untuk uji cepat tanpa UI.
    print("RAG Chatbot Akademik (CLI). Ketik 'keluar' untuk berhenti.\n")
    chat_history: list[dict[str, str]] = []
    while True:
        try:
            q = input("Anda: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if q.lower() in {"keluar", "exit", "quit"}:
            break
        if not q:
            continue
        result = answer(q, history=chat_history)
        print(f"\nAsisten: {result.answer}\n")
        if result.sources:
            print("Sumber:")
            for s in result.sources:
                page = f" (hal. {s['page'] + 1})" if isinstance(s["page"], int) else ""
                print(f"  - {s['source']}{page}")
            print()
        chat_history.append({"role": "user", "content": q})
        chat_history.append({"role": "assistant", "content": result.answer})
