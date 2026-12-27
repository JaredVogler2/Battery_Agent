# Which cells disappear from a rested-voltage energy test?

**Working paper · 27 December 2026 · A08–A10 and A12–A15**

[Calibration](../../projects/ageing/VOLTAGE.md) · [Reproduction](../../projects/ageing/REPRODUCE.md#transfer-and-follow-up) · [Data and calculations](../../projects/ageing/results/) · [Prior work](../../research/prior-work.md)

## Abstract

We tested how much electrical energy commercial sodium-ion cells delivered before recharge. In 164 check-ups after calendar storage, six voltage-based overestimates exceeded 0.25 Wh. All six belonged to the two cells with no records after visit six. Over identical visits, those two had 0.240 Wh mean absolute error against 0.022 Wh in seven other cells stored at the same temperature. Both also lost more full-reference energy than peers with the same assigned charge. A separate test on cycling cells gave 0.138 Wh mean error for the same voltage lookup. Using the previous error reduced average error on paired checks but breached the overestimate limit in two disjoint record samples. For small voltage changes the previous measured energy alone had lower mean error in both samples. The archive supports keeping incomplete histories in evaluations and reporting both average and extreme errors.

![Signed lookup errors for 24 cells by calendar visit](visits.svg)

**Figure 1.** Each line follows one serial. All 24 cells contribute to visits 2–6. Only 22 contribute at visits 7–8 and the previously examined ninth visit. Positive errors imply less available energy than predicted. [Figure source](figure.py)

## 1. Measurements and comparisons

We used the [Bahrke et al. study](https://doi.org/10.1039/D6EB00020G) and [TUM archive](https://doi.org/10.14459/2026mp1840745). The investigators examined degradation and discussed possible sodium plating. We study prediction errors on their archived measurements. Voltage hysteresis, temperature, capacity change, rest time and preceding current history can all matter. [Related studies](../../research/prior-work.md) examine cell variability and voltage-based energy estimation.

On arrival take the last voltage of the initial pause. Let W be delivered energy in discharge steps 11 and 12, retaining both signs. R denotes the second full reference discharge, steps 17 and 18 after recharge. Both are in Wh. R measures a different starting state and becomes available only later. The endpoint is specific to the laboratory procedure. It does not represent all energy accessible under arbitrary loads.

For 210 calendar and 315 cycling exports we checked text SHA3-512 against the pinned source manifest, serials, step sequence, channel metadata and timestamps. Cumulative counter differences agreed with the opening step energies within $10^{-7}$ Wh. A separate right-endpoint integration checks each step in mAh and Wh against its own visit's full reference as denominator. Require absolute discrepancies ≤0.5%, initial rest ≥1.9 hours and at most 0.01 mAh absolute integrated current during rest. Calendar visits 1–9 had no exclusions. Keep the earlier final-visit comparison as a secondary challenge. All check-ups in the two cycling samples have positive W. Four small step-12 sign disagreements were retained, each with less than 0.000021 Wh difference. See [cycling inputs](../../projects/ageing/results/cycling_inputs.csv), [repeat inputs](../../projects/ageing/results/repeat_inputs.csv) and [calendar counters](../../projects/ageing/results/follow_up_references.csv).

The fixed table $f$ interpolates W linearly against rested voltage among 24 first calendar visits, averaging exact voltage ties and clamping beyond the endpoints. Exclude every record of the target serial from fitting. Compare individual-row linear regression, training median and, for calendar cells, the mean at the assigned charge level. For paired records let p denote the latest eligible sampled check of that serial ending before the current start.

| Estimate | Formula | Earlier information required |
|---|---|---|
| Lookup | $f(V)$ | Calibration only |
| Previous | $W_p$ | Earlier opening discharge |
| Scaled | $R_p g(V)$, with $g$ fitted like $f$ to $W/R$ | Earlier reference discharge |
| Corrected | $W_p+f(V)-f(V_p)$ | Earlier voltage and opening discharge |

Error is estimate minus W. Average absolute or signed errors within each cell, then across cells equally. Maxima and threshold counts use individual records. Win counts compare within-cell mean absolute errors with ties within $10^{-10}$ Wh. A low average can come from large gains for just a few cells. Visits share histories and equipment. We give descriptive results without treating observations as independent replicates.

## 2. Calendar storage and incomplete histories

**A08, [planned comparison](../../projects/ageing/SEQUENCE_PLAN.md) at d068821.** All 164 intervening visits passed the raw checks. The largest integration difference was 0.0782% of reference and rests were about four hours. Fitting on other first visits completed before testing, the lookup averaged 0.05955 Wh absolute error and +0.03731 Wh signed error. The linear fit averaged 0.18186 Wh, assignment 0.14315 Wh and repeating the first measurement 0.10260 Wh. Lookup beat assignment on 12 of 24 cells and the immediately preceding measurement on only 7. Previous measurement averaged 0.04774 Wh with a 0.37504 Wh maximum overestimate. Ten lookup readings were clamped.

Lookup mean absolute error was 0.05276 Wh after storage at 25 °C and 0.07086 Wh at 45 °C. Removing implausible discharge-start temperatures outside 15–35 °C in training and testing gave 0.05885 Wh overall. Shifting every test reading by −5 or +5 mV gave 0.05605 or 0.06365 Wh. In each case at least one overestimate still exceeded 0.25 Wh. The 120-record and 20-cell minimum, 0.10 Wh mean limit and 20% improvements versus regression and assignment were met. **The maximum overestimate of 0.30620 Wh failed the screen.** [Results by visit](../../projects/ageing/results/sequence_summary.csv) · [Individual forecasts](../../projects/ageing/results/sequence_predictions.csv)

**A14, exploratory follow-up.** Hold the forecasts fixed and condition only the scoring on whether a ninth record exists. Over visits 2–6, all 24 cells have exactly five observations. Limiting scoring to the 22 with later records drops mean absolute error from 0.05534 to 0.03858 Wh and the maximum overestimate from 0.30620 to 0.16591 Wh. Restricting all of A08 to these 22 gives 154 observations and would pass all four error criteria. This comparison explains how selection can change the decision. It does not estimate missing outcomes.

| Stored at 45 °C | Assigned charge | Mean absolute error, visits 2–6 | Mean error magnitude of two matched peers | R change, visits 1 to 6 | Individual peers' R changes |
|---|---:|---:|---:|---:|---:|
| 078 | 50% | 0.25269 Wh | 0.02070 Wh | −14.53% | −1.04%, −1.16% |
| 084 | 90% | 0.22669 Wh | 0.03419 Wh | −6.43% | −1.58%, −0.98% |

All ten errors of these two cells were positive. Six exceeded 0.25 Wh across four visits and multiple channels. Both cells changed channel labels at each of these five visits. For the seven other cells at 45 °C the average absolute error was 0.02167 Wh versus 0.23969 Wh for the two with incomplete records. The archive does not identify why their records ended. Equipment changes, cell differences and test interventions remain possible explanations. No mechanism or predictive dropout model is inferred. [Cell comparisons](../../projects/ageing/results/follow_up_cells.csv) · [Matched visits](../../projects/ageing/results/follow_up_summary.csv)

## 3. Transfer from storage to cycling

[A09 and A10](../../projects/ageing/CYCLING_ENERGY_PLAN.md) were recorded at 83070b8 and [A12](../../projects/ageing/TRANSFER_HISTORY_PLAN.md) at 7b4e3cc before scoring. These are internal analysis plans. The underlying archive, A02 reference measurements and calendar results were already known. We used four files per cycling serial in ascending published MATLAB digest order, checking the separate text hashes. The 33 serials are disjoint from calibration. Twelve rests were short and one file failed integration. Of 119 eligible tests, 104 on 32 serials started after the last calibration completed on 27 October 2023 at 14:07:09 in archive time. The earliest primary test started at 14:28:36. An earlier eligible history can predate the cutoff. No later or same-visit reference enters a prediction.

**A09.** Across these 104 checks, lookup error averaged 0.13769 Wh against 0.26051 for linear regression and 0.93650 for the median. Other cells' protocol means gave 0.28407 Wh, weighting donor cells equally and permitting later measurements for retrospective context. Mean lookup bias was +0.08511 Wh. Calibration spanned 2.1170 to 3.5350 V. The 36 clamped readings averaged 0.20012 Wh error. The 68 in range averaged 0.13285 Wh and included nine of the eleven overestimates above 0.25 Wh. The largest overestimate was 0.62373 Wh on cell 077. Across all dates the lookup averaged 0.12955 Wh. Removing outlying temperatures gave 0.13538 Wh on the primary dates. [All nine protocols and subgroup results](../../projects/ageing/results/cycling_summary.csv)

**A10 and A12.** The paired comparison has 84 measurements across 32 serials. The next table includes the [A13 repeat](../../projects/ageing/REPEAT_PLAN.md), planned at 81786c1 after viewing the first sample. Units are Wh except counts.

| Sample | Estimate | Mean absolute | Signed mean | Largest overestimate | Over +0.25 | Absolute error >0.25 |
|---|---|---:|---:|---:|---:|---:|
| First | Lookup | 0.14432 | +0.09277 | 0.62373 | 11 | 12 |
| First | Previous | 0.24269 | −0.16946 | 1.75251 | 1 | 6 |
| First | Scaled | 0.09945 | +0.03735 | 0.34606 | 3 | 4 |
| First | Corrected | 0.06099 | +0.00846 | 0.33455 | 3 | 5 |
| Repeat | Lookup | 0.13809 | +0.11528 | 0.63554 | 18 | 18 |
| Repeat | Previous | 0.17851 | +0.01163 | 2.76611 | 5 | 10 |
| Repeat | Scaled | 0.08941 | +0.05505 | 0.46440 | 4 | 4 |
| Repeat | Corrected | 0.04333 | +0.03133 | 0.43457 | 5 | 6 |

A09 required 75 checks and 20 cells, A10 and A12 at least 45 pairs and 20 cells. Each required mean absolute error below 0.10 Wh, a 20% improvement over both comparators and no overestimate above 0.25 Wh. A09 beat linear and median but failed both absolute limits. A10 and A12 improved over lookup and previous by at least 20% each but exceeded the maximum overestimate. A12's average gain over each survived deleting any single scoring serial. Compared with previous alone, correction won on nine cells, tied on six and lost on 17. On 48 pairs separated by at most 90 days, scaling and correction averaged 0.09137 and 0.04951 Wh. On 36 longer gaps they averaged 0.09775 and 0.06241 Wh. The temperature filter preserved all three failures. In the previously inspected calendar visit 9 to 10 challenge on 22 serials, scaling gave 0.03354 Wh versus lookup 0.07728, previous 0.04441 and correction 0.02639 Wh. [Decisions](../../projects/ageing/results/cycling_gates.csv) · [Predictions](../../projects/ageing/results/cycling_predictions.csv)

## 4. A13 · Does a small voltage change identify reliable estimates?

Take positions 5 through 10 per serial where available. Of 183 unused cycling files on 32 serials, seven had short rests and two failed integration. Of 174 eligible checks, 157 on 30 serials met the date cutoff. There were 137 pairs. No history crossed between samples. The two samples share cells, equipment and calibration. The repeat tests different measurements, with no claim of independent replication across cells.

| Absolute voltage change | Pairs / cells | Previous MAE | Corrected MAE | Previous worst absolute | Corrected worst absolute |
|---|---:|---:|---:|---:|---:|
| First, ≤50 mV | 65 / 26 | 0.02286 | 0.02561 | 0.24433 | 0.17657 |
| First, >50 mV | 19 / 11 | 0.81294 | 0.15881 | 3.07871 | 0.55099 |
| Repeat, ≤50 mV | 111 / 27 | 0.01567 | 0.01860 | 0.19064 | 0.25742 |
| Repeat, >50 mV | 26 / 10 | 0.97293 | 0.13568 | 2.76611 | 0.43457 |

The smaller-change repeat covers 81.0% of pairs and 70.7% of eligible primary checks. It clears 50 pairs, 20 serials and half of all pairs. Both methods beat 0.05 Wh mean error. Only previous alone met the 0.25 Wh absolute limit. Correction won against it on 5 cells and tied on 10. On 31 of 111 checks the correction was effectively zero. The larger-change group included 24 of its 26 pairs from three full-range protocols. Changing group also changes the protocol mix. The corrected estimate beat previous on eight of the ten cells in this group. Both methods had large errors. The full-pair A12 screen failed again.

**A counterexample.** Over 113 days, cell 077 went from 3.51704 to 3.53973 V. W fell from 2.37343 to 2.18279 Wh. The lookup rose by 0.06679 Wh to its clamped endpoint. This increased the overestimate from 0.19064 to 0.25742 Wh. Five repeat pairs could switch groups under independent ±5 mV reading offsets. Limiting the small group to ≤40 mV kept 108 pairs and this same failure. The temperature sensitivity also retained it. The failed correction and the positive comparison for previous alone depend on a descriptive boundary selected for follow-up. **Keep full measurements.** [Paired errors](../../projects/ageing/results/repeat_summary.csv) · [Coverage](../../projects/ageing/results/repeat_coverage.csv) · [Subset decisions](../../projects/ageing/results/repeat_decisions.csv) · [Overall decisions](../../projects/ageing/results/repeat_full_gates.csv)

## 5. A15 · Counter discontinuity in an excluded file

A post hoc scan checked 559,567 adjacent intervals within steps 11, 12 and the second 17 and 18 across all 525 files. Positive changes in signed Ah-Step mean the delivered charge count moved backwards. Only one step had a backward increment above 1 mAh. In cell 077 file 9496, adjacent rows in step 11 both have DataSet 918. Over 0.227 s, State changed from 1 to 4, current went from −0.625 A to nearly zero, voltage fell from 2.882 to 1.741 V and the counters reversed by 8.331 mAh and 0.02409 Wh. Even 0.625 A sustained for that interval gives only 0.0394 mAh in magnitude. The state code's operational meaning is unverified.

The export failed integration at 0.924% of reference. Its W was 1.04178 Wh against 2.07910 Wh in the earlier repeat file 9360. Rested voltages differed by just 0.191 mV. The observed counter reversal is far smaller than that energy difference. Including this record would defeat even the small-change comparison for previous energy. **It remains excluded** under the original rule. Instrument logs and independent energy measurement are needed to distinguish a recording problem from an interrupted discharge or a cell event. [Step maxima](../../projects/ageing/results/rollback_steps.csv) · [Counts](../../projects/ageing/results/rollback_summary.csv)

## 6. Scope, next test and credit

All comparisons concern one cell model and one archive. The research thresholds are engineering screens, without a safety interpretation. A future study should preserve all early observations including discontinued cells, document reasons for withdrawal, vary prior state and rest separately, and record calibrated independent current and voltage. Test previous energy against corrected estimates on independent serials before designing a replacement for any full check. The archived study cannot show a causal effect of the measurement schedule.

Derived from Julius Bahrke et al., [Ageing data for commercial sodium-ion batteries, including Check-ups and degradation mode analysis](https://doi.org/10.14459/2026mp1840745), Technical University of Munich, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Our modifications include selection, counter differences, aggregation, forecasting, exclusions and the figure. The original investigators did not perform these comparisons.
