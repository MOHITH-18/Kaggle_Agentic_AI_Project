"""Module: Health check endpoint."""
from __future__ import annotations

from fastapi import APIRouter

from backend.schemas.schemas import HealthResponse
from backend.utils.config import get_settings

router = APIRouter(tags=["Health"])


@router.get("/api/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        app_name=settings.app_name,
        environment=settings.environment,
        gemini_model=settings.gemini_model,
    )
