"""Module 5: Assignment Generator endpoint."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.schemas.schemas import AssignmentRequest, AssignmentResponse
from backend.services.gemini_service import GeminiService, GeminiServiceError, get_gemini_service
from backend.services.storage_service import StorageService, get_storage_service
from backend.utils.logger import get_logger
from src.assignment import run_assignment

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["Assignment"])


@router.post("/assignment", response_model=AssignmentResponse)
async def generate_assignment(
    payload: AssignmentRequest,
    gemini: GeminiService = Depends(get_gemini_service),
    storage: StorageService = Depends(get_storage_service),
) -> AssignmentResponse:
    source_material: str | None = None

    if payload.video_id:
        summary = storage.load_json(f"summary_{payload.video_id}.json")
        if summary is None:
            raise HTTPException(
                status_code=422,
                detail=f"No summary found for '{payload.video_id}'. Generate one via /api/summary first.",
            )
        source_material = summary.get("summary", "") + "\n" + "\n".join(summary.get("key_concepts", []))
    elif payload.topic:
        source_material = payload.topic
    else:
        raise HTTPException(status_code=422, detail="Provide either 'video_id' or 'topic'.")

    try:
        content, markdown, path = await run_assignment(
            source_material, payload.source_label(), payload.difficulty, gemini, storage
        )
    except GeminiServiceError as exc:
        logger.error("Assignment generation failed: %s", exc)
        raise HTTPException(status_code=502, detail=f"Gemini error: {exc}") from exc

    return AssignmentResponse(
        source=payload.source_label(), difficulty=payload.difficulty, content=content, markdown=markdown, saved_to=path
    )
