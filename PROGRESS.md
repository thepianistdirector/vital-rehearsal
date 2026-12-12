# Vital Rehearsal — Progress

Current operational progress log. For the detailed historical release and scientific-gate ledger (required by `tools/validate_plan.py`), see [STATUS.md](STATUS.md). For owner-only gates, see [BLOCKERS.md](BLOCKERS.md).

## 2026-12-08 — Readable roadmap, next quarter planned as quests, project images

- **Owner direction** (`2026-12-08-tanduna-tanduna-oss-roadmap-depth-1ce3a8`, `2026-12-08-tanduna-tanduna-oss-publish-quarter-3dc6f5`): a description a stranger understands, a readable 3-month, 12-month, 3-year and 5-year roadmap, the next three months published as waves of quests, and Codex-made project images.
- **Roadmap horizons** now live in [plan/tasks.json](plan/tasks.json) (`vision.horizons`), are validated by `tools/validate_plan.py` and render first in [ROADMAP.md](ROADMAP.md); the README opening and the Tanduna project story carry the same text.
- **Next quarter (Dec 8, 2026 – Mar 1, 2027)**: 54 quests `VR-Q11`..`VR-Q64` (Gauntlet size S or M) in six two-week waves, created on Tanduna with repository, base commit, models and Gauntlet set. The quarter plan is **submitted, not published**: publication `tpub_3047f1e2f665f4ce9e93f30cb8e48bf8` (proposal `prp_005bb76577bd538a01881c143c8440be`) came back `CHANGES_REQUESTED` with one blocking finding (VR-Q59 export notice vs inspection) and ten advisory ones; see [BLOCKERS.md](BLOCKERS.md). Only the earlier wave-1 plan (`VR-Q03`, `VR-Q04`, `VR-Q06`..`VR-Q10`) is published. [tanduna/quests.json](tanduna/quests.json) keeps mirroring only the quests that also have GitHub issues.
- **Tanduna roadmap**: [tanduna/roadmap.json](tanduna/roadmap.json) carries the vision, the 5-year, 3-year and 12-month horizons and the four quarters in the Tanduna roadmap shape; `tests/test_roadmap_json.py` checks its shape, length limits and sync with [ROADMAP.md](ROADMAP.md). Upload waits for the `update_roadmap` tool.
- **Quarter grouping**: [tanduna/quarter-plan.json](tanduna/quarter-plan.json) records the six waves (name, dates, quest keys and task ids in order) and their dependencies, to apply in one step with Tanduna re-plan. Per the owner's update, no copies of quests are created in the meantime.
- **Images**: four illustrative images in [docs/assets/](docs/assets/IMAGES.md), generated with the Codex CLI image tool. Compressed WebP copies live in [docs/assets/tanduna/](docs/assets/tanduna/images.json) with alt text and captions in `images.json`, and are uploaded to the Tanduna page (cover first).

## 2026-12-08 — Contributor readiness & v1.0 direction

- **Owner direction recorded** (`owner-model`, scope `project:vital-rehearsal`):
  - **12-month north star**: Multi-model reproducible physiology workbench (CellML/Pulse, sensitivity, calibration vs confirmation) combined with synthetic care-process queues, versioned model applicability cards, and audited one-way coupling (`2026-12-08-vital-rehearsal-vital-rehearsal-north-star-8c01c0`).
  - **Primary users & contributors**: Computational biology / physiological modeling researchers and scientific Python developers (NumPy/SciPy/CellML) (`2026-12-08-vital-rehearsal-vital-rehearsal-first-users-5db3a0`).
  - **First stable v1.0 proof bar**: Clean end-to-end reproduction in CI, versioned model cards, and strict semantic unit/quantity contracts, keeping explicit limits and zero clinical claims (`2026-12-08-vital-rehearsal-vital-rehearsal-first-release-22ca10`).
  - **Hard out-of-scope boundaries**: Zero real patient data, zero clinical advice/dosing, no whole-body engines, and no physiology-queue coupling without qualified domain review (`2026-12-08-vital-rehearsal-vital-rehearsal-out-of-scope-e39527`).
  - **Ambition & quarterly arc directive**: Upgraded [ROADMAP.md](ROADMAP.md), [README.md](README.md), and [AGENTS.md](AGENTS.md) with a purpose-first 12-month vision, what must be true, and a full Q1–Q4 quarterly roadmap (`2026-12-08-vital-rehearsal-vital-rehearsal-ambition-direc-7da015`).
  - **Public-repo CI policy**: Confirmed GitHub Actions runs on free GitHub-hosted `ubuntu-latest` runners, not InstaBox (`2026-12-08-vital-rehearsal-vital-rehearsal-ci-github-host-47a437`).
