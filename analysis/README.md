# Paper analysis code (BIBM 2026 Doctoral Forum, paper S60204)

This folder holds the code that produces every number, table, and figure in
`manuscript/main_bibm2026.tex`. It is separate from the research harness
(`scripts/`, `papercheck/`, `harness/`, `tools/`, `makefiles/`, `playbooks/`,
`.claude/`), which is synced from the audit repository (see the top-level README).

All scripts read restricted data **locally** and write only aggregate,
de-identified JSON to `outputs/aggregate/` (or a figure PDF). Nothing
subject-level is ever written to the repository. One script writes a
subject-level file outside it: `regen_reservoir_embedding.py` saves the pooled
embedding as `.npy` at `ARSPI_RESERVOIR_NPY` (default under the system temp
directory, see `docs/REPRODUCIBILITY.md`, Data).

## Data

| Input | Where it comes from | Environment variable |
|---|---|---|
| SHAPE feature pickle (`shape_features_211.pkl`: `X_ds`, `y`, `subjects`) | restricted; held outside this repository | `ARSPI_SHAPE_FEATURES` (fallbacks differ by script: a sibling `operational-distinctness-paper/data/` directory or a fixed absolute path. Always set the variable, `docs/REPRODUCIBILITY.md`) |
| DEAP `data_preprocessed_python` (`s01.dat`…`s32.dat`) | DEAP authors, under the DEAP end-user licence | `DEAP_DIR` (default `/home/user/data_local/deap`) |

The pickle's `conv_feats` field is **not used** by E1 to E5: it cannot be
reproduced from `X_ds` with the documented band-power estimator (see
`docs/CODE_AUDIT.md`), so band power is recomputed from the analysed signal.
The exception is the pooled-PCA sensitivity script
`reanalysis_subject_bootstrap.py` (`build_blocks`), whose band-power block
still reads `conv_feats`. The paper quotes only its reservoir value.

## Common protocol

StratifiedGroupKFold (5 folds) × seeds 42–46 with subjects as groups;
train-only standardization; balanced L2 logistic readout; out-of-fold class
probabilities averaged per observation over the five partitions; 95% CIs from a
subject-level bootstrap (211 subjects resampled with replacement, each keeping
its three condition observations; 4000 resamples); encoder or fill contrasts as
paired differences under the same resampling. The reservoir PCA basis is fitted
on the training subjects of each fold unless a script says otherwise.

## Map: paper element → script → output

| Paper element | Script | Output |
|---|---|---|
| Fig. 1 (reservoir dynamics; accuracy vs ρ; damage-spreading order parameter and its rate-associated crossover ρ*) | `make_fig_reservoir_dynamics.py` (needs `e1_rho_sweep.json`) | `manuscript/figures/imported/fig_reservoir_dyn.pdf` |
| Spectral-radius sweep (ρ = 0…1.5, ρ = 0 ablation, damage spreading) | `experiment_camera_ready.py e1` | `e1_rho_sweep.json` |
| Fig. 2 (grand-average affective ERP) | `make_fig_erp.py` | `manuscript/figures/imported/fig_erp.pdf` |
| Table I (clean BA [CI], macro-F1, macro OvR AUC); permutation null; PCA component count; BSC₁ vs BSC₆; encoder centeredness | `experiment_controls.py` | `e5_controls.json` |
| Table II, Fig. 3 (feature-coordinate fill experiment, train-only PCA; Fig. 3 plots the paired fill-minus-zero contrasts at every dropout level, `fill_minus_zero`) | `experiment_camera_ready.py e2`; figure: `make_fig_subject_level.py` (also reads `e5_controls.json` for the centeredness legend) | `e2_trainonly_pca_fills.json`; `fig_impute_subj.pdf` |
| Table III (signal level: electrode removal 10/30/50%, 5 dB noise, ±50 ms jitter; all encoders; EEGNet paired augmented-minus-unaugmented and clean-minus-condition contrasts) | `experiment_signal_perturbations.py` (band-power, ERP-window, reservoir), `experiment_eegnet_signal.py` (EEGNet ± augmentation) | `e4_signal_perturbations.json`, `e3_eegnet_signal.json` |
| Fig. 4 (DEAP fill-rule check; EEGNet training effect) | `deap_replication.py`; figure: `make_fig_deap_aug.py` | `deap_replication_v2.json`; `fig_deap_aug.pdf` |
| Transductive (pooled-PCA) sensitivity | `regen_reservoir_embedding.py` → `reanalysis_subject_bootstrap.py` | `subject_bootstrap_reanalysis.json` |
| Shared scientific core (constants, weight draw, LIF update, BSC6, ERP-window encoder, readout); extracted after acceptance with bitwise-equal outputs, see `docs/BASELINE.md` | `core.py` | — |
| Shared helpers (band power, ERP windows, fills, subject bootstrap) | `experiment2_rawsignal.py`, `reanalysis_subject_bootstrap.py` | — |
| Shared signal-level perturbations (identical draws for every encoder) | `perturbations.py` | — |

## Run order

```sh
python analysis/experiment_camera_ready.py e1        # ~30 min on 4 cores
python analysis/experiment_camera_ready.py e2        # ~20 min
python analysis/experiment_signal_perturbations.py   # ~30 min
python analysis/experiment_eegnet_signal.py          # ~75 min (CPU, PyTorch)
python analysis/experiment_controls.py               # ~20 min
python analysis/deap_replication.py                  # ~10 min (needs DEAP_DIR)
python analysis/make_fig_reservoir_dynamics.py
python analysis/make_fig_erp.py
python analysis/make_fig_subject_level.py            # after E2 and E5
python analysis/make_fig_deap_aug.py                 # after E3 and the DEAP run
python analysis/export_paper_values.py               # paper-values CSV for the table gate
```

The pooled-PCA sensitivity check (S1) runs separately:
`regen_reservoir_embedding.py` (writes the subject-level `.npy` outside the
repository), then `reanalysis_subject_bootstrap.py`. Two figure helpers need no
restricted data, `splice_fig_reservoir_dyn_panel_d.py` and
`upsample_fig_erp_raster.py`, but **both rewrite a frozen figure in place**
(`manuscript/figures/imported/fig_reservoir_dyn.pdf`, `fig_erp.pdf`) and have no
output override. Do not run them in this working tree
(`docs/EXPERIMENT_REGISTRY.md`, Figures).

Then build the paper into a scratch directory (`manuscript/BUILD.md`) and run
`make test`. The harness value gate fails on Table II by design
(`docs/HARNESS_OVERRIDES.md`, item 2).

## Superseded outputs

`outputs/aggregate/controls_*.json`, `eegnet.json`, `eegnet_aug.json`, and
`deap_replication.json` were produced before the camera-ready by scripts that
were never committed. They are kept for provenance only; no number in the
camera-ready manuscript depends on them. `experiment2_rawsignal.json` (the
pre-camera-ready signal-level table) is superseded by `e4_signal_perturbations.json`, which embeds
training and test reservoir codes with the same PCA transform (see `docs/CODE_AUDIT.md`, A10).
