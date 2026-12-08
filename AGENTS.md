# Vital Rehearsal — Agent & Maintainer Operating Contract

This repository is a bounded physiology and synthetic care-process research workbench maintained by Lucas Santana ([thepianistdirector](https://github.com/thepianistdirector)).

## Project Direction (recorded 2026-12-08)

- **12-month north star** (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-north-star-8c01c0`): Build Vital Rehearsal into a reproducible multi-model physiology and synthetic care-process workbench combining CellML/Pulse physiological models (sensitivity, calibration vs confirmation) with synthetic care-process queues, versioned model applicability cards, and audited one-way coupling.
- **Primary users and contributors** (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-first-users-5db3a0`): Computational biology / physiological modeling researchers and scientific Python developers (NumPy/SciPy/CellML).
- **First stable v1.0 proof bar** (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-first-release-22ca10`): Clean end-to-end reproduction in CI, versioned model applicability cards, and strict semantic unit/quantity contracts, preserving explicit limits and zero clinical claims.
- **Hard out-of-scope boundaries** (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-out-of-scope-e39527`): Zero real patient data, zero clinical advice or dosing, no whole-body engines, and no physiology-queue coupling without qualified domain review.

## Repository Invariants

- **Canonical plan ledger**: [plan/tasks.json](plan/tasks.json) is the single source of truth for roadmap tasks and waves. Never edit [ROADMAP.md](ROADMAP.md), [TASKS.md](TASKS.md), or [plan/roadmap-export.json](plan/roadmap-export.json) by hand — update `plan/tasks.json` and regenerate them with `python3 tools/render_plan.py`, then verify with `python3 tools/validate_plan.py`.
- **Frozen lineage**: `plan/lineage/foundation-2026-09-07/` is SHA-256 pinned in [tools/validate_plan.py](tools/validate_plan.py) and must never be modified.
- **Licensing and attribution**: Application code is [AGPL-3.0](LICENSE). The admitted Ben-Tal 2006 CellML model (`src/vital_rehearsal/bental_model.cellml`) and generated Python (`src/vital_rehearsal/bental_source.py`) retain **CC BY 3.0** as documented in [BENTAL_NOTICE.txt](src/vital_rehearsal/BENTAL_NOTICE.txt). Never strip attribution or silently edit source model equations.
- **Scientific integrity**: Never weaken numerical tolerances, validation bounds, manifest checks, or privacy/clinical exclusions to make a check pass. Preserve failed and interrupted attempts rather than overwriting them.
- **Link integrity**: `tools/validate_plan.py` checks every relative Markdown link across the repository; verify before committing any documentation change.

## Verification Commands

Supported runtime: Linux x86_64, CPython 3.12, pinned `requirements.txt` (`numpy==2.2.6`, `scipy==1.15.3`). Heavy test suites and builds run in GitHub Actions CI or on the InstaBox Linux box (`t3-lab`), never on the Mac (`owner: 2026-12-07-global-heavy-commands-off-mac-291c70`).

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
