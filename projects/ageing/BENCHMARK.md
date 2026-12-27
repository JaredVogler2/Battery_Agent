# A02–A03 · Can a 15-minute discharge replace a full reference test?

**2026-12-27 decision — keep the complete test.** The voltage model met the internal average-error criterion. Large errors on lower-capacity cells and a failed temperature transfer make it unsuitable for sorting, warranty decisions or ending tests early. This retrospective calculation estimates charge available on the same discharge. It does not predict remaining cycles.

[Study plan](BENCHMARK_PLAN.md) · [Transfer plan](TRANSFER_PLAN.md) · [Paper draft](../../manuscripts/archive-audit/) · [Reproduce](REPRODUCE.md)

## What is lost when cells appear on both sides of a split?

We took four check-ups per serial from the [A01 index](README.md), requiring a common 30-minute constant-current interval and agreement between the instrument totals and integrated current. Of 132 selected records, 130 passed across all 33 serials and nine cycling protocols. The predictors see a voltage sample at each elapsed minute after the reference discharge starts. The target includes the subsequent low-voltage hold. We averaged absolute errors within each cell, then across cells.

| Estimate | Unseen cells | Records shuffled within protocol | Unseen protocol |
|---|---:|---:|---:|
| Median of training capacities | 105.94 | 106.29 | 109.01 |
| Nearest voltage curve, 5 min | 60.09 | 56.20 | 63.73 |
| Nearest voltage curve, 15 min | 50.00 | 42.86 | 48.36 |
| Nearest voltage curve, 30 min | 37.92 | 34.43 | 42.30 |
| Ridge regression, 15 min | 54.81 | 53.17 | 56.81 |
| Ridge using only minute 15 | 55.36 | 54.65 | 56.69 |

All errors are mAh. Each of 100 shuffles preserved the number of records per fold and protocol. On average, 96.6% of test observations had a same-serial training record. At 15 minutes, shuffled nearest-neighbor error was **14.3% lower** than the fixed cell split. The paired difference remained positive when omitting one cell at a time from the error summary (4.97–8.66 mAh, without refitting). This passed the planned split-sensitivity test. A separate, deliberately invalid control added a training twin for each of 35 eligible test records in its fold. Its 34.17 mAh error illustrates how severe contamination can look. Adding those examples also changes the neighbors available to other test records.

The magnitude depends on the choice of cells. In an exploratory check, 100 alternative cell partitions preserving protocol and record counts averaged 48.17 mAh. This implies 11.0% lower shuffled error. Preserving protocol counts of cells alone gave 47.09 mAh, or 9.0% lower shuffled error. The latter falls below the proposed 10% criterion. **There is no universal 14% correction.** Instrument and cell effects may be linked. All 37 distinct channel strings in the sample map to a single serial each.

![Error sensitivity to test partition](../../manuscripts/archive-audit/errors.svg)

## Why average error misses the engineering risk

The 15-minute ridge fit improved on the training median by 48.3% and averaged 54.81 mAh against the internal target of 62.5 mAh (5% of nameplate). However, the 95th percentile absolute error over individual records was 185.48 mAh. The largest error was 320.11 mAh. The charge put in immediately before discharge, used directly as a separate proxy, averaged 171.22 mAh absolute error.

| Measured discharge | Check-ups | Distinct cells | Ridge mean absolute error | Signed bias |
|---|---:|---:|---:|---:|
| Below 750 mAh | 6 | 5 | 182.16 | −27.17 |
| 750 to below 1,000 mAh | 20 | 10 | 114.27 | +108.10 |
| At least 1,000 mAh | 104 | 30 | 34.91 | −20.14 |

This exploratory table weights records equally within each capacity band. A cell can occur in more than one band. Bias is prediction minus measurement, in mAh. Conditioning on the measured target can introduce regression-to-the-mean effects. The relatively few degraded records make the low-capacity estimates uncertain. Overestimating capacity near a decision threshold is especially concerning.

One short constant-current discharge ended after about 25 minutes. Restoring it in the 15-minute analysis gave 56.36 mAh ridge and 50.45 mAh nearest-neighbor errors. Another record failed the current-integration check and remained excluded. At minute 15 the primary records had a median 109.7 minutes of discharge remaining. That is potential time omitted from the measurement, not demonstrated factory savings. Preparation, prior charging and any need to restore the state of charge remain.

## Cross-study check on four other CY cells

We fit the same ridge model on all 130 primary records. We then read the first reference discharge before and after each efficiency sequence in [Rehm et al.](../stationary/REFERENCE.md), with four different serials repeated across the three chamber settings. A second fit subtracted minute-one voltage to remove any constant offset. Both used only the development records for calibration.

| Chamber | Absolute voltage | Change from minute one | Training median | Rated 1,250 mAh |
|---|---:|---:|---:|---:|
| 10 °C | 57.18 | 46.42 | 21.09 | 65.41 |
| 20 °C | 34.40 | 66.10 | 50.95 | 35.55 |
| 25 °C | 29.27 | 67.27 | 57.57 | 28.93 |

Values are cell-weighted mean absolute errors in mAh. Both voltage fits underestimated every one of the 24 targets. The absolute fit failed the required 20% improvement over the training median at 10 °C. The change-based fit never passed both criteria at the same temperature. Subtracting the initial offset helped at 10 °C and worsened the two warmer comparisons. Constant offset cancellation alone does not account for changing polarization and voltage-curve shape. The nominal rating slightly outperformed the absolute fit at 25 °C. External capacities spanned only 1,168–1,236 mAh, versus 390–1,233 mAh in development. These checks share a research setting, include previously inspected outcomes and do not validate degraded cells.

## Next decision

Test on new lots spanning the low-capacity range, with randomized channels and balanced temperatures. Compare against a single voltage reading and temperature-specific baselines fitted without the test cells. Define an allowable false-accept rate at the intended application threshold before scoring. Include all short and interrupted records in the evaluation flow, with full-test fallback when a prefix is missing. Stop development if a simpler baseline remains as accurate or if the time cost of handling uncertain cases erases the benefit. No operating settings or automated rejection decisions are recommended.
