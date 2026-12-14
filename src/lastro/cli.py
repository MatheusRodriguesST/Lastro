"""Command-line interface: ``lastro langs`` and ``lastro run``."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from lastro import langs
from lastro.engines import REGISTRY

app = typer.Typer(help="Lastro: citation faithfulness benchmark.", no_args_is_help=True)

LangsDir = Annotated[Path, typer.Option(help="Folder that holds the language packs.")]


@app.command("langs")
def list_langs(langs_dir: LangsDir = Path("langs")) -> None:
    """List available language packs and their question counts."""
    for code in langs.available(langs_dir):
        typer.echo(f"{code}\t{len(langs.load_questions(langs_dir, code))} questions")


@app.command()
def run(
    engine: Annotated[str, typer.Option(help=f"One of: {', '.join(sorted(REGISTRY))}.")],
    lang: Annotated[str, typer.Option(help="Language code, e.g. pt, es, en.")],
    langs_dir: LangsDir = Path("langs"),
    out: Annotated[Path, typer.Option(help="Output folder for responses.")] = Path("runs"),
    limit: Annotated[int | None, typer.Option(help="Only the first N questions.")] = None,
) -> None:
    """Ask every question of a language pack to one engine and save the responses as JSONL."""
    if engine not in REGISTRY:
        raise typer.BadParameter(f"unknown engine {engine!r}", param_hint="--engine")
    questions = langs.load_questions(langs_dir, lang)[:limit]
    adapter = REGISTRY[engine]()
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{engine}-{lang}.jsonl"
    with path.open("w", encoding="utf-8") as f:
        for question in questions:
            f.write(adapter.answer(question).model_dump_json() + "\n")
    typer.echo(f"wrote {len(questions)} responses to {path}")
