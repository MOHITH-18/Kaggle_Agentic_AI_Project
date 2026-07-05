"""Module 4: Video Comparison endpoint."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.schemas.schemas import ComparisonRequest, ComparisonResponse
from backend.services.gemini_service import GeminiService, GeminiServiceError, get_gemini_service
from backend.services.storage_service import StorageService, get_storage_service
from backend.utils.logger import get_logger
from src.compare import run_comparison

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["Comparison"])


@router.post("/comparison", response_model=ComparisonResponse)
async def compare_videos(
    payload: ComparisonRequest,
    gemini: GeminiService = Depends(get_gemini_service),
    storage: StorageService = Depends(get_storage_service),
) -> ComparisonResponse:
    try:
        markdown_table, path = await run_comparison(payload.video_ids, gemini, storage)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except GeminiServiceError as exc:
        logger.error("Comparison failed: %s", exc)
        raise HTTPException(status_code=502, detail=f"Gemini error: {exc}") from exc

    return ComparisonResponse(video_ids=payload.video_ids, markdown_table=markdown_table, saved_to=path)
