# Vital Rehearsal

**An open atlas of mathematical disagreements.** We want researchers to pinpoint where published accounts of physiology and disease diverge, test the assumptions and share unresolved questions. A separate capacity lab will let planning teams compare fictional service schedules. [Explore the vision and limits](docs/ATLAS.md).

**Why does the second job wait half a second?** Run a fictional queue offline, find the answer in a CSV row and check the arithmetic yourself. Students, teachers and scientific Python contributors can also compare two numerical methods on the same published equations.

[Try the queue](#try-the-queue) · [Check a published equation](docs/REPLAY.md) · [Find a first contribution](docs/QUESTS.md) · [Roadmap](ROADMAP.md) · [Tanduna](https://tanduna.com/projects/vital-rehearsal)

## Try the queue

From a clean source checkout on Linux x86_64 with CPython 3.12, install the pinned libraries once. This step needs a package source. For the separate rc4 archive with offline wheels, use the [release guide](docs/v1/FIRST_RUN.md).

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

The rest runs offline. Use fresh names and an unused output directory. The final wildcard selects the single attempt from this lesson.

<!-- queue-walkthrough -->
```sh
.venv/bin/python -I vital-rehearsal research example --model synthetic-fcfs --output draft.json
.venv/bin/python -I vital-rehearsal research seal draft.json --output study.json
.venv/bin/python -I vital-rehearsal research run study.json --output runs/lesson
.venv/bin/python -I vital-rehearsal research inspect runs/lesson/*
```

Open the printed bundle’s **report.html** and follow **schedule.csv**. One server handles 12 jobs in arrival order. Each arrives one second after the last and needs 1.5 seconds of uninterrupted service.

| Job | Arrival (s) | Start (s) | Finish (s) | Wait (s) |
|---|---:|---:|---:|---:|
| job-0000 | 0 | 0 | 1.5 | 0 |
| job-0001 | 1 | 1.5 | 3 | 0.5 |
| job-0011 | 11 | 16.5 | 18 | 5.5 |

Job 1 must wait for job 0. Its wait is `max(1, 1.5) − 1 = 0.5 s`. The waits increase by half a second, so their mean is `(0 + 5.5) / 2 = 2.75 s`. Check `metrics.mean_wait_s` in **result.json**. Try predicting the mean for two servers before [changing a draft](docs/REPLAY.md).

**Read both signals.** `COMPLETED` describes execution. `VERIFIED` checks file integrity and the study seal. A failed attempt can also pass inspection. Keep the whole folder, including diagnostics and the retained runner.

## What you can trust

- This is educational software. Use fictional jobs and the supplied mathematical example only. No patient records, care advice, diagnosis, treatment or real interventions.
- The Ben-Tal 2006 CellML combination is one published encoding. The methods share equations and a known derivative discrepancy. [See the numerical evidence](docs/v1/FINDINGS.md). Empirical validity and independent human reproduction remain unestablished.
- The queue runs separately. Versioned cards are bound to studies. Full semantic unit checks and automatic source admission remain [targets](ROADMAP.md). [Release 1.0.0rc4](https://github.com/thepianistdirector/vital-rehearsal/releases/tag/v1.0.0rc4) predates the checkout’s card schema.

## Target for 30 November 2027

The queue teaches the first check. Our [12-month goal](ROADMAP.md) is one offline archive for three reviewed, rights-cleared mathematical models and seeded synthetic cohorts. Each model needs verified units, an explicit list of unsupported cases and an independent reproduction receipt. Today only the Ben-Tal encoding is admitted for bounded numerical replay. The queue stays separate pending qualified review of any proposed mapping.

## First contribution

Try a tie. Reverse two simultaneous arrivals in a synthetic fixture and check that ASCII job ID still decides their order. Read [VR-Q87](https://tanduna.com/projects/vital-rehearsal/quests/tsk_35c35213d7d00b493d15bafdfd467027) and [CONTRIBUTING.md](CONTRIBUTING.md) before claiming work. The [quest map](docs/QUESTS.md) groups 47 active items into six demonstrations and records replacements.

## Evidence and stewardship

Lucas Santana maintains this project. [Progress](PROGRESS.md) · [Gates](BLOCKERS.md) · [Evidence ledger](STATUS.md) · [Contract](docs/v1/CONTRACT.md) · [Admission](docs/benchmarks/bental-2006/ADMISSION.md) · [Release receipt](docs/publication/v1/receipt.json) · [Source study](research/reproduction/) · [Sensitivity study](research/robustness/) · [Queue study](research/scheduling/)

Application code uses [AGPL-3.0](LICENSE). The CellML model and generated Python retain [CC BY 3.0 attribution](src/vital_rehearsal/BENTAL_NOTICE.txt). [Project illustrations](docs/assets/IMAGES.md) are conceptual.
