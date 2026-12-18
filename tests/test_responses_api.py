from __future__ import annotations

import json

import httpx
from typer.testing import CliRunner

from lastro.cli import app
from lastro.schema import EngineResponse


def test_custom_language_api_cache_and_failed_refresh(tmp_path, monkeypatch) -> None:
    pack = tmp_path / "packs" / "ca"
    pack.mkdir(parents=True)
    question = {
        "id": "ca-1",
        "parallel_id": "p1",
        "lang": "ca",
        "text": "Per què és salat el mar?",
        "topic": "science",
        "locality": "global",
    }
    (pack / "questions.jsonl").write_text(json.dumps(question), encoding="utf-8")
    source = "[font](https://example.org/mar)"
    answer = f"L'aigua conté sals. ({source}) També conté oxigen."
    start = answer.index(source)
    requests = []
    status = 200

    def provider(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            status,
            json={
                "id": "resp_1",
                "status": "completed",
                "model": "local-search-v1",
                "output": [
                    {
                        "type": "message",
                        "content": [
                            {
                                "type": "output_text",
                                "text": answer,
                                "annotations": [
                                    {
                                        "type": "url_citation",
                                        "start_index": start,
                                        "end_index": start + len(source),
                                        "url": "https://example.org/mar",
                                    }
                                ],
                            }
                        ],
                    }
                ],
            },
        )

    client = httpx.Client
    monkeypatch.setattr(
        httpx, "Client", lambda **kwargs: client(transport=httpx.MockTransport(provider), **kwargs)
    )
    monkeypatch.setenv("LASTRO_API_KEY", "test-key")
    out = tmp_path / "runs"
    args = [
        "run",
        "--engine",
        "openai",
        "--lang",
        "ca",
        "--langs-dir",
        str(pack.parent),
        "--out",
        str(out),
        "--cache-dir",
        str(tmp_path / "cache"),
        "--base-url",
        "https://engine.example/v1",
        "--model",
        "local-search",
    ]
    runner = CliRunner()
    first = runner.invoke(app, args)
    assert first.exit_code == 0, first.output
    (request,) = requests
    assert request.url.path == "/v1/responses"
    assert request.headers["Authorization"] == "Bearer test-key"
    body = json.loads(request.content)
    assert body["input"] == question["text"]
    assert "(ca)" in body["instructions"]
    assert body["model"] == "local-search"
    assert body["tools"] == [{"type": "web_search"}]

    output = out / "openai-ca.jsonl"
    original = output.read_text(encoding="utf-8")
    response = EngineResponse.model_validate_json(original)
    assert response.question and response.question.lang == "ca"
    assert response.cost_usd is None
    assert [sentence.citation_indexes for sentence in response.sentences] == [[0], []]

    monkeypatch.delenv("LASTRO_API_KEY")
    cached = runner.invoke(app, args)
    assert cached.exit_code == 0, cached.output
    assert "1 cache hits" in cached.output
    assert len(requests) == 1

    monkeypatch.setenv("LASTRO_API_KEY", "test-key")
    status = 503
    failed = runner.invoke(app, [*args, "--refresh"])
    assert failed.exit_code == 1
    assert "HTTP 503" in failed.output
    assert len(requests) == 2
    assert output.read_text(encoding="utf-8") == original
    assert list(out.iterdir()) == [output]
