"""
Atlas FastAPI application entrypoint.

Run with:
    uvicorn backend.main:app --reload --port 8000
"""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.routers import assignment, comparison, health, history, papers, search, summary, transcript
from backend.utils.config import get_settings
from backend.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="AI-powered educational platform for learning from YouTube videos and academic papers.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(search.router)
app.include_router(transcript.router)
app.include_router(summary.router)
app.include_router(comparison.router)
app.include_router(assignment.router)
app.include_router(papers.router)
app.include_router(history.router)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all so unexpected errors never leak stack traces to the client."""
    logger.exception("Unhandled exception on %s %s", request.method, request.url)
    return JSONResponse(status_code=500, content={"detail": "Internal server error.", "context": None})


@app.get("/")
async def root() -> dict:
    return {"message": f"{settings.app_name} API is running. See /docs for the interactive API reference."}
