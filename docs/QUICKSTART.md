# Replay a fictional queue

Use a Linux x86_64 checkout with CPython 3.12. Once the pinned libraries are installed, run this from the repository root with a new or empty destination.

```sh
.venv/bin/python -I vital-rehearsal research demo --output runs/demo
```

Use `research list --output runs/demo` to find this attempt again. Open the printed **report** path offline. The demo seals study.json, runs one attempt and checks its bundle. Look for both `execution_state` of `COMPLETED` and `inspection.integrity` of `VERIFIED`. Even a failed attempt can have intact files. Preserve its logs and choose a fresh output directory for the next run.

In schedule.csv, job-0001 arrives at 1 s. The previous job ends at 1.5 s. One server and zero extra delay give a wait of 0.5 s. Twelve jobs spaced one second apart wait 0 to 5.5 s in half-second steps. Check the mean of 2.75 s in result.json.

## Set up and see each step

Run these commands in a fresh checkout. Installation needs a package source. The remaining four commands work offline. Keep runs/quick-check for this single attempt so the wildcard selects one folder.

<!-- quickstart-commands -->
```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -I vital-rehearsal research example --model synthetic-fcfs --output quick-draft.json
.venv/bin/python -I vital-rehearsal research seal quick-draft.json --output quick-study.json
.venv/bin/python -I vital-rehearsal research run quick-study.json --output runs/quick-check
.venv/bin/python -I vital-rehearsal research inspect runs/quick-check/*
```

Open report.html in the bundle directory in a browser. Try changing time_unit to minute on a **copy** of the draft. Sealing that copy to a fresh file should fail. Keep sealed files unchanged.

## Compare published equations

```sh
.venv/bin/python -I vital-rehearsal research demo --model bental-2006-combination --output runs/math-demo
```

Compare the last V_A in trajectory.csv with the report’s rounded final value in litres. The reference uses the same equations. Keep the source derivative warning visible. This numerical example and the fictional queue are independent educational exercises. See the [glossary](GLOSSARY.md) and [limitations](v1/FINDINGS.md).
