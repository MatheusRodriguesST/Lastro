# Paper

Working draft of the paper that accompanies Lastro. It is updated as the benchmark advances.

- `main.tex` and `sections/`: the paper
- `references.bib`: bibliography. Entries with `note = {TODO: verify}` are not yet checked
- Text marked `\pending{...}` (in red) depends on data that has not been collected yet

## Build

```bash
make pdf        # needs latexmk (TeX Live / MacTeX) or tectonic
open build/main.pdf
```

For a double-blind submission, set `\anonymoustrue` in `main.tex`: the author block,
the identifying statements and the author note are removed.
