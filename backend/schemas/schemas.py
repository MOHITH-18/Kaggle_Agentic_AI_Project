"""
Pydantic request/response models shared across all Atlas routers.

Keeping every schema in one module makes it trivial to see the full
public contract of the API at a glance and avoids circular imports
between routers and services.
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, HttpUrl


# --------------------------------------------------------------------------- #
# Shared / generic
# --------------------------------------------------------------------------- #
class HealthResponse(BaseModel):
    status: str = "ok"
    app_name: str
    environment: str
    gemini_model: str


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


# --------------------------------------------------------------------------- #
# Module 1: YouTube Search
# --------------------------------------------------------------------------- #
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=2, description="Natural language search query")
    max_results: int = Field(10, ge=1, le=25)


class VideoResult(BaseModel):
    video_id: str
    title: str
    channel: str
    thumbnail: HttpUrl
    description: str
    published_at: datetime
    url: HttpUrl


class SearchResponse(BaseModel):
    query: str
    results: list[VideoResult]
    saved_to: str


# --------------------------------------------------------------------------- #
# Module 2: Transcript Extraction
# --------------------------------------------------------------------------- #
class TranscriptRequest(BaseModel):
    video_id: str = Field(..., description="YouTube video ID, e.g. dQw4w9WgXcQ")
    languages: list[str] = Field(default_factory=lambda: ["en"])
    transcript: str | None = Field(None, description="Manually pasted transcript text to bypass extraction blocks")



class TranscriptResponse(BaseModel):
    video_id: str
    language: str
    transcript: str
    word_count: int
    saved_to: str


# --------------------------------------------------------------------------- #
# Module 3: AI Summarization
# --------------------------------------------------------------------------- #
class SummaryRequest(BaseModel):
    video_id: str
    title: str | None = None
    transcript: str | None = Field(
        None, description="If omitted, Atlas loads the transcript already saved for video_id"
    )


class SummaryContent(BaseModel):
    overview: str
    key_concepts: list[str]
    important_points: list[str]
    examples: list[str]
    practical_applications: list[str]
    interview_questions: list[str]
    summary: str


class SummaryResponse(BaseModel):
    video_id: str
    title: str | None
    content: SummaryContent
    saved_to: str


# --------------------------------------------------------------------------- #
# Module 4: Video Comparison
# --------------------------------------------------------------------------- #
class ComparisonRequest(BaseModel):
    video_ids: list[str] = Field(..., min_length=2, description="Video IDs already summarized")


class ComparisonResponse(BaseModel):
    video_ids: list[str]
    markdown_table: str
    saved_to: str


# --------------------------------------------------------------------------- #
# Module 5: Assignment Generator
# --------------------------------------------------------------------------- #
class AssignmentRequest(BaseModel):
    video_id: str | None = None
    topic: str | None = Field(None, description="Alternative to video_id: generate from a raw topic")
    difficulty: Difficulty = Difficulty.MEDIUM

    def source_label(self) -> str:
        return self.video_id or self.topic or "unknown"


class MCQ(BaseModel):
    question: str
    options: list[str]
    correct_answer: str


class AssignmentContent(BaseModel):
    mcqs: list[MCQ]
    short_questions: list[str]
    long_questions: list[str]
    programming_tasks: list[str]
    mini_project_ideas: list[str]


class AssignmentResponse(BaseModel):
    source: str
    difficulty: Difficulty
    content: AssignmentContent
    markdown: str
    saved_to: str


# --------------------------------------------------------------------------- #
# Module 6: Academic Papers RAG
# --------------------------------------------------------------------------- #
class PaperUploadResponse(BaseModel):
    paper_id: str
    filename: str
    chunks_indexed: int
    saved_to: str


class PaperQueryRequest(BaseModel):
    question: str = Field(..., min_length=3)
    paper_id: str | None = Field(None, description="Restrict retrieval to a single paper if set")
    top_k: int = Field(5, ge=1, le=20)


class SourceChunk(BaseModel):
    paper_id: str
    chunk_text: str
    score: float


class PaperQueryResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceChunk]
    confidence: float


# --------------------------------------------------------------------------- #
# Errors
# --------------------------------------------------------------------------- #
class ErrorResponse(BaseModel):
    detail: str
    context: dict[str, Any] | None = None
