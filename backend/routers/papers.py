"""Module 6: Academic Papers RAG endpoints (upload + query)."""
from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from backend.schemas.schemas import PaperQueryRequest, PaperQueryResponse, PaperUploadResponse
from backend.services.gemini_service import GeminiService, GeminiServiceError, get_gemini_service
from backend.services.papers_service import PapersService, PapersServiceError, get_papers_service
from backend.utils.config import get_settings
from backend.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/papers", tags=["Papers"])


def _papers_service_dep(gemini: GeminiService = Depends(get_gemini_service)) -> PapersService:
    return get_papers_service(gemini)


@router.post("/upload", response_model=PaperUploadResponse)
async def upload_paper(
    file: UploadFile = File(...),
    service: PapersService = Depends(_papers_service_dep),
) -> PaperUploadResponse:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=422, detail="Only PDF files are supported.")

    settings = get_settings()
    dest = settings.papers_dir / f"{uuid.uuid4().hex[:8]}_{file.filename}"
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        paper_id, chunk_count = await service.ingest_pdf(dest, file.filename)
    except PapersServiceError as exc:
        logger.error("Paper ingestion failed: %s", exc)
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except GeminiServiceError as exc:
        logger.error("Embedding failed during ingestion: %s", exc)
        raise HTTPException(status_code=502, detail=f"Gemini error: {exc}") from exc

    return PaperUploadResponse(
        paper_id=paper_id, filename=file.filename, chunks_indexed=chunk_count, saved_to=str(dest)
    )


@router.post("/query", response_model=PaperQueryResponse)
async def query_papers(
    payload: PaperQueryRequest,
    service: PapersService = Depends(_papers_service_dep),
) -> PaperQueryResponse:
    try:
        answer, sources, confidence = await service.query(payload.question, payload.paper_id, payload.top_k)
    except PapersServiceError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except GeminiServiceError as exc:
        logger.error("Paper query failed: %s", exc)
        raise HTTPException(status_code=502, detail=f"Gemini error: {exc}") from exc

    return PaperQueryResponse(question=payload.question, answer=answer, sources=sources, confidence=confidence)
