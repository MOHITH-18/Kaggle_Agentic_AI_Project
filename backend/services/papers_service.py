"""
Academic Papers RAG service (Module 6).

Pipeline: PDF -> chunk -> Gemini embeddings -> LanceDB -> top-K
retrieval -> Gemini answer synthesis with citations.

LlamaIndex is used for PDF parsing + chunking; LanceDB is used as the
vector store; Gemini is used for both embeddings and the final answer,
so no other LLM/embedding provider is ever involved.
"""
from __future__ import annotations

import uuid
from pathlib import Path

import lancedb
import pyarrow as pa
from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import SentenceSplitter

from backend.schemas.schemas import SourceChunk
from backend.services.gemini_service import GeminiService
from backend.utils.config import get_settings
from backend.utils.logger import get_logger

logger = get_logger(__name__)

TABLE_NAME = "paper_chunks"


class PapersServiceError(Exception):
    """Raised when the papers RAG pipeline fails."""


class PapersService:
    def __init__(self, gemini: GeminiService) -> None:
        self._settings = get_settings()
        self._gemini = gemini
        self._db = lancedb.connect(str(self._settings.lancedb_dir))
        self._splitter = SentenceSplitter(
            chunk_size=self._settings.chunk_size,
            chunk_overlap=self._settings.chunk_overlap,
        )

    def _get_or_create_table(self, dim: int) -> "lancedb.table.Table":
        if TABLE_NAME in self._db.table_names():
            return self._db.open_table(TABLE_NAME)
        schema = pa.schema(
            [
                pa.field("id", pa.string()),
                pa.field("paper_id", pa.string()),
                pa.field("filename", pa.string()),
                pa.field("text", pa.string()),
                pa.field("vector", pa.list_(pa.float32(), dim)),
            ]
        )
        return self._db.create_table(TABLE_NAME, schema=schema)

    async def ingest_pdf(self, file_path: Path, original_filename: str) -> tuple[str, int]:
        """Chunk, embed, and index a PDF. Returns (paper_id, chunk_count)."""
        paper_id = uuid.uuid4().hex[:12]
        documents = SimpleDirectoryReader(input_files=[str(file_path)]).load_data()
        nodes = self._splitter.get_nodes_from_documents(documents)
        if not nodes:
            raise PapersServiceError("No extractable text found in the uploaded PDF.")

        rows = []
        dim: int | None = None
        for node in nodes:
            text = node.get_content().strip()
            if not text:
                continue
            vector = await self._gemini.embed_text(text)
            dim = dim or len(vector)
            rows.append(
                {
                    "id": uuid.uuid4().hex,
                    "paper_id": paper_id,
                    "filename": original_filename,
                    "text": text,
                    "vector": vector,
                }
            )

        if not rows or dim is None:
            raise PapersServiceError("Failed to embed any chunk from the uploaded PDF.")

        table = self._get_or_create_table(dim)
        table.add(rows)
        logger.info("Indexed %s chunks for paper %s (%s)", len(rows), paper_id, original_filename)
        return paper_id, len(rows)

    async def query(self, question: str, paper_id: str | None, top_k: int) -> tuple[str, list[SourceChunk], float]:
        """Retrieve top-K chunks and synthesize a cited answer with Gemini."""
        if TABLE_NAME not in self._db.table_names():
            raise PapersServiceError("No papers have been uploaded yet.")

        table = self._db.open_table(TABLE_NAME)
        query_vector = await self._gemini.embed_text(question)

        search = table.search(query_vector).limit(top_k)
        if paper_id:
            search = search.where(f"paper_id = '{paper_id}'")
        results = search.to_list()

        if not results:
            return (
                "I couldn't find relevant content in the indexed papers to answer this question.",
                [],
                0.0,
            )

        context_blocks = []
        sources: list[SourceChunk] = []
        for row in results:
            distance = row.get("_distance", 1.0)
            score = max(0.0, 1.0 - float(distance))
            sources.append(SourceChunk(paper_id=row["paper_id"], chunk_text=row["text"], score=round(score, 4)))
            context_blocks.append(f"[Source: {row['filename']}]\n{row['text']}")

        prompt = f"""You are Atlas, an academic research assistant.
Answer the question using ONLY the context below. Cite which source
each claim comes from by filename. If the context is insufficient,
say so explicitly.

Context:
{chr(10).join(context_blocks)}

Question: {question}

Answer:"""
        answer = await self._gemini.generate_text(prompt, temperature=0.2)
        confidence = round(sum(s.score for s in sources) / len(sources), 4)
        return answer, sources, confidence


_papers_service: PapersService | None = None


def get_papers_service(gemini: GeminiService) -> PapersService:
    global _papers_service
    if _papers_service is None:
        _papers_service = PapersService(gemini)
    return _papers_service
