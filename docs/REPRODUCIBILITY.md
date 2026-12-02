# Reproducibility

What is known to run, in which environment, and what is not yet verified. This
file separates recorded facts from gaps on purpose.

## Environment

### Recorded for the accepted results

From `docs/CODE_AUDIT.md`, section 3 (2026-10-01):

| Package | Version | Source of the record |
|---|---|---|
| numpy | 2.4.6 | audit |
| scikit-learn | 1.9.1 | audit |
| Python | not recorded | |
| scipy | not recorded. 1.18.1 is pinned because the test suite was verified with it on 2026-11-21 | this modernization |
| torch (E3) | not recorded | |
| matplotlib, pymupdf, Pillow (figures) | not recorded | |

The author does not have the unrecorded versions. They cannot be recovered
from this repository.

### Constraints visible in the code

- numpy 2.0 or later: `experiment2_rawsignal.bandpower_all` calls `np.trapezoid`.
- scikit-learn with `StratifiedGroupKFold` (1.0 or later).
- E3 ran on CPU with two torch threads; the audit reports identical reruns
  under that setting.

### Installing

```sh
pip install "numpy==2.4.6" "scikit-learn==1.9.1" "scipy==1.18.1" "pytest>=8"
```

`pyproject.toml` holds the same pins, plus optional extras `eegnet` and
`figures` whose camera-ready versions are unknown and therefore carry lower
bounds only. Treat any environment other than the pinned one as unverified:
PCA with the randomized solver, the logistic solver, and torch training can
all shift low-order digits between library versions.

Verified 2026-11-21: with Python 3.13.18 and the three pins above, all 91
tests pass (85 without torch, with the 6 EEGNet code tests skipped). torch
2.15.0 was used for those 6; the camera-ready torch version is not recorded. The pinned reservoir hash in `tests/golden/` was also reproduced
under numpy 2.5.3, so the spike code did not depend on that numpy difference.

Counts have grown since: X01 added 10 tests (2026-11-22) and
the 2026-12-02 audit added 13 (`docs/FINAL_ENGINEERING_AUDIT.md`). At 76916b1, a fresh
clone without torch gave 95 passed and 1 module skipped (the 6 EEGNet code
tests) in 190 s on 4 cores. The CI run on GitHub for 76916b1 gave 101 passed
with torch 2.15.0+cpu (`docs/FINAL_ENGINEERING_AUDIT.md`). CI installs the
newest CPU torch, not a pinned version.

## Data

Nothing restricted is in the repository, by rule (`CLAUDE.md`, Data isolation).

| Input | Contents | How scripts find it |
|---|---|---|
| SHAPE feature pickle | `X_ds` (N, 256, 34), `y`, `subjects`; also `conv_feats` and a zeroed `lsm_bsc6_pca` | environment variable `ARSPI_SHAPE_FEATURES` |
| DEAP `data_preprocessed_python` | `s01.dat` to `s32.dat` | environment variable `DEAP_DIR` |
| Regenerated pooled-PCA embedding | subject-level `.npy`, written by `regen_reservoir_embedding.py` | environment variable `ARSPI_RESERVOIR_NPY` |
| Raw SHAPE epochs (X01 extension only) | `.txt` epoch files | environment variable `SHAPE_RAW_DIR` (no fallback). Also required: `X01_RAW_FILE_REGEX` (file-name pattern, group 1 subject ID, group 2 condition) and `X01_EXCLUDED_SUBJECTS` (comma-separated). Both values are restricted-data details held outside the repository |

Output overrides, none of which needs restricted data: `FIG_OUT` (every
`make_fig_*.py`, default is the frozen figure in `manuscript/figures/imported/`),
`FIG_SUBJ_JSON` (`make_fig_subject_level.py` input), `E3_OUT`
(`experiment_eegnet_signal.py` output directory, default `outputs/aggregate/`),
`E3_JSON` (`make_fig_deap_aug.py` input). Set `FIG_OUT` and `E3_OUT` to a
scratch path unless the goal is a deliberate regeneration.

**Always set the environment variables explicitly.** The fallbacks differ by
script: `reanalysis_subject_bootstrap._resolve_pickle` searches for a sibling
`operational-distinctness-paper/data/` directory, while
`regen_reservoir_embedding.py` and `experiment2_rawsignal.py` use a fixed
default path, and the `.npy` default is under the system temp directory. Point
`ARSPI_RESERVOIR_NPY` at the local restricted-data directory named in
`CLAUDE.md`, not at a shared temp location.

Access: SHAPE is access-controlled (Laboratory for Clinical Affective
Neuroscience, Stony Brook University). DEAP is available from its authors
under the DEAP licence.

## Procedures

### A. Check that the accepted artifacts are intact (no data needed)

```sh
make check
```

This runs both checksum manifests, the author wording gate, and the test
suite (about three minutes on 4 cores. `make test-fast` skips the baseline
comparison and takes about one minute). Verified on 2026-11-21: passes
(91 tests). Verified on 2026-12-02 at 76916b1: passes (95 tests, EEGNet code
module skipped without torch). The tests include every
cell of Tables I to III against the aggregate JSON.

### B. Check the manuscript against the aggregate outputs (no data needed)

