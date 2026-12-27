# Can the average discharge voltage rise while the voltage at equal delivered charge falls?

**Working paper · A34–A38 · 27 December 2026**

[Original plan at 082b324](https://github.com/JaredVogler2/Battery_Agent/blob/082b324615a3296bdfcadb2e89ae8ee3a8628f0d/projects/ageing/CAPACITY_PLAN.md) · [Corrected chronology at 48d0ee1](https://github.com/JaredVogler2/Battery_Agent/blob/48d0ee1caeb4004da7f4896b2d87ec81f727a27b/projects/ageing/REVERSE_PLAN.md) · [Data and license](../../projects/ageing/A123_DATA.md) · [Reproduce](../../projects/ageing/REPRODUCE.md#paired-capacity-tests)

In three A123 lithium iron phosphate (LFP) cells the first confirmed drop below 80% of initial energy occurred at the same observed visit as the drop below 80% of initial capacity. Yet **117 of 220 later discharges** showed a higher mean voltage over the entire discharge and a lower mean voltage over the same delivered ampere-hours (Ah). The lost low-voltage end of a discharge can change the sign of the comparison. Report both windows before interpreting a mean-voltage trend.

![Voltage changes in SN0030 and number of sign reversals that persist under bounded measurement errors](windows.svg)

*Figure 1.* A uses the mean of two within-arm comparisons against cycle zero in one illustrative serial. Lines connect observed visits. B counts individual later discharges across three serials. Current gain and voltage allowances are illustrative, with fixed recorded endpoints. [Figure script](figure.py) · [Measurements used](../../projects/ageing/results/a123_capacity_window_cases.csv) · [Error sensitivity](../../projects/ageing/results/a123_capacity_window_robustness.csv)

## 1. Context and population

[Dubarry, Harris and Wittman](https://scispace.com/papers/a-mechanistic-investigation-of-the-relationship-between-b2bwciv02ccw?utm_source=chatgpt&utm_medium=tool) already address the relationship between capacity retention and energy retention. [Ceraolo et al.](https://scispace.com/papers/experimental-evaluation-of-aging-indicators-for-lithium-iron-56dwjjtiuq?utm_source=chatgpt&utm_medium=tool) study several LFP ageing indicators. Our narrower questions concern repeat variation, truncation of the delivered-charge interval, tolerances for opposite voltage signs, and prediction between two recorded diagnostic procedures. We screened those papers at abstract level.

[Anselma et al.](https://doi.org/10.1016/j.apenergy.2021.116440) investigated hybrid vehicle energy management. Their [Borealis v1.1 measurements](https://doi.org/10.5683/SP3/23MFNE) include repeated full discharges labeled 1Ca and 1Cb, here A and B, and hybrid pulse power characterization (HPPC). We previously examined [HPPC records](../a123-ageing/). Each of three nominal 2.5 Ah cells followed a different vehicle power profile. The new files concern those same cells. They do not isolate profile effects.

[File inventory](../../projects/ageing/a123_capacity.tsv) · [Raw parser](../../projects/ageing/scripts/capacity_extract.py) · [All decisions and extracts](../../projects/ageing/results/a123_capacity_audit.csv) · [Pairs](../../projects/ageing/results/a123_capacity_pairs.csv)

### Selection and accounting

- From 241 CSV exports, six repeated measurement tables leave 235 distinct discharges. Pair by serial, measurement ID and folder cycle with A before B. Five A tests have no partner. Of 115 pairs, two include interruption or instrument messages. Exclude those two by default. The remaining 113 pairs include three initial and 110 later visits.
- Use the change in the cycler's sign-reversed Wh and Ah counters from the initial rest to the last discharge row of step 28 or 39. Verify zero starting counters. Independently sum $-V I\,\Delta t/3600$ and $-I\,\Delta t/3600$ at right endpoints on the step clock, with seconds as time unit. The first interval starts at step time zero. Repeated times contribute zero. No capacity file exceeded 0.040 Wh or 0.0125 Ah difference. A common instrument still supplies both calculations.
- For unflagged tests discharge current stayed within 0.0033 A of −2.5 A and final voltages were 2.4995–2.5000 V. The nominal current stays fixed as the cell ages. Its rate relative to remaining capacity rises. First discharge temperatures across the files span approximately 19.47–24.94 °C. Starting state, temperature and age are entangled.
- Use unweighted means over visits within each serial, then weight the three serials equally. Report counts without weighting. Cycles denote repeated driving profiles in folder names. Use the two full discharges at each visit as repeated measurements. They share history, testing order and equipment. No independent sample size of 220 cells is implied.

## 2. A34. Repeatability and threshold crossings

B delivered more energy in **104 of 113** pairs. The equally weighted mean B−A was +0.01161 Wh and the mean absolute difference was 0.01547 Wh. Mean voltage was higher on B in 111 pairs. The starting case temperature change averaged +0.026 °C, much smaller than the source's stated sensor accuracy. Test order was fixed, so the design cannot separate conditioning from order and instrument effects. Five absolute differences exceeded 0.040 Wh, all on SN0756. Integration gave four. At cycle 8400 a 0.04010 Wh counter difference became 0.03977 Wh by integration.

| Serial | Clean pairs | Previous check | First below 80% | Next check confirming it |
|---|---:|---:|---:|---:|
| SN1140 | 28 | 3,300 | 3,600 | 3,900 |
| SN0756 | 42 | 6,600 | 6,900 | 7,200 |
| SN0030 | 43 | 10,500 | 10,800 | 11,100 |

For each metric use its own first pair as reference, requiring two consecutive observed values strictly below 80%. The table agrees for Wh and Ah, pair means, A and B alone, both measurement methods and including warned pairs. No confirmed series was censored. The SN1140 cycle-3900 folder and header agree but the counter field repeats 3600. Excluding that visit leaves the first below-threshold observation unchanged and moves confirmation to 4200. Between-visit crossing times are unknown.

[Repeat differences](../../projects/ageing/results/a123_capacity_repeats.csv) · [Crossing audit](../../projects/ageing/results/a123_capacity_life.csv)

## 3. A35. Capacity as a proxy for energy

Let $W$ and $Q$ be the mean pair energy and capacity, and $V=W/Q$ the corresponding charge-weighted mean voltage. Subscript 0 denotes the initial pair. The retention gap in percentage points is $100(Q/Q_0-W/W_0)$. Its largest absolute value was 1.574 points by counter and 1.600 by integration, both at SN1140 test 1217. The difference between the two repeat-specific gaps there was just 0.016 points by counter. The two-point criterion and matching 80% crossings both passed in these histories.

Using current measured $Q$ and initial $V_0$ to reconstruct $W$ gave 0.03524 Wh mean absolute error (MAE). Using the preceding visit's voltage ratio gave 0.00659 Wh. The corresponding integrated errors were 0.03560 and 0.00666 Wh. No overestimate exceeded 0.25 Wh. **Current Ah requires the complete discharge.** These are reconstructions. A threshold agreement on three serials cannot justify substituting Ah for Wh in general.

The symmetric accounting identity is

$$
W-W_0=\tfrac12(V+V_0)(Q-Q_0)+\tfrac12(Q+Q_0)(V-V_0).
$$

Alternatively, integrate over the common charge interval for A and B separately, then average their energy changes. The remainder is work in the unmatched tails. The symmetric voltage term and common-window energy change had opposite signs in **60 of 110** integrated pair comparisons. Their largest absolute difference, 0.22776 Wh, occurred on SN1140 at cycle 8400. Each convention sums to the same total change. They answer different questions.

[Changes](../../projects/ageing/results/a123_capacity_changes.csv) · [Retention scores](../../projects/ageing/results/a123_capacity_retention.csv) · [Algorithm](../../projects/ageing/scripts/capacity_pairs.py)

## 4. A36 and A37. Which test can be used for a forecast?

**A36 has zero eligible visits.** Of 115 pairs, 114 match an HPPC recording and every one ended before that HPPC began. One pair lacks a matching pulse file. A same-visit HPPC forecast of the earlier discharge would use future information. We kept this null result and recorded [A37](../../projects/ageing/REVERSE_PLAN.md) after seeing the initial test order and some raw counter values.

A37 asks the reverse question. Index consecutive eligible matched visits on the same serial by $j-1,j$. Let $H_j$ denote net HPPC energy from the first complete half-hour pause to file end, including future return charge. Forecast $\widehat H_j=H_{j-1}W_j/W_{j-1}$. The current pair ended 4,364 to 8,273 seconds before HPPC across eligible visits including initial calibration. Require [A32 eligibility](../a123-ageing/) and rebuild prior histories for each sensitivity. Evaluation is conditional on completion.

| Predictor on 105 later visits | MAE (Wh) | Bias (Wh) | Worst absolute (Wh) | Over / under by >0.25 Wh |
|---|---:|---:|---:|---:|
| Previous HPPC value | 0.10871 | +0.10620 | 0.55500 | 10 / 0 |
| Previous ratio with pair Wh | 0.04009 | −0.02082 | 0.13960 | 0 / 0 |
| Previous ratio with pair Ah | 0.03934 | −0.01689 | 0.14456 | 0 / 0 |
| Previous ratio with A alone, Wh | 0.03985 | −0.02086 | 0.13777 | 0 / 0 |
| Initial Wh ratio held fixed | 0.33028 | −0.33004 | 0.77598 | 0 / 78 |
| Add change in pair Wh to previous HPPC | 0.04827 | −0.03630 | 0.17345 | 0 / 0 |

Bias is estimate minus outcome. The primary Wh comparison passed against persistence with a 63.12% reduction, three serial wins and no overestimate above 0.25 Wh. Its per-serial MAE was 0.04307 Wh (SN1140, 26 visits), 0.05028 (SN0756, 39) and 0.02694 (SN0030, 40). Integration gave 0.03496 Wh overall. Dropping the count mismatch gave 0.04065 Wh. Both the Ah control and the first discharge alone achieved slightly **lower** nominal MAE. There is no evidence of a forecasting advantage from repeating the discharge here.

Requiring meter agreement on both procedures and both sides removes two cycle-zero calibrations, leaving 22 later observations on one serial. This fails the coverage requirement. Exploratorily allowing each cell's first meter-qualified visit as reference restored 78 later visits across three serials and gave 0.04553 Wh MAE with one 0.33125 Wh underestimate. Selection affects the age gap as well as the files. No independent benefit or safety margin follows.

[Chronological forecasts](../../projects/ageing/results/a123_capacity_predictions.csv) · [All scores](../../projects/ageing/results/a123_capacity_summary.csv)

## 5. A38. Why the sign can change

This exploratory analysis follows the discrepancy in A35. Work separately within A and B using step-clock integrals. Every unflagged later discharge delivered less charge $q$ than its original $Q_0$. Write $P$ for the initial trace's mean voltage through $q$ Ah, $T$ for the initial mean over the remaining tail, $U$ for the later mean, and $V_0$ for the initial full mean. Then

$$
U-V_0=(U-P)+(1-q/Q_0)(P-T).
$$

The second term quantifies how dropping the original tail changes the comparison. In SN0030 test 1156 A, the full mean rose by 13.50 mV while the common-window mean fell by 18.66 mV. Excluding the original tail contributes +32.16 mV. Repeat B gave +12.17 and −20.40 mV. Equal delivered charge does not imply equal state of charge, electrode stoichiometry or temperature.

The full mean rose on 120 traces. The common-window mean fell on 217. Both occurred on 117 traces and in both repeats at 56 visits. These are individual discharges, whereas the 60 in A35 counts signs after combining each pair.

### Sensitivity to gain and voltage errors

Assume true current is logged current times a constant factor per trace in $[1-p,1+p]$, with voltage error at most $e$ per reading. Keep the recorded endpoints fixed. Each full mean cancels its current gain. The matched endpoint on the initial trace, in logged Ah, ranges from $q(1-p)/(1+p)$ to $q(1+p)/(1-p)$. If the interval reaches $Q_0$, equal delivered charges are possible and strict reversal cannot be guaranteed. Otherwise minimize the initial prefix mean $P$ throughout that interval. Between sample knots integrated work is affine in Ah under right-endpoint integration. Its ratio to charge is monotone or constant. Check both endpoints and all enclosed knots.

Both signs persist under every allowed error exactly when $U-V_0>2e$ and $\min P-U>2e$. Opposite constant voltage offsets on the two records can defeat either inequality individually if it fails. Each count describes separate guarantees per comparison, with a shared original record. Logged times, interpolation, fixed cutoff observations and the gain model are taken as given. A changed physical cutoff could alter these bounds.

| Gain allowance per trace | Exact voltage | ±1 mV | ±5 mV |
|---|---:|---:|---:|
| 0 | 117 | 107 | 46 |
| ±0.5% | 106 | 96 | 40 |
| ±1% | 98 | 88 | 35 |
| ±2% | 81 | 72 | 27 |

At ±1% and ±1 mV both repeats retain the reversal on 42 of 110 visits. [Interval witnesses](../../projects/ageing/results/a123_capacity_alignment.csv) · [Sensitivity script](../../projects/ageing/scripts/capacity_window.py) · [Voltage summaries](../../projects/ageing/results/a123_capacity_window_summary.csv) · [Tests](../../projects/ageing/scripts/test_capacity.py)

## Decision

Keep the two diagnostic windows in ageing studies. Replicate with independent meters and cells per profile, record starting state and case temperature, and counterbalance conditioning procedures. Include different loads and intervals between diagnostic visits. Verify whether simple previous-ratio estimates retain their accuracy outside the same instrument. The agreement near 80% gives no evidence that capacity and energy track throughout other chemistries, operating regimes or end-of-life definitions.

Pier Giuseppe Anselma, Phillip Kollmeyer, Jeremy Lempert and Ziyu Zhao, [Battery Aging Dataset for HEV Drive Cycles applied to 2.5Ah A123 LFP Cells](https://doi.org/10.5683/SP3/23MFNE), 2023, Borealis v1.1. Data adaptations in this study, including tables and figure, are provided under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We deduplicated files, extracted discharges, integrated power and current, compared measurements, calculated error bounds and drew the figure. [Details](../../projects/ageing/A123_DATA.md).
