"""Module 3: AI Summarization endpoint."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.schemas.schemas import SummaryRequest, SummaryResponse
from backend.services.gemini_service import GeminiService, GeminiServiceError, get_gemini_service
from backend.services.storage_service import StorageService, get_storage_service
from backend.utils.logger import get_logger
from src.youtube_pipeline import run_summary

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["Summary"])


@router.post("/summary", response_model=SummaryResponse)
async def summarize_video(
    payload: SummaryRequest,
    gemini: GeminiService = Depends(get_gemini_service),
    storage: StorageService = Depends(get_storage_service),
) -> SummaryResponse:
    try:
        content, path = await run_summary(payload.video_id, payload.title, payload.transcript, gemini, storage)
    except GeminiServiceError as exc:
        logger.error("Summarization failed: %s", exc)
        raise HTTPException(status_code=502, detail=f"Gemini error: {exc}") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return SummaryResponse(video_id=payload.video_id, title=payload.title, content=content, saved_to=path)