```sh
python3 scripts/check_table_manifest.py harness/table_manifest.yaml
```

**Fails** for Table II, for a known reason unrelated to the numbers. See
`docs/HARNESS_OVERRIDES.md`, item 2. `tests/test_manuscript_tables.py` checks
the same cells, and more, against the accepted layout.

### C. Build the paper (needs a LaTeX installation)

```sh
cd manuscript && latexmk -pdf -interaction=nonstopmode -outdir="$(mktemp -d)" main_bibm2026.tex
```

Acceptance checks are listed in `CLAUDE.md`, Build validation. Not verified in
the session that wrote this file: no LaTeX installation was available.
Verified 2026-12-02 in a scratch clone of 76916b1 (TeX Live 2023, pdfTeX
1.40.25): 7 pages, body ends on page 6, 0 overfull boxes, 0 undefined
references or citations, and the extracted text equals that of the committed
`main_bibm2026.pdf`.

### D. Reproduce the numerical anchor (needs SHAPE)

```sh
export ARSPI_SHAPE_FEATURES=<path to the pickle>
export ARSPI_RESERVOIR_NPY=<path in the local restricted-data directory>
python3 analysis/regen_reservoir_embedding.py
```

Expected: `regenerated reservoir clean BA = 0.4626` and `MATCH`. The script's
own tolerance is 0.02 around 0.463; the audit reproduced 0.4626 exactly with
the recorded versions.

### E. Reproduce the accepted experiments (needs SHAPE and DEAP)

Follow the run order in `analysis/README.md`. **Do not run it inside this
working tree unless the goal is a deliberate reproduction**: every script
overwrites its file in `outputs/aggregate/`. To reproduce safely:

1. Work in a separate clone or worktree.
2. Run the scripts.
3. Compare the new JSON with the committed JSON value by value.
4. Report differences. Do not commit regenerated outputs over the accepted ones.

Cross-script consistency checks that should hold after a faithful rerun are in
`docs/CODE_AUDIT.md`, section 3, and memory entry #29.

## Verification status

| Claim | Status | By whom |
|---|---|---|
| Accepted artifacts match their checksums | verified 2026-11-21 | this modernization, Phase 2 |
| Three reservoir implementations and three weight initializers are bitwise equal | verified 2026-11-21, synthetic signals only | this modernization, Phase 3 |
| All cells of Tables I to III match the aggregate JSON | verified 2026-11-21 | this modernization, Phase 3 |
| Refactored `analysis/` equals the baseline commit bitwise on 141 outputs | verified 2026-11-21, synthetic signals only | this modernization, Phase 4 |
| A fresh clone of the pushed branch passes `make check` (67 tests) | verified 2026-11-21 | this modernization, Phase 5 |
| The same checks pass on a GitHub-hosted runner (workflow `tests`, run 1, commit `45bfddc`) | verified 2026-11-21. A second machine reproduced the pinned reservoir hash and the baseline comparison | this modernization, Phase 5 |
| Refactored `analysis/` reproduces the accepted numbers on SHAPE | **historical, partial** (2026-11-22, memory entry #54): `regen_reservoir_embedding.py` printed 0.4626 and `MATCH`, and X01 condition A reproduced the E5 reservoir and ERP-window values through `core`. E1, E2, E4, E5 drivers, EEGNet and DEAP not re-run since the refactor. Not re-verified by any later session | memory journal |
| Anchor 0.4626 reproduces | historical, 2026-10-01 | camera-ready audit |
| E2, E3 (EEGNet) reruns identical to first runs | historical, 2026-10-01 | camera-ready audit |
| DEAP: ten values reproduce the original July run to 4.8e-05 | historical, 2026-10-01; the comparison of the two committed files re-verified 2026-11-21 | camera-ready audit; this modernization |
| Every EEGNet and DEAP number in the manuscript matches the committed outputs | verified 2026-11-21 | this modernization |
| Paper builds, body ends on page 6 | verified 2026-12-02 (procedure C) | `docs/FINAL_ENGINEERING_AUDIT.md` |
| Results reproduce on library versions other than the recorded ones | **unverified** | |
| Any experiment re-run since acceptance | All accepted experiments, including EEGNet and DEAP, were run for the camera-ready (`docs/EXPERIMENT_REGISTRY.md`, Run record). Since acceptance, historical: the S1 anchor step (`regen_reservoir_embedding.py`) and the extension X01-2026-11 were run on SHAPE on 2026-11-22 (memory entries #53 to #55). No accepted experiment driver has been re-run | |
| Reproduction by anyone outside the author's environment | **none recorded** | |

## Known limits

- Real-data reproduction cannot be done in a cloud session unless the
  restricted data is made reachable from that session by the author.
- Equivalence of the reservoir implementations is shown on synthetic signals.
  On the SHAPE data only the anchor and the X01 condition-A values are
  recorded (historical, memory entry #54). The two unmerged reservoir loops
  were not compared there.
- The EEGNet code tests need torch, which is an optional extra. Without it
  they are skipped and reported as skipped; the EEGNet output tests still run.
- Output JSON files carry a protocol string but no commit, version, or
  timestamp. Their provenance is the git history and `docs/CODE_AUDIT.md`.
