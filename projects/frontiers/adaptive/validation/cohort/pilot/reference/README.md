# Matching a lithium–sulfur cell by its relaxation voltage can fail

**F20 · Independent measurements and deadline audit · 28 December 2026**

[Plan](PLAN.md) · [Measurement method](MEASUREMENTS.md) · [Independent proof check](AUDIT.md) · [External reference test](HOLDOUT.md) · [Original pilot](../)

**After the same pulse count and ten-minute rest, two 3.4 Ah OXIS pouches agreed within 0.763 mV throughout the sampled recovery trace. Their remaining service differed by 73.13 mAh.** This occurred at 20 °C. The two traces even have the same timestamp at the end of the rest, and their earlier integrated discharges agree within 0.012 mAh. Matching a recent relaxation curve, elapsed time and preceding charge would therefore be insufficient evidence for a common ±32 mAh service capacity here.

This is a stress test on a separate measurement by [Propp et al.](https://doi.org/10.1016/j.jpowsour.2016.07.090) using [Cranfield data](https://doi.org/10.17862/cranfield.rd.3507737). **It does not refute the Zhang recovery model.** The measurements end near the first 1.5 V cutoff. The target here is the actual charge delivered from a selected **pre-cutoff rest** to that limit under continuing pulses. The model concerns accessible charge after a prior cutoff under a different load. It requires fast constant demand. Here the cells alternate loads and rests, so demand can be below the assumed recovery speed.

![At the 38th matched 1.45 A rest, the measured cells differ by at most 0.763 mV while the remaining charge differs by 73.13 mAh. The two possible common centers are separated even with a 32 mAh allowance and a sensitivity to timing of current transitions.](relaxation.svg)

## What the observer knows

There are two cell identifiers, each studied at 10, 20, 30 and 50 °C. A 0.29, 1.45 and 2.9 A pulse sequence repeats, with approximately 30 s per pulse and 600 s between pulses. We compared recoveries immediately after a middle pulse. The baseline sees just the final resting voltage. The primary observer sees 600 one-second samples from the rest. A stronger check also sees the next high-current voltage from 0 to 5 s. All observers know temperature and program position within the three-pulse sequence. Elapsed cycle count is either concealed or required to match exactly.

With independent errors bounded by ±2 mV per sample, two readings can be identical whenever every component differs by at most 4 mV. The componentwise midpoint constructs such a record. Any correct interval for both underlying traces then has to contain both delivered charges. The largest such cross-cell separation is a lower bound on required width. This is a finite counterexample search, with no inference that every other pair is separable or that the two cells represent a population.

| Temperature | End of rest alone | Full rest | Full rest plus first 5 s of next pulse | Full rest with same pulse count |
|---|---:|---:|---:|---:|
| 10 °C | 9.17 | 9.17 | 9.17 | 9.17 |
| 20 °C | 1,387.12 | 227.72 | 34.48 | 73.13 |
| **30 °C primary** | **1,354.94** | **195.54** | **118.25** | **40.95** |
| 50 °C | 2,705.75 | 386.93 | 309.64 | 0.48 |

Values are mAh. The first three columns withhold pulse count. [Every case and eligible count](cases.csv) · [critical voltage error](limits.csv) · [individual charge windows](windows.csv).

* **Primary result at 30 °C.** The full relaxation left 191 of 4,970 cross-cell pairs compatible. In 30 pairs, more than 100 mAh separated the remaining charges. Appending five seconds of the next load left nine compatible pairs and four above 100 mAh. The most separated of these was pulse 27 versus 29. A ±1.603 mV readout permits a shared record despite a 118.25 mAh difference. Keeping the true count eliminated all such large discrepancies at this temperature. Allowing just one count of disagreement admits 79.60 mAh.
* **Independent temperature challenge.** At 20 °C, 51 of 68 same-count pairs survived the full-rest voltage test. All 51 differed by more than 64 mAh. At the illustrated pulse 38 the charges were 1,182.49 and 1,255.62 mAh. Assuming only that current stays between adjacent readings during each sampling interval leaves a gap of at least 71.04 mAh. Another ±3.52 mAh per measurement could consume this last margin. At ±10 mAh, the exceedance of 64 mAh is unresolved. Appending the first five seconds of the high pulse rejected **every** same-index pair at 20 °C. There is no positive matching result on that subset.
* **Important control.** At 20 °C the two final loaded timestamps differ by 3,774.83 s. Even a 0.5 Ah/h monotone clock could change by 524.28 mAh in that time. The 73 mAh charge difference between unequal **end ages** alone cannot disprove that clock. The repeated comparisons also reuse overlapping suffixes of only two records per temperature.

The original paper describes low-plateau voltage returning to about 2.1 V during relaxation. The new question is how badly a finite voltage tolerance can conceal a difference in remaining delivered charge and what command history changes that answer.

## Check the charge convention

Integrating the eight current records against their actual timestamps gives **26.61–98.12 mAh less** than the published Table 1 capacities. Weighting every sample as one second reproduces seven of eight table entries to their displayed precision. For example, a 30 °C file has 6,597 loaded rows, representing about 6,380.70 s of loaded time. Treating each row as a full second gives 2,832.04 instead of 2,739.03 mAh. The table gives 2,830 mAh. The current-transition sensitivity is only ±2.62 mAh here. The authors' processing history and exact table provenance are unverified. This discrepancy motivates independent time and charge logs before trusting a ±10 mAh meter budget. It gives no basis to assign the same discrepancy to a different experiment. [Totals](totals.csv) · [conventions](capacity_check.csv).

## What this means for five versus fifty

An [independent interval-graph calculation](AUDIT.md) reproduced the pilot's **50** simultaneous-origin requirement on its one-second command grid. It also reproduced the optimal decision time, 173.290069 s after the target, and all deadlines on other tested grids. The printed alternatives still defeat 50 commands one millisecond earlier. The **five** staggered observations are a separate conditional guarantee. No experimental reduction in specimen count was demonstrated.

**Use an independently observed endpoint to challenge the forecast.** The [hold-out proposal](HOLDOUT.md) predicts opposite stop-time inequalities on fresh specimens and separately brackets the target using only measured end times, charge intervals, monotonicity and a specimen allowance. With a ±32 mAh allowance and ±10 mAh charge error, one trusted stop on either side of the target gives a 100 mAh bracket only if the later charge exceeds the earlier one by at most **16 mAh**, away from clipping. Passing the endpoint predictions alone can leave a much wider interval.

Retain true pulse counts, active-current timestamps and independent sensor calibration. Reassess exchangeability on the actual post-cutoff experiment before relying on its specimen budget. A linear voltage match, a similar plotted curve or agreement of rounded totals cannot replace that check.

[Reproduce offline or from eight measured traces](MEASUREMENTS.md#reproduce). Derived data and plot from Auger, Fotouhi and Longo, [Cranfield University](https://doi.org/10.17862/cranfield.rd.3507737), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
