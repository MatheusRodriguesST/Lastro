"""Command-line interface for Lastro."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from lastro import langs
from lastro.cache import ResponseCache, atomic_text, request_key
from lastro.engines import REGISTRY, OpenAIEngine
from lastro.engines.openai import DEFAULT_BASE_URL, DEFAULT_MODEL
from lastro.schema import EngineResponse

app = typer.Typer(help="Lastro: citation faithfulness benchmark.", no_args_is_help=True)

LangsDir = Annotated[Path, typer.Option(help="Folder that holds the language packs.")]


@app.command("langs")
def list_langs(langs_dir: LangsDir = Path("langs")) -> None:
    """List and validate available language packs."""
    try:
        for code in langs.available(langs_dir):
            typer.echo(f"{code}\t{len(langs.load_questions(langs_dir, code))} questions")
    except (OSError, ValueError) as exc:
        raise typer.BadParameter(str(exc), param_hint="--langs-dir") from exc


@app.command()
def run(
    engine: Annotated[str, typer.Option(help=f"One of: {', '.join(sorted(REGISTRY))}.")],
    lang: Annotated[str, typer.Option(help="Language code, e.g. pt, es, en.")],
    langs_dir: LangsDir = Path("langs"),
    out: Annotated[Path, typer.Option(help="Output folder for responses.")] = Path("runs"),
    limit: Annotated[int | None, typer.Option(min=1, help="Only the first N questions.")] = None,
    model: Annotated[str | None, typer.Option(help="Responses API model.")] = None,
    max_tool_calls: Annotated[
        int | None, typer.Option(min=1, help="Maximum built-in tool calls per API response.")
    ] = None,
    base_url: Annotated[str, typer.Option(help="Responses API base URL.")] = DEFAULT_BASE_URL,
    cache_dir: Annotated[Path, typer.Option(help="Responses cache folder.")] = Path(
        ".cache/lastro"
    ),
    refresh: Annotated[
        bool, typer.Option(help="Query the API again and update the cache.")
    ] = False,
) -> None:
    """Run one language pack and save the responses as JSONL."""
    if engine not in REGISTRY:
        raise typer.BadParameter(f"unknown engine {engine!r}", param_hint="--engine")
    try:
        questions = langs.load_questions(langs_dir, lang)[:limit]
    except (OSError, ValueError) as exc:
        raise typer.BadParameter(str(exc), param_hint="--lang") from exc

    try:
        adapter = (
            OpenAIEngine(model or DEFAULT_MODEL, base_url, max_tool_calls=max_tool_calls)
            if engine == OpenAIEngine.name
            else REGISTRY[engine]()
        )
        path = out / f"{engine}-{lang}.jsonl"
        cache = ResponseCache(cache_dir)
        cache_hits = 0
        with atomic_text(path) as file:
            for question in questions:
                if isinstance(adapter, OpenAIEngine):
                    key = request_key(
                        adapter.name,
                        adapter.model,
                        question.text,
                        {
                            "base_url": adapter.base_url,
                            "request": adapter.request(question),
                            "question": question.model_dump(mode="json"),
                            "adapter_version": 1,
                        },
                    )
                    cached = None if refresh else cache.get(key)
                    if cached is None:
                        response = adapter.answer(question)
                        cache.put(key, response.model_dump(mode="json"))
                    else:
                        response = EngineResponse.model_validate(cached)
                        cache_hits += 1
                else:
                    response = adapter.answer(question)
                file.write(response.model_dump_json() + "\n")
    except (KeyError, TypeError, ValueError, OSError) as exc:
        typer.echo(f"Run failed: {exc}", err=True)
        raise typer.Exit(1) from exc
    typer.echo(f"wrote {len(questions)} responses to {path} ({cache_hits} cache hits)")
