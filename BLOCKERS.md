# Vital Rehearsal — Blockers

Owner-only decisions and external gates. Entries are listed newest first and removed once resolved.

## 2026-12-08 — Quarter plan review came back CHANGES_REQUESTED; a third review needs approval
Task/PR: Tanduna publication `tpub_3047f1e2f665f4ce9e93f30cb8e48bf8` (proposal `prp_005bb76577bd538a01881c143c8440be`, 54 quests `VR-Q11`..`VR-Q64`)   Branch: n/a
Blocked on: The paid plan review found one blocking conflict: `VR-Q59` adds a `NOTICE.txt` to exported zips without saying where, while `VR-Q15`/`VR-Q32` fail inspection on extra files and `VR-Q61` needs an unpacked export to inspect as VERIFIED. Submitted tasks are immutable, and the owner asked not to duplicate quests while Tanduna adds quest editing and re-plan.
Options: (a) Wait for quest editing or re-plan, then fix `VR-Q59` (bundle under `bundle/`, `NOTICE.txt` at the archive root, plus an unpack-and-inspect acceptance check) and the ten advisory clarifications, and approve one more plan review; (b) Approve recreating the 54 quests now with the fix and a third review.   Recommendation: (a); the grouping is ready in [tanduna/quarter-plan.json](tanduna/quarter-plan.json).
Evidence: Tanduna review `tpr_e17cd9fa8c98cd1144e939972349288a`; [PROGRESS.md](PROGRESS.md)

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
