# C11–C12 · What can one more voltage reading buy?

27 December 2026 · Retrospective plan before computing the noisy bounds or evaluating the new comparisons. We know the [C10 results](../../manuscripts/voltage-recovery/) and earlier voltage analyses using these files. We inspected time coverage. Of 248 eligible rests, 247 have all intermediate samples within 0.1 s of the two-minute grid. One lacks the 16 and 46 minute samples. This is a numerical benchmark, with no physical change to test duration.

## C11 · Mathematical limit under bounded error

Use C10's nonnegative exponential mixture with an unknown constant and total initial amplitude at most 200 mV. For each available reading allow ±0.1 mV error. This illustrative tolerance is unverified on the equipment. Predict the underlying value at sixty minutes. Compare the original five times (2, 4, 6, 8 and 10 min) with those times plus one exact-grid reading at each of 12, 14, …, 58 min. Also test ±0.05, ±0.25 and ±0.5 mV as sensitivities.

For each sample set seek lower bounds from pairs indistinguishable with allowed error and upper bounds from linear combinations plus an offset. Check the interval across the continuous decay domain with outward rounding or exact arithmetic. Identify the earliest tested time, if any, supporting an error guarantee of at most 1 mV. Do not infer monotonicity, unrestricted optimal sampling or actual instrument accuracy from the tested grid. Retain any undecided cases.

## C12 · Does the model describe measured voltage?

Use the seven C10 files and its eligibility rules. Do not fit to target outcomes. Apply the C11 upper-bound estimators for ±0.1 mV using the logged observations nearest each available time within 0.1 s. Primary summary uses the same 247 complete rests at all times. Repeat with all available observations at each time. Use the one-hour recorded voltage as the evaluation endpoint. Report bias, mean absolute error, maximum and fraction within 1 mV, with results by file. Compare with carrying forward the last reading and a straight line through the last two available selected readings. These simple controls and the theoretical estimator use only the specified samples.

Include both the mathematical error and allowances for time deviations and target measurement error before reporting an apparent contradiction. A violation challenges the combined model, amplitude cap, timing and tolerance assumptions. Report different charge histories separately. Compare the theoretical crossing time, if one exists, with observations and the simple controls. For an empirical follow-up require all seven files to have maximum error no greater than 1 mV and mean error at least 20% below both controls at that crossing. Measurements within files are dependent. This check cannot establish safety or a universal guarantee on real cells.

The archive includes high observed pulse voltages. Analyze the historical measurements only. No prototype, controller change, early test termination, or claim of novelty is part of this comparison.
