"""Konfigurasi terpusat untuk RAG Chatbot Akademik.

Membaca variabel dari file .env (lihat .env.example) dengan default yang aman.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Matikan telemetri ChromaDB (mencegah warning posthog yang tidak relevan).
os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")
os.environ.setdefault("CHROMA_TELEMETRY_IMPL", "none")

ROOT_DIR = Path(__file__).resolve().parent.parent


def _env(key: str, default: str) -> str:
    value = os.getenv(key)
    return value if value is not None and value.strip() != "" else default


def _env_int(key: str, default: int) -> int:
    try:
        return int(_env(key, str(default)))
    except ValueError:
        return default


VALID_LLM_PROVIDERS = {"gemini", "groq"}
VALID_EMBED_PROVIDERS = {"gemini"}

DEFAULT_LLM_MODELS = {
    "gemini": "gemini-2.5-flash",
    "groq": "llama-3.3-70b-versatile",
}
DEFAULT_EMBED_MODELS = {
    "gemini": "models/gemini-embedding-001",
}


@dataclass(frozen=True)
class Settings:
    # Provider switches
    llm_provider: str
    embedding_provider: str
    llm_model: str
    embedding_model: str

    # API keys per provider
    google_api_key: str
    groq_api_key: str

    # Storage & retrieval
    data_dir: Path
    vector_dir: Path
    collection_name: str
    chunk_size: int
    chunk_overlap: int
    top_k: int

    def validate(self) -> None:
        if self.llm_provider not in VALID_LLM_PROVIDERS:
            raise RuntimeError(
                f"LLM_PROVIDER tidak valid: '{self.llm_provider}'. "
                f"Pilih: {', '.join(sorted(VALID_LLM_PROVIDERS))}."
            )
        if self.embedding_provider not in VALID_EMBED_PROVIDERS:
            raise RuntimeError(
                f"EMBEDDING_PROVIDER tidak valid: '{self.embedding_provider}'. "
                f"Pilih: {', '.join(sorted(VALID_EMBED_PROVIDERS))}."
            )
        # Cek key yang diperlukan oleh provider terpilih.
        needed: list[tuple[str, str]] = []
        if self.llm_provider == "gemini" or self.embedding_provider == "gemini":
            needed.append(("GOOGLE_API_KEY", self.google_api_key))
        if self.llm_provider == "groq":
            needed.append(("GROQ_API_KEY", self.groq_api_key))
        for env_name, val in needed:
            if not val or val.startswith("ISI_"):
                raise RuntimeError(
                    f"{env_name} belum diisi di .env, padahal dibutuhkan oleh "
                    f"provider yang dipilih (LLM='{self.llm_provider}', "
                    f"EMBEDDING='{self.embedding_provider}')."
                )


def _resolve_default(env_key: str, fallback_table: dict[str, str], provider_key: str) -> str:
    """Pilih default model berdasarkan provider, kecuali user sudah set di .env."""
    val = os.getenv(env_key)
    if val and val.strip():
        return val
    return fallback_table.get(provider_key, "")


def get_settings() -> Settings:
    llm_provider = _env("LLM_PROVIDER", "gemini").lower()
    embedding_provider = _env("EMBEDDING_PROVIDER", "gemini").lower()

    settings = Settings(
        llm_provider=llm_provider,
        embedding_provider=embedding_provider,
        llm_model=_resolve_default("LLM_MODEL", DEFAULT_LLM_MODELS, llm_provider),
        embedding_model=_resolve_default("EMBEDDING_MODEL", DEFAULT_EMBED_MODELS, embedding_provider),
        google_api_key=_env("GOOGLE_API_KEY", ""),
        groq_api_key=_env("GROQ_API_KEY", ""),
        data_dir=(ROOT_DIR / _env("DATA_DIR", "data/raw")).resolve(),
        vector_dir=(ROOT_DIR / _env("VECTOR_DIR", "data/vector_store")).resolve(),
        collection_name=_env("COLLECTION_NAME", "kampus_akademik"),
        chunk_size=_env_int("CHUNK_SIZE", 800),
        chunk_overlap=_env_int("CHUNK_OVERLAP", 120),
        top_k=_env_int("TOP_K", 5),
    )
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.vector_dir.mkdir(parents=True, exist_ok=True)
    return settings
