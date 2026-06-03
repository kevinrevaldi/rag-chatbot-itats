"""Factory pluggable untuk LLM & Embedding.

Provider didaftarkan via .env:
    LLM_PROVIDER       : openai | groq
    EMBEDDING_PROVIDER : openai

Setiap provider butuh API key di .env yang sesuai (OPENAI_API_KEY
atau GROQ_API_KEY). Groq tidak menyediakan API embedding, sehingga
embedding selalu memakai OpenAI.
"""
from __future__ import annotations

from typing import Any

from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel

from app.config import Settings


def _require(api_key: str, provider: str, env_name: str) -> None:
    if not api_key:
        raise RuntimeError(
            f"{env_name} belum diisi di .env, padahal provider yang dipilih = '{provider}'."
        )


def get_llm(settings: Settings) -> BaseChatModel:
    """Buat instance Chat LLM sesuai LLM_PROVIDER."""
    provider = settings.llm_provider.lower()
    model = settings.llm_model
    temperature = 0.2

    if provider == "openai":
        _require(settings.openai_api_key, provider, "OPENAI_API_KEY")
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model,
            api_key=settings.openai_api_key,
            temperature=temperature,
        )

    if provider == "groq":
        _require(settings.groq_api_key, provider, "GROQ_API_KEY")
        from langchain_groq import ChatGroq

        return ChatGroq(
            model=model,
            api_key=settings.groq_api_key,
            temperature=temperature,
        )

    raise ValueError(
        f"LLM_PROVIDER tidak dikenal: '{provider}'. "
        f"Pilih: openai | groq"
    )


def get_embeddings(settings: Settings) -> Embeddings:
    """Buat instance Embedding sesuai EMBEDDING_PROVIDER."""
    provider = settings.embedding_provider.lower()
    model = settings.embedding_model

    if provider == "openai":
        _require(settings.openai_api_key, provider, "OPENAI_API_KEY")
        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(
            model=model,
            api_key=settings.openai_api_key,
        )

    raise ValueError(
        f"EMBEDDING_PROVIDER tidak dikenal: '{provider}'. Pilih: openai"
    )


def describe(settings: Settings) -> dict[str, Any]:
    """Ringkasan provider aktif untuk ditampilkan di UI."""
    return {
        "llm_provider": settings.llm_provider,
        "llm_model": settings.llm_model,
        "embedding_provider": settings.embedding_provider,
        "embedding_model": settings.embedding_model,
    }
