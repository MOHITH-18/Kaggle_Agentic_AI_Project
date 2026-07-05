"""
Module 6: Academic Papers RAG orchestration (thin re-export).

The heavy lifting (LlamaIndex chunking, LanceDB indexing/search,
Gemini embeddings + synthesis) lives in `backend/services/papers_service.py`
so it can be dependency-injected into FastAPI routes. This module exists
so the pipeline can also be driven from a CLI / notebook, mirroring the
other `src/` modules.
"""
from __future__ import annotations

from pathlib import Path

from backend.schemas.schemas import SourceChunk
from backend.services.papers_service import PapersService


async def ingest_pdf(service: PapersService, file_path: Path, filename: str) -> tuple[str, int]:
    return await service.ingest_pdf(file_path, filename)


async def query_papers(
    service: PapersService, question: str, paper_id: str | None, top_k: int
) -> tuple[str, list[SourceChunk], float]:
    return await service.query(question, paper_id, top_k)
