"""Utility endpoint powering the frontend History page.

Not explicitly listed in the original spec's endpoint table, but the
Dashboard's "History" page needs a way to list previously generated
artifacts from `storage/pipeline_output/`, so it lives here rather than
being bolted onto an unrelated router.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.services.storage_service import StorageService, get_storage_service

router = APIRouter(prefix="/api", tags=["History"])


@router.get("/history")
async def get_history(storage: StorageService = Depends(get_storage_service)) -> list[dict]:
    return storage.list_history()
