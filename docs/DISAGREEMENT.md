# Where do the expressions diverge?

From a prepared checkout run the following commands offline.

```sh
.venv/bin/python -I vital-rehearsal atlas model.scope
.venv/bin/python -I vital-rehearsal atlas comparisons.inspect
.venv/bin/python -I vital-rehearsal atlas limitations.report
```

Find row 0. Time is in seconds, pressure in mmHg and both derivatives in mmHg/s. The cosine terms cancel at every time. The remaining difference is `−2.5 E + (E V / 2)(1 + w) sin(w t)` in the source convention. At t = 0 the sine term vanishes and E is 2.5. That gives **−6.25 mmHg/s** for encoded minus analytic. The peak row is the largest absolute sampled difference, with its sign intact. Its time may change with the grid.

For a second grid, save `{"samples": 51, "duration_s": 5, "unit": "mmHg/s"}` in a fresh JSON file and pass its path with `--input`. Try changing the unit to mmHg and expect exit 2. Atlas domain errors use `state=REJECTED` and a human-readable reason. Shared machine-readable refusal codes remain a target. Do not parse the reason as a stable identifier. The Python API is `vital_rehearsal.atlas.call("comparisons.inspect", {})` with src on the import path.

This checks two expressions in a single [CC BY 3.0 encoding](../src/vital_rehearsal/BENTAL_NOTICE.txt). Both depend on time alone. The generated function receives the original initial state for unrelated fields. No integration, calibration, external model admission or qualified interpretation occurs. Compare with [the full numerical investigation](v1/FINDINGS.md).

[Explore the curve offline](EXPLORER.md) or [check the slopes on three grids](CHALLENGE.md).
