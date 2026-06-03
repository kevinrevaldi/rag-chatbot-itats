"""Pipeline ingest: load dokumen -> chunking -> embedding -> simpan ke ChromaDB.

Cara pakai (dari root project):
    python -m app.ingest                 # ingest semua file di data/raw
    python -m app.ingest --reset         # hapus index lama lalu ingest ulang
    python -m app.ingest --path file.pdf # ingest 1 file spesifik
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from typing import Iterable

from langchain_chroma import Chroma
from langchain_community.document_loaders import (
    Docx2txtLoader,
    PyPDFLoader,
    TextLoader,
)
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from tqdm import tqdm

from app.config import get_settings
from app.providers import get_embeddings

SUPPORTED_EXT = {".pdf", ".docx", ".txt", ".md"}


def _load_one(path: Path) -> list[Document]:
    """Load satu file menjadi list Document."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        loader = PyPDFLoader(str(path))
    elif suffix == ".docx":
        loader = Docx2txtLoader(str(path))
    elif suffix in {".txt", ".md"}:
        loader = TextLoader(str(path), encoding="utf-8")
    else:
        return []
    docs = loader.load()
    for d in docs:
        d.metadata["source"] = path.name
    return docs


def load_documents(data_dir: Path, only: Path | None = None) -> list[Document]:
    """Load semua dokumen dari folder, atau hanya 1 file jika `only` diberikan."""
    if only is not None:
        if not only.exists():
            raise FileNotFoundError(f"File tidak ditemukan: {only}")
        return _load_one(only)

    files: Iterable[Path] = (
        p for p in data_dir.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXT
    )
    all_docs: list[Document] = []
    for f in files:
        try:
            all_docs.extend(_load_one(f))
        except Exception as e:  # noqa: BLE001
            print(f"[WARN] Gagal load {f.name}: {e}")
    return all_docs


def split_documents(docs: list[Document], chunk_size: int, chunk_overlap: int) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", "? ", "! ", " ", ""],
    )
    return splitter.split_documents(docs)


def build_vectorstore(reset: bool = False, only: Path | None = None) -> int:
    """Bangun atau perbarui vector store. Mengembalikan jumlah chunk yang diindeks."""
    settings = get_settings()
    settings.validate()

    if reset and settings.vector_dir.exists():
        print(f"[INFO] Menghapus index lama: {settings.vector_dir}")
        shutil.rmtree(settings.vector_dir)
        settings.vector_dir.mkdir(parents=True, exist_ok=True)

    print(f"[INFO] Memuat dokumen dari: {settings.data_dir}")
    raw_docs = load_documents(settings.data_dir, only=only)
    if not raw_docs:
        print("[WARN] Tidak ada dokumen yang ditemukan. "
              "Tambahkan file ke folder data/raw lalu jalankan ulang.")
        return 0
    print(f"[INFO] {len(raw_docs)} halaman/bagian dokumen dimuat.")

    chunks = split_documents(raw_docs, settings.chunk_size, settings.chunk_overlap)
    print(f"[INFO] Dipotong menjadi {len(chunks)} chunk.")

    embeddings = get_embeddings(settings)

    vectorstore = Chroma(
        collection_name=settings.collection_name,
        embedding_function=embeddings,
        persist_directory=str(settings.vector_dir),
    )
    print(
        f"[INFO] Embedding provider: {settings.embedding_provider} "
        f"({settings.embedding_model})"
    )

    # Tambahkan dengan progress bar (per batch agar hemat memori & lebih informatif)
    batch = 64
    for i in tqdm(range(0, len(chunks), batch), desc="Mengindeks", unit="batch"):
        vectorstore.add_documents(chunks[i : i + batch])

    print(f"[OK] Index disimpan di: {settings.vector_dir}")
    return len(chunks)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest dokumen ke ChromaDB.")
    parser.add_argument("--reset", action="store_true", help="Hapus index lama dulu.")
    parser.add_argument("--path", type=str, default=None, help="Ingest hanya 1 file ini.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    only_path = Path(args.path).resolve() if args.path else None
    build_vectorstore(reset=args.reset, only=only_path)