- **License verification**: Verified `gh api repos/thepianistdirector/vital-rehearsal/license --jq .license.spdx_id` returns `AGPL-3.0` on `main`. Verbatim FSF [LICENSE](LICENSE) text preserved without modification.
- **Baseline verification (InstaBox `t3-lab`, Linux x86_64 CPython 3.12.15, NumPy 2.2.6, SciPy 1.15.3)**: 65 baseline unit tests PASS; `tools/validate_plan.py` PASS (244 canonical records, 28 waves).
- **Contributor-readiness & Q1 v1.0 PRs** (tracked in [Issue #1](https://github.com/thepianistdirector/vital-rehearsal/issues/1)):
  - T1 (`PR #2`, merged `1399cbb`): GitHub Actions Linux Python 3.12 CI workflow + `.github/review-models.json` + `tests/test_ci_config.py`.
  - T2 (`PR #3`, merged `0739707`): Ambitious 12-month vision & Q1–Q4 roadmap arc in [ROADMAP.md](ROADMAP.md) (regenerated from [plan/tasks.json](plan/tasks.json)), [AGENTS.md](AGENTS.md), [README.md](README.md), [CONTRIBUTING.md](CONTRIBUTING.md), [PROGRESS.md](PROGRESS.md), and [BLOCKERS.md](BLOCKERS.md).
  - T3 (`PR #14`, merged `5030d5f`): Scoped Tanduna contributor quests (`tanduna/quests.json`), validator/tests in CI, and matching GitHub `quest` / `good first issue` issues (`#4`–`#13`).
  - T4 (`PR #15`, Wave 106 `VR-W06-01`..`VR-W06-03`, the one initial cross-cutting task): Versioned model applicability cards (`src/vital_rehearsal/model_cards.py`) with each `card_revision` pinned to its content digest, explicit represented/omitted mechanisms, separated evidence categories (with sources) in cards and offline HTML reports, and `card_revision` bound into study seals under the new study schema `vital-research/2` (`vital-research/1` studies get a diagnostic pointing to their retained `source.pyz`). Quests `VR-Q01`, `VR-Q02` and `VR-Q05` (issues #4, #5, #8) are completed by this PR and leave the catalog.
- **Scope stop (owner, 2026-12-08 ~14:30Z)**: after the roadmap and this one task, work stops. Semantic units (`VR-W08-01`..`03`) and intake quarantine (`VR-W07-04`..`05`) remain open quests `VR-Q07` and `VR-Q08` for contributors.

## Next Roadmap Milestones (toward stable v1.0)

1. **Wave 106 (Model cards delimit scientific use)**: `PARTIAL` applicability gating and unsupported transition rejection (`VR-W06-04`..`VR-W06-05`, quest `VR-Q06`), on top of the versioned cards from PR #15.
2. **Wave 108 (Units and semantic quantities survive interfaces)**: Implement dependency-free reviewed unit conversion, reference-frame separation, and quantity-kind enforcement (`VR-W08-01`..`VR-W08-03`).
3. **Wave 109 & Wave 107**: Standalone scheduler STRESS-DES metrics and safe intake quarantine checks.

## Atlas draft · Source consistency

The [disagreement exercise](docs/DISAGREEMENT.md) compares two prescribed expressions in the same encoding. Independent replication and interpretation remain open.

## Atlas draft · Fictional capacity

The [calendar exercise](docs/CAPACITY.md) separates refusals, waits and staffing. The scenario preference depends on arrival timing and the declared comparison rule.

## Atlas draft · Selective review

The [offline exchange](docs/EXCHANGE.md) previews a bounded question and note against a versioned selection. Explicit approval creates a fresh revision. Old inputs stay available for recovery.

## Atlas draft · Local assistance

A [local classifier](docs/ASSISTANT.md) retrieves a review question with a computed observation. Its suggestion can be refused or corrected. Word similarity cannot establish a scientific result.

## Atlas draft · Local clients

The [client adapters](docs/CLIENTS.md) expose only the in-memory operations. The stdio contract is exercised by a local test client. No external client or provider integration is certified.

## Atlas draft · Local receipts

A [selective replay](docs/REPLICATION.md) records differences and unsupported comparisons separately. No outside replication is asserted.

## Atlas draft · A competing calculation

The [grid exercise](docs/CHALLENGE.md) estimates a slope directly from neighboring pressure samples. No source change, fitted parameter or external confirmation is involved.

### Read the atlas offline

An offline HTML view now follows a sample to both expressions, checks a proposed unit, and passes a selected local suggestion to packet review. A separate tab compares fictional schedules. The view carries the attribution and uses the same bounded operations as the [CLI](docs/EXPLORER.md). Interpretation and independent review remain open.
