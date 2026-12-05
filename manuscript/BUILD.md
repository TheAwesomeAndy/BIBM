# Building the paper

The committed `main_bibm2026.pdf` is the frozen accepted version
(`docs/baseline/results.sha256`). Build into a scratch directory so it is never
overwritten:

```sh
cd manuscript
latexmk -pdf -interaction=nonstopmode -outdir="$(mktemp -d)" main_bibm2026.tex
```

The bibliography uses an inline `thebibliography` (no BibTeX or `.bib` file).

Acceptance checks (`docs/BASELINE.md`, Rules): the body, through Data
Availability, ends on page 6, with zero undefined references or citations and zero overfull
boxes.
