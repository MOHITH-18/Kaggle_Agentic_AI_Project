"""
Small filesystem-backed persistence layer.

Atlas intentionally avoids a database for pipeline artifacts: every
search, transcript, summary, comparison and assignment is written to
`storage/pipeline_output/` as JSON/TXT/MD so it can be inspected,
diffed, or re-used without any infrastructure.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.utils.config import get_settings
from backend.utils.logger import get_logger

logger = get_logger(__name__)


class StorageService:
    def __init__(self) -> None:
        self._settings = get_settings()
        self._out_dir = self._settings.pipeline_output_dir

    def _path(self, filename: str) -> Path:
        return self._out_dir / filename

    def save_json(self, filename: str, data: dict[str, Any] | list[Any]) -> str:
        path = self._path(filename)
        path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        logger.info("Saved JSON -> %s", path)
        return str(path)

    def save_text(self, filename: str, content: str) -> str:
        path = self._path(filename)
        path.write_text(content, encoding="utf-8")
        logger.info("Saved text -> %s", path)
        return str(path)

    def load_json(self, filename: str) -> dict[str, Any] | list[Any] | None:
        path = self._path(filename)
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def load_text(self, filename: str) -> str | None:
        path = self._path(filename)
        if not path.exists():
            return None
        return path.read_text(encoding="utf-8")

    def list_history(self) -> list[dict[str, Any]]:
        """Return metadata for every artifact ever produced, newest first."""
        items = []
        for path in sorted(self._out_dir.glob("*"), key=lambda p: p.stat().st_mtime, reverse=True):
            if path.is_file():
                items.append(
                    {
                        "filename": path.name,
                        "size_bytes": path.stat().st_size,
                        "modified_at": path.stat().st_mtime,
                    }
                )
        return items


_storage_service: StorageService | None = None


def get_storage_service() -> StorageService:
    global _storage_service
    if _storage_service is None:
        _storage_service = StorageService()
    return _storage_service
