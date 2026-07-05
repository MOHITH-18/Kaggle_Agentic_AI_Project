"""
Module 4: Video Comparison orchestration.

Loads previously generated summaries (Module 3 output) for a set of
video IDs and asks Gemini to produce a comparative markdown table.
"""
from __future__ import annotations

from backend.services.gemini_service import GeminiService
from backend.services.storage_service import StorageService
from backend.utils.logger import get_logger

logger = get_logger(__name__)

COMPARISON_PROMPT = """You are Atlas, an expert educational content reviewer.
Compare the following YouTube video summaries across these dimensions:
Teaching Quality, Beginner Friendliness, Technical Depth, Examples,
Practical Content, Speed, and Recommended Audience.

Return ONLY a GitHub-flavored markdown table with videos as columns
and dimensions as rows, followed by a short 2-3 sentence recommendation
paragraph on which video suits which kind of learner.

{summaries_block}
"""


async def run_comparison(video_ids: list[str], gemini: GeminiService, storage: StorageService) -> str:
    blocks = []
    for video_id in video_ids:
        summary = storage.load_json(f"summary_{video_id}.json")
        if summary is None:
            raise ValueError(f"No summary found for '{video_id}'. Generate one via /api/summary first.")
        blocks.append(f"### Video: {summary.get('title') or video_id} ({video_id})\n{summary.get('summary')}")

    prompt = COMPARISON_PROMPT.format(summaries_block="\n\n".join(blocks))
    markdown_table = await gemini.generate_text(prompt, temperature=0.3)
    filename = "comparison_" + "_vs_".join(video_ids)[:80] + ".md"
    path = storage.save_text(filename, markdown_table)
    return markdown_table, path
