# Contributing

Thanks for helping. The most useful contributions right now:

1. **A new language pack.** See [docs/adding-a-language.md](docs/adding-a-language.md).
2. **Annotation.** If you read English, Spanish or Portuguese fluently, you can help label
   (sentence, citation) pairs. Open an issue titled "Annotator: <languages>".
3. **Engine adapters.** One file in `src/lastro/engines/` implementing the `Engine` protocol,
   with tests that use recorded responses (no live API calls in tests).
4. **Protocol feedback.** Edge cases the [protocol](docs/protocol.md) does not cover.

## Reproduce a run

Start with the [offline demo](docs/running.md) and inspect an answer in the dashboard.
If you report a problem with an API run, include the engine, model, language, question or
parallel ID, and a minimal example that can be shared. For a translation, describe the
language or region and flag any terms that need a native speaker's review.

## Development

```bash
uv sync
uv run ruff check && uv run ruff format --check
uv run pytest
```

## Commits

[Conventional Commits](https://www.conventionalcommits.org/): `type(scope): summary`, in the
imperative mood, one logical change per commit. Common scopes: `core`, `engines`, `cli`,
`langs`, `protocol`, `analysis`, `paper`.

## Research integrity

- No result enters the README or the paper without the script that produced it.
- Changes to `docs/analysis-plan.md` after it is frozen go in its Deviations section.
- Never commit API keys or raw responses that a provider's terms do not allow to share.
