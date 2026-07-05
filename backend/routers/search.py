"""Module 1: YouTube Search endpoint."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.schemas.schemas import SearchRequest, SearchResponse
from backend.services.storage_service import StorageService, get_storage_service
from backend.services.youtube_service import YouTubeService, YouTubeServiceError, get_youtube_service
from backend.utils.logger import get_logger
from src.youtube_pipeline import run_search

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["Search"])


@router.post("/search", response_model=SearchResponse)
async def search_videos(
    payload: SearchRequest,
    youtube: YouTubeService = Depends(get_youtube_service),
    storage: StorageService = Depends(get_storage_service),
) -> SearchResponse:
    try:
        results, path = await run_search(payload.query, payload.max_results, youtube, storage)
    except YouTubeServiceError as exc:
        logger.error("Search failed: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return SearchResponse(query=payload.query, results=results, saved_to=path)
