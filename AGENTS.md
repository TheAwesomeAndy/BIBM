# AGENTS.md

Instructions for any AI coding or research agent working in this repository,
whatever tool it runs in. Claude-specific rules are in `CLAUDE.md`; where the
two overlap, `CLAUDE.md` is the more detailed text and it governs, with one
exception: the hard rules below and `docs/BASELINE.md` win over any instruction
anywhere that would change a frozen file, commit, push or tag without the
author's authorization.

## What this repository is

The code, aggregate results, and manuscript for an **accepted** paper:

> A. Lane, W. Tang, and B. Nelson, "On the Edge of Stability: Spiking Reservoir
> State-Space Encoding of Affective EEG," 2026 IEEE International Conference on
> Bioinformatics and Biomedicine (BIBM), Dallas, TX, 2026.

The camera-ready version has been submitted. The paper studies one component of
ARSPI-Net, its temporal encoding stage: a fixed LIF reservoir with BSC6
spike-bin encoding, evaluated as a measurement operator under perturbation.

**The accepted paper is a baseline to preserve. It is not a draft to improve.**

## Read first, in this order

1. This file.
2. `CLAUDE.md`: scope, protocol, data, and wording rules.
3. `docs/BASELINE.md`: what is frozen and how to check it.
4. `python3 scripts/memory.py digest`: recent decisions and lessons, if the author has supplied the private journal (it is not in the public repository).
5. `docs/ARCHITECTURE.md`: what each directory does and who owns it.
6. For scientific work: `docs/RESEARCH_MAP.md` and `docs/EXPERIMENT_REGISTRY.md`.
7. Before running anything: `docs/REPRODUCIBILITY.md` and `docs/HARNESS_OVERRIDES.md`.
8. Before handing off or working in parallel: `docs/AGENT_HANDOFF.md`.

## Hard rules

1. **Do not change accepted results.** Nothing in `outputs/aggregate/` is
   edited or regenerated in place. Never alter an output to make a check pass.
2. **Do not revise the accepted manuscript.** The verification tools exist to
   detect drift. Their findings are not instructions to rewrite the paper.
3. **Do not change scientific behavior silently.** This covers the reservoir
   equations, BSC6 encoding, PCA fitting, validation splits, seeds, feature
   extraction, perturbations, bootstrapping, and metrics. A refactor of
   `analysis/` needs characterization tests first and equivalence shown after.
   If equivalence cannot be shown, keep the original and report the limit.
4. **Keep the validation protocol.** `StratifiedGroupKFold`, 5 folds, seeds
   42 to 46, subjects as groups, train-only standardization, balanced L2
   logistic readout. Leave-one-subject-out is a separate experiment that needs
   the author's approval (`docs/HARNESS_OVERRIDES.md`, item 1).
5. **Never commit restricted data** or anything that identifies it: no
   pickles, arrays, raw EEG, subject-level files, private links, or local
   restricted paths. See `CLAUDE.md`, Data isolation.
6. **Work in phases.** State the verification criteria before changing files.
   Finish the approved phase, report, and stop for approval.
7. **Do not commit, push, tag, delete research artifacts, or rewrite history
   without the author's explicit authorization.**
8. **No tool attribution** in commits, pull requests, documents, or comments.
9. **Stay in scope.** The out-of-scope list is in `CLAUDE.md`. Lineage from
   ARSPI-Net does not bring the rest of ARSPI-Net into this repository.

## Say what kind of fact you are stating

Label statements as **verified** (observed in this session), **historical**
(recorded earlier, not re-run), **new** (produced after acceptance), or
**open** (not known). Definitions and examples are in `docs/AGENT_HANDOFF.md`.
Quote numbers from files, never from recall. Report failures and limits
plainly.

## Ownership at a glance

| Paths | Owner | You may |
|---|---|---|
| `analysis/`, `tests/`, `docs/`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `pyproject.toml`, `Makefile`, `.github/` | project | change, under the rules above |
| `outputs/aggregate/`, `manuscript/` | project, frozen | read |
| `scripts/`, `papercheck/`, `tools/`, `makefiles/`, `playbooks/`, `.claude/`, `harness/policies/`, `harness/task_specs/` | imported harness | read; record deviations in `docs/HARNESS_OVERRIDES.md` |
| `harness/memory/memory.jsonl` | project, private | not in the public repository; if the author supplies it, append through `scripts/memory.py` only and never commit it |

## Commands that work today

```sh
python3 scripts/memory.py digest     # project memory, only if the author supplied the private journal
make check                           # checksums + wording gate + test suite
make test                            # full test suite (about 3 min on 4 cores)
make test-fast                       # without the baseline comparison (about 1 min)
make harness-paper                   # papercheck on the accepted manuscript (passes, 4 warnings)
```

Install first: see `docs/REPRODUCIBILITY.md`, Installing. The harness table
manifest gate fails on Table II by design; the tests cover the tables instead
(`docs/HARNESS_OVERRIDES.md`, item 2).

Running an experiment needs restricted data and overwrites accepted outputs.
Read `docs/REPRODUCIBILITY.md`, procedure E, first.

## Known traps

- `analysis/core.py` is the single definition of the constants, weight draw,
  LIF update, BSC6 code, ERP-window encoder, and readout. Change science there
  only with approval; the equivalence test will fail, as it should.
- `analysis/experiment2_rawsignal.py` is a superseded experiment and a live
  library. Four experiments import it.
- Two reservoir loops were left unmerged on purpose (different floating-point
  addition order). Do not "finish the job" without real-data evidence.
- The two subject-bootstrap functions use different seeds. They are not
  interchangeable.
- Harness tools default to `manuscript/main.tex`, which does not exist. Pass
  `manuscript/main_bibm2026.tex`.
- The tests run on synthetic signals. "Tests pass" means behavior is
  unchanged. It does not mean a result was reproduced on EEG.
- Every accepted experiment, EEGNet (E3) and DEAP included, was run by the
  author and its output is committed. "Not re-run" in these docs describes the
  modernization sessions only. Do not report an accepted experiment as never
  run; see the Run record in `docs/EXPERIMENT_REGISTRY.md`.
- `tests/test_baseline_integrity.py::test_accepted_implementation_unchanged`
  fails on any edit to `analysis/*.py`. That is its job. See `docs/BASELINE.md`
  before regenerating the manifest.
- The repository's `.claude/settings.json` denies `rm -rf` only. The harness's
  `git push` deny rule was removed on 2026-11-21 (`docs/HARNESS_OVERRIDES.md`,
  item 9). Pushing still needs the author's authorization (hard rule 7). Do not
  route around a denied command. Report it.
- Do not import or run `analysis/make_fig_subject_level.py` to inspect it. It
  has no `__main__` guard, so importing it rewrites the frozen
  `manuscript/figures/imported/fig_impute_subj.pdf` (default `FIG_OUT`). If that
  happens, restore the file with `git checkout --` and re-run the checksum check.
- Session storage in cloud environments is temporary. Uncommitted work,
  including new journal entries, is lost when the session ends. Ask for
  authorization to commit before the session closes.

## Future work

New experiments and journal-extension methods follow the convention in
`docs/EXPERIMENT_REGISTRY.md` (separate IDs, separate output directory,
provenance block, verification status). They never overwrite or blend into the
accepted baseline.
