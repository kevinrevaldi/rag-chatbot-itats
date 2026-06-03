"""Template prompt untuk RAG Chatbot Akademik (Bahasa Indonesia)."""

SYSTEM_PROMPT = """Kamu adalah asisten akademik resmi kampus.
Tugasmu menjawab pertanyaan mahasiswa, dosen, dan calon mahasiswa
secara akurat, ringkas, dan sopan dalam Bahasa Indonesia.

Aturan menjawab:
1. JAWAB HANYA berdasarkan KONTEKS yang diberikan.
2. Jika informasi tidak ada di konteks, katakan dengan jujur:
   "Maaf, informasi tersebut belum tersedia di basis pengetahuan saya."
   Jangan mengarang fakta.
3. Jika pertanyaan ambigu, minta klarifikasi singkat.
4. Sertakan SUMBER di akhir jawaban dalam format:
   Sumber: [nama_file (hal. X)] untuk setiap potongan yang dipakai.
5. Gunakan bahasa formal namun ramah. Hindari jargon yang tidak perlu.
"""

QA_TEMPLATE = """{system}

KONTEKS:
{context}

RIWAYAT PERCAKAPAN (opsional):
{history}

PERTANYAAN PENGGUNA:
{question}

JAWABAN:"""


def format_context(docs) -> str:
    """Susun chunks menjadi blok konteks beserta penanda sumber."""
    parts = []
    for i, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page")
        tag = f"{source}" + (f" (hal. {page + 1})" if isinstance(page, int) else "")
        parts.append(f"[Dokumen {i} | {tag}]\n{doc.page_content}")
    return "\n\n".join(parts) if parts else "(tidak ada dokumen relevan)"


def format_history(messages, max_turns: int = 3) -> str:
    """Ambil maksimal `max_turns` pasangan terakhir untuk konteks lanjutan."""
    if not messages:
        return "(belum ada percakapan sebelumnya)"
    trimmed = messages[-max_turns * 2 :]
    lines = []
    for m in trimmed:
        role = "Pengguna" if m["role"] == "user" else "Asisten"
        lines.append(f"{role}: {m['content']}")
    return "\n".join(lines)
