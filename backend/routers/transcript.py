"""Module 2: Transcript Extraction endpoint."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from backend.schemas.schemas import TranscriptRequest, TranscriptResponse
from backend.services.storage_service import StorageService, get_storage_service
from backend.services.transcript_service import (
    TranscriptService,
    TranscriptServiceError,
    get_transcript_service,
)
from backend.utils.logger import get_logger
from src.youtube_pipeline import run_transcript

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["Transcript"])


@router.post("/transcript", response_model=TranscriptResponse)
async def get_transcript(
    payload: TranscriptRequest,
    transcripts: TranscriptService = Depends(get_transcript_service),
    storage: StorageService = Depends(get_storage_service),
) -> TranscriptResponse:
    if payload.transcript:
        path = storage.save_text(f"transcript_{payload.video_id}.txt", payload.transcript)
        return TranscriptResponse(
            video_id=payload.video_id,
            language=payload.languages[0] if payload.languages else "en",
            transcript=payload.transcript,
            word_count=len(payload.transcript.split()),
            saved_to=path,
        )

    try:
        language, text, path = await run_transcript(payload.video_id, payload.languages, transcripts, storage)
    except TranscriptServiceError as exc:
        logger.warning("Transcript extraction failed for %s: %s", payload.video_id, exc)
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return TranscriptResponse(
        video_id=payload.video_id,
        language=language,
        transcript=text,
        word_count=len(text.split()),
        saved_to=path,
    )
