# Contributing to Vital Rehearsal

Start with the [queue lesson](README.md), [operating rules](AGENTS.md), [roadmap](ROADMAP.md), [architecture](ARCHITECTURE.md) and [experiment contract](EXPERIMENTS.md). Write code, docs and commits in English. Lucas Santana decides scope, source admission and releases.

## Choose a live task

Use the [quest map](docs/QUESTS.md) to find one observable change. For a first test, shuffle two equal arrivals and check the order. Read the current [Tanduna](https://tanduna.com/projects/vital-rehearsal) revision, prerequisites, claim, model requirements and file limits before work. Check GitHub for overlapping PRs. Claim through Tanduna before submitting there. A GitHub draft alone reserves nothing.

Use one worktree and branch per outcome. Commit the failing test first and record the failure. Include inputs, commands, observed output and limitations in a draft PR. Before merge, require green CI, maintainer review and two independent reviews from the other two provider families. For OpenAI-authored work those reviewers are Opus 5.5 and Gemini 4 Neon. Check the exact model IDs against the applicable base policy and the quest requirements. Use high effort or the stricter required level. Bind the actual author, reviewers and approvals to the PR and current head SHA. Leave unrecognised identities and missing evidence pending. The verification job skips drafts.

## Local setup & verification

Supported environment: Linux x86_64, CPython 3.12, pinned `requirements.txt` (`numpy==2.2.6`, `scipy==1.15.3`). Note that the legacy software-control CLI uses the Python standard library only, while the `research` workbench requires the pinned NumPy/SciPy environment.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
python3 tools/validate_plan.py
python3 tools/render_plan.py --check
python3 tools/validate_quests.py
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

## Keep the projections consistent

The renderer also writes [Tanduna roadmap JSON](tanduna/roadmap.json). The historical [quarter grouping](tanduna/quarter-plan.json) and [issue catalog](tanduna/quests.json) preserve earlier IDs. Use the live task page for claim and scope. Never count a draft, a closed issue or a planning review as verified completion.

Submitting a contribution does not authorize automatic merge, release, deployment, or real-world action. Do not contact people or post publicly without owner authorization. Do not post sensitive vulnerabilities, personal data, or credentials publicly; contact the maintainer privately when needed.
