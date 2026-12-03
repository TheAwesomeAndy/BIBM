# On the Edge of Stability: Spiking Reservoir State-Space Encoding of Affective EEG

Andrew A. Lane, Wendy Tang (Department of Electrical and Computer Engineering, Stony Brook University) and Brady D. Nelson (Department of Psychology, Stony Brook University).

**Accepted** at the 2026 IEEE International Conference on Bioinformatics and Biomedicine (BIBM), Doctoral Forum, paper S60204. This repository holds the analysis code, aggregate results and accepted manuscript.

**At a glance.** On the SHAPE cohort (211 subjects, three affective conditions, 34 channels, subject-grouped CV), a trained EEGNet reaches balanced accuracy 0.731 [0.701, 0.763] and an ERP-window representation 0.629 [0.597, 0.660]. The fixed spiking reservoir used here is a *scoring-analysis reference, not a proposed method* (0.487 [0.447, 0.523]; interval overlaps band power). The main result is methodological: at 30% electrode dropout, switching from zero-fill to train-mean fill raises ERP-window BA by +0.042 [+0.011, +0.074] and halves the measured ERP-window lead over the reservoir (+0.049 vs +0.092 to +0.107 under in-distribution fills). The same fill-rule effect appears on DEAP (band power at 30% dropout: 0.540 zero-fill vs 0.621 mean fill; clean 0.639).

## What the paper asks and finds

Channel-dropout robustness is often reported for EEG representations as if it described the representation alone. The paper tests whether such rankings are stable under reasonable changes to the scoring protocol. It compares four affective-ERP representations on the SHAPE cohort (211 subjects, three affective conditions, 34 channels): band power, ERP-window amplitudes, a fixed leaky integrate-and-fire reservoir summarized by a six-bin spike-count code with train-only PCA, and a trained EEGNet. Validation is subject-grouped, and every interval is a subject-level bootstrap. Electrode removal, noise and jitter are applied identically to every encoder.

The main result is methodological. Two scoring conventions change the conclusions:

- **Zero-fill depends on the coordinate origin** (Proposition 1). At 30% dropout, replacing zero-fill with train-mean fill raises ERP-window BA by +0.042 [+0.011, +0.074] and band power by +0.055 [+0.024, +0.087], and leaves the near-centered reservoir unchanged (−0.000 [−0.022, +0.022]). Zero-fill halves the measured ERP-window lead over the reservoir: +0.049 [+0.003, +0.095] against +0.092 to +0.107 under the three in-distribution fills. On DEAP, band power at 30% dropout scores 0.540 under zero-fill and 0.621 under mean fill, against a clean 0.639.
- **Raw retention has a chance floor** (Proposition 2). For the reservoir (clean BA 0.487) raw retention cannot fall below 0.69 unless its perturbed score falls below chance, so raw-retention rankings favor near-chance models.

Clean accuracy, subject-level 95% CIs (Table I):

| Representation | BA [95% CI] |
|---|---|
| EEGNet (trained) | 0.731 [0.701, 0.763] |
| ERP-window (102 features) | 0.629 [0.597, 0.660] |
| Band power (170 features) | 0.494 [0.460, 0.528] |
| Reservoir, BSC6 + PCA (2176 features) | 0.487 [0.447, 0.523] |

The reservoir is a reference for the scoring analysis, not a proposed method. Its point estimate is the lowest, and its interval overlaps band power's. Removing its recurrence costs 0.049 BA [−0.098, −0.002]. The paper reads its "edge of stability" as a rate-associated crossover of a damage-spreading statistic (ρ* ≈ 0.82), not as a measured transition between ordered and chaotic dynamics.

![Fig. 3: paired change in BA relative to zero-fill versus the share of electrodes dropped](docs/img/fig3_fill_rule.png)

