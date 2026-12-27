# How much energy information survives a long voltage rest?

**Working paper · A28–A30 · 27 December 2026**

[Analysis plan at 2537354](https://github.com/JaredVogler2/Battery_Agent/blob/25373548fe51e01062680c7183dcc044f7d07430/projects/ageing/MEMORY_PLAN.md) · [Prior results](../chemistry-transfer/) · [Independent laboratory challenge](../a123-ageing/) · [Reproduction](../../projects/ageing/REPRODUCE.md#voltage-during-rest)

For one commercial lithium iron phosphate (LFP) model, using voltage 10 seconds into a pause reduced the mean absolute error (MAE) in predicting remaining energy by **87.3%** compared with the final voltage. The early estimate agreed with a simple pulse-position estimate in 449 of 456 observations. Results on two sodium-ion models and on [three other LFP cells](../a123-ageing/) give little support for generalizing that gain. **Every physical pause retained its original length.**

![HAIDI ambiguity by measurement time and held-file errors by temperature](timing.svg)

*Left* shows the smallest possible worst absolute error in each file, summarized across files. The curves connect seven sampled times. *Right* shows actual prediction errors, averaging four held files equally at each temperature. The two panels use different scales and error definitions. [Figure script](figure.py)

## Test population and target

The [Rehm data](https://doi.org/10.14459/2024mp1762675) include one-hour pauses during intermittent discharge. We used the 1C sequence of each of 72 files, four per model at 10, 20, 25, 30, 35 and 45 °C. HAIDI is a 1.8 Ah LFP model. HAKADI and CY are 1.5 Ah and 1.25 Ah sodium-ion models. Serial labels change across chambers for HAIDI and HAKADI. Four CY serials recur across temperatures. File counts do not establish independent cells or production lots.

The target at arrival for pulse $j$ is the net Wh delivered from the end of the pause through the remaining prescribed pulses, including pulse $j$. See the [counter and independent power checks](../intermittent-energy/). A28 uses the earlier extracts. For A29–A30 start at pulse 3 to remove the initial rest after charge and the rest after the initial short pulse. Combine step clocks on lines 75 and 76. Retain readings within 0.25 s of each designated early time and the last within 1 s of 3600 s. Check pause current, duration, final program clock and voltage against the earlier extracts. All 1,355 requested pauses were available. One HAIDI file at 45 °C had a repeated prefix. We repeated the comparison excluding it.

The one-hour values and outcomes had been examined before the plan. The within-rest comparisons were specified before scoring the new readings. Uncertainty allowances are illustrative. The archive does not establish those tolerances.

[Clock checks](../../projects/ageing/scripts/pause_times.py) · [Times and voltages](../../projects/ageing/results/pause_voltages.csv) · [HAIDI and HAKADI outcomes](../../projects/ageing/results/chemistry_inputs.csv) · [CY outcomes](../../projects/ageing/results/intermittent_inputs.csv)

## A28. A sharp limit with missing history

Consider only states in one file and give the estimator access to the entire labeled file. State $i$ has remaining energy $y_i$ and set $S_i$ of possible observed histories. The smallest achievable worst absolute error is

$$
B=\tfrac12\max_{S_i\cap S_j\ne\varnothing}|y_i-y_j|.
$$

An observation in the intersection needs the same answer for both states, which forces at least half their gap. Conversely, at any observation choose the midpoint of the minimum and maximum compatible energy. Both extremes are compatible with that observation and hence their gap is at most $2B$. This extends [A26](../chemistry-transfer/). Zero means that the labeled states with different outcomes are distinguishable under the assumed error model. It gives no accuracy guarantee for a new cell.

For each history assume an unknown common voltage offset within $\pm b$ mV and independent reading errors within $\pm a$ mV. These are bounds without a probability model. Two alternative histories with coordinate differences $d_\ell$ in mV can agree exactly when

$$
\max_\ell |d_\ell|\le 2(a+b),\qquad \max d_\ell-\min d_\ell\le4a.
$$

Indeed the offset difference must belong to $[-2b,2b]$ and every $[d_\ell-2a,d_\ell+2a]$. The inequalities express intersection of these intervals. For each positive completed pulse energy with independent relative error up to $p$ percent, require $100|x-y|\le p(x+y)$ as well.

Hide clock, starting state, pulse index and earlier history. A window of $k$ end voltages includes the current arrival. The earliest allowed voltage precedes pulse 2. Intervening energies end at pulse $j-1$. For $a=1$, $b=0$, HAIDI gave the following results.

| Voltages | Available targets | Files forcing >0.25 Wh | Same 360 targets, files forcing >0.25 Wh | Same targets, median bound (Wh) |
|---:|---:|---:|---:|---:|
| 1 | 480 | 24 | 24 | 0.4459 |
| 2 | 456 | 24 | 24 | 0.3002 |
| 3 | 432 | 24 | 12 | 0.2190 |
| 4 | 408 | 24 | 0 | 0.1501 |
| 5 | 384 | 1 | 0 | 0.1501 |
| 6 | 360 | 0 | 0 | 0.0000 |

The same-target comparison starts at pulse 7. With four voltages, including the earlier positions changes the decision in all 24 files. With six, nine files still force errors above 0.10 Wh. The worst pair is pulses 7 and 8 of MRe050 at 45 °C (0.15268 Wh). Moving 0.9 mV of each 1 mV allowance to a shared offset makes all six-reading bounds zero. At ±5 mV independent error, 11 files force more than 0.25 Wh even with six readings.

Adding ±1% energy readings eliminates **no** HAIDI pairs at ±1 mV. The largest tolerance needed for any already compatible pair was 0.45647% rounded up. Near-repeated pulse sizes carry little additional information here. The column `largest_pct` maximizes across all compatible pairs in the row. Pulse IDs identify the pair attaining the energy bound.

[Bound calculations](../../projects/ageing/scripts/rest_bounds.py) · [Cases](../../projects/ageing/results/rest_history_cases.csv) · [Summary including HAKADI and single-reading controls](../../projects/ageing/results/rest_history_summary.csv)

## A29. Timing with the same targets

The primary 10-second comparison passed all three criteria at ±1 mV. Among the 24 HAIDI files the median bound fell from 0.7532 Wh at the end to zero. All 24 bounds decreased and the count above 0.25 Wh fell from 24 to zero. The 10-second worst bound was 0.15194 Wh (MRe061, 45 °C, pulses 4 and 5). Pairing early and late values gave the same maximum. All 23 unrepaired files still improved. By 300 s every HAIDI file forced more than 0.25 Wh. Under ±5 mV all 24 already crossed that threshold at 10 s. Neither sodium-ion model forced a nonzero bound at 10 s or at the end under ±1 mV.

[Timing cases](../../projects/ageing/results/rest_timing_cases.csv) · [Summary](../../projects/ageing/results/rest_timing_summary.csv)

## A30. Forecasts on other files

For each held file, use the other three at that model and temperature. In each donor take the nearest voltage and average exact ties. For paired voltages minimize the largest of the two absolute voltage differences. Average donors equally. The position baseline uses the same pulse index, returning zero beyond a donor's sequence. The unconditional reference averages donor means. Average absolute error first within file and then equally over files. Wins use the same paired files. The forecasts may use contemporaneous or later donors.

| Model | Pauses | 10 s MAE (Wh) | End MAE | Position MAE | Files improved by 10 s |
|---|---:|---:|---:|---:|---:|
| HAIDI | 456 | 0.01546 | 0.12201 | 0.01430 | 24/24 |
| HAKADI | 451 | 0.02218 | 0.02393 | 0.02294 | 4/24 |
| CY | 448 | 0.04375 | 0.04613 | 0.04088 | 5/24 |

HAIDI passed the planned 20% improvement and majority-win tests. At recorded voltages its maximum absolute error fell from 1.38843 to 0.09348 Wh, and overestimates above 0.25 Wh fell from 39 to zero. Paired MAE was 0.01572 Wh and the unconditional MAE was 1.40250 Wh. Removing the repaired file from targets and donors gave 0.01622 Wh early MAE with 23 wins in 23 files. Agreement counts use a tolerance of $10^{-9}$ Wh.

**Instrument sensitivity.** Keep donors fixed. Test all combinations of zero and the two extreme target shifts at ±1 or ±5 mV. This grid can miss intermediate extrema. For each scalar reading we also calculated the full closed-interval range. Sort the distinct donor voltages within each donor. The estimate is constant between the pooled adjacent-voltage midpoints. Test both endpoints, every included midpoint with ties, and one point per open subinterval. At ±5 mV the HAIDI late grid gives 276 possible overestimates above 0.25 Wh versus 282 over the interval. At ±1 mV even the early reading permits three such overestimates and a peak of 0.29871 Wh. Averaging the worst absolute error per target gives 0.04031 Wh. Perturbations may differ across targets. Paired results cover only the grid.

[Forecasts](../../projects/ageing/results/rest_transfer_predictions.csv) · [All conditions](../../projects/ageing/results/rest_transfer_summary.csv) · [Algorithm](../../projects/ageing/scripts/rest_transfer.py) · [Checks](../../projects/ageing/scripts/test_memory.py)

## Interpretation and next experiment

Flat LFP voltage curves complicate state estimation ([Nejad et al.](https://doi.org/10.1109/IECON.2015.7392591)). [Che et al.](https://doi.org/10.1021/acsenergylett.4c03223) already study short-rest voltage in LFP charge estimation. Our comparison asks about remaining energy on a specific future load. The early reading may reflect polarization, load history, temperature, schedule position or equipment. The files do not isolate the mechanism.

Retain the time-resolved signal for a prospective replication. Compare blinded files from new lots with earlier calibration, independently metered Wh, varying pulse lengths and starting states. Separate the effect of *when voltage is read* from *when load resumes* using a second arm with independently varied rest duration. Report per-cell errors and extremes alongside pulse position, accumulated charge and a hysteresis-aware model. The [other laboratory result](../a123-ageing/) already rules out treating the observed benefit as universal.

M. Rehm, M. Fischer, M. Rubio-Gomez, M. Schütte, D. U. Sauer and A. Jossen, [Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025. [TUM data](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adaptations include prefix validation, time selection, derived tables, comparisons and the figure.
