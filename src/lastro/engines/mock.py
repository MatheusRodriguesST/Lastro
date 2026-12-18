"""A deterministic, offline engine for development and tests. Costs nothing."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import ClassVar

from lastro.schema import Citation, EngineResponse, Question, Sentence


class MockEngine:
    name: ClassVar[str] = "mock"

    def __init__(self, model: str = "mock-1") -> None:
        self.model = model

    def answer(self, question: Question) -> EngineResponse:
        citations = [Citation(index=0, url="https://example.org/source", title="Example source")]
        sentences = [
            Sentence(index=0, text=f"Answer to: {question.text}", citation_indexes=[0]),
            Sentence(index=1, text="This sentence cites nothing.", citation_indexes=[]),
        ]
        return EngineResponse(
            question_id=question.id,
            question=question,
            engine=self.name,
            model=self.model,
            queried_at=datetime.now(UTC),
            answer=" ".join(s.text for s in sentences),
            sentences=sentences,
            citations=citations,
        )
