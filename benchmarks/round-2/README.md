# Lastro round 2

This exploratory collection has 24 new question sets in English, Spanish and Portuguese.
The four questions from the first pilot are outside this collection. Each set preserves
the task, location and scope across its three translations.

| Stratum | Question sets | Examples |
| --- | ---: | --- |
| Global | 8 | HTTP redirects, DNS, GPS, climate and UNESCO |
| Brazil | 8 | Pix, PRODES, SUS and Fala.BR |
| Spain | 8 | Cl@ve, Meteoalerta, public health cards and empadronamiento |

The two local strata cover the same eight domains. For each question, all three prompts use
the same jurisdiction. The local questions emphasize public documentation and narrow
facts that a reviewer can check. Global questions span technical and non-technical topics.
These are intentionally selected tasks, so estimates describe the sample.

## Collection

Use GPT-6 Luna throughout, with web search enabled, a maximum of three built-in tool calls per
answer, and the same adapter instructions. This cap is new for round 2. Compare languages
within this round.

~~~bash
uv run lastro langs --langs-dir benchmarks/round-2/langs
for lang in en es pt; do
  uv run lastro run --engine openai --model gpt-6-luna --lang "$lang" \
    --max-tool-calls 3 --langs-dir benchmarks/round-2/langs --out runs/round-2
done
uv run python -m lastro.pilot prepare runs/round-2/*.jsonl --out runs/round-2/review.csv
~~~

The API documents a per-call web search charge plus model tokens. Three search calls in each
of 72 answers would cost US$2.16 for tools at the published US$10 per 1,000 rate. The first
pilot’s largest observed per-answer token use puts an illustrative total near US$2.40.
Actual billing depends on tool calls, returned evidence and tokens.
[OpenAI pricing](https://developers.openai.com/api/docs/pricing)

## Review

Archive cited sources close to collection and use the [annotation protocol](../../docs/protocol.md).
The primary outcome is fully supported pairs divided by verifiable pairs. Report counts and
unverifiable pairs separately for every language. Report both overall and by stratum. Each
parallel question is the unit for a paired comparison or bootstrap resample. All citations
from a resampled question travel together. Record material translation disagreements and have
at least 15% of pairs reviewed independently before reporting a general language effect.
