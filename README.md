# BIBM 2026: On the Edge of Stability

Analysis code, aggregate results, and manuscript for the accepted IEEE BIBM 2026 paper. It is derived from the ARSPI-Net work and studies its temporal encoding stage on its own.

## Status

**Accepted** (IEEE BIBM 2026 Doctoral Forum, paper S60204). The camera-ready version has been submitted. The accepted manuscript, results, and implementation are a protected baseline: see `docs/BASELINE.md`.

## Citation

A. Lane, W. Tang, and B. Nelson, "On the Edge of Stability: Spiking Reservoir State-Space Encoding of Affective EEG," 2026 IEEE International Conference on Bioinformatics and Biomedicine (BIBM), Dallas, TX, 2026.

Machine-readable form: `CITATION.cff`.

## Where to start

| You want to | Read |
|---|---|
| Work here as an AI agent | `AGENTS.md`, then `CLAUDE.md` |
| Understand the layout and ownership | `docs/ARCHITECTURE.md` |
| Find the code and evidence behind a scientific claim | `docs/RESEARCH_MAP.md` |
| See every experiment, its parameters, and its status | `docs/EXPERIMENT_REGISTRY.md` |
| Check or reproduce results | `docs/REPRODUCIBILITY.md` |
| Know which harness defaults this project overrides | `docs/HARNESS_OVERRIDES.md` |
| Hand work to another agent | `docs/AGENT_HANDOFF.md` |

## Scope

This paper isolates the reservoir temporal-encoding component. It focuses on affective ERP observations, fixed LIF reservoir encoding, six-bin spike-count encoding, PCA-compressed reservoir embeddings, subject-level validation, and perturbation characterization.

## Related repositories

None of these is needed to run anything here: every import in `analysis/`,
`experiments/` and `tests/` resolves inside this repository. Roles as stated by
the author:

| Repository | Role |
|---|---|
| `TheAwesomeAndy/dissoAdventureExperiments` | ARSPI-Net dissertation codebase. The reservoir code here replicates its `ch5_4class` feature extraction (`docs/CODE_AUDIT.md`, A1) |
| `TheAwesomeAndy/dissoAdventuresv2` | later dissertation validation work |
| `TheAwesomeAndy/theBIBMsequel` | journal extension of this paper |
| `TheAwesomeAndy/myResearchAssitantHarness` | source of the research harness (below) |

## Reserved for later journal work

The repository should not contain the full integrated ARSPI-Net manuscript, graph-topological tPLV analysis, structure-function coupling, closed-loop EFE results, or broad diagnostic claims.

## Repository layout

| Path | What it is | Owner |
|---|---|---|
| `manuscript/` | IEEE two-column paper (`main_bibm2026.tex`), cover letter, CV appendix, build guide (`BUILD.md`) | paper |
| `manuscript/figures/imported/` | figure PDFs used by the paper (produced by the `analysis/` scripts) | paper |
| `analysis/` | every script that produces a number, table, or figure in the paper; see `analysis/README.md` for the full paper-element → script → output map | paper |
| `outputs/aggregate/` | aggregate, de-identified results (JSON/CSV) written by `analysis/` | paper |
| `experiments/<ID>/`, `outputs/extensions/<ID>/` | post-acceptance extension experiments and their aggregate outputs (currently `X01-2026-11`), **not part of the accepted paper**, see `docs/EXPERIMENT_REGISTRY.md` | extension |
| `docs/CODE_AUDIT.md` | camera-ready code audit: findings, fixes, and reproduction checks | paper |
| `docs/` (other files), `AGENTS.md`, `CITATION.cff` | baseline definition and checksums, architecture, research map, experiment registry, reproducibility, agent handoff, harness overrides | paper |
| `tests/`, `pyproject.toml`, `Makefile`, `.github/` | project test suite (synthetic signals), pinned dependencies, `make check`, CI | paper |
| `scripts/`, `papercheck/`, `harness/`, `tools/`, `makefiles/`, `playbooks/`, `.claude/` | research/audit harness (quality gates, memory journal, agent skills) | harness |

## Harness provenance and sync status

The harness directories are installed from the audit repository
[`TheAwesomeAndy/myResearchAssitantHarness`](https://github.com/TheAwesomeAndy/myResearchAssitantHarness)
with `scripts/install_harness.py`. As of 2026-10-01 they are byte-identical to its
`main` at commit `b549c07`, with these deliberate, project-local differences:

- `harness/papercheck.toml` — project configuration (main file, single-blind venue);
- `harness/memory/memory.jsonl` — this project's memory journal;
- `.claude/settings.json` — the `git push` deny rule is removed (see `docs/HARNESS_OVERRIDES.md`, item 9);
- `scripts/verify_latex.py` — bug fix not yet upstream: the build ran inside the
  manuscript directory but passed the caller-relative path, so any manuscript in a
  subdirectory (e.g. `manuscript/main.tex`) failed to build (the harness's own
  `good_latex_build` fixture fails without the fix; 70/70 fixtures pass with it).

`harness/table_manifest.yaml` is not an upstream file: it is generated here by
`analysis/export_paper_values.py`. Re-checked 2026-12-02 against upstream
`b549c07` (still its `main`): no other difference.

To re-sync, run the installer from a fresh clone of the harness repository and
re-apply the differences above.

## Building the paper

```sh
cd manuscript
latexmk -pdf -interaction=nonstopmode main_bibm2026.tex
```

The submission file is the paper followed by the one-page CV
(`main_bibm2026_with_cv.pdf`); see `manuscript/BUILD.md`. Committed PDFs are
build artifacts and can lag the source; always rebuild before submitting.

## Reproducing the results

All analysis code, its inputs, run order, and the map from each paper element to
its script and output are in `analysis/README.md`. `make test` checks every
cell of Tables I to III and the numbers quoted in the text against the
aggregate outputs. The harness table-value gate
(`python3 scripts/check_table_manifest.py harness/table_manifest.yaml`) fails
on Table II by design because its generated rows follow an earlier layout
(`docs/HARNESS_OVERRIDES.md`, item 2).

## Data access and privacy

Raw EEG and subject-level derivatives are never committed. The SHAPE data are
access-controlled (Laboratory for Clinical Affective Neuroscience, Stony Brook
University); DEAP is available from its authors under the DEAP licence. Only
aggregate, de-identified results are stored in `outputs/aggregate/`.
