"""
Thin wrapper around the Google Gen AI SDK (`google-genai`).

This is the ONLY module in Atlas allowed to talk to an LLM provider.
Every other service that needs text generation must go through
`GeminiService`, which keeps the "Gemini only, no paid APIs" rule
enforceable in one place.

Note: the legacy `google-generativeai` package is deprecated upstream.
Atlas uses the current `google-genai` SDK (`from google import genai`)
instead, which is what `pip install google-genai` provides.
"""
from __future__ import annotations

import json
import re
from typing import Any

from google import genai
from google.genai import types
from google.genai.errors import ClientError, ServerError
from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exponential

from backend.utils.config import get_settings
from backend.utils.logger import get_logger

logger = get_logger(__name__)


class GeminiServiceError(Exception):
    """Raised when Gemini fails to produce a usable response."""


def _is_retryable(exc: BaseException) -> bool:
    # ServerError (5xx, e.g. 503 "high demand") is always worth retrying —
    # it's Google's infrastructure being temporarily overloaded, not
    # anything wrong with the request.
    if isinstance(exc, ServerError):
        return True
    # ClientError covers 4xx, which includes 429 RESOURCE_EXHAUSTED. Only
    # retry that specific case (a burst rate limit that clears in seconds),
    # not other 4xx errors like bad requests, which retrying won't fix.
    if isinstance(exc, ClientError):
        return "RESOURCE_EXHAUSTED" in str(exc) or getattr(exc, "code", None) == 429
    return False


class GeminiService:
    """Wraps `google.genai.Client` with typed async helpers and automatic
    retries for transient failures (503 overload, brief 429 bursts)."""

    def __init__(self) -> None:
        settings = get_settings()
        if not settings.gemini_api_key:
            logger.warning("GEMINI_API_KEY is not set. Calls to Gemini will fail.")
        self._client = genai.Client(api_key=settings.gemini_api_key)
        self._model_name = settings.gemini_model
        self._embedding_model = settings.embedding_model

    @retry(
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=1, min=2, max=20),
        retry=retry_if_exception(_is_retryable),
        reraise=True,
    )
    async def _generate_content(self, prompt: str, temperature: float):
        return await self._client.aio.models.generate_content(
            model=self._model_name,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=temperature),
        )

    async def generate_text(self, prompt: str, temperature: float = 0.4) -> str:
        """Generate raw text from a prompt using the configured Gemini model."""
        try:
            response = await self._generate_content(prompt, temperature)
            return (response.text or "").strip()
        except ServerError as exc:
            logger.exception("Gemini is overloaded (503) after retries")
            raise GeminiServiceError(
                f"Gemini is experiencing high demand and didn't recover after retries. "
                f"Try again shortly. Original error: {exc}"
            ) from exc
        except Exception as exc:  # noqa: BLE001 - surface as domain error
            logger.exception("Gemini generation failed")
            raise GeminiServiceError(str(exc)) from exc

    async def generate_json(self, prompt: str, temperature: float = 0.3) -> dict[str, Any]:
        """Generate text and parse it as JSON, tolerating markdown code fences."""
        raw = await self.generate_text(
            prompt
            + "\n\nRespond with ONLY valid JSON. No markdown fences, no preamble, no commentary.",
            temperature=temperature,
        )
        return self._parse_json(raw)

    @staticmethod
    def _parse_json(raw: str) -> dict[str, Any]:
        cleaned = raw.strip()
        cleaned = re.sub(r"^```(json)?", "", cleaned).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            logger.error("Failed to parse Gemini JSON response: %s", cleaned[:500])
            raise GeminiServiceError(f"Gemini returned invalid JSON: {exc}") from exc

    @retry(
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=1, min=2, max=20),
        retry=retry_if_exception(_is_retryable),
        reraise=True,
    )
    async def _embed_content(self, text: str):
        return await self._client.aio.models.embed_content(
            model=self._embedding_model,
            contents=text,
        )

    async def embed_text(self, text: str) -> list[float]:
        """Return an embedding vector for a chunk of text (used by the RAG pipeline)."""
        try:
            result = await self._embed_content(text)
            return list(result.embeddings[0].values)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Gemini embedding failed")
            raise GeminiServiceError(str(exc)) from exc


_gemini_service: GeminiService | None = None


def get_gemini_service() -> GeminiService:
    """FastAPI dependency-injection factory (singleton)."""
    global _gemini_service
    if _gemini_service is None:
        _gemini_service = GeminiService()
    return _gemini_service