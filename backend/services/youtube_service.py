"""
YouTube Data API v3 wrapper for Module 1 (Search).
"""
from __future__ import annotations

from datetime import datetime

import httpx

from backend.schemas.schemas import VideoResult
from backend.utils.config import get_settings
from backend.utils.logger import get_logger

logger = get_logger(__name__)

YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"


class YouTubeServiceError(Exception):
    """Raised when the YouTube Data API request fails."""


class YouTubeService:
    def __init__(self) -> None:
        settings = get_settings()
        self._api_key = settings.youtube_api_key
        if not self._api_key:
            logger.warning("YOUTUBE_API_KEY is not set. Search calls will fail.")

    async def search_videos(self, query: str, max_results: int = 10) -> list[VideoResult]:
        """Search YouTube for videos matching a natural-language query."""
        params = {
            "part": "snippet",
            "q": query,
            "type": "video",
            "maxResults": max_results,
            "key": self._api_key,
        }
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(YOUTUBE_SEARCH_URL, params=params)
        if resp.status_code != 200:
            logger.error("YouTube API error %s: %s", resp.status_code, resp.text)
            raise YouTubeServiceError(f"YouTube API returned {resp.status_code}: {resp.text}")

        payload = resp.json()
        results: list[VideoResult] = []
        for item in payload.get("items", []):
            video_id = item["id"]["videoId"]
            snippet = item["snippet"]
            results.append(
                VideoResult(
                    video_id=video_id,
                    title=snippet["title"],
                    channel=snippet["channelTitle"],
                    thumbnail=snippet["thumbnails"]["high"]["url"],
                    description=snippet["description"],
                    published_at=datetime.fromisoformat(snippet["publishedAt"].replace("Z", "+00:00")),
                    url=f"https://www.youtube.com/watch?v={video_id}",
                )
            )
        return results


_youtube_service: YouTubeService | None = None


def get_youtube_service() -> YouTubeService:
    global _youtube_service
    if _youtube_service is None:
        _youtube_service = YouTubeService()
    return _youtube_service
