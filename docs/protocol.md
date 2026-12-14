# Annotation protocol

**Version:** 0.1 (draft, not yet piloted)

This document defines how a (sentence, citation) pair is labelled. Human annotators and
automatic verifiers follow the same definitions, so their labels can be compared directly.

## Unit

- **Sentence**: one sentence of the engine's answer, as produced by the segmenter. Headings,
  list markers and boilerplate ("Here is what I found") are not sentences to judge.
- **Citation**: one source attached to that sentence by the engine. A sentence with *k*
  citations yields *k* pairs. A sentence with no citation is recorded as *uncited* and is not
  labelled.
- **Source**: the text of the cited page **as fetched at answer time** and stored as a snapshot.
  Annotators judge the snapshot, never the live page.

## Labels

| Label | Definition |
|---|---|
| `supported` | Every factual claim in the sentence can be inferred from the source by a careful reader without outside knowledge. Paraphrase and translation count as support. |
| `partial` | At least one claim in the sentence is supported and at least one is not (missing, more specific, or a different number, date or scope). |
| `unsupported` | No claim in the sentence is supported by the source, or the source contradicts it. |
| `unverifiable` | The source cannot be judged: unreachable, paywalled, not text, or not in a language the annotator reads. |

## Decision procedure

1. Split the sentence into atomic claims (who, what, how much, when, where).
2. For each claim, look for evidence in the source. Note the span.
3. All claims found → `supported`. Some → `partial`. None, or contradicted → `unsupported`.
4. If step 2 is impossible → `unverifiable`, with the reason.

## Rules

- **Blind annotation.** Annotators do not see which engine produced the answer.
- **Language.** Annotators label only languages they read fluently. Pairs whose source is in a
  language the annotator does not read go to another annotator, not to machine translation.
- **No outside knowledge.** A true sentence that the source does not support is `unsupported`.
  Lastro measures attribution, not truth.
- **Hedges count.** "Some studies suggest X" is supported only if the source reports X as
  suggested by studies.
- **Numbers must match**, allowing for rounding shown in the source.

## Quality control

- At least 15% of pairs, stratified by language and engine, are labelled by two annotators.
- Agreement is reported as Krippendorff's α on the four labels and on the binary
  `supported` vs. the rest. See the [analysis plan](analysis-plan.md).
- Disagreements are discussed and the protocol is updated with a new version number and a
  changelog entry below. Labels from earlier versions are kept and marked with their version.

## Changelog

- 0.1: first draft.
