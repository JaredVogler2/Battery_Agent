# How well does a slow discharge curve predict remaining energy at a higher current?

**Working paper · A20 · 27 December 2026**

[Analysis plan](../../projects/ageing/RATE_CHANGE_PLAN.md) · [Earlier references](../../projects/ageing/results/rate_change_reference.csv) · [Predictions](../../projects/ageing/results/rate_change_predictions.csv) · [Per-cell results](../../projects/ageing/results/rate_change_cells.csv) · [Summary](../../projects/ageing/results/rate_change_summary.csv) · [Decisions](../../projects/ageing/results/rate_change_decision.csv)

## Finding

At 20, 30 and 35 °C a slow continuous discharge curve overestimated the remaining energy at **all 248 rested observations** in four sodium-ion cells undergoing intermittent 1C discharge. Using two earlier full-discharge measurements to extrapolate the change with nominal current reduced mean absolute error to 0.0411, 0.0415 and 0.0275 Wh, respectively. It beat all three fixed comparators on each cell at each of these temperatures. Its largest individual error was 0.1433 Wh, an underestimate at the high starting state. The result supports replication on other cells and loads. The same four serials recur throughout.

## 1. What was held out

We recorded the [A20 comparison at b6ea041](https://github.com/JaredVogler2/Battery_Agent/blob/b6ea04136038b1c843529ed364f219644df4fdc6/projects/ageing/RATE_CHANGE_PLAN.md) after seeing [A18 and A19](../../projects/ageing/INTERMITTENT_PLAN.md) at 10, 25 and 45 °C. Those temperatures are secondary. The three additional chamber settings were designated primary before downloading those files. This was an internal plan. The serials, step layout and current levels were already familiar. The earlier C/2 reference energies had not been used in this comparison.

All 24 open-circuit test exports come from the same [Rehm et al. archive](https://doi.org/10.14459/2024mp1762675). Each chamber includes MJBRe056, MJBRe060, PJ010 and PJ011 of model CY_18650-12P-Na. At the last voltage reading of each approximately one-hour pause preceding a nominal 1C pulse, the target is net energy delivered through the end of the discharge sequence, including that pulse and the terminal taper. Retain the initial high state and all pulses with positive net delivery. The target depends on this specific future current and rest schedule. [Test starts](../../projects/ageing/results/intermittent_tests.csv) put the chambers in the same order for each cell (45, 35, 30, 20, 10 and 25 °C). The primary designation describes when we selected the files for analysis. It does not imply a randomized temperature order or a later calendar date.

## 2. Measurement and calculation

The [manifest](../../projects/ageing/intermittent.tsv) fixes file lengths and SHA-256 digests. Identify the **second** consecutive pair of program lines 16 and 17, after the second line 15. Sum the negatives of their final signed Wh-Step and Ah-Step values. Line 16 had median current near −0.625 A. The voltage hold on line 17 ended near 1.500 V and −0.062 A and contributed 0.0404–0.0979 Wh. Cumulative meter differences from the preceding rest agreed within 0.000001 Wh and 0.000001 Ah. The largest absolute differences from integrating $-VI$ and $-I$ at right endpoints on each step clock were 0.293% and 0.203% or less, respectively, below the 0.5% limits. [Line 25](../../projects/ageing/results/intermittent_tests.csv), the slower continuous discharge, followed both conditioning cycles and preceded the pulse sequences.

For rested voltage $v$, let $S(v)$ be remaining energy interpolated on that cell's earlier C/20 discharge at the same chamber setting. A19 averages energy at exact voltage ties, interpolates linearly and clamps beyond the endpoints. Its other cell-specific comparator uses the completed 0.1C pulse sequence in that same file. The [A07 lookup](../../projects/ageing/VOLTAGE.md) uses 24 separate calendar cells. We reuse [exactly the A19 prediction rows](../../projects/ageing/results/intermittent_predictions.csv) for 1C.

Let $r$ be the full C/2 energy including the voltage hold divided by the full C/20 energy. Compare $r S(v)$ with

$$
\left[1+\frac{1-0.05}{0.5-0.05}(r-1)\right]S(v).
$$

This second expression extrapolates the two full energies linearly in nominal current, then applies the implied fraction at every voltage. A fixed voltage loss per ampere with equal delivered charge motivates the calculation. Even the C/2 to C/20 charge ratio ranged from 0.9824 to 1.0046. Voltage cutoffs, taper, history and recovery between pulses all limit this interpretation. Neither multiplier uses the target discharge outcomes, fitted coefficients or truncation.

Errors are estimates minus delivered Wh. Average absolute and signed errors within serial, then give serials equal weight. Count wins by lower within-cell mean absolute error (MAE). Maxima use individual readings. For each method separately require all four cells, MAE below 0.10 Wh, at least 20% lower MAE than **each** comparator, and no overestimate above 0.25 Wh at each primary temperature.

## 3. Results

All entries after the counts are MAE in Wh. The first three rows are primary.

| °C | Readings | A07 lookup | C/20 curve | 0.1C pulses | Ratio | Extrapolation |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 80 | 0.1172 | 0.1457 | 0.1233 | 0.0863 | 0.0411 |
| 30 | 84 | 0.1694 | 0.1070 | 0.0891 | 0.0646 | 0.0415 |
| 35 | 84 | 0.1957 | 0.0830 | 0.0684 | 0.0473 | 0.0275 |
| 10 | 82 | 0.0953 | 0.2176 | 0.1678 | 0.1322 | 0.0549 |
| 25 | 82 | 0.1373 | 0.1297 | 0.1099 | 0.0770 | 0.0472 |
| 45 | 84 | 0.2237 | 0.0629 | 0.0559 | 0.0319 | 0.0241 |

**Both methods passed the three primary comparisons.** The ratio still overestimated every primary reading and lost to the calendar lookup on one cell at 20 °C. Its largest primary overestimate was 0.1606 Wh. At 10 °C it failed the mean threshold and the improvement against the lookup. Its largest overestimate there reached 0.2696 Wh at pulse 14 of PJ011.

| °C | Extrapolation bias (Wh) | Largest overestimate (Wh) | Largest absolute error (Wh) | Cells beating all three comparators |
|---:|---:|---:|---:|---:|
| 20 | +0.0204 | 0.1176 | 0.1433 | 4/4 |
| 30 | +0.0175 | 0.1213 | 0.1424 | 4/4 |
| 35 | +0.0077 | 0.0701 | 0.1131 | 4/4 |
| 10 | +0.0372 | 0.2043 | 0.2043 | 4/4 |
| 25 | +0.0184 | 0.1409 | 0.1723 | 4/4 |
| 45 | −0.0025 | 0.0573 | 0.0932 | 4/4 |

PJ010's first pulse produced the largest absolute extrapolation error at each primary temperature. That same cell favored the simpler ratio at 30 and 35 °C. The screen constrains average error and maximum overestimation. It allows individual errors larger than 0.10 Wh.

**Endpoint sensitivity.** MJBRe060 ended at 1.7141 V at 25 °C and 1.6966 V at 30 °C. The respective final pulses delivered just 0.000411 and 0.000443 Wh net. We retained both. Removing the first and last pulses of every sequence gave primary extrapolation MAEs of 0.0403, 0.0413 and 0.0269 Wh. Extrapolation still passed at all six temperatures. The ratio failed the 20 °C improvement criterion on this subset, with MAE 0.0896 versus 0.0928 Wh for the calendar lookup. It also failed again at 10 °C.

**Additional exploratory check.** Replacing only the two reference energies in $r$ by their right-endpoint integrals left every temperature decision unchanged. Primary extrapolation MAEs were 0.0405, 0.0409 and 0.0288 Wh. [Meter sensitivity](../../projects/ageing/results/rate_change_meter.csv)

## 4. Limits and decision

The 496 observations are repeated readings within four cells. Adjacent targets share most of their future energy. Temperature changes coincide with different points in the cells' test histories. These data cannot establish independent replication across lots, infer resistance from the multiplier or guarantee a maximum error under other loads. Acquiring two prior discharge curves at each temperature is itself expensive. Replicate the fixed comparison on different lots and rates with independently specified rest and cutoff rules before considering any practical use.

## 5. Reproduction and attribution

From the repository root with Python 3.12 and NumPy 2.3.5, verify the supplied tables offline with

~~~sh
python3 -B projects/ageing/scripts/rate_change.py
python3 -B projects/ageing/scripts/test_rate_change.py
~~~

For raw verification, the first command below fetches missing A18–A19 exports into an external directory. The second rechecks the same files and the conditioning references. Append **--write** to regenerate derived tables.

~~~sh
python3 -B projects/ageing/scripts/intermittent.py --raw /tmp/rehm-ocv --fetch
python3 -B projects/ageing/scripts/rate_change.py --raw /tmp/rehm-ocv
~~~

[Calculation](../../projects/ageing/scripts/rate_change.py) · [Tests](../../projects/ageing/scripts/test_rate_change.py). Tests use a synthetic two-cycle trace, check references and time order, change all measured targets to detect feedback, and independently aggregate per-cell errors. CSV fields round to nine decimal places.

M. Rehm, M. Fischer, M. Rubio-Gomez, M. Schütte, D. U. Sauer and A. Jossen, [Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025, [TUM measurements](https://doi.org/10.14459/2024mp1762675). Calendar calibration uses J. Bahrke et al., [TUM measurements](https://doi.org/10.14459/2026mp1840745) and [associated article](https://doi.org/10.1039/D6EB00020G), 2026. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The extracts, interpolations, energy comparisons and scoring are our modifications.
