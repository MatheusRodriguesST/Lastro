"""Data model shared by every stage of the benchmark.

The unit of analysis is a (sentence, citation) pair: one sentence of an engine's
answer together with one source that sentence cites. Each pair receives a
support label from a human annotator or an automatic verifier.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field, JsonValue, field_validator, model_validator

LANGUAGE_CODE_PATTERN = r"^[a-z]{2,3}(-[A-Z]{2})?$"


class Locality(StrEnum):
    """Whether a question is about a topic tied to one language community."""

    GLOBAL = "global"  # e.g. how vaccines work
    LOCAL = "local"  # e.g. a Brazilian tax rule, a Spanish regional law


class Question(BaseModel):
    """A benchmark question in one language.

    Questions sharing a ``parallel_id`` are translations of each other. That
    alignment is what lets us compare the same information need across languages.
    """

    id: str
    parallel_id: str
    lang: str = Field(pattern=LANGUAGE_CODE_PATTERN)
    text: str = Field(min_length=1)
    topic: str
    locality: Locality
    split: str = "test"


class Citation(BaseModel):
    """A source cited by an engine, in the order the engine listed it."""

    index: int = Field(ge=0)
    url: str
    title: str | None = None


class Sentence(BaseModel):
    """One sentence of an answer and the indexes of the citations attached to it."""

    index: int = Field(ge=0)
    text: str
    citation_indexes: list[int] = Field(default_factory=list)


class EngineResponse(BaseModel):
    """What one engine answered to one question, with the provenance needed to reproduce it."""

    question_id: str
    engine: str
    model: str
    queried_at: datetime
    answer: str
    sentences: list[Sentence]
    citations: list[Citation]
    cost_usd: float | None = Field(default=0.0, ge=0)
    question: Question | None = None
    api_base_url: str | None = None
    requested_model: str | None = None
    response_id: str | None = None
    usage: dict[str, JsonValue] | None = None

    @field_validator("sentences")
    @classmethod
    def _indexes_are_sequential(cls, sentences: list[Sentence]) -> list[Sentence]:
        if [s.index for s in sentences] != list(range(len(sentences))):
            raise ValueError("sentence indexes must be 0..n-1 in order")
        return sentences

    @model_validator(mode="after")
    def _citations_exist(self) -> EngineResponse:
        if self.question is not None and self.question.id != self.question_id:
            raise ValueError("question metadata does not match question_id")
        known = {c.index for c in self.citations}
        if len(known) != len(self.citations):
            raise ValueError("citation indexes must be unique")
        for sentence in self.sentences:
            missing = set(sentence.citation_indexes) - known
            if missing:
                raise ValueError(
                    f"sentence {sentence.index} cites unknown citations {sorted(missing)}"
                )
        return self


class SupportLabel(StrEnum):
    """Does the cited source support the sentence? See docs/protocol.md for definitions."""

    SUPPORTED = "supported"
    PARTIAL = "partial"
    UNSUPPORTED = "unsupported"
    UNVERIFIABLE = "unverifiable"  # source unreachable, paywalled or not text


class Judgment(BaseModel):
    """A support label for one (sentence, citation) pair, from a human or a model."""

    question_id: str
    engine: str
    sentence_index: int = Field(ge=0)
    citation_index: int = Field(ge=0)
    label: SupportLabel
    judge: str  # annotator id ("human:a1") or model id ("model:minicheck-7b")
    rationale: str | None = None
