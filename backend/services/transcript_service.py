"""
Transcript extraction for Module 2, backed by youtube-transcript-api.
"""
from __future__ import annotations

import asyncio

from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
)

from backend.utils.logger import get_logger

logger = get_logger(__name__)


class TranscriptServiceError(Exception):
    """Raised when a transcript cannot be retrieved for a video."""


class TranscriptService:
    """Fetches and flattens YouTube transcripts."""

    async def get_transcript(self, video_id: str, languages: list[str] | None = None) -> tuple[str, str]:
        """Return (language_code, full_text) for the given video."""
        languages = languages or ["en"]
        try:
            api = YouTubeTranscriptApi()
            fetched = await asyncio.to_thread(
                api.fetch, video_id, languages=languages
            )
            segments = fetched.to_raw_data()
        except TranscriptsDisabled as exc:
            raise TranscriptServiceError(f"Transcripts are disabled for video '{video_id}'.") from exc
        except NoTranscriptFound as exc:
            raise TranscriptServiceError(
                f"No transcript found for video '{video_id}' in languages {languages}."
            ) from exc
        except VideoUnavailable as exc:
            raise TranscriptServiceError(f"Video '{video_id}' is unavailable.") from exc
        except Exception as exc:  # noqa: BLE001
            logger.exception("Unexpected transcript extraction error")
            raise TranscriptServiceError(str(exc)) from exc

        text = " ".join(segment["text"].strip() for segment in segments if segment["text"].strip())
        language = languages[0]
        return language, text


_transcript_service: TranscriptService | None = None


def get_transcript_service() -> TranscriptService:
    global _transcript_service
    if _transcript_service is None:
        _transcript_service = TranscriptService()
    return _transcript_service