*Fig. 3 of the accepted paper (© 2026 IEEE, reproduced from the author's accepted version). Paired subject-level change in BA relative to zero-fill, with 95% CIs. (a) train-mean fill, (b) kNN fill.*

## Limitations

- One trial-averaged cohort, one reservoir weight draw, and an electrode mask per seed and fold. The intervals measure subject sampling only.
- The reservoir's analysis window lies mostly before stimulus onset (about −160 to +73 ms). No benefit of six time bins over one was detected.
- **Post-acceptance extension, not part of the paper.** X01-2026-11 asked whether the reservoir's accuracy depends on the per-epoch z-scoring of its input. Under the paper's scaling it reproduces 0.487. Scaled by the pre-stimulus SD it scores 0.294 [0.261, 0.325], inside its permutation null. The 34 pre-stimulus channel means alone score 0.542 [0.507, 0.577] under the paper's scaling. X01 tested clean accuracy only, was run once, and its interpretation is the authors' to make. Details: `docs/EXPERIMENT_REGISTRY.md`.

## Where the evidence lives

| Claim | Output | Script |
|---|---|---|
| Table I, controls, centeredness | `outputs/aggregate/e5_controls.json` | `analysis/experiment_controls.py` |
| Fill rules, Table II, Fig. 3 | `outputs/aggregate/e2_trainonly_pca_fills.json` | `analysis/experiment_camera_ready.py e2` |
| Spectral-radius sweep, Fig. 1 | `outputs/aggregate/e1_rho_sweep.json` | `analysis/experiment_camera_ready.py e1` |
| Signal-level perturbations, Table III | `outputs/aggregate/e4_signal_perturbations.json`, `e3_eegnet_signal.json` | `analysis/experiment_signal_perturbations.py`, `experiment_eegnet_signal.py` |
| DEAP check, Fig. 4(a) | `outputs/aggregate/deap_replication_v2.json` | `analysis/deap_replication.py` |

The full map from each paper element to its script and output is `analysis/README.md`. The shared reservoir, encoder and readout code is `analysis/core.py`.

## Checking the repository

```sh
pip install "numpy==2.4.6" "scikit-learn==1.9.1" "scipy==1.18.1" "pytest>=8"
make check
```

`make check` verifies the checksums of the accepted outputs, manuscript and figures, and runs the test suite. The tests run on synthetic signals. They check that the code and every table cell are unchanged. They do not reproduce any result on EEG, which needs the restricted data (`docs/REPRODUCIBILITY.md`).

To build the paper, build into a scratch directory, because the committed PDFs are the frozen accepted versions:

```sh
cd manuscript && latexmk -pdf -interaction=nonstopmode -outdir="$(mktemp -d)" main_bibm2026.tex
```

## Data availability

Raw EEG and subject-level derivatives are not in this repository. SHAPE was collected by the Laboratory for Clinical Affective Neuroscience at Stony Brook University and is available on request from that laboratory. DEAP is available from its authors under the DEAP end-user licence.

## Citation

A. Lane, W. Tang, and B. Nelson, "On the Edge of Stability: Spiking Reservoir State-Space Encoding of Affective EEG," 2026 IEEE International Conference on Bioinformatics and Biomedicine (BIBM), Dallas, TX, 2026.

Machine-readable form: `CITATION.cff`.

## Licence

The code in this repository is released under the MIT licence (`LICENSE`). The manuscript, its PDFs and its figures are not covered. The SHAPE and DEAP data are not included and remain under their own access terms.

**IEEE copyright notice** for the manuscript (`manuscript/main_bibm2026.tex`, `manuscript/main_bibm2026.pdf`) and its figures (`manuscript/figures/imported/`, `docs/img/`):

> © 2026 IEEE. Personal use of this material is permitted. Permission from IEEE must be obtained for all other uses, in any current or future media, including reprinting/republishing this material for advertising or promotional purposes, creating new collective works, for resale or redistribution to servers or lists, or reuse of any copyrighted component of this work in other works.

This is the author's accepted manuscript. The final published version will be available from IEEE Xplore (DOI to be added on publication).

## Research context

The reservoir studied here is the temporal encoding stage of ARSPI-Net, a staged neuromorphic framework for EEG/ERP analysis (Lane, Tang and Nelson, IEEE LISAT 2023 and 2024). This paper examines that stage on its own. The rest of ARSPI-Net (graph topology, structure-function coupling, closed-loop control) is outside its scope.

| Repository | Role |
|---|---|
| [`TheAwesomeAndy/dissoAdventureExperiments`](https://github.com/TheAwesomeAndy/dissoAdventureExperiments) | Companion experiment code and confirmatory record for the Ph.D. manuscript. The reservoir code here replicates its `ch5_4class` feature extraction (`docs/CODE_AUDIT.md`, A1). |
| [`TheAwesomeAndy/dissoAdventuresv2`](https://github.com/TheAwesomeAndy/dissoAdventuresv2) | Later validation; this is the current scientific position on the measurement chain. |
| [`TheAwesomeAndy/theBIBMsequel`](https://github.com/TheAwesomeAndy/theBIBMsequel) | journal extension of this paper |

None of these is needed to run anything here.

## Repository layout

| Path | What it is |
|---|---|
| `manuscript/` | the accepted paper (`main_bibm2026.tex` and PDF), figures, build guide |
| `analysis/` | every script behind a number, table or figure in the paper |
| `outputs/aggregate/` | aggregate, de-identified results of the accepted paper (frozen) |
| `experiments/`, `outputs/extensions/` | post-acceptance extensions, **not part of the accepted paper** |
| `tests/`, `pyproject.toml`, `Makefile`, `.github/` | test suite, pinned dependencies, CI |
| `docs/` | baseline definition and rules, research map, experiment registry, reproducibility, code audit |

## Maintainer

Repository maintained by Andrew A. Lane. The accepted baseline, the rules for working on it, and how to check it are in `docs/BASELINE.md`.
