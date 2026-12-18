# Adding a language

Lastro is designed so that a native speaker can add a language without writing code.

## 1. Create the pack

```
langs/<code>/questions.jsonl
```

`<code>` is an ISO 639 code (`ca`, `gl`, `eu`, `it`, `fr`...), optionally with a region
(`pt-BR`). Each line is one question:

```json
{"id": "ca-0001", "parallel_id": "p0001", "lang": "ca", "text": "Quant de temps dura la protecció de la vacuna del xarampió?", "topic": "health", "locality": "global", "split": "example"}
```

To try a single question locally, you can stop here. Pass the directory containing the pack to
--langs-dir and try the commands in the [run guide](running.md).

## 2. Translate the existing parallel sets

For an official contribution, translate every question in `langs/en/questions.jsonl`, keeping its `parallel_id`, `topic`
and `locality`. Translate the meaning, not word by word: the question must read as something a
native speaker would type.

## 3. Propose local questions (optional, very welcome)

Local questions are about topics tied to your language community: local laws, institutions,
public services, history. Propose them in an issue rather than in the pack: every pack must
cover the same `parallel_id`s, so a local question is added to all languages at once, after
it has been translated. This is what lets the congruence effect be measured.

## 4. Check and open a pull request

```bash
uv run lastro langs
uv run pytest
uv run lastro run --engine mock --lang <code>
```

The tests check that every pack covers the same `parallel_id`s. Then open a pull request
describing who translated the questions and their fluency in the language.
