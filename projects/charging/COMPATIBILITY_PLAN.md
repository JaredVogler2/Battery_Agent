# C14–C15 · Are large voltage changes the only problem?

27 December 2026 · Retrospective analysis plan. [C11–C13](../../manuscripts/voltage-timing/) found five incompatible endpoint drops under a 200 mV amplitude cap and ±0.1 mV measurement error. One early drop requires at least 300.68 mV. Simple monotonicity and convexity checks did not find contradictions at that tolerance. These observations motivate this analysis. We have seen the voltage records and previous forecasts.

## C14 · Model compatibility

For each of the same 248 rests, ask whether **all available readings** at the two-minute grid through one hour are compatible with a constant plus a nonnegative mixture of decaying exponentials. Use logged times. Keep the one record missing two intermediate readings. The initial amplitude budget is 200 mV, 302 mV, 400 mV or unrestricted. The baseline is free and all positive time constants are admissible. Use ±0.1 mV as the primary uniform error tolerance, with ±0.05, ±0.25 and ±0.5 mV as sensitivities. None is a calibrated uncertainty.

Seek explicit curves establishing compatibility and signed combinations of observations proving incompatibility across the continuous decay domain. Require a check of timing deviations and numerical error before classifying either outcome. Mark remaining cases unresolved. Compare with C13's pairwise drop, monotonicity and convexity checks. Report counts by file, the original five exceptions and evidence for the largest lower bounds. A contradiction with unlimited amplitude rules out amplitude alone as an explanation at that tolerance. Fitting the endpoint makes this a diagnostic study only. It cannot establish forecast accuracy or identify the responsible physics.

## C15 · What changes when the amplitude budget grows?

Repeat C11's fixed schedule at ±0.1 mV for the finite budgets above. Use the five prescribed initial times and at most one extra reading on the same two-minute grid. Bound best worst-case error using the same separated-pair and polynomial checks. Retain unresolved cases. Identify the first tested time with a certified error at most 1 mV, if any. Compare with the diagnostic results before drawing any conclusion about the benchmark's relevance.

The archive contains high pulse voltages. No hardware use, shortened test, operating change or claim of novelty follows from this work. Independent calibration and validation on separate records remain necessary.
