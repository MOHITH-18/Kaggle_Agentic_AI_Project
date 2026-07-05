"""
Module 5: Assignment Generator orchestration.
"""
from __future__ import annotations

from backend.schemas.schemas import AssignmentContent, Difficulty
from backend.services.gemini_service import GeminiService
from backend.services.storage_service import StorageService
from backend.utils.logger import get_logger

logger = get_logger(__name__)

ASSIGNMENT_PROMPT = """You are Atlas, an expert curriculum designer.
Based on the following source material, generate an assignment set at
"{difficulty}" difficulty. Respond as JSON with exactly these keys:

- "mcqs": array of 10 objects, each with "question" (string), "options"
  (array of exactly 4 strings), "correct_answer" (string, must match one
  of the options)
- "short_questions": array of 5 strings
- "long_questions": array of 3 strings
- "programming_tasks": array of strings (practical coding exercises)
- "mini_project_ideas": array of strings (small project briefs)

Source material:
{source_material}
"""


def _to_markdown(content: AssignmentContent, difficulty: Difficulty, source: str) -> str:
    lines = [f"# Assignment: {source}", f"**Difficulty:** {difficulty.value}\n", "## Multiple Choice Questions"]
    for i, mcq in enumerate(content.mcqs, 1):
        lines.append(f"\n**Q{i}. {mcq.question}**")
        for opt in mcq.options:
            lines.append(f"- {opt}")
        lines.append(f"*Answer: {mcq.correct_answer}*")

    lines.append("\n## Short Questions")
    lines += [f"- {q}" for q in content.short_questions]
    lines.append("\n## Long Questions")
    lines += [f"- {q}" for q in content.long_questions]
    lines.append("\n## Programming Tasks")
    lines += [f"- {q}" for q in content.programming_tasks]
    lines.append("\n## Mini Project Ideas")
    lines += [f"- {q}" for q in content.mini_project_ideas]
    return "\n".join(lines)


async def run_assignment(
    source_material: str,
    source_label: str,
    difficulty: Difficulty,
    gemini: GeminiService,
    storage: StorageService,
) -> tuple[AssignmentContent, str, str]:
    prompt = ASSIGNMENT_PROMPT.format(difficulty=difficulty.value, source_material=source_material[:20000])
    raw = await gemini.generate_json(prompt)
    content = AssignmentContent.model_validate(raw)
    markdown = _to_markdown(content, difficulty, source_label)
    safe_label = source_label.strip().lower().replace(" ", "_")[:60]
    path = storage.save_text(f"assignment_{safe_label}_{difficulty.value}.md", markdown)
    return content, markdown, path
