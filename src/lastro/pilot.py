"""Prepare a review sheet and summarize a matched multilingual pilot."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path
from typing import Annotated

import typer

from lastro.cache import atomic_text
from lastro.schema import EngineResponse, SupportLabel

app = typer.Typer(no_args_is_help=True)
COLUMNS = [
    "language",
    "parallel_id",
    "question_id",
    "engine",
    "model",
    "queried_at",
    "sentence_index",
    "citation_index",
    "sentence",
    "url",
    "snapshot",
    "label",
    "evidence",
]


@app.command()
def prepare(
    runs: Annotated[list[Path], typer.Argument(exists=True, dir_okay=False)],
    out: Annotated[Path, typer.Option(help="CSV sheet for human review.")],
) -> None:
    """Export one row per sentence-citation pair from one matched engine/model pilot."""
    questions: dict[str, set[str]] = defaultdict(set)
    rows = []
    configuration = set()
    for path in runs:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            response = EngineResponse.model_validate_json(line)
            question = response.question
            if response.engine == "mock" or question is None:
                raise typer.BadParameter(
                    "pilot runs must be collected with an API and include questions"
                )
            configuration.add((response.engine, response.model, response.api_base_url))
            if question.parallel_id in questions[question.lang]:
                raise typer.BadParameter(
                    f"duplicate question set {question.parallel_id} in {question.lang}"
                )
            questions[question.lang].add(question.parallel_id)
            sources = {citation.index: citation for citation in response.citations}
            for sentence in response.sentences:
                for index in sorted(set(sentence.citation_indexes)):
                    rows.append(
                        {
                            "language": question.lang,
                            "parallel_id": question.parallel_id,
                            "question_id": question.id,
                            "engine": response.engine,
                            "model": response.model,
                            "queried_at": response.queried_at.isoformat(),
                            "sentence_index": sentence.index,
                            "citation_index": index,
                            "sentence": sentence.text,
                            "url": sources[index].url,
                        }
                    )
    if (
        len(configuration) != 1
        or len(questions) < 2
        or len(set(map(frozenset, questions.values()))) != 1
    ):
        raise typer.BadParameter(
            "use at least two languages with the same parallel IDs and the same model and endpoint"
        )
    if not rows:
        raise typer.BadParameter("the pilot returned no sentence-citation pairs")
    with atomic_text(out) as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        for row in rows:
            # Spreadsheet apps may treat text beginning with these characters as a formula.
            writer.writerow(
                {
                    key: "'" + value
                    if isinstance(value, str)
                    and value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r"))
                    else value
                    for key, value in row.items()
                }
            )
    typer.echo(f"{len(rows)} pairs from {sum(map(len, questions.values()))} answers → {out}")
    for lang in sorted(questions):
        typer.echo(f"{lang}: {sum(row['language'] == lang for row in rows)} pairs")


@app.command()
def report(sheet: Annotated[Path, typer.Argument(exists=True, dir_okay=False)]) -> None:
    """Report descriptive precision by language from a completed review sheet."""
    counts: dict[str, Counter[SupportLabel]] = defaultdict(Counter)
    seen = set()
    with sheet.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not set(COLUMNS).issubset(reader.fieldnames or ()):
            raise typer.BadParameter("expected the columns produced by pilot prepare")
        for row in reader:
            key = tuple(
                row[field]
                for field in ("language", "parallel_id", "sentence_index", "citation_index")
            )
            if key in seen:
                raise typer.BadParameter(f"line {reader.line_num}: duplicate pair")
            seen.add(key)
            try:
                label = SupportLabel(row["label"])
            except ValueError as exc:
                raise typer.BadParameter(
                    f"line {reader.line_num}: assign a valid support label"
                ) from exc
            if not (row["evidence"] or "").strip():
                raise typer.BadParameter(f"line {reader.line_num}: add evidence or reason")
            if label != SupportLabel.UNVERIFIABLE and not (row["snapshot"] or "").strip():
                raise typer.BadParameter(
                    f"line {reader.line_num}: add the source snapshot reference"
                )
            counts[row["language"]][label] += 1
    if not counts:
        raise typer.BadParameter("the review sheet has no labeled pairs")

    precision = {}
    typer.echo("Language | Supported | Verifiable | Unverifiable | Citation precision")
    for lang, labels in sorted(counts.items()):
        supported = labels[SupportLabel.SUPPORTED]
        unavailable = labels[SupportLabel.UNVERIFIABLE]
        denominator = labels.total() - unavailable
        if denominator:
            precision[lang] = supported / denominator
        percentage = f"{precision[lang]:.1%}" if denominator else "—"
        typer.echo(f"{lang} | {supported} | {denominator} | {unavailable} | {percentage}")
    if "en" in precision:
        for lang in sorted(precision.keys() - {"en"}):
            typer.echo(f"{lang} vs en: {100 * (precision[lang] - precision['en']):+.1f} pp")


if __name__ == "__main__":
    app()
