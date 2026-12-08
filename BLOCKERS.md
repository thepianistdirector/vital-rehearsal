# Vital Rehearsal — Blockers

Owner-only decisions and external gates. Entries are listed newest first and removed once resolved.

## 2026-12-08 — Tanduna tasks are unpublished drafts; they need a connected repository, model settings and publication
Task/PR: Tanduna project `vital-rehearsal` (7 tasks mirroring [tanduna/quests.json](tanduna/quests.json))   Branch: `main`
Blocked on: The public project page carries the roadmap story and links. The 7 tasks (acceptance criteria, scope paths, verification, acceptance workflow) are saved as unpublished maintainer drafts with internal status READY; the public page shows "Open tasks 0" until they pass Tanduna's web publication review. Their planning requirements stay INCOMPLETE on two fields only the owner can set: (1) the connected GitHub repository (`tanduna_repositories_candidates` returns "No repository choice is available. Open /app/projects/new to authorize GitHub"), and (2) the allowed and recommended models for contributors. Tanduna bug seen earlier: `tanduna_projects_search` with an empty query failed with Cloudflare error 1102 at 2026-12-08T14:17Z (fixed ~14:55Z per the Tanduna root).
Options: (a) Authorize the GitHub repository in Tanduna's browser flow, set repository and model requirements on the 7 tasks, then approve them in the web publication flow; (b) keep the tasks unpublished and contributions on GitHub.   Recommendation: (a), with no model restriction beyond what Tanduna requires.
Evidence: [tanduna/quests.json](tanduna/quests.json), Tanduna task ids `tsk_c0834fd1…` (VR-Q03) through `tsk_4e9c753f…` (VR-Q10)

## 2026-12-08 — Clarify Pulse scope vs "no whole-body engines" boundary
Task/PR: [PR #3](https://github.com/thepianistdirector/vital-rehearsal/pull/3) (`AGENTS.md`, `ROADMAP.md`, `CONTRIBUTING.md`)   Branch: `task/T2-contributor-ready-docs`
Blocked on: Owner clarification resolving a wording tension between two 2026-12-08 recorded rules: the 12-month north star (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-north-star-8c01c0`) names "CellML/Pulse physiological models" (and `VR-W01-01` compares a pinned Pulse case), whereas the out-of-scope rule (`owner: 2026-12-08-vital-rehearsal-vital-rehearsal-out-of-scope-e39527`) says "no whole-body engines" (while [ARCHITECTURE.md](ARCHITECTURE.md) only rejects a *bespoke* whole-body simulator).
Options: (a) Narrow the exclusion to "no bespoke whole-body simulator; upstream Pulse allowed only for bounded subsystem validation cases"; (b) Drop Pulse from the 12-month north star and keep physiology focused on CellML subsystem models.   Recommendation: (a) — matches [ARCHITECTURE.md](ARCHITECTURE.md) and keeps `VR-W01-01` consistent without expanding scope to bespoke whole-body simulation; wording left verbatim from the owner ledger until Lucas decides.
Evidence: [AGENTS.md](AGENTS.md), [ARCHITECTURE.md](ARCHITECTURE.md) (line 367), `owner-model` ids `2026-12-08-vital-rehearsal-vital-rehearsal-north-star-8c01c0` and `2026-12-08-vital-rehearsal-vital-rehearsal-out-of-scope-e39527`

## 2026-12-08 — Authenticated Tanduna MCP publication (`tanduna.*`)
Task/PR: [Issue #1](https://github.com/thepianistdirector/vital-rehearsal/issues/1) (T3 / `VR-W05-09`)   Branch: `main`
Blocked on: Two separate prerequisites: (1) authenticated `tanduna.*` MCP access in this session, and (2) explicit owner authorization for the exact regenerated native packet and quests catalog to be published (distinct from authentication alone; prior `docs/publication/v1/authorization.json` covered the historical rc4 packet whose `canonicalExportSha256` predates subsequent `plan/roadmap-export.json` updates).
Options: (a) Once MCP access is available, regenerate the native packet from the merged head with `tools/prepare_tanduna_publication.py`, confirm authorization for the exact packet and `tanduna/quests.json`, and publish; (b) Keep contributor quests live on GitHub (`quest` issues + `tanduna/quests.json`) and defer native Tanduna writes.   Recommendation: (a) — keep GitHub quests active immediately, regenerate the packet after merge, and publish only once both authentication and exact publication authorization are confirmed.
Evidence: [docs/publication/v1/receipt.json](docs/publication/v1/receipt.json), [tools/prepare_tanduna_publication.py](tools/prepare_tanduna_publication.py), [STATUS.md](STATUS.md)

## 2026-12-08 — Qualified domain reviewer & external human reproduction for final v1.0 acceptance
Task/PR: `VR-W01-07`, `VR-W05-06`, `VR-W05-07`   Branch: `main` (`v1.0.0rc4`)
Blocked on: A qualified cardio-respiratory modeling reviewer to assess Ben-Tal 2006 source semantics/pressure-derivative wording, plus an independent external researcher reproducing `v1.0.0rc4` (and final `v1.0`) outside the maintainer's host. No participant outreach or public claims are authorized without Lucas's approval.
Options: (a) Keep `v1.0.0rc4` clearly marked prerelease / qualified review pending while completing technical v1.0 proof items (CI, versioned model cards, semantic units); (b) Authorize external reviewer outreach once the v1.0 technical proof bar is complete.   Recommendation: (a) now, then review (b) with Lucas when Wave 106/108 v1.0 proof PRs have landed.
Evidence: [docs/v1/CONTRACT.md](docs/v1/CONTRACT.md), [STATUS.md](STATUS.md)
