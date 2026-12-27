# Can a discharge forecast rely on a later quality check?

**Working paper · A16–A17 · 27 December 2026**

[Plan at 07e6949](https://github.com/JaredVogler2/Battery_Agent/blob/07e69497a51095d3d3847a76b296c872510c03cb/projects/ageing/AVAILABILITY_PLAN.md) · [Earlier study](../energy-transfer/) · [Code](../../projects/ageing/scripts/availability.py) · [Reproduction](../../projects/ageing/REPRODUCE.md#forecast-timing-and-pulse-tests)

For the recorded counter target, carrying forward the last measured energy had mean absolute error below 0.006 Wh when the rested voltage changed by at most 50 mV, both before and after applying a later agreement check. The **largest** absolute error in that subgroup in the pooled archive changed from 0.054 Wh after screening to 1.037 Wh using eligibility known at rest. A single previously flagged file accounts for this difference. The archive cannot establish whether that file measures a real drop in accessible energy.

## 1. Design

We extended the [Bahrke et al. archive](https://doi.org/10.14459/2026mp1840745) analysis of CY_18650-12P-Na sodium-ion cells to all 818 cycling exports. The third sample comprises positions 11 onward by ascending published MATLAB digest within serial, after samples of 132 and 183 files. The 503 new records share cells and instruments with earlier work. We checked SHA3-512 hashes of text files, serials and start times. No duplicate export, missing discharge or overlapping check on a serial was found. [New inputs](../../projects/ageing/results/availability_inputs.csv) · [All file checks](../../projects/ageing/results/availability_checks.csv)

The target $W$ is net energy delivered before recharge on steps 11 and 12. Take voltage $V$ at the end of the initial pause, requiring ≥1.9 hours and ≤0.01 mAh absolute throughput. A later check compares right-endpoint integration of current and power with step counters for 11, 12 and the second 17 and 18. Require discrepancies ≤0.5% of the full reference discharge in Ah and Wh. Use this check for **completed histories** throughout. For the current test use it only in the retrospective screen.

Fit $f(V)$ to $W$ and $g(V)$ to $W/R$ on 24 other cells' first calendar visits. Here $R$ is energy on the second full reference discharge. Average exact voltage ties, interpolate linearly and clamp at endpoints. Require target starts after calibration ended on 27 October 2023 at 14:07:09 in archive time. Take the latest eligible check $p$ of the same serial completed before the target starts, including earlier dates. For A16 use only the third sample's histories. For the pooled diagnostic reselect histories across all samples. No prediction uses a current discharge or reference.

Report mean absolute error (MAE) within cells, then average cells equally. Threshold counts and maxima refer to individual forecasts. Repeated checks, different visit intervals and unequal protocol mixes preclude a simple independent-trial interpretation.

## 2. A16 · Remaining measurements

Of 503 checks on 29 serials, 21 had short pauses and one failed integration. Among 481 retained checks, 431 met the date requirement and 427 had eligible histories. The later check removed no additional target after the cutoff in this sample.

| Estimate | MAE, Wh | Maximum absolute error, Wh | Errors above +0.25 Wh | Absolute errors above 0.25 Wh |
|---|---:|---:|---:|---:|
| Lookup $f(V)$ | 0.12349 | 0.65956 | 49 | 50 |
| Previous $W_p$ | 0.02951 | 1.89586 | 3 | 7 |
| Scaled $R_p g(V)$ | 0.08109 | 0.52766 | 0 | 1 |
| Corrected $W_p+f(V)-f(V_p)$ | 0.01793 | 0.51228 | 2 | 3 |

Correction met the A12 size requirement of 45 pairs and 20 cells, averaged below 0.10 Wh and reduced MAE by 85.5% versus lookup and 39.2% versus previous. Both gains survived deleting any one scoring serial. Against previous, nine cells improved, eight tied and twelve worsened. The 0.512 Wh overestimate on MJBRe069 file 8808 breached the 0.25 Wh limit. **The overall comparison failed.**

| Absolute voltage change | Pairs / cells | Previous MAE, Wh | Corrected MAE, Wh | Previous worst absolute, Wh | Corrected worst absolute, Wh |
|---|---:|---:|---:|---:|---:|
| ≤50 mV | 401 / 25 | 0.00486 | 0.00625 | 0.07314 | 0.12093 |
| >50 mV | 26 / 12 | 0.28005 | 0.09725 | 1.89586 | 0.51228 |

Both estimates passed the A13 small-change check here. It required at least 50 pairs, 20 cells and half the pairs, MAE below 0.05 Wh and no absolute error above 0.25 Wh. Both had large misses among the 26 larger changes, satisfying the separate comparison requiring at least ten larger changes. The median interval for small changes was 17.68 days. Restricting to 40 mV kept 399 pairs. Four of 427 pairs could switch groups under independent ±5 mV offsets. Restricting training, histories and targets to 15–35 °C at discharge start left the decisions unchanged. This sensitivity uses a temperature observation at discharge. [Coverage](../../projects/ageing/results/availability_coverage.csv) · [Overall decisions](../../projects/ageing/results/availability_full_gates.csv) · [Subset tests](../../projects/ageing/results/availability_decisions.csv)

## 3. A17 · Timing and the exceptional record

Pooling all 818 files on 33 cells includes earlier inspected outcomes. Forty pauses were short and four files failed integration. Of 774 eligible checks, 692 met the date requirement and 691 had histories on 32 cells. Using the pause alone for target eligibility brought back one check after the cutoff, yielding 693 tests and 692 pairs. All had recorded outcomes.

| Small changes only | Pairs / cells | Previous MAE, Wh | Corrected MAE, Wh | Previous worst absolute, Wh | Corrected worst absolute, Wh |
|---|---:|---:|---:|---:|---:|
| Later check required | 623 / 28 | 0.00437 | 0.00544 | 0.05424 | 0.12093 |
| Eligible at rest | 624 / 28 | 0.00544 | 0.00651 | 1.03732 | 1.03732 |
| Eligible at rest, integral target | 624 / 28 | 0.00659 | 0.00759 | 1.01417 | 1.01417 |

MJBRe077 files 9360 and 9496 differ by just 0.191 mV (3.547741 to 3.547550 V), both beyond the calibration ceiling. The correction is zero. Recorded $W$ falls from 2.07910 to 1.04178 Wh. In step 11 of 9496, DataSet 918 repeats across a state change from 1 to 4. The delivered counter moves backwards by 8.331 mAh in 0.227 s. This was the sole repeated ID and the sole step with a backward increment above 1 mAh across 857,438 within-step intervals in 3,272 steps. The [earlier audit](../energy-transfer/) documents the current interruption. The increment itself is far too small to account for the energy difference. Integrating recorded power instead gives 1.06492 Wh for that discharge. This alternative shares the instrument and changes only the scored outcome. [Predictions and prior IDs](../../projects/ageing/results/availability_predictions.csv) · [Errors by subset and definition](../../projects/ageing/results/availability_summary.csv)

**Decision.** Keep full discharge measurements. A future evaluation should retain every forecast issued at rest, classify interruptions separately and measure the delivered load independently. Seek state definitions and instrument event logs for 9496. Neither a physical failure rate nor the error on a completed uninterrupted discharge can be inferred from this case.

J. Bahrke et al., [study](https://doi.org/10.1039/D6EB00020G) and [TUM data](https://doi.org/10.14459/2026mp1840745), 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We extracted measurements, integrated signals, linked histories and calculated errors.
