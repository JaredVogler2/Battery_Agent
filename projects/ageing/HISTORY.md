# Can a cell's previous discharge improve an energy estimate after storage?

**A11 · Working research note · 2026-12-27**

[Analysis plan](HISTORY_PLAN.md) · [Individual estimates](results/history_predictions.csv) · [All comparisons](results/history_summary.csv) · [Screening criteria](results/history_gate.csv) · [Reproduction](REPRODUCE.md#calibration-and-history-checks)

## Summary

We tested a conventional bias correction for a rested-voltage estimate of available energy. In 22 repeatedly tested commercial sodium-ion cells, adding each cell's previous prediction error reduced mean absolute error from 0.0773 to 0.0264 Wh. Reusing the last measured energy gave 0.0444 Wh. **One cell accounted for more than the entire improvement over reusing the last measurement.** Across the other 21 cells the two methods were nearly tied, with slightly lower error for the simpler estimate. The correction merits testing on independent histories with large changes in available charge. Keep a measured reference for reserve decisions.

![The cell-specific correction had the lowest mean absolute error across 22 cells. Omitting cell 009 reversed its advantage over reusing measured energy.](results/history.svg)

**Figure 1.** Both panels use the same predictions. Only the scoring set changes. The right panel is a retrospective sensitivity check. Cell 009 remains in the primary comparison.

## Why a voltage measurement can miss energy

After rest, the terminal voltage reflects a difference in electrochemical potentials. Usable energy also depends on how much charge can pass before cutoff and on voltage losses under load. For positive discharge current, an approximate expression is

$$ W = \int_0^{Q_{\rm delivered}} [U_{\rm eq}(q,T) - I(q)R(q,T) - \eta(q,T)]\,dq. $$

Here q is discharged Ah, voltage is in V, and W is in Wh. The term η includes non-ohmic polarization. Ageing can change the available inventory, electrode utilization and losses. A single voltage value cannot resolve all of them. We observed a 0.322 Wh difference between two discharges starting only 1.79 mV apart. The [voltage-only analysis](VOLTAGE_LIMITS.md) derives the implications under explicit uncertainty assumptions. Neither the pair nor this correction establishes an electrochemical mechanism.

## Cohort and estimator

The source is the [Bahrke et al. TUM archive](https://doi.org/10.14459/2026mp1840745). Its [associated article](https://doi.org/10.1039/D6EB00020G) studies commercial layered-oxide and hard-carbon cells. We used the 22 serials with both ninth and final regular calendar checks. All had four-hour logged rests at both visits. Visits started 81.9–105.0 days apart. All ninth tests started in February 2025 and final tests in May 2025. Storage labels of 25 and 45 °C refer to the preceding storage condition. The energy measurement is signed Wh returned during the opening discharge and voltage hold before recharge, steps 11 and 12. [Calendar methods and caveats](../../manuscripts/calendar-checks/)

For target cell i, fit the [A07 lookup](VOLTAGE.md) using first visits from the other 23 cells. Call that fixed function fᵢ. It interpolates Wh linearly between adjacent voltages and clamps beyond the endpoints. Let W₉ be measured arrival Wh at visit nine, and V₉ and V₁₀ the two resting voltages. The cell-specific estimate is

$$ \widehat W_{10}=W_9 + [f_i(V_{10}) - f_i(V_9)]. $$

This adds the previous measured-minus-predicted residual to the final lookup. A stable cell-specific error would cancel. A drifting error or a steep local interpolation slope could make the estimate worse. Using W₉ requires an earlier discharge measurement.

The other-cell correction adds the mean ninth-visit residual across 21 peers. For each peer, exclude both that peer and the target cell from the first-visit fit. Thus the target's previous energy is available only to the cell-specific correction and the carry-forward comparison. No method uses the final outcome to make its estimate.

Earlier research examined [voltage hysteresis during rest](https://scispace.com/papers/hysteresis-in-sodium-ion-batteries-temperature-and-3zhyss60cbp3?utm_source=chatgpt&utm_medium=tool) and [learning from historical errors in energy estimates](https://scispace.com/papers/joule-counting-correction-for-electric-vehicles-using-fe2aeyayym?utm_source=chatgpt&utm_medium=tool). See the [literature map](../../research/prior-work.md). We test a simple correction in a specific archive. No priority claim follows.

**Analysis status.** A07 had already exposed both visits and the four largest overestimates. We recorded the comparison and thresholds at [0668cbb](https://github.com/JaredVogler2/Battery_Agent/commit/0668cbb5f225305439f764b0740784f645bcd077) before calculating correction scores. The choice of comparison was informed by these cells. These results are exploratory.

## Results

Errors are in Wh. Signed error is estimate minus measurement. All methods use the same 22 final observations. Each cell contributes once.

| Method | Mean absolute | Signed mean | Peak overestimate | Peak absolute | Cells where cell-specific correction won |
|---|---:|---:|---:|---:|---:|
| Voltage alone | 0.07728 | +0.06016 | 0.28153 | 0.28153 | 18 / 22 |
| Previous measured Wh | 0.04441 | +0.03711 | 0.42936 | 0.42936 | 8 / 22, one tie |
| Cell-specific correction | 0.02639 | +0.00442 | 0.04741 | 0.09392 | — |
| Other-cell correction | 0.07532 | +0.00418 | 0.23429 | 0.23429 | 20 / 22 |

All planned criteria passed on the full set, including mean absolute error below 0.10 Wh, at least 20% improvement over voltage alone and over carry-forward, and no overestimate above 0.25 Wh. The cell-specific correction reduced the two average errors by 65.9% and 40.6%, respectively. A small overall bias was also attainable using other cells' residuals, but that method still had a 0.234 Wh overestimate.

### What drives the improvement?

- **Cell 009.** Rested voltage fell from 2.597 to 2.129 V. Energy fell from 0.6513 to 0.2219 Wh. Carry-forward overestimated by 0.4294 Wh. The corrected estimate was 0.1976 Wh, an underestimate of 0.0243 Wh. Voltage alone already predicted 0.1970 Wh. The voltage change was 468 mV, versus at most 44 mV in the other cells. A first-visit temperature anomaly on this serial was documented in A07. Its first visit was excluded from its own calibration. The cause of the later voltage drop is unverified.
- **Deleting one cell from scoring.** The absolute-error saving on 009 was 0.4050 Wh, larger than the net 0.3964 Wh across all 22. Without 009 the correction averaged 0.02649 Wh versus 0.02608 Wh for carry-forward. It was the only single deletion that lost the 20% improvement against carry-forward. These deletions leave predictions fixed, including the donor pool.
- **Storage groups.** At 25 °C the two methods averaged 0.02496 versus 0.05361 Wh for 15 cells. At 45 °C they averaged 0.02945 versus 0.02469 Wh for seven. The correction beat carry-forward in only three of eight temperature and charge-target groups. Omitting the 25 °C, 30% group left nearly identical errors of 0.02868 and 0.02867 Wh. The largest absolute corrected error was a 0.09392 Wh underestimate on 083.
- **Selection.** The four cells that motivated the analysis (038, 039, 044, 047) had 0.04202 Wh corrected error versus 0.23731 Wh for voltage alone. Among the other 18 the corresponding errors were 0.02292 and 0.04172 Wh. Cell 009 belongs to that latter group.

## Decision

The strongest evidence is the reduction in systematic overestimation versus voltage alone. The advantage over a previous energy measurement depends on one unusually large state change. Repeated measurements share equipment, study conditions and calibration cells. Twenty-two cells cannot establish a safe reserve margin, a universal improvement or a benefit to cell life.

For a new test, specify the sampling frame before looking at errors. Include different lots and many independently observed large and small voltage changes. Keep the two reference estimators, compare matched histories with and without a previous discharge, and log channel calibration, rest, storage temperature and interventions. Assess shortfalls against an application-specific reserve requirement. A previous test may disturb storage and carries a cost.

Data from Bahrke et al. are attributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The pairings, corrections, mathematical limits and figures are secondary calculations. The original investigators have not endorsed this analysis. This draft requires independent measurements, prior-work review, human review of authorship and disclosures, and clearance before submission.
