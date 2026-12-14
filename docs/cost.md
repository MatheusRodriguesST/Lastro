# Running Lastro on a small budget

Paid API calls are the main cost of the benchmark. Lastro is built so that a full run stays
cheap and that nobody pays twice for the same answer.

## Rules built into the code

- **Response cache.** Every request is keyed by engine, model, prompt and parameters
  (`src/lastro/cache.py`). A repeated request is served from disk.
- **Mock engine.** `--engine mock` exercises the whole pipeline offline, at zero cost.
- **Cost logging.** Every response records `cost_usd`, and each run reports its total.

## Practices

1. **Develop locally.** Build and debug with the mock engine and local models (for example
   through Ollama). Paid engines are used only for frozen, final runs.
2. **Pilot first.** Run a handful of questions per language before any full run, and estimate
   the full cost from the pilot.
3. **Batch APIs.** Several providers price asynchronous batch requests well below interactive
   ones. Use them wherever latency does not matter (verification, labelling).
4. **Free tiers.** Some providers offer free or rate-limited tiers that are enough for
   development and small pilots.
5. **Verifier triage.** Run cheap local verifiers on every pair and send only a stratified
   sample to humans and expensive judges.
6. **Share raw responses** (when the provider's terms allow it), so others can re-analyse
   without querying again.
7. **Research credit programs.** Several providers run programs that give API credits to
   researchers. They are worth applying to once the protocol and pilot are public.

Check current pricing and terms of each provider before a run. Prices change often, so
this guide avoids quoting them.
