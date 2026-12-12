# Could sampling explain the disagreement?

Run `.venv/bin/python -I vital-rehearsal atlas comparisons.challenge`. The [first comparison](DISAGREEMENT.md) uses two expressions. This check asks what the slope would be if a reader had only sampled pressure values.

1. Look up the observations on either side of a shared time. Subtract the earlier pressure from the later one, then divide by elapsed seconds. This estimate uses neither derivative.
2. Compare with the two expressions in mmHg/s at the center time. Repeat on grids of 21, 41 and 81 points across five seconds. Every comparison uses the same 19 interior times. Endpoints lack a neighbor on one side.
3. Compare the **largest** absolute gap to the analytic expression with the **smallest** gap to the encoded derivative. If the ranges overlap, the extremes alone cannot distinguish them. Inspect the paired points. Never extrapolate from this finite grid.

Use `--input` with `{"intervals":16,"duration_s":4}` to challenge the defaults. Finer spacing reduces truncation error for smooth curves, but subtracting similar values can amplify roundoff. A trend is numerical evidence for a given grid. Both checks use the same published source. Which expression should be interpreted in context remains an open question requiring qualified review.
