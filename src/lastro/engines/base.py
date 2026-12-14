"""The interface every engine adapter implements."""

from __future__ import annotations

from typing import ClassVar, Protocol

from lastro.schema import EngineResponse, Question


class Engine(Protocol):
    """An AI search engine, commercial or open source, behind a uniform call."""

    name: ClassVar[str]
    model: str

    def answer(self, question: Question) -> EngineResponse:
        """Ask the engine one question and return its answer split into cited sentences."""
        ...
