# When two discharge landmarks cease to track a hidden load

**F16 · Independent transfer and meter reconstruction · 28 December 2026**

[First plan](PLAN.md) · [Reserve plan](RESERVE.md) · [Masking and digests](SEAL.md) · [Equations](METHODS.md) · [Data and replay](SOURCES.md) · [Earlier result](../)

**The timing result failed to transfer.** On repeated driving discharges the error in measured branch redistribution was **58.12 mS** using the two landmarks and **3.05 mS** predicting no change. On a second set the errors were 34.70 and 4.49 mS. A different test, concealing one branch meter, found a useful but narrow result. Subtracting the two visible branch currents from the pack column worked on repeated profiles. Its error rose to **30.38 mS** when the profile changed.

## What changed from the resistor study

The earlier [Cui analysis](../) used nominal external resistor assignments on individual cylindrical cells under a repeated stress test. Here, [de la Vega Hernández et al.](https://doi.org/10.1038/s41597-025-06229-5) recorded a Panasonic NCA pack with three parallel strings of twelve cells each. We scored **88 measured discharges from this one pack**. There was no assigned leakage intervention. Current redistribution gives an independent check on what timing can reveal when one branch is unobserved. A change in the recorded meter reading could reflect genuine redistribution, instrumentation, or both. **No sensitivity or false-alarm rate for internal shorts can be inferred.**

We used two pilot files outside scoring. Each of 22 later blocks contained two capacity checks (C) and two driving discharges (W, a repeated WLTP demand). Alternating blocks went to the first transfer, leaving 11 untouched blocks for the second test. We declared the methods locally and recorded voltage-only predictions before opening current columns in each set. The protocol, archive and current scale were known. The second comparison used lessons from the first. The reserve shares instruments and interleaves ages with the first set. It is a within-pack replication. All scores use recorded windows with no imputed failures, no fitting on the reserve and no claim of independent samples.

## 1 · Timing versus changing current share

For each string use the mean cell voltage. Time the interval from 4.00 to 3.50 V. Take the difference in nominal charge between two discharges and divide by the voltage integral on the shorter leg. Compare this prediction against the **change in measured branch charge in excess of a third of the three-branch sum**, normalized by each leg's own voltage integral. Units are mAh/(V h), or mS on the mean-cell voltage scale. At 3.7 V, 10 mS corresponds to 37 mA. This is an equivalent current contrast. A conductance across the entire twelve-cell string would have a different voltage scale.

The unmodified Cui pulse detector gave paired landmarks on **0/66** capacity pairs and **16/66** driving pairs. It signalled ≥10 mS on 15 of those 16, while none of the matching observed contrasts crossed that cut. The declared adaptation interpolated descending crossings on C and averaged crossings at matched phases of the repeated driving profile on W. This changes how the two states are located. We use the entire relevant stage offline.

| Set and load | Eligible of 33 | Zero MAE | From start | Two landmarks | Largest two-landmark error | False / missed at 10 mS |
|---|---:|---:|---:|---:|---:|---:|
| First C | 30 | 4.37 | 4.48 | 4.47 | 11.79 | 0 / 1 |
| First W | 24 | 3.05 | 36.41 | 58.12 | 328.69 | 13 / 1 |
| Reserve C | 33 | 5.68 | 5.75 | 5.73 | 21.29 | 0 / 5 |
| Reserve W | 28 | 4.49 | 21.64 | 34.70 | 98.77 | 15 / 2 |

Errors in mS. The two-state estimate had to beat both controls on both loads with at least 80% coverage per load. It lost to zero in every row. Rotating the first set's branch labels while keeping the same windows changed the estimate's MAE only from 4.47 to 4.57 mS on C and 58.12 to 58.50 mS on W. The first W set also missed the coverage requirement. [First scores](scores.csv) · [reserve scores](reserve/scores.csv) · [first pulse check](pulse.csv) · [reserve pulse check](reserve/pulse.csv).

**Why it fails.** On the first W set, changes in actual metered charge between nominally matched states alone contributed a mean absolute **46.90 mS** to the signed error decomposition. Replacing nominal current by the integrated branch mean still gave 46.95 mS MAE. Dropping the worst block (374) leaves timing at 21.01 mS. Unmatched raw driving-voltage crossings give 1,013 mS on 30 pairs. The waveforms can cross the lower level during transient dips at very different accessible charges. On C, the three timing predictions within a block were almost the same. Even an oracle choosing the best common additive correction in every block leaves 3.56 and 5.09 mS on the two sets. The common pack voltage conveys little information about which branch carried a larger fraction here. [Decomposition](decomposition.csv) · [first common corrections](common.csv) · [reserve corrections](reserve/common.csv).

## 2 · Withhold a real branch reading

For the reserve test the target uses **only the withheld branch meter** relative to the supplied nominal current on each voltage window. This avoids putting the other two meter readings into both the target and its predictor. The C→W challenge uses 640 mA as the reference on both legs. All methods use the same recorded voltage windows within each comparison. The full-resolution current methods get more information than timing.

![Log-scale comparison. Pack minus two peers wins among fully withheld methods on repeated profiles but fails across profiles. Interpolating the difference to peers helps on driving loads but loses slightly to direct interpolation on constant demand.](transfer.svg)

* **Fully withheld.** Subtraction beat both pack/3 and the voltage method in aggregate MAE on C (3.33 versus 5.88 and 6.67 mS) and W (1.90 versus 4.51 and 30.89 mS). It beat pack/3 in 6 of 11 C blocks and 8 of 10 eligible W blocks. Maximum errors were 9.00 and 3.79 mS. There were four false 10 mS crossings and no misses on C, one false crossing and one miss on W. Across C→W, subtraction lost to pack/3 in every block. Every transition overestimated the observed increase, despite all 32 crossing the correct 10 mS cut. On the reserve the pack column minus the branch sum averaged **−147.6 mA on C and −31.8 mA on W** over full discharges, averaging stages equally. A changing discrepancy of this size is enough to explain the failure. The subtraction identity is exact for the interval readings. The responsible sensor or recording process remains unknown.
* **Sparse readings.** Retain about 1.56% of target readings, one in 64 plus endpoints, at most 20.50 s apart. Interpolate the target's difference from the other two strings' mean and add that mean back. Compared with straight interpolation this cut W error from **9.58 to 2.39 mS** and C→W from **10.27 to 1.90**. It lost on C, **0.163 versus 0.133**, failing the universal criterion. On W it also lost to full withholding with subtraction. At a half-step grid shift, W went from 14.73 to 3.32 and C from 0.193 to 0.213. On complete W stages, without landmark selection, the values were 6.49 and 1.91 on 31 pairs. Additional target measurements have a clear use here only with the right comparison and operating profile.

[Held-out summaries](reserve/comparison.csv) · [blocks](reserve/comparison_blocks.csv) · [sampling](reserve/sampling.csv) · [current discrepancies](reserve/closure.csv)

## What the meters leave unresolved

If each channel can have an unknown additive error in its interval mean, current conservation forces a minimum allowance. Giving each channel **10 mA beyond this minimum** lets zero true change in excess share fit 29 of 30 first C pairs, 24 of 24 first W, 28 of 33 reserve C and 26 of 28 reserve W. This is a per-comparison feasibility result, with no common calibration model across overlapping windows. In a separate ranking stress test, allowing the withheld branch target to drift independently by ±5 mA per leg can reverse both repeated-profile MAE wins of subtraction over pack/3. A stable offset reused on both legs has much less effect. [Bounds and assumptions](METHODS.md) · [sensitivity](reserve/uncertainty.csv).

**Decision.** Reject the two-voltage clock as a general estimator of redistribution in this pack. Keep subtraction as a same-profile cross-check on recorded channels and the sparse peer comparison as a candidate for offline filling of dynamic gaps. Neither establishes actual leakage or safe online detection. A decisive experiment needs an independent calibrated branch reference, sensor timing and balancing logs, repeated profiles in randomized order and known shunt states, including zero. Measure the residual between total and summed currents before evaluating any threshold. A higher-quality sensor reference could also overturn the apparent meter rankings.

[Run the tests and source replay](SOURCES.md). Data derivatives credited to de la Vega Hernández, Ortega Redondo and Riba Ruiz, [CORA.RDR V3.0](https://doi.org/10.34810/data2395), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
