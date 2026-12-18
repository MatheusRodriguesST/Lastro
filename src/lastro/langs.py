"""Loading language packs from ``langs/<code>/questions.jsonl``."""

from __future__ import annotations

import re
from pathlib import Path

from lastro.schema import LANGUAGE_CODE_PATTERN, Question

QUESTIONS_FILE = "questions.jsonl"


def available(root: Path) -> list[str]:
    """Language codes that have a question file, sorted."""
    return sorted(p.parent.name for p in root.glob(f"*/{QUESTIONS_FILE}"))


def load_questions(root: Path, lang: str) -> list[Question]:
    """Read a nonempty language pack with unique question and parallel IDs."""
    if not re.fullmatch(LANGUAGE_CODE_PATTERN, lang):
        raise ValueError(f"invalid language code {lang!r}; expected a code like ca or pt-BR")

    path = root / lang / QUESTIONS_FILE
    questions: list[Question] = []
    ids: set[str] = set()
    parallel_ids: set[str] = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            question = Question.model_validate_json(line)
            if question.lang != lang:
                raise ValueError(
                    f"question {question.id} has lang={question.lang!r}, expected {lang!r}"
                )
            if question.id in ids:
                raise ValueError(f"duplicate question id {question.id!r}")
            if question.parallel_id in parallel_ids:
                raise ValueError(f"duplicate parallel id {question.parallel_id!r}")
        except ValueError as exc:
            raise ValueError(f"{path}:{line_number}: {exc}") from exc
        ids.add(question.id)
        parallel_ids.add(question.parallel_id)
        questions.append(question)

    if not questions:
        raise ValueError(f"{path}: pack contains no questions")
    return questions
