# Vital Rehearsal — Agent & Maintainer Operating Contract

This repository is an open, tamper-evident physiology and synthetic care-process research workbench maintained by Lucas Santana ([thepianistdirector](https://github.com/thepianistdirector)).

## Project Direction & 12-Month Ambition (recorded 2026-12-08)

- **Purpose & 12-month north star** (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-north-star-8c01c0`, `2026-12-08-vital-rehearsal-vital-rehearsal-ambition-direc-7da015`): Turn weeks of fragile notebook archaeology, hidden equation defects, and silent parameter extrapolation into a <5-minute offline reproducible evidence bundle. Over 12 months (see the full Q1–Q4 arc in [ROADMAP.md](ROADMAP.md)), build Vital Rehearsal into the open verification harness combining multi-model reproducible physiology (CellML/Pulse, sensitivity, leakage-proof calibration vs confirmation) with standalone STRESS-DES synthetic care-process queues, versioned model applicability cards, semantic unit/quantity contracts, and qualified-review-gated one-way coupling over correlated synthetic cohorts.
- **Primary users and contributors** (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-first-users-5db3a0`): Computational biology / physiological modeling researchers and scientific Python developers (NumPy/SciPy/CellML).
- **First stable v1.0 proof bar** (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-first-release-22ca10`): Clean end-to-end reproduction in CI, versioned model applicability cards, and strict semantic unit/quantity contracts, preserving explicit limits and zero clinical claims.
- **Hard out-of-scope boundaries** (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-out-of-scope-e39527`): Zero real patient data, zero clinical advice or dosing, no whole-body engines (see [BLOCKERS.md](BLOCKERS.md) for pending Pulse subsystem wording clarification), and no physiology-queue coupling without qualified domain review.

## Repository Invariants

- **Canonical plan ledger**: [plan/tasks.json](plan/tasks.json) is the single source of truth for the 12-month vision, quarterly arc, and 244 roadmap task records. Never edit [ROADMAP.md](ROADMAP.md), [TASKS.md](TASKS.md), or [plan/roadmap-export.json](plan/roadmap-export.json) by hand — update `plan/tasks.json` and regenerate them with `python3 tools/render_plan.py`, then verify with `python3 tools/validate_plan.py`.
- **Frozen lineage**: `plan/lineage/foundation-2026-09-07/` is SHA-256 pinned in [tools/validate_plan.py](tools/validate_plan.py) and must never be modified.
- **Licensing and attribution**: Application code is [AGPL-3.0](LICENSE). The admitted Ben-Tal 2006 CellML model (`src/vital_rehearsal/bental_model.cellml`) and generated Python (`src/vital_rehearsal/bental_source.py`) retain **CC BY 3.0** as documented in [BENTAL_NOTICE.txt](src/vital_rehearsal/BENTAL_NOTICE.txt). Never strip attribution or silently edit source model equations.
- **Scientific integrity**: Never weaken numerical tolerances, validation bounds, manifest checks, or privacy/clinical exclusions to make a check pass. Preserve failed and interrupted attempts rather than overwriting them.
- **Link integrity**: `tools/validate_plan.py` checks every relative Markdown link across the repository; verify before committing any documentation change.

## Verification & CI Policy

Supported runtime: Linux x86_64, CPython 3.12, pinned `requirements.txt` (`numpy==2.2.6`, `scipy==1.15.3`). Because this repository is public, GitHub Actions CI runs on GitHub's free hosted runners (`runs-on: ubuntu-latest`), not InstaBox (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-ci-github-host-47a437`). Heavy test suites and builds run in GitHub Actions CI or on the InstaBox Linux box (`t3-lab`), never on the Mac (`owner: 2026-12-07-global-heavy-commands-off-mac-291c70`).

```sh
python3 tools/validate_plan.py
python3 tools/render_plan.py --check
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python tools/package_cli.py /tmp/vital-rehearsal-check.pyz
```

## Contribution & PR Workflow

- One bounded task per branch, worktree, and PR, test-first (capture failing check before implementing).
- Update [PROGRESS.md](PROGRESS.md) when state changes; record owner-only decisions or gates in [BLOCKERS.md](BLOCKERS.md).
- Keep all code, documentation, and commits in English. Never commit secrets, change repository settings, force-push `main`, incur unapproved spend, or make unauthorized public claims.
- Every PR requires green CI and cross-family review approvals on the pushed head before merge.

## Before commissioning any audit

Use the trusted default branch and run `python3 -I tools/review_bound.py preflight PLAN.json` for the exact PR, commits, author and planned reviewers. Stop if the consumer, supported runtime and effort, owner comment path or fresh review-bound status is missing. Follow the [receipt contract](docs/REVIEW_BOUND.md). A successful preflight grants no authority to launch, spend, waive checks or add another round.
