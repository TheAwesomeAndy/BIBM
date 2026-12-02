# Accepted baseline (BIBM 2026, paper S60204)

This file defines what "the accepted baseline" means in this repository and how
to prove it has not moved.

## Status

- Paper: A. Lane, W. Tang, and B. Nelson, "On the Edge of Stability: Spiking
  Reservoir State-Space Encoding of Affective EEG," 2026 IEEE International
  Conference on Bioinformatics and Biomedicine (BIBM), Dallas, TX, 2026.
- Accepted (Doctoral Forum, S60204). The camera-ready version has been submitted.
- Baseline commit: `1667277e43b51e3cc2b88d2ef99ef265c8441dbc` (merge of PR #41).
- Lineage: the paper isolates the temporal encoding stage of ARSPI-Net (LISAT
  2023 and 2024 papers, cited in the manuscript as `lane2023arspi` and
  `lane2024arspi`). Lineage is provenance. It does not widen the scope (Rules,
  below).

The tag `bibm2026-camera-ready` marks the baseline commit. It was created
locally on 2026-11-21 with the author's approval. Check `git ls-remote --tags
origin` before relying on it: at the time of writing it had not been pushed.

## What is frozen

| Class | Files | Rule |
|---|---|---|
| Accepted results | `outputs/aggregate/*` | Never edited, never regenerated in place |
| Accepted manuscript | `manuscript/main_bibm2026.tex` and `manuscript/main_bibm2026.pdf` | Not revised. The verification tools check it; they are not a reason to rewrite it |
| Accepted figures | the four files named in Rules, Figures (below) | Not regenerated |
| Accepted implementation | `analysis/*.py` at the baseline commit | Changed only by an approved, behavior-preserving refactor with equivalence tests. One such refactor has landed (see below) |

## Checksums

Two SHA-256 manifests were written at the baseline commit:

- `docs/baseline/results.sha256`: aggregate outputs, manuscript source and
  PDFs, cover note, and the four manuscript figures. **These must always
  verify.** A failure means an accepted artifact changed.
- `docs/baseline/implementation.sha256`: every `analysis/*.py` file as of the
  last approved change. It stops verifying on any edit to `analysis/`. After an
  approved refactor, the equivalence evidence is recorded, and the file is
  regenerated in the same commit, with the change recorded in this file.

### Refactor of 2026-11-21 (approved, behavior-preserving)

`analysis/core.py` was extracted and four scripts now import it
(`docs/ARCHITECTURE.md`). The implementation manifest was regenerated.

The reference for "what the accepted code computes" is the baseline commit
itself, not the manifest. `tests/test_refactor_equivalence.py` checks out
`analysis/` from that commit, runs it and the working tree on the same
synthetic input, and requires bitwise-equal results. Result on 2026-11-21:
141 of 141 outputs equal.

Limit: the comparison uses synthetic signals. Equivalence on the restricted
EEG data was not shown on 2026-11-21, because that data was not reachable.
Historical, 2026-11-22 (not re-run since): with the data
reachable, `regen_reservoir_embedding.py` printed the 0.4626 anchor and
`MATCH` on the refactored code, and X01 reproduced the E5 reservoir and
ERP-window values through `core`. The E1, E2, E4 and E5 drivers have not been
re-run on the refactored code. Five kinds
of script were not edited by the refactor: `experiment_eegnet_signal.py`,
`deap_replication.py`, the figure scripts, `experiment_controls.py`, and
`experiment_signal_perturbations.py`. The EEGNet and DEAP scripts are
byte-identical to the versions that produced the accepted results, and now
have their own characterization tests. The last two reach the
shared code only through functions the comparison covers.

Verify from the repository root:

```sh
sha256sum -c --quiet docs/baseline/results.sha256
sha256sum -c --quiet docs/baseline/implementation.sha256
```

### Recorded baseline change of 2026-12-02 (author decision)

`manuscript/cover_note.md`, the camera-ready response to the reviews, was removed
from the public repository because it paraphrased the peer reviews. Its line was
removed from `docs/baseline/results.sha256`. Every other entry is unchanged. The
file remains in git history at `1667277`.

The same day, the submission's CV and cover letter were removed for the same
reason (personal material, not part of the paper): `cv_appendix_template.tex`
and `.pdf`, `cover_bibm2026.tex` and `.pdf`, and the combined
`main_bibm2026_with_cv.tex` and `.pdf`. The combined PDF's line was removed from
`docs/baseline/results.sha256`. The paper itself, `main_bibm2026.tex` and
`main_bibm2026.pdf`, is unchanged.

## Numerical anchors

The anchors that tie the code to the accepted numbers are in
`docs/CODE_AUDIT.md`, section 3. The primary one is the pooled-PCA reservoir
clean balanced accuracy, per-fold mean 0.4626, printed by
`analysis/regen_reservoir_embedding.py`. Reproducing any anchor needs the
restricted data (see `docs/REPRODUCIBILITY.md`).

## Rules for work after the baseline

1. New experiments do not write into `outputs/aggregate/`. They follow the
   extension convention in `docs/EXPERIMENT_REGISTRY.md`.
2. A newer result never replaces an accepted one. If a later run disagrees with
   the paper, record both and keep the question open.
3. Methods developed for the journal extension stay out of the scripts that
   produced the accepted numbers.
4. Known open items inherited from the camera-ready (for example the
   corrected-window rerun, `docs/CODE_AUDIT.md` A18, and the pre-threshold
   membrane histogram) are extension work, not baseline fixes.

## Rules

**Scope.** One idea: a fixed LIF reservoir with BSC6 spike-bin encoding as a
perturbation-characterized temporal measurement operator for affective EEG/ERP
observations. Out of scope: the full ARSPI-Net framework, graph topology,
structure-function coupling, closed-loop control, clinical or diagnostic claims,
and hardware energy or latency. Clinical labels, if mentioned, are task
variables only.

**Validation protocol.** `StratifiedGroupKFold`, 5 folds, seeds 42 to 46,
subject IDs as groups, train-only standardization, balanced L2 logistic
readout. ROC-AUC is macro one-vs-rest from pooled out-of-fold probabilities.
Leave-one-subject-out, other seeds, classifiers or scalers are separate
experiments that need the author's approval.

**PCA statement.** The reservoir's PCA basis is fitted, without labels, on the
training subjects of each fold in every main analysis. The pooled basis
(transductive with respect to subject inclusion) is a sensitivity check only:

| Representation | BA (subject level, partitions pooled) |
|---|---:|
| Train-only PCA per fold | 0.487 [0.447, 0.523] |
| Pooled (transductive) PCA, sensitivity check | 0.485 [0.447, 0.521] |

The sensitivity check did not show evidence of optimistic inflation from the
transductive basis under the tested subject-grouped protocol. It does not prove
the absence of leakage. The earlier per-fold means (pooled 0.4626, fold-local
0.4652) are rows of `outputs/aggregate/phaseB_reproduction_summary.csv`.

**Data isolation.** Raw data and restricted derivatives live outside the
repository. Never commit pickles, arrays (`.npy`, `.npz`, `.mat`), raw EEG,
clinical or subject-level files, private links, credentials, local
restricted-data paths, or identifiers. Only aggregate, de-identified summaries
are committed: accepted results in `outputs/aggregate/` (frozen), new ones under
`outputs/extensions/<ID>/`.

**Figures.** The paper uses four figures, each made by a committed script:
`fig_reservoir_dyn.pdf` (Fig. 1, `analysis/make_fig_reservoir_dynamics.py`),
`fig_erp.pdf` (Fig. 2, `analysis/make_fig_erp.py`), `fig_impute_subj.pdf`
(Fig. 3, `analysis/make_fig_subject_level.py`) and `fig_deap_aug.pdf` (Fig. 4,
`analysis/make_fig_deap_aug.py`), all in `manuscript/figures/imported/`. Other
files there are earlier assets kept for provenance and are not used by the
paper. Figures are grayscale-legible and do not depend on color alone.

**Build checks.** Build into a scratch directory (`manuscript/BUILD.md`). The
body, through Data Availability, ends on page 6, with zero undefined references
or citations, no missing figures and zero overfull boxes.
