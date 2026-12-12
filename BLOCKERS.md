# Vital Rehearsal — Blockers

Owner-only decisions and external gates. Entries are listed newest first and removed once resolved.

## 2026-12-11 — Public plan visible, maintainer edits unverified

The earlier review request for publication `tpub_3047f1e2f665f4ce9e93f30cb8e48bf8` is historical. The [corrected plan](tanduna/quarter-plan.json) and replacement publication `tpub_31781889b552c6d2351eec56d1967578` are visible. VR-Q74 supersedes Q32 and Q59 and puts the notice inside the sealed bundle. Do not recreate the original tasks or repeat the paid review. Public reads cannot establish write permission. Recheck revisions and claims before applying any [quest map](docs/QUESTS.md) changes.

## 2026-12-08 — Clarify Pulse scope vs "no whole-body engines" boundary
Task/PR: [PR #3](https://github.com/thepianistdirector/vital-rehearsal/pull/3) (`AGENTS.md`, `ROADMAP.md`, `CONTRIBUTING.md`)   Branch: `task/T2-contributor-ready-docs`
Blocked on: Owner clarification resolving a wording tension between two 2026-12-08 recorded rules: the 12-month north star (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-north-star-8c01c0`) names "CellML/Pulse physiological models" (and `VR-W01-01` compares a pinned Pulse case), whereas the out-of-scope rule (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-out-of-scope-e39527`) says "no whole-body engines" (while [ARCHITECTURE.md](ARCHITECTURE.md) only rejects a *bespoke* whole-body simulator).
Options: (a) Narrow the exclusion to "no bespoke whole-body simulator; upstream Pulse allowed only for bounded subsystem validation cases"; (b) Drop Pulse from the 12-month north star and keep physiology focused on CellML subsystem models.   Recommendation: (a) — matches [ARCHITECTURE.md](ARCHITECTURE.md) and keeps `VR-W01-01` consistent without expanding scope to bespoke whole-body simulation; wording left verbatim from the owner ledger until Lucas decides.
Evidence: [AGENTS.md](AGENTS.md), [ARCHITECTURE.md](ARCHITECTURE.md) (line 367), `owner-model` ids `2026-12-08-vital-rehearsal-vital-rehearsal-north-star-8c01c0` and `2026-12-08-vital-rehearsal-vital-rehearsal-out-of-scope-e39527`

## 2026-12-08 — Qualified domain reviewer & external human reproduction for final v1.0 acceptance
Task/PR: `VR-W01-07`, `VR-W05-06`, `VR-W05-07`   Branch: `main` (`v1.0.0rc4`)
Blocked on: A qualified cardio-respiratory modeling reviewer to assess Ben-Tal 2006 source semantics/pressure-derivative wording, plus an independent external researcher reproducing `v1.0.0rc4` (and final `v1.0`) outside the maintainer's host. No participant outreach or public claims are authorized without Lucas's approval.
Options: (a) Keep `v1.0.0rc4` clearly marked prerelease / qualified review pending while completing technical v1.0 proof items (CI, versioned model cards, semantic units); (b) Authorize external reviewer outreach once the v1.0 technical proof bar is complete.   Recommendation: (a) now, then review (b) with Lucas when Wave 106/108 v1.0 proof PRs have landed.
Evidence: [docs/v1/CONTRACT.md](docs/v1/CONTRACT.md), [STATUS.md](STATUS.md)
