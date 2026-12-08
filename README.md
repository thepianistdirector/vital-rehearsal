# Vital Rehearsal

Vital Rehearsal is a reproducible multi-model physiology and synthetic care-process research workbench for computational biology researchers and scientific Python developers. Inspect rights-admitted public source models (CellML), seal immutable experiment specifications, run numerical ODE solvers and independent synthetic care-process queues, compare trajectories with explicit limitations, and export checksummed offline evidence bundles.

Maintained by Lucas Santana ([thepianistdirector](https://github.com/thepianistdirector)). [Repository](https://github.com/thepianistdirector/vital-rehearsal) · [Tanduna project](https://tanduna.com/projects/vital-rehearsal) · [Roadmap](ROADMAP.md) · [Progress](PROGRESS.md).

## Status

**Public prerelease `1.0.0rc4`** — [download release and checksums](https://github.com/thepianistdirector/vital-rehearsal/releases/tag/v1.0.0rc4). Anonymous downloads and fresh-environment execution are verified on Linux x86_64 CPython 3.12 (`numpy==2.2.6`, `scipy==1.15.3`). Active work toward stable **v1.0** focuses on clean end-to-end reproduction in CI, versioned model applicability cards (Wave 106), and strict semantic unit/quantity contracts (Wave 108), while keeping all historical software controls and limitations intact.

**Hard limits (out of scope):**
- Numerical reproduction and synthetic process engineering only — **no real patient data**, **no clinical advice or dosing**, and **no whole-body engines**.
- The admitted Ben-Tal 2006 CellML combination exposure is licensed for reuse (CC BY 3.0) and executable, with a documented source pressure-derivative inconsistency preserved and measured. It does not equal any single model from the original paper.
- Synthetic FCFS care-process scheduling runs independently; **no physiology-queue coupling** is admitted without qualified domain review.
- Human-qualified physiological interpretation review and independent external human reproduction remain pending gates (see [BLOCKERS.md](BLOCKERS.md) and [STATUS.md](STATUS.md)).

## How to run

Supported environment: Linux x86_64, CPython 3.12, `numpy==2.2.6`, `scipy==1.15.3`. See the [external first-run guide](docs/v1/FIRST_RUN.md) for offline wheel installation, report navigation, export, and recovery.

From this checkout:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python vital-rehearsal research models
.venv/bin/python vital-rehearsal research example --output draft.json
# Inspect draft.json and adjust supported numerical settings before sealing.
.venv/bin/python vital-rehearsal research seal draft.json --output study.json
.venv/bin/python vital-rehearsal research run study.json --output runs/research
```

Inspect and export the resulting bundle (including its offline `report.html`, raw CSV/JSON trajectories, and retained source archive):

```sh
.venv/bin/python vital-rehearsal research inspect BUNDLE
.venv/bin/python vital-rehearsal research export BUNDLE --output evidence.zip
```

Run the independent synthetic care-process scheduler with `research example --model synthetic-fcfs`. Use `research list` to inspect failed and unfinalized attempts, and `research recover` to rerun into a fresh attempt without overwriting prior evidence. The original exact-integer stdlib software control remains available under `models`, `example`, `validate`, `run`, `inspect`, and `list-attempts` (see [historical lineage docs](docs/lineage/2026-09-08-pre-v1/README.md)).

## Verification

```sh
.venv/bin/python -m unittest discover -s tests -v
python3 tools/validate_plan.py
python3 tools/render_plan.py --check
.venv/bin/python tools/package_cli.py /tmp/vital-rehearsal-dev.pyz
```

## How to contribute

You can contribute either through **[Tanduna](https://tanduna.com/projects/vital-rehearsal)** (pick up a scoped quest) or directly with a **GitHub pull request**:

1. Read [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md), and the [ROADMAP.md](ROADMAP.md).
2. Browse open **[`quest`](https://github.com/thepianistdirector/vital-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3Aquest)** and **[`good first issue`](https://github.com/thepianistdirector/vital-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)** tasks on GitHub (or claim a quest on [tanduna.com](https://tanduna.com)).
3. Open a focused PR with tests proving the change (failing test first for fixes/contracts) and honest reporting of checks and limitations.

High-impact contributions include versioned model applicability cards (Wave 106), semantic unit/reference-frame/quantity-kind contracts (Wave 108), standalone scheduler STRESS-DES metrics (Wave 109), rights-cleared model/reference intake (Wave 107), independent first-run reproduction reports, and qualified review of the Ben-Tal source semantics. Never submit patient records or clinical recommendations.

## Evidence, research drafts, and licensing

- Contracts & state: [v1.0 contract](docs/v1/CONTRACT.md), [Ben-Tal 2006 admission](docs/benchmarks/bental-2006/ADMISSION.md), [current state](STATUS.md), [canonical task ledger](plan/tasks.json).
- Finite research drafts: [source reproduction](research/reproduction/), [solver/parameter robustness](research/robustness/), [synthetic scheduling](research/scheduling/).
- **License**: Application code is [AGPL-3.0](LICENSE). The attributed Ben-Tal CellML model and generated Python retain **CC BY 3.0** ([BENTAL_NOTICE.txt](src/vital_rehearsal/BENTAL_NOTICE.txt)).
