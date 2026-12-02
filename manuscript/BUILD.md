# Building the paper

The committed `main_bibm2026.pdf` is the frozen accepted version
(`docs/baseline/results.sha256`). Build into a scratch directory so it is never
overwritten:

```sh
cd manuscript
latexmk -pdf -interaction=nonstopmode -outdir="$(mktemp -d)" main_bibm2026.tex
```

The bibliography uses an inline `thebibliography` (no BibTeX or `.bib` file).

Acceptance checks are in `CLAUDE.md`, Build validation: the body, through Data
Availability, ends on page 6 (the Doctoral Forum limit is six pages excluding
references), with zero undefined references or citations and zero overfull
boxes.

The Doctoral Forum submission also required a one-page first-author CV and a
cover letter. Those were removed from the public repository on 2026-12-02 (author
decision) and remain in git history.
