# From a reported number to its inputs

Start with the [checkout lesson](../README.md). Work on new drafts and keep the original folder intact. A seal fixes the inputs and card revision. A manifest records file hashes. Neither proves who created a folder.

## Change one assumption

Copy draft.json to two.json and set `servers` to 2. Leave the 12 fictional jobs and zero service delay unchanged. Each server gets two seconds between arrivals and needs only 1.5 seconds. The prediction is zero mean wait.

```sh
.venv/bin/python -I vital-rehearsal research seal two.json --output two-study.json
.venv/bin/python -I vital-rehearsal research run two-study.json --output runs/two
.venv/bin/python -I vital-rehearsal research inspect runs/two/*
```

Check every wait in schedule.csv. The [scheduler](../src/vital_rehearsal/scheduler.py) orders jobs by arrival then ASCII ID. Pick the server with earliest previous finish, then lowest index for a tie. Start at the later of arrival and server availability. Add service and fixed delay to get finish. Subtract arrival from start to get wait. This deterministic exercise has no sampling uncertainty or observed service data.

Now copy the original draft to wrong.json and change `time_unit` from `second` to `minute`. Try sealing it into a fresh path. Expect exit 2 and no study. Correct the unit and the values together in a new draft. Renaming a unit alone would change the meaning.

## Follow a published equation

```sh
.venv/bin/python -I vital-rehearsal research example --model bental-2006-combination --output math.json
.venv/bin/python -I vital-rehearsal research seal math.json --output math-study.json
.venv/bin/python -I vital-rehearsal research run math-study.json --output runs/math
.venv/bin/python -I vital-rehearsal research inspect runs/math/*
```

1. Read study.json for the sample count, duration, solver and tolerances. Check model-card.json for the source revision, units and limitations. The default includes 500 evenly spaced samples over 10 seconds.
2. In report.html find the final V_A in litres. Read the last V_A in trajectory.csv. The report rounds to six significant digits. Match time_s in reference.csv and compute the absolute difference. The maximum over **all** rows is the comparison column. The default methods are Radau and VODE/BDF.
3. In algebraic.csv subtract the analytic derivative from the source derivative in the same row. Take the largest absolute residual and compare with `diagnostics.source_derivative_max_abs_error_mmHg_per_s`. The [adapter](../src/vital_rehearsal/research_model.py) computes the analytic expression. The retained [source](../src/vital_rehearsal/bental_source.py) supplies the other expression. Preserve the disagreement.
4. Solver spread measures numerical disagreement for shared equations. The supported resistance multiplier range of 0.9–1.1 defines a sensitivity exercise. It provides no empirical confidence interval. Read the [findings](v1/FINDINGS.md) before interpreting any graph.

## Repeat or investigate

Run `research list --output runs/lesson` and choose one trusted bundle you created. Set `BUNDLE` to its printed directory. Keep the path quoted even if you have several attempts.

```sh
.venv/bin/python -I "${BUNDLE:?Choose one trusted bundle}/source.pyz" research run "$BUNDLE/study.json" --output runs/replay
```

Compare schedule.csv and metrics across attempts. IDs, timestamps and costs can differ. Never run an untrusted archive. For failed attempts keep stderr.log, runtime.json, study.json and result.json if present. Use `research list --output runs/lesson` to locate unfinished attempts and `research recover BUNDLE --output runs/retry` to start fresh. Replace BUNDLE with the actual path. Record discrepancies and missing outputs alongside successes.
