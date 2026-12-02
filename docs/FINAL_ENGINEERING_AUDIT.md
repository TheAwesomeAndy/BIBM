# Final engineering audit (2026-12-02)

This file is an engineering, provenance, reproducibility and agent-readiness audit of the repository at commit `76916b1`, written by an AI coding agent working for the author. It is not `docs/CODE_AUDIT.md`. That file is the camera-ready code audit of 2026-10-01, which checked the analysis code against the paper before submission. This audit checks the repository as a whole after acceptance: the modernization pass of 2026-11-21, the extension X01-2026-11, the harness, the docs and the agent layer. It re-analyses nothing and changes no method, number, output, figure or manuscript file.

**Corrections (2026-12-02, after a second review).** A later review by separate reviewer agents found errors in this audit. They are corrected below, and the main ones are:

- R5, R7 and R8 were marked PASS. They are PARTIAL. No behavioural test enforces that perturbations touch test rows only, and E4's and E5's inline train-only PCA is untested. The abstract, Sec. V-C and the pooled-PCA sentence are not tied to the manuscript text by any test. Nothing enforces the extension convention beyond X01. R5 also wrongly placed cross-validation code in `core.py`.
- Section 5 stated an interpretation of X01 more firmly than the evidence and journal entry #53 allow. It is now stated as observations only.
- The PR #44 edit to `analysis/README.md` described the two figure helpers as safe to run. Both rewrite frozen figures in place. Fixed in `analysis/README.md`.
- P5 proposed a `.gitignore` pattern that `*SHAPE*` already covers.
- Section 12's readiness judgment did not hold: three CLAUDE.md instructions, under the precedence in AGENTS.md, led to prohibited actions. Fixed in CLAUDE.md and AGENTS.md.

Passages that described data-access arrangements or pending correspondence have been removed from this file.

Evidence labels, as defined in `docs/AGENT_HANDOFF.md`:

- **verified**: observed in this session, with the command named.
- **historical**: recorded earlier in the repository, its journal or its CI, and not re-run here.
- **new**: produced by this audit.
- **open**: not known.

Where a check was run, the result says which kind it is: numerical reproduction of a committed result, a run on synthetic data, a structural or code-reading check, or a check not run.

## 1. Executive assessment

The repository is in better shape than most research code. Its claims mostly hold when tested. The accepted outputs, manuscript, figures and implementation verify against their SHA-256 manifests. No file under `outputs/aggregate/` or `manuscript/` has changed since the baseline commit `1667277`. `make check` passes from a fresh clone. The manuscript builds from source to a PDF whose text equals the committed PDF. The paper-value export regenerates `paper_values.csv` and the table manifest byte for byte. The harness matches its upstream commit except for the documented differences. Every Table I to III cell, and now every in-text number in Sec. III-B, III-E, V-A and V-B, is tied to the aggregate JSON by a test.

The weak points are provenance and governance, not computation. Five items stay open and are the author's to settle. Whether the committed manuscript matches the uploaded camera-ready is for the author to confirm (section 10, Q1). A subject index sits in a public repository pending a data-agreement answer (Q2). The baseline tag does not exist on the remote (Q3). There is no licence (Q4). The authoritative scripts carry fallback paths to local restricted files (Q5). There is also one scientific concern that the repository already records but does not resolve: the extension X01 shows that the reservoir's above-chance accuracy depends on an input scaling computed from post-stimulus samples, while its analysis window is mostly pre-stimulus (section 5).

The documentation had drifted in about a dozen places since 2026-11-21: wrong permission statement, stale test counts and run times, "unverified" rows superseded by the journal, an extension convention described as unused after it was used. These were low-risk and are fixed in the working tree (section 8). One defect in the frozen code is a real hazard for agents: `analysis/make_fig_subject_level.py` rewrites a frozen figure when imported. It did so during this audit. The file was restored at once and the manifests verify (section 8, D4).

## 2. Baseline statement

