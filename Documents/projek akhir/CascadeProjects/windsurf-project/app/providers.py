"""Factory pluggable untuk LLM & Embedding.

Provider didaftarkan via .env:
    LLM_PROVIDER       : gemini | groq
    EMBEDDING_PROVIDER : gemini

Setiap provider butuh API key di .env yang sesuai (GOOGLE_API_KEY
atau GROQ_API_KEY). Groq tidak menyediakan API embedding, sehingga
embedding selalu memakai Gemini.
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

    if provider == "gemini":
        _require(settings.google_api_key, provider, "GOOGLE_API_KEY")
        from langchain_google_genai import ChatGoogleGenerativeAI

        # Workaround bug langchain-google-genai 2.0.5: di async path, kwargs
        # (termasuk `temperature`) ikut diteruskan ke
        # `async_client.generate_content()` yang tidak menerima argumen tsb.
        # Subclass ini menelan kwargs sampling pada async generate/stream
        # supaya RAGAS dapat memakai Gemini sebagai judge tanpa error.
        SAMPLING_KWARGS_TO_STRIP = (
            "temperature",
            "top_p",
            "top_k",
            "max_tokens",
            "max_output_tokens",
            "n",
            "stop",
            "presence_penalty",
            "frequency_penalty",
            "seed",
        )

        class _GeminiLLMPatched(ChatGoogleGenerativeAI):
            async def _agenerate(self, *args: Any, **kwargs: Any):  # type: ignore[override]
                for k in SAMPLING_KWARGS_TO_STRIP:
                    kwargs.pop(k, None)
                return await super()._agenerate(*args, **kwargs)

            async def _astream(self, *args: Any, **kwargs: Any):  # type: ignore[override]
                for k in SAMPLING_KWARGS_TO_STRIP:
                    kwargs.pop(k, None)
                async for chunk in super()._astream(*args, **kwargs):
                    yield chunk

        return _GeminiLLMPatched(
            model=model,
            google_api_key=settings.google_api_key,
            temperature=temperature,
            # 32768 = batas atas output Gemini 2.5 Flash. Diperlukan supaya
            # thinking-mode (yang ikut menyita kuota output) tidak menyebabkan
            # response RAGAS judge ter-truncate (LLMDidNotFinishException).
            max_output_tokens=32768,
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
        f"Pilih: gemini | groq"
    )


def get_embeddings(settings: Settings) -> Embeddings:
    """Buat instance Embedding sesuai EMBEDDING_PROVIDER."""
    provider = settings.embedding_provider.lower()
    model = settings.embedding_model

    if provider == "gemini":
        _require(settings.google_api_key, provider, "GOOGLE_API_KEY")
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        return GoogleGenerativeAIEmbeddings(
            model=model,
            google_api_key=settings.google_api_key,
        )

    raise ValueError(
        f"EMBEDDING_PROVIDER tidak dikenal: '{provider}'. Pilih: gemini"
    )


def describe(settings: Settings) -> dict[str, Any]:
    """Ringkasan provider aktif untuk ditampilkan di UI."""
    return {
        "llm_provider": settings.llm_provider,
        "llm_model": settings.llm_model,
        "embedding_provider": settings.embedding_provider,
        "embedding_model": settings.embedding_model,
    }
