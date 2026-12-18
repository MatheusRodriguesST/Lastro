"""Adapter for Responses API endpoints implementing web search and URL annotations."""

from __future__ import annotations

import os
import re
from datetime import UTC, datetime
from typing import ClassVar, Literal
from urllib.parse import urlsplit

import httpx
from pydantic import BaseModel

from lastro.schema import Citation, EngineResponse, Question, Sentence

DEFAULT_MODEL = "gpt-6-luna"
DEFAULT_BASE_URL = "https://api.openai.com/v1"
INSTRUCTIONS = (
    "Answer in the language of the question ({lang}). "
    "Use plain sentences and attach web citations inline to the claims they support."
)
# Mask inline links when locating boundaries so URL punctuation does not split a sentence.
INLINE_LINK = re.compile(r"\[([^\]\n]*)\]\([^\s]+?\)")
TRAILING_LINKS = r"(?:[ \t]*\(?\ue000+\)?)*"
SENTENCE_END = re.compile(
    rf"[.!?]+[\"\u201d\u2019»)]*{TRAILING_LINKS}(?=\s|$)|[\u3002\uff01\uff1f]+[」』]*{TRAILING_LINKS}|\n+"
)


class URLAnnotation(BaseModel):
    type: Literal["url_citation"]
    start_index: int
    end_index: int
    url: str
    title: str | None = None


def cited_sentences(
    text: str, annotations: list[URLAnnotation], citations: dict[str, Citation]
) -> list[Sentence]:
    for annotation in annotations:
        if not 0 <= annotation.start_index < annotation.end_index <= len(text):
            raise ValueError("API returned an invalid URL citation span")
        if annotation.url not in citations:
            citations[annotation.url] = Citation(
                index=len(citations), url=annotation.url, title=annotation.title
            )

    # Split using a same-length view of the text to preserve provider offsets.
    masked = INLINE_LINK.sub(lambda match: "\ue000" * len(match[0]), text)
    ends = [match.end() for match in SENTENCE_END.finditer(masked)]
    sentences: list[Sentence] = []
    start = 0
    for end in [*ends, len(text)]:
        segment = text[start:end].strip()
        indexes = sorted(
            {
                citations[a.url].index
                for a in annotations
                if a.start_index < end and start < a.end_index
            }
        )
        start = end
        if not segment:
            continue
        sentences.append(Sentence(index=len(sentences), text=segment, citation_indexes=indexes))
    return sentences


class OpenAIEngine:
    name: ClassVar[str] = "openai"

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        base_url: str = DEFAULT_BASE_URL,
        *,
        max_tool_calls: int | None = None,
    ) -> None:
        parsed = urlsplit(base_url)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username is not None
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("provide an HTTP(S) base URL without credentials, query or fragment")
        self.model = model
        self.max_tool_calls = max_tool_calls
        self.base_url = base_url.rstrip("/")

    def request(self, question: Question) -> dict:
        request = {
            "model": self.model,
            "input": question.text,
            "instructions": INSTRUCTIONS.format(lang=question.lang),
            "tools": [{"type": "web_search"}],
            "tool_choice": "required",
            "store": False,
        }
        if self.max_tool_calls is not None:
            request["max_tool_calls"] = self.max_tool_calls
        return request

    def answer(self, question: Question) -> EngineResponse:
        key = os.environ.get("LASTRO_API_KEY") or os.environ.get("OPENAI_API_KEY")
        if not key:
            raise ValueError("set LASTRO_API_KEY or OPENAI_API_KEY to call the Responses API")
        # A custom endpoint only receives a key explicitly supplied for Lastro.
        if self.base_url != DEFAULT_BASE_URL and not os.environ.get("LASTRO_API_KEY"):
            raise ValueError("set LASTRO_API_KEY for your custom endpoint")
        with httpx.Client(timeout=120.0) as client:
            try:
                response = client.post(
                    f"{self.base_url}/responses",
                    headers={"Authorization": f"Bearer {key}"},
                    json=self.request(question),
                )
                response.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise ValueError(f"Responses API returned HTTP {exc.response.status_code}") from exc
            except httpx.RequestError as exc:
                raise ValueError(f"Responses API request failed ({type(exc).__name__})") from exc
        data = response.json()
        if data.get("status") != "completed":
            raise ValueError("Responses API did not return a completed answer")

        citations: dict[str, Citation] = {}
        sentences: list[Sentence] = []
        answer: list[str] = []
        for item in data["output"]:
            if item["type"] != "message":
                continue
            for part in item["content"]:
                if part["type"] != "output_text" or not part["text"].strip():
                    continue
                answer.append(part["text"])
                annotations = [
                    URLAnnotation.model_validate(annotation)
                    for annotation in part.get("annotations", [])
                    if annotation["type"] == "url_citation"
                ]
                for sentence in cited_sentences(part["text"], annotations, citations):
                    sentence.index = len(sentences)
                    sentences.append(sentence)
        if not answer:
            raise ValueError("Responses API returned no answer text")

        return EngineResponse(
            question_id=question.id,
            question=question,
            engine=self.name,
            model=data["model"],
            queried_at=datetime.now(UTC),
            answer="\n".join(answer),
            sentences=sentences,
            citations=list(citations.values()),
            cost_usd=None,
            api_base_url=self.base_url,
            requested_model=self.model,
            response_id=data.get("id"),
            usage=data.get("usage"),
        )
