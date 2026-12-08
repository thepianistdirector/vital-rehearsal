# Vital Rehearsal

**The open, tamper-evident flight recorder and verification harness for computational physiology and synthetic care-process modeling.** Public physiological model encodings can harbor undetected equation discrepancies (for example, our first admitted CellML combination exposure carries a measured source pressure-derivative inconsistency: a −6.25 mmHg/s mean signed offset, |residual| 5.09–7.41 mmHg/s over the cycle), implicit unit assumptions, dropped solver failures, and unverified extrapolations, while care-timing models stay disconnected or coupled via opaque scripts. Vital Rehearsal is built to replace weeks of fragile notebook archaeology with a 5-minute offline workflow: inspect a rights-admitted source model, seal an immutable experiment specification, enforce versioned applicability and unit contracts, run pinned numerical solvers and independent synthetic queues, and export a checksummed offline evidence bundle (`source.pyz` + raw trajectories + `report.html`) that researchers and reviewers can rerun offline and verify against checksummed manifests.

Maintained by Lucas Santana ([thepianistdirector](https://github.com/thepianistdirector)). [Repository](https://github.com/thepianistdirector/vital-rehearsal) · [Tanduna project](https://tanduna.com/projects/vital-rehearsal) · [12-Month Roadmap](ROADMAP.md) · [Progress](PROGRESS.md).

## 12-Month Direction & Current Status

- **Today (`1.0.0rc4` public prerelease):** [Download release and checksums](https://github.com/thepianistdirector/vital-rehearsal/releases/tag/v1.0.0rc4). Anonymous downloads, Linux x86_64 CPython 3.12 (`numpy==2.2.6`, `scipy==1.15.3`) execution, packaged offline reproduction, and GitHub Actions CI are verified.
- **Q1 (v1.0 foundation, in progress):** Versioned model applicability cards are merged (Wave 106, `VR-W06-01`..`03`); next come `PARTIAL` extrapolation gating and unsupported-transition rejection (Wave 106), dependency-free semantic unit/reference-frame/quantity-kind contracts (Wave 108), and adversarial archive/non-patient intake quarantine (Wave 107).
- **Q2–Q4 (full 12-month arc — see [ROADMAP.md](ROADMAP.md)):** Multi-model CellML/Pulse subsystem benchmarks, full STRESS-DES synthetic care queues (Wave 109), reproducible sensitivity & leakage-proof calibration-vs-confirmation splits (Waves 113–114), qualified-review-gated one-way coupled rehearsals over correlated synthetic cohorts (Waves 110–112), and verified-subset COMBINE/OMEX/SED-ML open-review workflows.

**Hard limits (out of scope):**
- Numerical reproduction and synthetic process engineering only — **no real patient data**, **no clinical advice or dosing**, and **no whole-body engines**.
- The admitted Ben-Tal 2006 CellML combination exposure is licensed for reuse (CC BY 3.0) and executable, with a documented source pressure-derivative inconsistency preserved, measured, and visible. It does not equal any single model from the original paper.
- The comparator uses the same model equations with a different numerical algorithm; no independent empirical reference data was obtained. Source-default R±10% cases are a numerical sensitivity neighbourhood, not a patient population or calibrated uncertainty distribution.
- Synthetic FCFS care-process scheduling runs independently; **no physiology-queue coupling** is admitted without qualified domain review.
- Every run retains its exact source archive and immutable study. Hashes detect changes, not authorship or scientific validity.
- Human-qualified physiological interpretation review and independent external human reproduction remain pending gates (see [BLOCKERS.md](BLOCKERS.md) and [STATUS.md](STATUS.md)). Paper submission and participant outreach are not authorized.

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

Contribute today via **GitHub pull requests** on the open quest issues. The [Tanduna project page](https://tanduna.com/projects/vital-rehearsal) shows the same roadmap; its tasks (one per quest in [`tanduna/quests.json`](tanduna/quests.json)) are saved as unpublished drafts awaiting the owner's publication review (see [BLOCKERS.md](BLOCKERS.md)):

1. Read [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md), and [ROADMAP.md](ROADMAP.md).
2. Browse open **[`quest`](https://github.com/thepianistdirector/vital-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3Aquest)** and **[`good first issue`](https://github.com/thepianistdirector/vital-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)** issues on GitHub — each is a small, well-scoped slice that ladders directly into our Q1–Q4 roadmap.
3. Open a focused PR with tests proving the change (failing test first for fixes/contracts) and honest reporting of checks and limitations.

High-impact contributions include versioned model applicability cards (Wave 106), semantic unit/reference-frame/quantity-kind contracts (Wave 108), standalone scheduler STRESS-DES metrics (Wave 109), safe intake quarantine (Wave 107), sensitivity & leakage-proof calibration (Waves 113–114), independent first-run reproduction reports, and qualified review of the Ben-Tal source semantics. Never submit patient records or clinical recommendations.

## Evidence, research drafts, and licensing

- Contracts & state: [v1.0 contract](docs/v1/CONTRACT.md), [Ben-Tal 2006 admission](docs/benchmarks/bental-2006/ADMISSION.md), [current state](STATUS.md), [canonical task ledger](plan/tasks.json), [publication receipt](docs/publication/v1/receipt.json).
- Finite research drafts: [source reproduction](research/reproduction/), [solver/parameter robustness](research/robustness/), [synthetic scheduling](research/scheduling/). Drafts require skeptical reproduction and qualified review before any physiological interpretation.
- **License**: Application code is [AGPL-3.0](LICENSE). The attributed Ben-Tal CellML model and generated Python retain **CC BY 3.0** ([BENTAL_NOTICE.txt](src/vital_rehearsal/BENTAL_NOTICE.txt)).
