# Contributing to Vital Rehearsal

[One-command offline demo](docs/QUICKSTART.md) · [Glossary](docs/GLOSSARY.md)

Welcome! Vital Rehearsal is an AGPL-3.0 open-source research workbench aimed at computational biology / physiological modeling researchers and scientific Python developers (`NumPy` / `SciPy` / `CellML`).

Before starting work, read [README.md](README.md), [AGENTS.md](AGENTS.md), [ROADMAP.md](ROADMAP.md), [ARCHITECTURE.md](ARCHITECTURE.md), and [EXPERIMENTS.md](EXPERIMENTS.md). Project code, docs, and commits are in English. Lucas Santana ([thepianistdirector](https://github.com/thepianistdirector)) is the project owner and decides scope, releases, and source admission.

## Ways to contribute

1. **Via GitHub PR (available now)**: Pick an open [`quest`](https://github.com/thepianistdirector/vital-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3Aquest) or [`good first issue`](https://github.com/thepianistdirector/vital-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) issue, branch from `main`, implement a small vertical slice with tests, and open a pull request.
2. **Via [Tanduna](https://tanduna.com/projects/vital-rehearsal)**: The project page carries the published quests, organised in waves of about two weeks. The roadmap in Tanduna's format lives in this repository as [tanduna/roadmap.json](tanduna/roadmap.json); it goes onto the page once Tanduna's roadmap upload is available. The full quarter (54 quests in six waves, Dec 8, 2026 to Mar 1, 2027) is submitted and appears there once its plan review passes. Each quest lists its goal, steps, acceptance criteria, allowed paths, the exact check to run and the models allowed to implement it.

## Local setup & verification

Supported environment: Linux x86_64, CPython 3.12, pinned `requirements.txt` (`numpy==2.2.6`, `scipy==1.15.3`). Note that the legacy software-control CLI uses the Python standard library only, while the `research` workbench requires the pinned NumPy/SciPy environment.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
python3 tools/validate_plan.py
python3 tools/render_plan.py --check
.venv/bin/python tools/package_cli.py /tmp/vital-rehearsal-dev.pyz
```

Keep scratch outputs under ignored `runs/` or `.cache/`, never in a parent directory or tracked path. Optional HTML report browser checks use `tools/verify_report.mjs` / `tools/verify_research_report.mjs` with an existing Chromium; Node/Chromium are not production dependencies.

## Working with the canonical plan

[plan/tasks.json](plan/tasks.json) is the canonical task ledger. [ROADMAP.md](ROADMAP.md), [TASKS.md](TASKS.md), and [plan/roadmap-export.json](plan/roadmap-export.json) are generated views — edit `plan/tasks.json`, regenerate with `python3 tools/render_plan.py`, and verify with `python3 tools/validate_plan.py`. Never modify the frozen lineage snapshot under `plan/lineage/foundation-2026-09-07/`. [STATUS.md](STATUS.md) records the detailed historical evidence and release gates; [PROGRESS.md](PROGRESS.md) tracks ongoing milestone progress; [BLOCKERS.md](BLOCKERS.md) records owner-only decisions and external gates.

## Standards and hard boundaries

- **Test-first and minimal diffs**: Include a reproducing test that fails before your fix/contract change and passes after. Keep PRs focused and well-scoped.
- **Honest evidence**: Report exact commands, actual passes/failures, source/license notices, and explicit limitations. Never weaken tolerances, contracts, or privacy/safety guards to make a test pass.
- **Strict exclusions**:
  - Reject real patient records, identifiers, and controlled-access clinical datasets. Synthetic data is not de-identified patient data.
  - No diagnosis, clinical guidance, dosing recommendations, whole-body engines, surgical instructions, pathogen enhancement, or wet-lab automation.
  - No physiology-queue coupling without explicit qualified domain review.
  - Keep admitted source model code (`src/vital_rehearsal/bental_source.py`, `src/vital_rehearsal/bental_model.cellml`) unchanged unless a separately reviewed model revision is explicitly admitted.
- **Licensing**: Original contributions must be compatible with [AGPL-3.0](LICENSE). Keep third-party licensing and attribution intact (including **CC BY 3.0** in [BENTAL_NOTICE.txt](src/vital_rehearsal/BENTAL_NOTICE.txt)). Cite research precisely without copying non-permitted paper text or datasets.

## High-priority contribution areas (toward stable v1.0)

- **Versioned model applicability cards (Wave 106)**: Immutable card revisions, explicit represented vs omitted mechanisms, separated evidence categories, partial applicability handling, and unsupported transition rejection.
- **Semantic units & quantities (Wave 108)**: Reviewed dimensional conversions, reference-frame separation (e.g., absolute vs gauge pressure), quantity-kind preservation, and error-budget accounting.
- **Standalone care-process scheduler (Wave 109)**: Deterministic event tie-breaking, STRESS-DES metrics, warm-up/observation windows, and known-answer benchmarks.
- **Source & data intake hygiene (Wave 107)**: Quarantine checks for unsafe archives, provenance records, and patient-derived rejection checks.
- **Qualified review & external reproduction**: Cardio-respiratory modeling review of the Ben-Tal pressure-derivative / normalization audit, independent external runs of [FIRST_RUN.md](docs/v1/FIRST_RUN.md), and accessibility audits of offline HTML reports.

Submitting a contribution does not authorize automatic merge, release, deployment, or real-world action. Do not contact people or post publicly without owner authorization. Do not post sensitive vulnerabilities, personal data, or credentials publicly; contact the maintainer privately when needed.
