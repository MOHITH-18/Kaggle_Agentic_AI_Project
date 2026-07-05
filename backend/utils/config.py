"""
Application settings loaded from environment variables (.env).

Uses pydantic-settings so every value is validated and typed at
startup instead of failing deep inside a service at request time.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Strongly typed application configuration."""

    # --- LLM provider (Gemini only) ---
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    # --- YouTube ---
    youtube_api_key: str = ""

    # --- App ---
    app_name: str = "Atlas"
    environment: str = "development"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # --- Storage paths ---
    storage_dir: Path = BASE_DIR / "storage"
    pipeline_output_dir: Path = BASE_DIR / "storage" / "pipeline_output"
    papers_dir: Path = BASE_DIR / "storage" / "papers"
    lancedb_dir: Path = BASE_DIR / "storage" / "lancedb"

    # --- RAG ---
    chunk_size: int = 1024
    chunk_overlap: int = 128
    top_k: int = 5
    embedding_model: str = "models/text-embedding-004"

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def ensure_dirs(self) -> None:
        for path in (self.storage_dir, self.pipeline_output_dir, self.papers_dir, self.lancedb_dir):
            path.mkdir(parents=True, exist_ok=True)



@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton so .env is parsed only once per process."""
    settings = Settings()
    settings.ensure_dirs()

    # TEMPORARY DEBUG: confirm .env keys are actually being loaded, without
    # printing the key itself. Remove once the YouTube 403/400 issue is fixed.
    env_path = BASE_DIR / ".env"
    print("ENV FILE PATH:", env_path, "EXISTS:", env_path.exists())
    print("YT KEY LOADED:", bool(settings.youtube_api_key), "LENGTH:", len(settings.youtube_api_key))
    print("GEMINI KEY LOADED:", bool(settings.gemini_api_key), "LENGTH:", len(settings.gemini_api_key))

    return settings
