"""Loading language packs from ``langs/<code>/questions.jsonl``."""

from __future__ import annotations

from pathlib import Path

from lastro.schema import Question

QUESTIONS_FILE = "questions.jsonl"


def available(root: Path) -> list[str]:
    """Language codes that have a question file, sorted."""
    return sorted(p.parent.name for p in root.glob(f"*/{QUESTIONS_FILE}"))


def load_questions(root: Path, lang: str) -> list[Question]:
    """Read and validate a language pack. Raises if a question is tagged with another language."""
    path = root / lang / QUESTIONS_FILE
    questions = [
        Question.model_validate_json(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    for q in questions:
        if q.lang != lang:
            raise ValueError(f"{path}: question {q.id} has lang={q.lang!r}, expected {lang!r}")
    return questions
