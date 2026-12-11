# Vital Rehearsal

[One-command offline demo](docs/QUICKSTART.md) · [Glossary](docs/GLOSSARY.md)

![Stylised heart and lung circulation loops sending a pressure waveform into a sealed glass evidence cube](docs/assets/cover.png)

**Vital Rehearsal lets researchers rerun a published computer model of the heart and lungs, or a simulated care queue, and lets anyone else check whether the same inputs reproduce the reported outputs.** Every run is sealed, every failure is kept, and everything needed to check it fits in one offline folder; the goal is that a stranger can rerun it on their own laptop in about five minutes.

Maintained by Lucas Santana ([thepianistdirector](https://github.com/thepianistdirector)). [Repository](https://github.com/thepianistdirector/vital-rehearsal) · [Tanduna project](https://tanduna.com/projects/vital-rehearsal) · [Roadmap](ROADMAP.md) · [Progress](PROGRESS.md).

## Who it is for

- **Researchers** who build or reuse physiology models and want their results to be checkable by others.
- **Scientific Python developers** (NumPy, SciPy, CellML) who like careful numerical tooling.
- **Reviewers, editors and students** who need to check a computational claim without trusting the author's notebook.

## What works today

- One published heart-lung model (Ben-Tal 2006, from the CellML model repository) reruns with two independent numerical solvers. A hidden inconsistency in its published encoding is measured and shown in every report: a −6.25 mmHg/s mean signed offset in a pressure derivative, |residual| 5.09–7.41 mmHg/s over the cycle.
- A simple, fully synthetic care queue (first come, first served) runs on its own.
- Every study is sealed before it runs; every attempt, including failed and interrupted ones, is kept; every result is a checksummed offline folder with raw data and an accessible `report.html`.
- Versioned model cards say what each model covers and leaves out, and are bound into each sealed study.
- `1.0.0rc4` prerelease for Linux x86_64 and CPython 3.12; GitHub Actions CI checks every non-draft pull request.

## What does not exist yet

Only one physiology model is admitted. Units are not yet checked at every boundary, model files have no machine-checked paper trail, and the care queue cannot be linked to physiology (that needs a qualified domain reviewer first). No outside lab has reproduced a release yet.

## How you can help

Pick a quest on the [Tanduna project page](https://tanduna.com/projects/vital-rehearsal) or a [`quest` issue on GitHub](https://github.com/thepianistdirector/vital-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3Aquest): each one is small, test-first and fits in one pull request. You can also rerun a bundle on your machine and report any difference, or, if you are a physiology modeller, review a model card. Start with [CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap at a glance

The full plan, generated from [plan/tasks.json](plan/tasks.json), is in [ROADMAP.md](ROADMAP.md).

**Next 3 months (planned as 54 quests in six two-week waves; the same roadmap is in [tanduna/roadmap.json](tanduna/roadmap.json)).**
- *December 2026* — **Anyone can install and check it** (Dec 8–21) and **Model cards guard every run** (Dec 22–Jan 4): a setup check, a quickstart CI keeps honest, stable error codes, and each report shows what its model covers and leaves out.
- *January 2027* — **Units are checked at every boundary** (Jan 5–18) and **Every model file has a paper trail** (Jan 19–Feb 1): wrong units, reference points or quantity kinds are refused before a run; every model file shows its origin, licence and transformations.
- *February 2027* — **Failures and drift cannot hide** (Feb 2–15) and **Care queues match hand-worked answers** (Feb 16–Mar 1): failures end with named reasons and raw diagnostics, bundles can be compared number by number, and the care queue is checked against hand-worked answers.

**12 months.** Q1 builds the trustworthy foundation above. Q2 (Mar–May 2027) admits two more heart, lung or circulation models and makes sensitivity and calibration honest. Q3 (Jun–Aug 2027), after qualified review, links synthetic care timing to physiology across synthetic cohorts. Q4 (Sep–Nov 2027) makes one archive reproduce everything offline, exports community formats (COMBINE/OMEX, SED-ML) and adds outside-lab reproduction receipts.

**3 years.** Model repositories and journals accept a Vital Rehearsal bundle as the reproducibility artefact; dozens of models carry versioned cards and machine-checked units; a public registry lists independent reproductions. Checking a model claim takes minutes instead of weeks.

**5 years.** A community-run open standard for credible computational physiology and synthetic care-process rehearsal, with linked subsystem models, qualified-review records and automatically produced credibility evidence. Trust in a computational physiology result becomes something anyone can verify.

## What it looks like

| | |
|---|---|
| ![From model source to sealed experiment, two solvers, a sealed bundle and an independent laptop reproducing the same waveform](docs/assets/how-it-works.png) | ![Illustrative mock of the offline report with overlapping trajectories, a tolerance band and status badges](docs/assets/report-mock.png) |
| How a run travels: model source → sealed study → two solvers → sealed bundle → independent rerun. | Illustrative mock of the offline report. |
| ![Synthetic care queues with a delayed lane lined up against a pressure waveform](docs/assets/care-queue.png) | |
| The synthetic queue runs independently. Linking its timing to physiology requires qualified domain review. | |

Images are illustrative and were generated with Codex; see [docs/assets/IMAGES.md](docs/assets/IMAGES.md).

## Hard limits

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

Quests live on the [Tanduna project page](https://tanduna.com/projects/vital-rehearsal). The next three months are planned as 54 small, test-first quests in six two-week waves, each with acceptance criteria, allowed paths and the exact check to run; that quarter plan is submitted and becomes visible there once its plan review passes, while the first wave-1 quests (`VR-Q03`, `VR-Q04`, `VR-Q06`..`VR-Q10`) are already published. The earlier quests are also open as [`quest`](https://github.com/thepianistdirector/vital-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3Aquest) and [`good first issue`](https://github.com/thepianistdirector/vital-rehearsal/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) issues on GitHub ([`tanduna/quests.json`](tanduna/quests.json) mirrors them).

1. Read [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md), and [ROADMAP.md](ROADMAP.md).
2. Pick one quest, branch from `main`, and write a failing test first.
3. Open a focused PR with the test output and honest reporting of checks and limitations.

Independent first-run reproduction reports and qualified review of the Ben-Tal source semantics are especially valuable. Never submit patient records or clinical recommendations.

## Evidence, research drafts, and licensing

- Contracts & state: [v1.0 contract](docs/v1/CONTRACT.md), [Ben-Tal 2006 admission](docs/benchmarks/bental-2006/ADMISSION.md), [current state](STATUS.md), [canonical task ledger](plan/tasks.json), [publication receipt](docs/publication/v1/receipt.json).
- Finite research drafts: [source reproduction](research/reproduction/), [solver/parameter robustness](research/robustness/), [synthetic scheduling](research/scheduling/). Drafts require skeptical reproduction and qualified review before any physiological interpretation.
- **License**: Application code is [AGPL-3.0](LICENSE). The attributed Ben-Tal CellML model and generated Python retain **CC BY 3.0** ([BENTAL_NOTICE.txt](src/vital_rehearsal/BENTAL_NOTICE.txt)).