| Item | Value | How established |
|---|---|---|
| Audited commit | `76916b1` (merge of PR #43), 107 commits reachable from `main` | verified: `git rev-list --count origin/main` after `git fetch --unshallow` (the session clone was shallow at 90) |
| Accepted baseline | `1667277` (merge of PR #41, 2026-10-26) | verified: `docs/BASELINE.md`, `git show 1667277` |
| Modernization pass | `95aad72`, `084fee4`, `d32f7c6`, `45bfddc`, `eb5ed32`, `292c9b8` (2026-11-21), merged as PR #42 | verified: `git show --stat` on each |
| Extension | `7532153` (code), `f08a6ee` (result), `38ab0d1` (second run), `d922242` (journal #56), merged as PR #43 | verified: same |
| Remote | 31 heads (30 branches plus `main`), 0 tags | verified: `git ls-remote --heads --tags origin` |
| Repository visibility | public, no licence detected by GitHub | verified: `gh api repos/TheAwesomeAndy/BIBM` |
| Authorship | 41 commits by "Claude", 66 by the author account | verified: `git log --format=%an \| sort \| uniq -c`. The modernization and X01 commits carry the "Claude" author field, so for them the author field does not understate AI authorship. For earlier `claude/*` branches merged by PR, the merge commits carry the author account |

## 3. Requirements matrix

Status scale: PASS, PARTIAL, FAIL, NOT VERIFIED, NOT APPLICABLE. Every status rests on a command run in this session unless the evidence column says historical.

| ID | Convention | Status | Evidence (this session unless marked) | Remaining gap |
|---|---|---|---|---|
| R1 | Accepted outputs never edited or regenerated in place, `results.sha256` verifies | PASS | `sha256sum -c docs/baseline/results.sha256` passes in a fresh clone and in the working tree. `git diff --stat 1667277 HEAD -- outputs/aggregate manuscript` is empty | None for history. During this audit an import of `make_fig_subject_level.py` overwrote one frozen figure in the working tree. It was restored with `git checkout --` and the manifest re-verified (D4) |
| R2 | The committed manuscript is the submitted camera-ready | NOT VERIFIED | The committed `main_bibm2026.pdf` was created 2026-10-22 13:30:23 UTC, ten seconds before commit `79b32d5` that last changed the `.tex`. A fresh LaTeX build of the committed `.tex` gives identical extracted text. Neither contains an AI-use acknowledgment (`pdftotext \| grep -i acknowledg` empty) | Whether the committed files match the uploaded camera-ready is for the author to confirm. Open (Q1) |
| R3 | `analysis/*.py` changes only by approved, behavior-preserving refactor, manifest regenerated in the same commit with a journal note | PASS | `git log 1667277..HEAD -- analysis/*.py` shows one commit, `45bfddc`, which also changes `implementation.sha256` and adds journal #49. `implementation.sha256` verifies | Approval is recorded only in the journal and commit messages (historical) |
| R4 | `core.py` refactor bitwise equal to the baseline on 141 outputs | PASS (synthetic) | `tests/test_refactor_equivalence.py` passed in a fresh full-history clone (`make check`). Run on synthetic data. CI for `45bfddc` also passed (historical: run 44938402238, 67 passed) | Real-data equivalence: historical, partial (memory #54, anchor 0.4626 MATCH). The two unmerged reservoir loops were not compared on SHAPE |
| R5 | Fixed validation protocol | PARTIAL (corrected) | Code reading: `StratifiedGroupKFold(5, shuffle=True, random_state=seed)` over `[42..46]` with `groups=subjects` in `experiment_camera_ready`, `experiment2_rawsignal`, `reanalysis_subject_bootstrap`, `experiment_controls`, `experiment_signal_perturbations`, `experiment_eegnet_signal`, `run_x01`. `core.fit_readout` fits `StandardScaler` on the training rows only. Readout is `LogisticRegression(C=1.0, class_weight="balanced", solver="lbfgs", max_iter=2000)`. Tests `test_protocol_constants`, `test_splits_are_subject_disjoint_and_cover`, `test_readout_uses_train_only_standardization` pass | DEAP uses a within-subject protocol by design, stated in the paper |
| R6 | No restricted data, subject-level files, private links or local restricted paths committed | PARTIAL | `git log --all --diff-filter=A --name-only` lists no `.pkl/.pickle/.npy/.npz/.mat/.edf/.bdf/.set/.fif/.dat` file on any branch. No list longer than 6 entries in any committed JSON. No Drive link or ID, token or key pattern in `git log -p --all`. Every JSON under `outputs/` holds aggregates only | Committed defaults name a local restricted file (`/home/user/operational-distinctness-paper/data/shape_features_211.pkl`, `/tmp/reservoir_bsc6_pca_211.npy`). The excluded subject index recorded in journal entry #56 is committed (Q2). `tools/check_path_markers.py` flags only `data_local` (3 known false positives, HARNESS_OVERRIDES item 6) and does not flag the other paths |
| R7 | Every number in the paper traces to `outputs/aggregate/`, tests check all cells of Tables I to III | PARTIAL (corrected) | `tests/test_manuscript_tables.py` passes. `export_paper_values.py`, run in a scratch clone, regenerates `paper_values.csv` and `harness/table_manifest.yaml` with `git diff` empty: numerical reproduction of a committed result. New `tests/test_paper_text_values.py` ties the abstract, Sec. III-B, III-E, V-A and V-B numbers to the JSON and code (10 tests, each drift probe caught) | Before this audit, in-text numbers outside Tables I to III and Sec. V-C/V-D had no test. The "±0.25 / ±0.11" interval statement in Sec. V-B is still untested |
| R8 | Extension convention: X-prefixed ID, own code and output directories, provenance block, status, never writes to `outputs/aggregate/` | PARTIAL (corrected) | `experiments/X01-2026-11/run_x01.py` sets `OUT_DIR = ROOT/outputs/extensions/X01-2026-11`. The JSON carries a provenance block (ID, commit `7532153`, `working_tree_dirty: false`, UTC time, versions, data checksums, full parameters). Registry row has status "reproduced once". New test `test_default_output_is_the_extension_directory` pins the path | Nothing enforces the convention for a future X02 |
| R9 | Fact labels, numbers quoted from files | PARTIAL | Labels are used in RESEARCH_MAP, REPRODUCIBILITY and the journal | Several statements had gone stale and still read as current (section 8). Fixed where found |
| R10 | Harness byte-identical to upstream `b549c07` except four listed differences | PASS | Cloned upstream. `git hash-object` compared for every tracked file in `scripts/ papercheck/ tools/ makefiles/ playbooks/ harness/` and `.claude/` (upstream path `templates/claude/.claude/`). Differ: `.claude/settings.json`, `scripts/verify_latex.py`, `harness/papercheck.toml`. Local only: `harness/memory/memory.jsonl`, `harness/table_manifest.yaml`. Upstream `main` is still `b549c07` | `harness/table_manifest.yaml` was not named in the README list. Now noted. `scripts/` has 19 files, not 20 |
| R11 | Pins match the versions recorded for the camera-ready runs, CI installs the same environment | PARTIAL | `docs/CODE_AUDIT.md` section 3 records numpy 2.4.6 and scikit-learn 1.9.1, matching `pyproject.toml`. CI installs those plus scipy 1.18.1 on Python 3.13 | scipy, Python, torch, matplotlib, pymupdf and Pillow camera-ready versions are not recorded (open). CI installs the newest CPU torch (2.15.0+cpu in the 76916b1 run), not a pin. `requires-python >=3.11` but only 3.13 is exercised |
| R12 | Every path, command, file and count in README, AGENTS and docs exists and does what it says | PARTIAL, fixed | Every backticked path resolves except intended external references. Commands `make check`, `make test-fast`, `make harness-paper`, `python3 scripts/memory.py digest` run as documented | Stale counts and times, wrong permission statement, stale "unverified" rows, unused-convention text, a wrong CLAUDE.md pointer. All fixed in the working tree (section 8) |
| R13 | Agent permission settings match the docs | FAIL at 76916b1, fixed | `.claude/settings.json` denies only `Bash(rm -rf *)`. AGENTS.md said it denies `git push` and `rm -rf` | Fixed in AGENTS.md. README and HARNESS_OVERRIDES item 9 were already correct |
| R14 | Tag `bibm2026-camera-ready` marks the baseline | FAIL | `git ls-remote --tags origin` returns nothing | Q3. Journal #50 says the push of the tag was refused in that session |
| R15 | Journal appended only through `scripts/memory.py`, statuses kept current | PARTIAL | All 50 entries have the `memory.py` schema. The only in-place change in history is #52 gaining `status: resolved` and `resolution`, which is what `memory.py resolve` does (verified by field diff of `7532153` against `f08a6ee`) | `memory.py save` rewrites the whole file, so "append only" is a convention. 49 of 50 entries are `open`, including #46 item 2, superseded by #54. IDs 17 to 22 never appear in any committed version of the file on any branch, though `memory.py` assigns max+1 (open, plausibly the reviewer entries moved to the ignored `submission/` per #27) |
| R16 (found) | Each test-count and timing statement matches the suite | PARTIAL, fixed | At 76916b1: 95 passed, 1 module skipped, 190 s (`make check`, fresh clone, 4 cores). `make test-fast`: 93 passed, 2 deselected, 68 s. CI at 76916b1: 101 passed, 177 s (historical, job log read this session) | Docs said 67, 91, "about 2.5 min" and "about 20 s" or "25 s". Fixed |
| R17 (found) | Harness self-test target behaves as documented | FAIL, documented | `make harness-tests` in a scratch clone: unittest discovers the project's pytest modules and fails with 8 import errors | HARNESS_OVERRIDES item 5 said zero tests run. Fixed in the doc. The target itself is harness-owned |

## 4. Architecture assessment

### Project code

The layout is a folder of scripts plus one shared module. For one accepted conference paper that is the right size, and nothing here argues for a package or framework.

- `analysis/core.py` is the single definition of the constants, weight draw, LIF update, BSC6 code, ERP-window encoder and readout for the four SHAPE scripts it serves (verified by reading and by `test_constants_agree_across_copies`). It is not the single definition for the whole repository, and AGENTS.md overstates it slightly. Separate copies remain, each documented in ARCHITECTURE.md: the LIF loops in `regen_reservoir_embedding.regen` and `experiment2_rawsignal.bsc6_all` (verified: they compute `leak + (input + recurrent)`, core computes `(leak + input) + recurrent`), `SEEDS` in `experiment_eegnet_signal.py` and `deap_replication.py`, `FS` in `perturbations.py`, and the readout in `deap_replication.fit_pred`.
- The reservoir parameters come from `core` and match the manuscript, Methods: N=256, ρ=0.9, β=0.05, ϑ=0.5, seed 42, window [10, 70), six bins, PCA-64, 34×64 = 2176 (verified: `core.py` lines 30 to 32, tex lines 79 to 86).
- The deliberate non-merges are real. The two loops differ in addition order (above). `RB.subject_bootstrap` uses seed 12345 and `E2S.subj_boot` seed 7 (verified, `test_the_two_bootstraps_are_not_interchangeable`). `experiment2_rawsignal.py` is imported by E1/E2, E3, E4 and E5 (verified by grep).
- Science, I/O, output paths and plotting are mixed inside each `main()`. The core functions are pure. This is acceptable at this size, because the pure parts are what the tests exercise. The cost shows in two places: no experiment driver can be tested without restricted data, and one figure script has no `main()` at all (D4).
- Data paths have three fallback styles (environment variable only, sibling directory search, fixed absolute path). Documented in REPRODUCIBILITY.md. Changing them touches frozen code (Q5).

### Harness

The harness is large next to the project: 19 scripts, the `papercheck` package, 7 policies, 5 task specs, 9 skills and 10 commands. For the accepted paper only these matter: `scripts/memory.py`, `make harness-paper` (papercheck), `scripts/check_table_manifest.py` (fails by design), `scripts/check_forbidden_phrases.py` and `tools/check_path_markers.py` (known false positives). HARNESS_OVERRIDES items 4 to 7 already say which skills apply. A cold-start agent can find this, but only after reading HARNESS_OVERRIDES. No simplification is proposed: removing harness files would break re-sync, and the overrides file already carries the project view. One proposal: add the list in the previous sentence to AGENTS.md as "harness parts that matter here" (P7).

## 5. Scientific integrity assessment

### Verified unchanged

- No accepted output, figure or manuscript file changed after `1667277` (verified: empty `git diff --stat 1667277 HEAD -- outputs/aggregate manuscript`, manifests pass).
- **Equations.** The LIF update printed as Eqs. (2) and (3) yields exactly the spike trains of `core.lif_step` at ρ = 0, 0.9 and 1.5 on synthetic drives (new test, synthetic data). The code also subtracts ϑ from a spiking unit's stored membrane. The paper does not, but that value is multiplied by `(1 - z)` = 0 at the next step. The two forms differ only in the stored membrane of units that just spiked, which can matter for the membrane-state trajectory in Fig. 1(b) but not for spikes or BSC6.
- **Protocol (code reading).** Subject-grouped folds with subjects as groups (test `test_splits_are_subject_disjoint_and_cover`). Train-only standardization in `core.fit_readout`. Train-only PCA in `fold_embeddings` (E1, E2), E4 and E5, and in X01. Out-of-fold class probabilities accumulated over the five partitions and divided by the count (`run_oof`) or summed (E1, E2, E4, E5), which gives the same argmax. Subject bootstrap: 4000 resamples of subject IDs with replacement, each subject's three rows kept together (`subject_bootstrap`, `paired_diff_ci`). Paired contrasts resample both arms together under one seed (999). The individual CIs use another seed (12345). That fits the paper's wording, "paired differences under the same resampling", read as both arms sharing resamples.
- **Perturbations (code reading).** Feature-level fills are zero, train mean, kNN (k=10, fitted on training rows) and spatial (mean of retained channels), applied in the raw feature space before standardization (`fill_test` then `readout_proba`). Signal-level removal, 5 dB noise and ±50 ms jitter use draws keyed to `(seed, fold)` in `perturbations.py` and are applied to test subjects only, with features recomputed (E4) and EEGNet trained on clean data (E3).
- **Scoring propositions (computed from code and JSON).** κ̄ = 13.434 (paper 13.4). p_ϑ for ρ_c = 0.82 is 0.091 (paper 0.09). The half-maximum crossing of the damage curve is 0.825 (paper ≈0.82), with the largest increment between 0.8 and 0.9. Rate-normalized damage is 0.724 at ρ=0.3 and within 0.72 to 0.84 through 1.5. Proposition 2 gives a floor of 0.685 (paper 0.69) with multiplier 6.53 (6.5) for the reservoir, and 0.530 and 3.39 (0.53, 3.4) for ERP-window. Centeredness 0.058, 0.746, 1.198 (paper 0.06, 0.75, 1.20). All now pinned by `tests/test_paper_text_values.py`.
- **Paper numbers.** Table I reservoir 0.487 [0.447, 0.523] = `e5_controls.json` 0.48657 [0.44708, 0.52291]. EEGNet 0.731 [0.701, 0.763] = `e3_eegnet_signal.json` 0.73144 [0.70142, 0.76303]. ρ = 0 contrast −0.049 [−0.098, −0.002] = `e1_rho_sweep.json` −0.04918 [−0.09795, −0.00158]. Fill contrast +0.049 [+0.003, +0.095] under zero and +0.092 to +0.107 otherwise = `e2_trainonly_pca_fills.json` 0.04904, 0.09168, 0.10338, 0.10739. DEAP 0.540, 0.621, 0.638, clean 0.639 match `deap_replication_v2.json` (existing test passes).
- **Figures.** The four paper figures match their checksums (manifest). The manuscript includes exactly those four (`\includegraphics` grep). `fig_overview_evidence_streams.pdf` is not referenced.
- **Build.** A scratch build (TeX Live 2023) gives 7 pages, body ends on page 6, 0 overfull boxes, 0 undefined references and citations, text identical to the committed PDF.

### X01 extension

- **Design before result.** Journal #52 (00:37:41 UTC) is committed in `7532153` together with the code. GitHub's own push events show `7532153` pushed at 00:39:39Z and the result commit `f08a6ee` at 01:28:26Z (verified: `gh api repos/TheAwesomeAndy/BIBM/events`). That server-side timestamp is stronger evidence than commit dates, which the committer sets. `run_x01.py` is unchanged from `7532153` to HEAD (verified: empty diff). The result JSON records `git_commit 7532153`, `working_tree_dirty false`, UTC 01:12:02.
- **Writes.** Only `outputs/extensions/X01-2026-11/` (code reading, new test).
- **Reproduction first.** Step 0, the rebuild of `X_ds` from raw epochs, is a hard gate before any classification (code reading, `test_step0_failure_stops_before_step1`). Reproduction of the E5 values is reported in the output, not gated: condition A for R1 and E equals the accepted E5 floats exactly, 0.48657187993680884 [0.44707740916, 0.52290679305] and 0.62875197472 [0.59715639810, 0.66034755134] (verified: JSON comparison. The run itself is historical).
- **Aggregate only.** Longest list in the JSON has 5 entries. The only subject token is the excluded index named in journal entry #56 (Q2).

### Scientific concern (documented, not acted on)

**Where the reservoir's accuracy comes from.** Code: `core.T_START, core.T_END = 10, 70` with onset at sample 51 (memory #33, A18), and per-epoch z-scoring upstream of `X_ds`. X01 (new, historical run, commit `7532153`) gives R1 0.487 under epoch z-scoring but 0.294 [0.261, 0.325] under pre-stimulus SD scaling, with the observed value inside the permutation null. The R2 reservoir, which never sees a post-stimulus sample, is above chance only under scalings computed from post-stimulus samples. The 34 pre-stimulus channel means alone score 0.542 [0.507, 0.577] under the paper's scaling. ERP-window accuracy also moves with scaling (A minus B +0.119). The paper states the offset caveat ("pre-stimulus samples also carry an offset set by the post-stimulus signal") and declines to attribute accuracy to an evoked component. What X01 means for the paper's framing is the authors' to decide (journal #53). X01 does not bear on Propositions 1 and 2, which are algebra, or on the DEAP check. It did not test the SHAPE fill-rule or spectral-radius results under other scalings. Any fix, such as a corrected-window rerun, is an extension that differs from the committed method (Q6).

**Minor.** `deap_replication.py` and the paper's "DEAP is public" sit beside README's "licensed by its authors". This is wording in the frozen manuscript and is reported, not acted on.

### Rests only on the repository's own records (historical)

- The camera-ready runs of E1 to E5, EEGNet and DEAP, and their reproduction anchors (`docs/CODE_AUDIT.md` section 3).
- The real-data anchor 0.4626 on the refactored code (#54).
- X01 results and their same-machine second run (#53, #55).
- The pinned reservoir hash reproduced under numpy 2.5.3 (REPRODUCIBILITY).

### Not verified

Anything on SHAPE or DEAP data (not available, not sought). The EEGNet code tests (torch's CPU index, download.pytorch.org, is blocked by this environment's network policy. CI ran them, historical). Whether the camera-ready used the same scipy or torch as the tests.

## 6. Reproducibility assessment

| Check | Result | Label |
|---|---|---|
| `make check`, fresh clone of 76916b1 with full history, Python 3.13.18, numpy 2.4.6, scikit-learn 1.9.1, scipy 1.18.1, pytest 9.1.1, 4 cores | exit 0. Checksums pass, wording gate passes, 95 passed, 1 skipped (`tests/test_eegnet_code.py`, torch missing), 188 s pytest, 190 s total. Tree clean afterwards except ignored caches | synthetic data, structural |
| `make test-fast` | 93 passed, 1 skipped, 2 deselected, 68 s | synthetic data |
| `make check` on the working tree with this audit's changes | exit 0. Both manifests verify, wording gate passes, 108 passed, 1 skipped, 172 s | synthetic data, structural |
| EEGNet code tests with torch | not run: `pip install torch --index-url https://download.pytorch.org/whl/cpu` refused by the proxy (403). CI run 44974941644 at 76916b1 ran them: 101 passed with torch 2.15.0+cpu | historical |
| EEGNet code tests without torch | module skipped with reason "could not import 'torch'". The EEGNet output tests still ran and passed | synthetic data |
| `make harness-paper` | PASS, 0 errors, 4 warnings (`ethics.statement`, `intro.gap`, `limits.pivot`, `related.position`), 1 info (`bib.files`) | structural |
| `scripts/check_table_manifest.py harness/table_manifest.yaml` | fails, 16 cells, all `tab:dropconf`, "required text not found", as documented | structural |
| `analysis/export_paper_values.py` in a scratch clone | `paper_values.csv` and `harness/table_manifest.yaml` byte-identical to committed | numerical reproduction of a committed result |
| LaTeX build (`latexmk -pdf` into a scratch directory) | 7 pages, body on page 6, 0 overfull, 0 undefined, text equals committed PDF | structural |
| Import of every `analysis/` and `experiments/` script | all import except: `experiment_eegnet_signal.py` (torch missing). With matplotlib 3.11.2 and pymupdf 2.2 in a scratch venv, the figure scripts import. `make_fig_subject_level.py` ran its whole body on import and wrote the frozen figure (D4) | structural |
| `py_compile`, `ruff --select F` | clean | structural |
| `ruff --select B,SIM115` (report only) | 26 `open` without context manager, 7 unused loop variables, 3 `zip` without `strict` | structural |
| Real-data experiments | not run, data not available | not verified |

What a new researcher needs, in order: Python 3.13 (3.11 allowed but untested), the three pins plus pytest, torch for E3, matplotlib/pymupdf/Pillow for figures (no versions recorded). Set `ARSPI_SHAPE_FEATURES`, `ARSPI_RESERVOIR_NPY`, `DEAP_DIR`, and `SHAPE_RAW_DIR` for X01. Set `FIG_OUT` and `E3_OUT` to scratch paths, because their defaults overwrite frozen files. The run order is in `analysis/README.md` (now including S1 and the two figure helpers). Every experiment script overwrites its file in `outputs/aggregate/`, so follow REPRODUCIBILITY procedure E and work in a separate clone.

Version sensitivity (inference from code, not measured): the PCA uses scikit-learn's default solver with `random_state=42`, and the readout uses lbfgs. Both can shift low-order digits across versions and BLAS builds. Bitwise equality of the reservoir across machines is historical (CI and numpy 2.5.3). E3 depends on torch determinism with two threads, observed once (historical).

## 7. Multi-agent readiness

Simulations were run read-only, starting from README.md.

**A. Orientation.** README → AGENTS → CLAUDE → BASELINE → EXPERIMENT_REGISTRY gives the layers clearly: accepted (outputs/aggregate, manuscript, four figures, analysis at `1667277`), superseded and legacy (registry table), modernization (BASELINE refactor section, journal #43 to #51), extension (registry X01 section) and harness (ARCHITECTURE, HARNESS_OVERRIDES). Gaps found: README's layout table did not list `experiments/` or `outputs/extensions/`, and the registry still said no extension existed. The related repositories were named nowhere. All three fixed. Completable: yes.

**B. Reservoir.** `core.py` docstring → ARCHITECTURE duplication table → RESEARCH_MAP rows. Parameters, weight draw, BSC6 layout and the two unmerged loops are findable and match the code. Dependants: E1/E2 (`experiment_camera_ready`), E4, E5, `regen`, `experiment2_rawsignal`, X01, Fig. 1. What an agent cannot learn without data: whether the unmerged loops agree on SHAPE, the membrane histogram, the real firing-rate distribution. Completable: yes.

**C. Trace a result.** Table I reservoir: tex line with `0.487` → `paper_values.csv` row `tab:clean,Reservoir,BA,0.486572` → `e5_controls.json` `clean_metrics.Reservoir` → `analysis/experiment_controls.py` (lines 142 and 143, `json.dump` to `outputs/aggregate/e5_controls.json`) → `EC.bsc6` → `core.reservoir_bsc6` → `RB._resolve_pickle()` → `ARSPI_SHAPE_FEATURES` or the fallback paths. ρ = 0 contrast: Fig. 1(c) caption and Sec. V-A → `e1_rho_sweep.json` `paired_vs_rho0.9["0.0"].clean` → `experiment_camera_ready.py e1` → `run_e1` → `RB.paired_diff_ci` (seed 999). Both traces completed without ambiguity. One ambiguity: `analysis/README.md` said "averaged" and the registry "summed" for out-of-fold probabilities. Both are true in different scripts and give the same argmax.

**D. Safe extension (X02).** The registry rules 1 to 7 plus X01 as a worked example are enough. An agent would create `experiments/X02-YYYY-MM/`, import `core`, write under `outputs/extensions/X02-.../`, copy X01's provenance block, add a registry row and a journal entry, and leave the reservoir window in `core` alone. For the corrected-window rerun, that means passing a different window to its own loop rather than editing `core.T_START`, because `core` constants are imported by the accepted scripts. Ambiguity: no guidance on whether X02 may import from `run_x01.py` or must copy it. Recommended: copy, to keep X01 frozen at its commit. Completable: yes, with care.

**E. Handoff.** AGENT_HANDOFF.md's note template, `memory.py digest` and `git status` are enough to resume. What would be lost if a session ended before commit: uncommitted code and docs, new journal entries (the journal lives in git), anything under `harness/reports/` (ignored), the restricted data fetched outside the repo, and installed tools. A data run needs the restricted data, which is not described in these docs. Completable: yes for code and docs work. A data run would need the author to restore data access.

Overall: a cold-start agent can find the rules, the authoritative code and the frozen material. The main risks are the import hazard (D4, now documented in AGENTS.md and ARCHITECTURE.md) and drift between the docs and the journal, which happened within 36 hours of the modernization.

## 8. Defects and remediation

Severity: High = affects integrity, privacy or provenance of the accepted work. Medium = can mislead an agent into a harmful action. Low = documentation or hygiene.

| # | Severity | Defect | Root cause | Files | Action | Verification | Remaining risk |
|---|---|---|---|---|---|---|---|
| D1 | High | Excluded subject index (journal #56) committed in a public repository | X01 records its exclusion list | the X01 code and output, and other files (see journal #56) | None (author instruction, #56) | grep | Open, Q2 |
| D2 | High | Committed manuscript may not be the uploaded camera-ready | Acknowledgment patch reportedly never pushed | `manuscript/main_bibm2026.tex`, both PDFs | None (frozen) | PDF and fresh build both lack an acknowledgment | Open, Q1 |
| D3 | Medium | `manuscript/cover_note.md` (frozen, public) tabulates paraphrased reviewer requests R1-W1 to R2-4, while journal #27 says peer-review content stays out of git while the repo is public | Cover note written as a response document | `manuscript/cover_note.md` lines 7 to 16 | None (frozen, author decision) | read | Open, Q7 |
| D4 | Medium | `analysis/make_fig_subject_level.py` has no `main()` or `__main__` guard. Importing it rewrites the frozen `fig_impute_subj.pdf`. **It did so once during this audit**, during an import check. Restored at once with `git checkout --`, both manifests re-verified | Script written as a top-level script | `analysis/make_fig_subject_level.py` | Documented as a trap in AGENTS.md and ARCHITECTURE.md. Code fix needs approval (P1) | `sha256sum -c` passes after restore. `git status` clean for that file | Any agent that imports it will repeat this |
| D5 | Medium | AGENTS.md said settings deny `git push` | Not updated after `d32f7c6` | `AGENTS.md` | Fixed: states `rm -rf` only, with pointer to item 9 and hard rule 7 | read against `.claude/settings.json` | None |
| D6 | Medium | BASELINE and REPRODUCIBILITY said real-data equivalence "has not been shown" and "no experiment re-run", superseded by #53 to #55 | Docs not updated with the X01 commits | `docs/BASELINE.md`, `docs/REPRODUCIBILITY.md`, `docs/RESEARCH_MAP.md` | Fixed: relabelled **historical, partial** with entry numbers. Not promoted to verified | read | Real-data check is still historical |
| D7 | Low | Tag missing on remote | Tag push refused in the 2026-11-21 session (#50) | n/a | None | `git ls-remote --tags` empty | Q3 |
| D8 | Low | No LICENSE, no licence in CITATION.cff | Undecided (#46) | n/a | None | GitHub reports `license: null` | Q4 |
| D9 | Low | Fallback paths name a local restricted file and a temp location for a subject-level array | Inherited from camera-ready scripts | `experiment2_rawsignal.py:38`, `regen_reservoir_embedding.py:29-31`, `reanalysis_subject_bootstrap.py:52-55,70`, `deap_replication.py:123` | None (frozen) | grep | Q5 |
| D10 | Low | Stale test counts and run times (67, 91, 2.5 min, 20 s or 25 s) | Suite grew, docs did not | `AGENTS.md`, `docs/REPRODUCIBILITY.md` | Fixed with measured values and date | `make check`, `make test-fast` | Will drift again. Prefer citing a date |
| D11 | Low | Registry said no extension exists and the convention was unused | Not updated by X01 commits | `docs/EXPERIMENT_REGISTRY.md` | Fixed | read | None |
| D12 | Low | HARNESS_OVERRIDES item 5 said `harness-tests` runs zero tests. It now fails with 8 import errors | Project `tests/` added after the item was written | `docs/HARNESS_OVERRIDES.md` | Fixed (doc). Target unchanged (harness-owned) | `make harness-tests` in scratch clone | `/verify` command will report failure |
| D13 | Low | `analysis/README.md` said `conv_feats` is never used (S1 uses it), gave one fallback for the pickle (there are three), said scripts write nothing subject-level (regen writes a `.npy` outside the repo), and omitted S1 from the run order | Written before the refactor and S1 notes | `analysis/README.md` | Fixed | code reading (`reanalysis_subject_bootstrap.build_blocks`) | None |
| D14 | Low | CLAUDE.md said 0.4652 is an anchor "in docs/CODE_AUDIT.md". It is not there. It is in `phaseB_reproduction_summary.csv`, which the registry said nothing referenced | Pointer error | `CLAUDE.md`, `docs/EXPERIMENT_REGISTRY.md` | Fixed both | grep | None |
| D15 | Low | README called the manifest gate a check that the paper's numbers match the outputs. It fails by design | Not updated after HARNESS_OVERRIDES item 2 | `README.md` | Fixed | ran the gate | None |
| D16 | Low | Restricted-file guard did not cover `.set` or the raw SHAPE `.txt` naming | Raw epochs are `.txt` | `tests/test_baseline_integrity.py` | Fixed: added `.set` and a raw-SHAPE file-name check | test passes | `.gitignore` also lacks `.set`/`.edf`/`.bdf`/`.fif`/`.dat` (P5) |
| D17 | Low | Journal statuses not maintained (49 of 50 `open`), IDs 17 to 22 absent | No routine for resolving entries | `harness/memory/memory.jsonl` | None (needs approval, P6) | `memory.py digest` | Misleads `digest` readers |
| D18 | Low | CI installs unpinned torch, tests only Python 3.13 | Camera-ready versions unknown | `.github/workflows/tests.yml`, `pyproject.toml` | None (needs approval, P4) | CI log | Future torch may change E3 code tests |

New tests added (section 7 of the brief): `tests/test_paper_text_values.py` (10 tests), `test_default_output_is_the_extension_directory` in `tests/test_x01_extension.py`, `test_noise_and_jitter_draws_pinned` in `tests/test_perturbations.py`, `test_knn_fill_uses_ten_neighbours_fitted_on_training_rows` in `tests/test_features_and_fills.py`, and the extended guard in `tests/test_baseline_integrity.py`. 13 tests in all. None needs restricted data. The new file runs in about 20 s. Drift probes in a scratch clone: changing any of six printed numbers (0.049, 13.4, 0.84, +0.042, 0.69, 0.610) fails exactly one test. Removing the reset factor from the paper-form update fails all three equation cases.

### Would the existing tests catch real regressions?

Mutation probes, each applied alone to `analysis/` in a scratch clone at 76916b1, before the new tests were added. Run with the two guards that fail on any edit deselected (`test_refactor_equivalence.py` and `test_accepted_implementation_unchanged`), to see whether the behavioral tests describe the semantics:

| Mutation | Caught by | Result |
|---|---|---|
| Validation seed 46 changed to 47 (`core.SEEDS`) | `test_protocol_constants`, `test_constants_agree_across_copies` | caught |
| Zero fill applied as in standardized space (equals train-mean fill in raw space) | `test_fill_values` | caught |
| Train-mean fill computed from test rows | `test_fill_values` | caught |
| PCA fitted on all subjects in `fold_embeddings` (E1, E2) | `test_fold_embeddings_train_only_pca` | caught |
| PCA fitted on all subjects inside E5 (`experiment_controls.py`) | nothing | **not caught**. E5's inline loops need restricted data |
| Subject bootstrap resamples observations, not subjects | `test_subject_bootstrap_pinned` | caught |
| Paired-contrast bootstrap resamples observations | `test_paired_diff_ci` | caught |
| BSC6 window shifted by one sample | 5 reservoir tests incl. golden hash | caught |
| Damage settling 10 to 9 steps | `test_damage_statistic` | caught |
| OOF probabilities summed without dividing by the count | nothing | not caught, and equivalent: every row is seen 5 times, so the argmax cannot change |
| Noise RNG offset 10000 to 10001 | nothing at 76916b1 | **not caught**. Now caught by new `test_noise_and_jitter_draws_pinned` |
| kNN fill k = 10 to 9 | nothing at 76916b1 | **not caught**. Now caught by new `test_knn_fill_uses_ten_neighbours_fitted_on_training_rows` |
| Centeredness with ddof=1 in E5 | nothing | **not caught**. E5 driver code. A ddof change scales `|mu|/sigma` by sqrt((n-1)/n), about 0.1% for about 506 training rows, below the printed precision, so the new text test would not catch it either |

Table drift is caught by `tests/test_manuscript_tables.py` (Tables I to III) and now by `tests/test_paper_text_values.py` (in-text numbers).

With the two deselected guards active, every one of these edits fails `test_accepted_implementation_unchanged` by design, and most also fail the bitwise comparison. The probes ask a different question: whether a future approved refactor that regenerates the manifest would still be caught.

## 9. Changes awaiting approval

| # | Change | Benefit | Risk | Files |
|---|---|---|---|---|
| P1 | Wrap `make_fig_subject_level.py` in `main()` with a `__main__` guard, no arithmetic change | Removes the import hazard (D4) | Changes a frozen script. Needs regeneration of `implementation.sha256` in the same commit and a journal entry (BASELINE rule) | `analysis/make_fig_subject_level.py`, `docs/baseline/implementation.sha256`, journal |
| P2 | Replace the fallback paths with "environment variable or exit" | No local restricted paths in code (D9), one fallback style | Changes provenance of the code behind accepted results. Same manifest procedure | 4 files in `analysis/` |
| P3 | Create and push `bibm2026-camera-ready` at `1667277` (or at the commit that matches the uploaded PDF once Q1 is settled) | Durable baseline reference (R14) | None technical. Choice of commit depends on Q1 | tag only |
| P4 | Pin torch in CI to the version the code tests were verified with (2.15.0+cpu), and add a Python 3.11 job or raise `requires-python` to 3.13 | CI matches docs (R11) | Pin may age out of the index | `.github/workflows/tests.yml`, `pyproject.toml` |
| P5 | Add `*.set *.edf *.bdf *.fif *.dat *.vhdr *.eeg` to `.gitignore` (raw SHAPE files are already covered by `*SHAPE*`) | Restricted EEG formats cannot be added by accident | None | `.gitignore` |
| P6 | Journal maintenance, draft below | Current statuses for `digest` readers | None | `harness/memory/memory.jsonl` via `memory.py` |
| P7 | AGENTS.md: list the harness parts that matter for this repository (`memory.py`, `make harness-paper`, the two gates with known results) | Faster cold start | Rule text, so author's call | `AGENTS.md` |
| P8 | Harness: make `harness-tests` either skip when no unittest cases exist or point at pytest | Removes a false failure in `/verify` | Harness edit, needs an override entry and re-sync care | harness makefile, HARNESS_OVERRIDES |
| P9 | Wording rule for docs: cite run time and test count with a date, never as standing facts | Stops D10 recurring | None | AGENTS.md |

Draft journal entries for P6 (not appended):

```sh
python3 scripts/memory.py add lesson "Independent engineering audit at 76916b1 (2026-12-02): make check passes from a fresh clone (95 passed, EEGNet code module skipped without torch, 190 s). Paper builds to 7 pages, body on 6, text equal to the committed PDF. export_paper_values.py regenerates paper_values.csv and the manifest byte for byte. Harness equals upstream b549c07 apart from the listed differences. Fixed stale docs (push-deny line, test counts, unverified rows superseded by #54, registry extension text, HARNESS_OVERRIDES item 5, analysis/README) and added tests/test_paper_text_values.py. Hazard: importing analysis/make_fig_subject_level.py rewrites the frozen Fig. 3. It happened once in the audit and was restored. Report: docs/FINAL_ENGINEERING_AUDIT.md." --tags audit,docs,tests
python3 scripts/memory.py resolve 46 --resolution "Item 2 superseded by #54 (anchor 0.4626 reproduced on the refactored code, 2026-11-22). Items 1, 3, 4, 5 remain open, see docs/FINAL_ENGINEERING_AUDIT.md, section 10."
```

The second command marks the whole of #46 resolved, because `memory.py` has no partial resolve. If items 1, 3, 4 and 5 should stay visible, add a new `question` entry restating them before resolving #46.

## 10. Open questions for the author

- **Q1. Submitted version.** Does the committed manuscript match the version uploaded to IEEE? If not: commit that source and PDF as a recorded post-baseline change (new manifest entry and journal note), or record in BASELINE.md which version the repository holds. `manuscript/patches/001_indicator_macro.diff` is unrelated. It is a June 2026 note introducing `\Ind`, already present in the source (line 17, used in Eq. 3). Its second hunk targets the earlier `z_{t+1}` form, so it would no longer apply. It is not a valid `git apply` patch (no hunk ranges).
- **Q2. Subject index.** Awaiting an answer under the SHAPE data agreement on whether the excluded index may appear (#56). The repository is public.
- **Q3. Tag.** Create `bibm2026-camera-ready`? At `1667277`, or at a commit matching the uploaded PDF (Q1)?
- **Q4. Licence.** None chosen. A public repository without a licence gives others no reuse rights by default (widely accepted, not legal advice). CITATION.cff has no `license` field.
- **Q5. Hardcoded paths.** Approve P2, or keep the defaults and document them as accepted provenance?
- **Q6. X01 implication.** Does the X01 result call for an erratum, a note in the journal extension, or nothing? It does not contradict the paper's stated caveat, but it bears on the framing of the reservoir as a temporal encoder.
- **Q7. Reviewer paraphrases.** Is `manuscript/cover_note.md` acceptable in a public repository given journal #27?
- **Q8. Personal details.** The committed CV template and combined PDF contain name, institutional email, education with years, employment history with years, teaching appointments and advisor. The email appears in `cv_appendix_template.pdf` and `main_bibm2026_with_cv.pdf`, not in the cover letter. No phone number or home address was found in the sources or PDFs. Keep as is?
- **Q9. Unmerged branches.** `agent/theory-protocol-figure` (PR #34, open since 2026-07-10, an operator-theory figure for the paper) and `ccr-32360f02-bttkbx` (no PR, three journal entries about a different project, the NMED-T pilot, whose IDs 43 to 45 collide with `main`'s). Neither is treated as done by any document. Close, keep or move?

## 11. Remaining technical debt

Ranked by scientific risk first, then maintainability and practical impact.

1. Reservoir accuracy versus input scaling (section 5, Q6). Scientific.
2. Single reservoir weight draw, no membrane histogram, no corrected-window run (RESEARCH_MAP open items, extension work).
3. Real-data equivalence of the refactor shown only for the anchor and X01 condition A. E1, E2, E4 and E5 drivers not re-run on the refactored code.
4. Unrecorded camera-ready versions of Python, scipy, torch, matplotlib, pymupdf and Pillow.
5. Experiment drivers untestable without data (science and I/O in one `main`). Acceptable at this size, but the reason the sweep and control drivers have no tests.
6. Import hazard in `make_fig_subject_level.py` (P1).
7. Docs drift: eight docs index each other and the journal. Statements of status and counts went stale within 36 hours. P9 helps.
8. Journal hygiene (statuses, ID gap).
9. Harness weight relative to use, and the failing `harness-tests` target.
10. 28 merged remote branches that could be deleted, after author approval.

## 12. Readiness judgment

Independent agents can work here reliably on code, tests and documentation. The rules, frozen classes, authoritative scripts and extension convention are findable from README.md in a few reads, and the test suite catches the regressions that matter: the probes in section 8 show this, and the bitwise baseline comparison backs it up. The repository is not ready to be called complete. Two high-severity items are open (Q1 submitted version, Q2 subject index). Real-data claims rest on historical records. One known hazard in frozen code needs approval to remove. An agent should treat Q1 to Q3 as blocking for any work that cites "the camera-ready" or touches privacy, and treat everything else as safe only after the CLAUDE.md corrections listed at the top of this file.

### Changed files in this audit (uncommitted)

`AGENTS.md`, `CLAUDE.md`, `README.md`, `analysis/README.md`, `docs/ARCHITECTURE.md`, `docs/BASELINE.md`, `docs/EXPERIMENT_REGISTRY.md`, `docs/HARNESS_OVERRIDES.md`, `docs/REPRODUCIBILITY.md`, `docs/RESEARCH_MAP.md`, `tests/test_baseline_integrity.py`, `tests/test_x01_extension.py`, `tests/test_perturbations.py`, `tests/test_features_and_fills.py`. New: `tests/test_paper_text_values.py`, `docs/FINAL_ENGINEERING_AUDIT.md`. Nothing under `analysis/*.py`, `outputs/`, `manuscript/`, `docs/baseline/`, the harness, `.claude/`, `pyproject.toml`, `.github/` or the journal was changed. Outside the repository: LaTeX packages installed in this container, and a scratch virtual environment.
