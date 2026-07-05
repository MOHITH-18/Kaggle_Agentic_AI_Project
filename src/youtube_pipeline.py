"""
Standalone orchestration for Modules 1-3: search -> transcript -> summary.

This module contains no HTTP concerns; it is pure pipeline logic that
both the FastAPI routers and a CLI (`python -m src.youtube_pipeline`)
can call.
"""
from __future__ import annotations

import asyncio
from typing import Any

from backend.schemas.schemas import SummaryContent
from backend.services.gemini_service import GeminiService, get_gemini_service
from backend.services.storage_service import StorageService, get_storage_service
from backend.services.transcript_service import TranscriptService, get_transcript_service
from backend.services.youtube_service import YouTubeService, get_youtube_service
from backend.utils.logger import get_logger

logger = get_logger(__name__)

SUMMARY_PROMPT = """You are Atlas, an expert educational content analyst.
Analyze the following YouTube transcript for the video titled "{title}"
and produce a structured JSON study guide with exactly these keys:

- "overview": string, 2-3 sentence high level overview
- "key_concepts": array of strings, core concepts taught
- "important_points": array of strings, the most important takeaways
- "examples": array of strings, concrete examples used in the video
- "practical_applications": array of strings, real world applications
- "interview_questions": array of strings, questions this content would prepare someone for
- "summary": string, a dense 4-6 sentence summary

Transcript:
{transcript}
"""


async def run_search(query: str, max_results: int, youtube: YouTubeService, storage: StorageService):
    results = await youtube.search_videos(query, max_results)
    safe_name = query.strip().lower().replace(" ", "_")[:60]
    path = storage.save_json(
        f"search_{safe_name}.json",
        {"query": query, "results": [r.model_dump(mode="json") for r in results]},
    )
    return results, path


async def run_transcript(video_id: str, languages: list[str], transcripts: TranscriptService, storage: StorageService):
    language, text = await transcripts.get_transcript(video_id, languages)
    path = storage.save_text(f"transcript_{video_id}.txt", text)
    return language, text, path


async def run_summary(
    video_id: str,
    title: str | None,
    transcript: str | None,
    gemini: GeminiService,
    storage: StorageService,
) -> tuple[SummaryContent, str]:
    if transcript is None:
        transcript = storage.load_text(f"transcript_{video_id}.txt")
        if transcript is None:
            raise ValueError(
                f"No transcript available for '{video_id}'. Call /api/transcript first "
                "or pass the transcript explicitly."
            )

    prompt = SUMMARY_PROMPT.format(title=title or video_id, transcript=transcript[:20000])
    raw: dict[str, Any] = await gemini.generate_json(prompt)
    content = SummaryContent.model_validate(raw)
    path = storage.save_json(f"summary_{video_id}.json", {"video_id": video_id, "title": title, **content.model_dump()})
    return content, path


async def _cli() -> None:
    """Quick manual test: `python -m src.youtube_pipeline "machine learning"`."""
    import sys

    query = sys.argv[1] if len(sys.argv) > 1 else "machine learning"
    youtube, storage = get_youtube_service(), get_storage_service()
    results, path = await run_search(query, 5, youtube, storage)
    print(f"Saved {len(results)} results to {path}")


if __name__ == "__main__":
    asyncio.run(_cli())
