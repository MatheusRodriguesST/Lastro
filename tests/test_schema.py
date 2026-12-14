from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from lastro.schema import Citation, EngineResponse, Locality, Question, Sentence


def make_question(**overrides: object) -> Question:
    fields = {
        "id": "pt-0001",
        "parallel_id": "p0001",
        "lang": "pt",
        "text": "Como funciona a vacina?",
        "topic": "health",
        "locality": Locality.GLOBAL,
    }
    return Question(**(fields | overrides))


def make_response(sentences: list[Sentence], citations: list[Citation]) -> EngineResponse:
    return EngineResponse(
        question_id="pt-0001",
        engine="mock",
        model="mock-1",
        queried_at=datetime(2026, 12, 14, tzinfo=UTC),
        answer="...",
        sentences=sentences,
        citations=citations,
    )


@pytest.mark.parametrize("lang", ["pt", "es", "ca", "eus", "pt-BR"])
def test_question_accepts_language_codes(lang: str) -> None:
    assert make_question(lang=lang).lang == lang


@pytest.mark.parametrize("lang", ["PT", "portuguese", "", "pt_BR"])
def test_question_rejects_malformed_language_codes(lang: str) -> None:
    with pytest.raises(ValidationError):
        make_question(lang=lang)


def test_response_rejects_citation_that_does_not_exist() -> None:
    with pytest.raises(ValidationError, match="unknown citations"):
        make_response(
            sentences=[Sentence(index=0, text="Claim.", citation_indexes=[3])],
            citations=[Citation(index=0, url="https://example.org")],
        )


def test_response_rejects_out_of_order_sentences() -> None:
    with pytest.raises(ValidationError, match="sentence indexes"):
        make_response(
            sentences=[Sentence(index=1, text="A."), Sentence(index=0, text="B.")],
            citations=[],
        )


def test_response_round_trips_through_json() -> None:
    response = make_response(
        sentences=[Sentence(index=0, text="Claim.", citation_indexes=[0])],
        citations=[Citation(index=0, url="https://example.org")],
    )
    assert EngineResponse.model_validate_json(response.model_dump_json()) == response
