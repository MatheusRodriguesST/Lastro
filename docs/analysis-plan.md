# Analysis plan (pre-registration)

**Status:** draft. It will be frozen, with a dated commit tag, before the main data collection
starts. After that, every change is listed under [Deviations](#deviations) with its date and
reason.

## Design

- **Questions.** *N* parallel question sets, each available in English (en), Spanish (es) and
  Portuguese (pt), stratified by topic and by locality: *global* (same answer in any country)
  vs. *local* (tied to the Brazilian or Spanish context). *N* is fixed after the pilot (see
  [Sample size](#sample-size)).
- **Engines.** A fixed list of commercial and open-source AI search engines, each queried once
  per question with default settings, in a fresh session, within a fixed collection window.
  Engine names, model versions, dates and the querying locale are recorded.
- **Unit of analysis.** The (sentence, citation) pair, labelled with the [protocol](protocol.md).

## Outcomes

| Metric | Definition |
|---|---|
| Citation precision | Share of judged pairs labelled `supported` |
| Sentence support rate | Share of cited sentences with at least one `supported` citation |
| Uncited rate | Share of factual sentences with no citation |
| Abstention rate | Share of answers that decline or say the information was not found |
| English-source share | Share of citations whose source is in English, for es and pt answers |

**Primary outcome:** citation precision, with `partial` counted as not supported.
`unverifiable` pairs are excluded from it and reported separately.

## Hypotheses

- **H1 (language gap).** For the same question, citation precision is lower in es and pt than in en.
- **H2 (congruence).** Citation precision is higher when the question language matches the
  community a local topic belongs to (e.g. a Brazilian topic asked in pt) than when it does
  not (the same topic asked in en or es).
- **H3 (source-language bias).** In es and pt answers, a non-trivial share of citations point
  to English sources, and those cross-language citations are less often `supported` than
  same-language citations.
- **H4 (verifier gap).** Agreement between automatic verifiers and human labels is lower in es
  and pt than in en.

RQ1 (per-engine, per-language levels) is descriptive and has no hypothesis test.

## Statistical analysis

- **H1, H2.** Mixed-effects logistic regression on pair-level outcome `supported`:
  `supported ~ lang * locality + engine + (1 | parallel_id) + (1 | answer_id)`.
  H1 is tested by the `lang` contrasts (es vs en, pt vs en). H2 by the interaction between
  question language and the community of the local topic.
- **H3.** The English-source share is reported with 95% bootstrap confidence intervals,
  resampling questions. The second part adds `source_lang_matches_question` as a predictor in
  the H1 model.
- **H4.** Cohen's κ and macro-F1 of each verifier against adjudicated human labels, per
  language, with bootstrap confidence intervals and a permutation test for the difference
  between languages.
- **Multiple comparisons.** Holm correction over the hypothesis tests. α = 0.05.
- **Agreement.** Krippendorff's α on doubly annotated pairs. If α < 0.67 in the pilot, the
  protocol is revised and the pilot repeated before the main collection.

## Sensitivity analyses

1. `partial` counted as `supported`.
2. Excluding engines with more than 20% `unverifiable` pairs.
3. Answer-level aggregation instead of pair-level.

## Sample size

The pilot (a few parallel sets per language) estimates the baseline citation precision and
the intra-question correlation. *N* is then chosen to detect a 10-percentage-point language
gap with 80% power, by simulation from the fitted pilot model. The pilot data are not used in
the confirmatory analysis.

## Exploratory analyses

Anything not listed above, for example per-topic results or source-domain analyses, is labelled
**exploratory** in the paper.

## Deviations

None yet.
