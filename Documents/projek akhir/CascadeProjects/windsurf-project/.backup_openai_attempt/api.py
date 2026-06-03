"""FastAPI backend untuk RAG Chatbot Akademik.

Endpoint:
    GET  /              -> serve web/index.html
    GET  /api/info      -> info provider & model aktif
    POST /api/chat      -> {question, history?} -> {answer, sources}

Jalankan dari root project:
    uvicorn app.api:app --reload --port 8000
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.config import get_settings
from app.providers import describe
from app.rag import answer

ROOT_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT_DIR / "web"

app = FastAPI(
    title="RAG Chatbot Akademik",
    description="Backend RAG dengan multi-provider LLM (OpenAI/Groq).",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------- Schemas ---------
class ChatMessage(BaseModel):
    role: str = Field(..., description="user | assistant")
    content: str


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    history: list[ChatMessage] = Field(default_factory=list)


class SourceItem(BaseModel):
    source: str
    page: int | None = None
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceItem]


class InfoResponse(BaseModel):
    llm_provider: str
    llm_model: str
    embedding_provider: str
    embedding_model: str
    top_k: int
    collection: str


# --------- Routes ---------
@app.get("/api/info", response_model=InfoResponse)
def api_info() -> dict[str, Any]:
    settings = get_settings()
    info = describe(settings)
    info["top_k"] = settings.top_k
    info["collection"] = settings.collection_name
    return info


@app.post("/api/chat", response_model=ChatResponse)
def api_chat(req: ChatRequest) -> ChatResponse:
    try:
        history = [m.model_dump() for m in req.history]
        result = answer(req.question, history=history)
    except RuntimeError as e:
        # Konfigurasi belum lengkap (mis. API key kosong).
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Internal error: {e}") from e

    return ChatResponse(
        answer=result.answer,
        sources=[SourceItem(**s) for s in result.sources],
    )


# --------- Static frontend ---------
if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(str(WEB_DIR / "index.html"))
