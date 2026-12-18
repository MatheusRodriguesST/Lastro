# Collect and explore responses

Run the commands from a repository checkout with [uv](https://docs.astral.sh/uv/) installed.

## Offline demo

~~~bash
uv sync --locked --extra dashboard
uv run lastro langs
uv run lastro run --engine mock --lang pt
uv run lastro run --engine mock --lang en
uv run streamlit run src/lastro/dashboard.py --server.address 127.0.0.1
~~~

Upload both JSONL files from runs/. Use the run, language, model and parallel question filters
to compare outputs or inspect individual answers and their source links. Older outputs open with
"Unknown" language when they lack an embedded question. Mock answers are synthetic examples.

## Bring your own API

Set OPENAI_API_KEY in your environment to use OpenAI with your account and billing.
The default model is gpt-6-luna. Start with one question and increase the limit as needed.

~~~bash
uv run lastro run --engine openai --lang pt --limit 1
~~~

A custom endpoint uses LASTRO_API_KEY. Set it in your environment and supply the base URL up to
the API prefix and the model offered by that endpoint.

~~~bash
uv run lastro run --engine openai --lang pt --limit 1 \
  --base-url http://localhost:8000/v1 --model my-search-model
~~~

The endpoint must accept POST /responses with the web_search tool and return the Responses API
output format, including url_citation annotations for cited passages.
A chat/completions-compatible endpoint alone does not implement this contract.
Use HTTPS for remote endpoints. The adapter sends the question text and its language code.
See the [OpenAI web search guide](https://developers.openai.com/api/docs/guides/tools-web-search).

Use --out to keep separate runs of the same engine and language, for example
--out runs/pilot-a. Each successful run replaces its output file for that engine and language.
The API cache reuses completed calls to the same endpoint, model and question. Use --refresh for
a new collection or --cache-dir to isolate projects and experiments. Sequential retries can reuse
the completed portion of an interrupted run. Parallel runs may issue the same request.

## Use your own questions

Point --langs-dir at a directory containing a pack such as my-packs/ca/questions.jsonl.
A local pack can have a single question. Use the [language pack guide](adding-a-language.md)
for the schema and the extra alignment checks required for contributions to the official set.

~~~bash
uv run lastro langs --langs-dir my-packs
uv run lastro run --engine mock --langs-dir my-packs --lang ca
~~~

## Interpret the output

New files include the question, language, parallel ID, response timestamp, engine and model.
API responses also retain provider response ID and usage when supplied. Dollar cost is unknown
for API runs and should be checked with the provider.

The dashboard reports descriptive citation coverage over segmented sentences. The sentence
splitter is heuristic and citation attachment uses the provider's character offsets. Review
segmentation and citation attachment in the languages under study before a formal audit.
Source snapshots, support judgments and statistical estimates follow the
[annotation protocol](protocol.md) and [analysis plan](analysis-plan.md).

## Review a multilingual pilot

Collect the same question sets in each language using one model and endpoint in a short time
window. Keep filenames and collection timestamps. For the bundled example packs, this is four
questions per language:

~~~bash
for lang in en es pt; do
  uv run lastro run --engine openai --lang "$lang" --limit 4 --out runs/pilot
done
uv run python -m lastro.pilot prepare runs/pilot/*.jsonl --out runs/pilot/review.csv
~~~

Save the cited source pages near collection time. Fill in the snapshot reference, evidence span
or reason, and one protocol label for every pair in review.csv. Keep a copy of the original sheet
and preserve every row. Use the protocol's independent review and adjudication before publishing.
An inaccessible source may be marked unverifiable with a reason and no snapshot.

~~~bash
uv run python -m lastro.pilot report runs/pilot/review.csv
~~~

The report counts supported pairs over all verifiable pairs, includes partial in the denominator
and reports unverifiable separately. Differences from English are in percentage points. The
bundled example packs give a descriptive pilot, with four parallel questions and one model;
the report does not estimate effects across languages generally.

The [round 2 packs](../benchmarks/round-2/) contain 24 new parallel question sets with a fixed search-call cap and matched Brazilian and Spanish topics.
