# Lastro

**Do AI search engines cite faithfully in every language?**

[English](README.md) · [Español](README.es.md)

Lastro is an open, multilingual benchmark that checks, sentence by sentence, whether the
sources cited by AI search engines actually support what the answer says. It asks the same
questions in English, Spanish and Portuguese, so the gap between languages can be measured
directly. Anyone can add their own language.

> *Lastro* (Portuguese and Spanish): ballast, or the reserve that backs a currency.
> An answer is only as good as what backs each of its sentences.

> [!NOTE]
> **Status: early (v0.0.1).** The protocol and analysis plan are being written and no
> results have been published yet. Every number that appears in this repository will come
> from a script in it, with the engine versions and dates recorded.

## Why

AI search engines show citations next to their answers, and readers take them as evidence.
Existing audits show that this trust is often misplaced: in a 2025 Tow Center study of eight
AI search tools, more than 60% of answers to news queries were incorrect, and wrong or missing
citations were common [[1]](#references). Earlier work found that only about half of the
sentences produced by generative search engines were fully supported by their citations
[[2]](#references).

Almost all of this evidence is in English. Multilingual RAG benchmarks cover Spanish but not
Portuguese, and they evaluate models, not the commercial engines people actually use
[[3, 4]](#references). Lastro fills that gap.

## Research questions

| | Question |
|---|---|
| **RQ1** | How often does a cited source support the sentence it is attached to, per engine and per language? |
| **RQ2** | Is faithfulness lower in Spanish and Portuguese than in English for the *same* question, and does the gap grow for locally relevant topics? |
| **RQ3** | Do engines prefer English sources when answering in other languages, and is that preference linked to unsupported citations? |
| **RQ4** | Can a small open verifier reproduce human support judgments across languages? |

The hypotheses, metrics and statistical tests are fixed in advance in the
[analysis plan](docs/analysis-plan.md).

## How it works

```
 parallel questions        engines             (sentence, citation)       judges            metrics
 en / es / pt / ...   ─▶  commercial + OSS  ─▶  pairs + fetched source ─▶ humans + verifier ─▶ per engine
 global vs local          (cached calls)                                  (protocol labels)    per language
```

1. **Parallel questions.** Every question exists in each language under a shared `parallel_id`,
   split into *global* topics (the same in any country) and *local* topics (tied to one
   language community, such as a Brazilian tax rule or a Spanish regional law).
2. **Engines.** Each engine sits behind a single adapter interface. Every call is cached by its
   full input, so nothing is paid for twice.
3. **Pairs.** Answers are split into sentences, and every sentence is paired with each source it cites.
4. **Judges.** Each pair gets a label (`supported`, `partial`, `unsupported`, `unverifiable`)
   following the [annotation protocol](docs/protocol.md). A human-labelled subset measures how
   far automatic verifiers can be trusted.
5. **Metrics.** Citation precision, sentence-level support rate, uncited-sentence rate,
   abstention rate and source-language share, with bootstrap confidence intervals.

## Quickstart

```bash
git clone https://github.com/MatheusRodriguesST/Lastro.git
cd Lastro
uv sync
uv run lastro langs                         # list available language packs
uv run lastro run --engine mock --lang pt   # offline dry run, costs nothing
```

## Add your language

A language pack is a folder with a translated question file and a short note on local
sources. You do not need to write code. See [docs/adding-a-language.md](docs/adding-a-language.md).

## Running it cheaply

The benchmark is designed to run on a small budget: response caching, development against
local models, free tiers and batch APIs. See [docs/cost.md](docs/cost.md).

## Repository layout

```
src/lastro/      package: schema, engine adapters, response cache, CLI
langs/<code>/    language packs (questions + notes)
docs/            protocol, analysis plan, cost guide, contributor guides
paper/           the accompanying paper (LaTeX), updated as results come in
tests/           test suite
```

## Roadmap

- [x] Data schema, engine interface and response cache
- [ ] Annotation protocol v1 and pilot inter-annotator agreement
- [ ] Question set v1: parallel en / es / pt, global and local topics
- [ ] Engine adapters (commercial APIs and open-source engines)
- [ ] First audit and public results table
- [ ] Verifier comparison against human labels (RQ4)
- [ ] Preprint

## Citation

If you use Lastro, please cite it using the metadata in [CITATION.cff](CITATION.cff).

## License

Code: [MIT](LICENSE). Benchmark data, once released: CC BY 4.0.

## References

1. Jaźwińska, K. & Chandrasekar, A. (2025). *AI Search Has A Citation Problem.* Tow Center for Digital Journalism, Columbia Journalism Review.
2. Liu, N. F., Zhang, T. & Liang, P. (2023). *Evaluating Verifiability in Generative Search Engines.* Findings of EMNLP 2023.
3. *MEMERAG: A Multilingual End-to-End Meta-Evaluation Benchmark for Retrieval Augmented Generation* (2025). arXiv:2502.17163.
4. Thakur, N. et al. (2024). *MIRAGE-Bench: Automatic Multilingual Benchmark Arena for Retrieval-Augmented Generation Systems.* arXiv:2410.13716.
