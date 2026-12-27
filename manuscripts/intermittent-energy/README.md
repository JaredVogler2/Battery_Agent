# Predicting remaining energy when discharge current changes

**Working paper · A18–A19 and A21–A23 · 27 December 2026**

[Transfer plan](https://github.com/JaredVogler2/Battery_Agent/blob/0a0534e556ef0da3597654a2ac3f9ef80fa54d42/projects/ageing/INTERMITTENT_PLAN.md) · [A20 paper](../rate-change/) · [Exploratory analysis plan](../../projects/ageing/RATE_ERROR_PLAN.md) · [Reproduction](../../projects/ageing/REPRODUCE.md#forecast-timing-and-pulse-tests)

An earlier discharge curve on the same cell predicted the energy left in 0.1C pulses to 0.0205 Wh mean absolute error at 25 °C. At 1C that curve **overestimated every one of 496 observations** across six temperatures. The difference in mean delivered voltage accounted for most of the energy gap between pulse rates. A two-rate comparison on three additional temperatures merits independent testing. An exploratory correction with a smaller average error proved sensitive to voltage offsets and the choice of calibration cells.

![Mean absolute errors for four estimates at six temperatures](errors.svg)

**Figure 1.** Each point weights four serials equally. Connecting lines guide the eye. Shading indicates the three primary temperatures of the [two-rate comparison](../rate-change/). The other temperatures were already familiar when that analysis was designed. [Figure code](figure.py) · [Matching results](../../projects/ageing/results/rate_change_summary.csv)

## 1. Measurements and comparators

We used [Rehm et al.](https://doi.org/10.1016/j.jpowsour.2025.236290) open-circuit test files for CY_18650-12P-Na cells MJBRe056, MJBRe060, PJ010 and PJ011. These serials differ from the earlier efficiency and Bahrke calibration serials. Independence of production lots is unknown. We analyzed 739 observations at 25, 10 and 45 °C, then 732 at 20, 30 and 35 °C. The 975 slow and 496 fast observations have overlapping future discharges. **There are only four cells.**

At the last voltage of each 0.95–1.05 h pause with ≤0.01 mAh absolute throughput, predict the net Wh delivered from the upcoming pulse through the final taper. Retain the initial high state. At 0.1C the first discharge is line 39 after 38, the second includes 41 and 44–46 after 40, and later pulses use 44–46 after 47–48. At 1C the corresponding groups are 66 after 64–65, 69 and 72–74 after 67–68, then 72–74 after 75–76. All pulse groups delivered positive net energy. We checked timing, signed step sums against cumulative differences to 0.00001 Wh and Ah, and right-endpoint integrals against each remaining sum. The largest discrepancy relative to the respective entire series was 0.02739%, below 0.5%. These checks share the tester. [Manifest](../../projects/ageing/intermittent.tsv) · [Pulse measurements](../../projects/ageing/results/intermittent_inputs.csv) · [Earlier tests](../../projects/ageing/results/intermittent_tests.csv)

A18 transfers the [A07 lookup, regression and median](../../projects/ageing/VOLTAGE.md) from 24 first calendar visits. The expected load, pauses and prior history differ. A19 uses the same cell and chamber's earlier continuous C/20 discharge on line 25. Subtract the final signed Wh-Step from each reading to obtain remaining energy. For 1C, also use the earlier complete 0.1C sequence's resting voltages and remaining energies. Curves average exact ties, interpolate linearly and clamp beyond endpoints. No prediction uses a future target measurement.

## 2. A18 and A19 · Primary comparison at 25 °C

| Method | MAE at 0.1C, Wh (162 readings) | MAE at 1C, Wh (82 readings) |
|---|---:|---:|
| Calendar median | 0.91781 | 0.90306 |
| Calendar regression | 0.23941 | 0.19642 |
| Calendar lookup | 0.21079 | 0.13730 |
| Earlier C/20 curve | **0.02046** | 0.12969 |
| Earlier 0.1C pulses | — | 0.10993 |

Mean absolute error (MAE) weights each cell equally after averaging its errors. Require all four cells, MAE below 0.10 Wh, no overestimate above 0.25 Wh and ≥20% lower MAE than the specified comparators. A18 compares lookup with regression and median. A19 compares the earlier curves with lookup. Only C/20 at 0.1C passed, with maximum overestimate 0.08522 Wh. For the slower pulses all 120 lookup predictions inside calibration range were low. Excluding the four initial states still left 0.19615 Wh lookup MAE. Both earlier curves overestimated every 1C target across all six temperatures. [Predictions](../../projects/ageing/results/intermittent_predictions.csv) · [Errors and subsets](../../projects/ageing/results/intermittent_summary.csv)

Two of 48 series ended more than 0.01 V from 1.5 V. MJBRe060's final 1C groups at 25 and 30 °C ended at 1.7141 and 1.6966 V with currents of −4.51 and −10.95 mA. They delivered only 0.00041 and 0.00044 Wh net. We retained both. Omitting only the final forecast at 25 °C while leaving prior outcomes intact gives 0.13694 Wh lookup MAE. The terminal behavior warrants instrument review.

**A20.** Using earlier C/20 and C/2 full energies to extrapolate the current dependence reduced MAE to 0.04109, 0.04153 and 0.02747 Wh at the three designated temperatures. It beat all three comparators on each serial at each primary temperature. [Design, endpoint checks and limitations](../rate-change/).

## 3. A21 · Charge and voltage contributions

These follow-ups used known outcomes. For slower and faster pulse sequences $s,f$, write $W=QU$ where $Q$ is delivered Ah and $U$ the charge-weighted delivered voltage. Split the interaction equally.

$$
W_s-W_f=(Q_s-Q_f)\frac{U_s+U_f}{2}+(U_s-U_f)\frac{Q_s+Q_f}{2}.
$$

Compare full sequences from their respective initial states first. Their initial voltages need not agree. The average gap fell from 0.29871 Wh at 10 °C to 0.17014 Wh at 25 °C and 0.09546 Wh at 45 °C. Across chambers the voltage term accounted for 76.83–91.93% of the cell-balanced mean gap. Next interpolate the slower sequence's remaining Wh and Ah at each faster rested voltage with identical weights, then compute $U_s=W_s/Q_s$. The voltage share was 71.52–88.92%. The voltage term was positive on all 496 comparisons. Two charge terms were negative. The partition is an identity. It cannot separate polarization from cutoff, recovery, history or temperature effects. [Individual terms](../../projects/ageing/results/rate_error_parts.csv) · [Full, matched and interior summaries](../../projects/ageing/results/rate_error_decomposition.csv)

## 4. A22 · How much can one multiplier correct?

Let $x_i>0$ be the 0.1C prediction at the measured rested voltage, $y_i$ the 1C result. For worst absolute error at most $e$, a common multiplier must belong to every interval $[(y_i-e)/x_i,(y_i+e)/x_i]$. Intervals on a line intersect if and only if every lower endpoint is no greater than every upper endpoint. Cross-multiplication gives the exact optimum

$$
\min_c \max_i |cx_i-y_i| = \max_{i<j}\frac{|x_i y_j-x_j y_i|}{x_i+x_j}.
$$

For a maximizing pair the binding endpoints meet at $c=(y_i+y_j)/(x_i+x_j)$. The code verifies the resulting maximum on every row. Even with access to all 496 outcomes, a single multiplier cannot beat **0.12469 Wh**. The first pulses of MJBRe056 at 45 °C and PJ010 at 10 °C suffice to prove it. Separate within-temperature optima ranged from 0.02972 to 0.07511 Wh. [All 23 certificates](../../projects/ageing/results/rate_error_bounds.csv)

We then excluded one serial at all temperatures and fitted on the other three at 10, 25 and 45 °C only. Compare one multiplier fitted across those temperatures against linear interpolation between the three temperature-specific multipliers. Score only the excluded serial at 20, 30 and 35 °C. Repeat over serials. Each prediction still needs the excluded cell's own completed 0.1C test at that temperature. These are retrospective comparisons because all outcomes were inspected before choosing the analysis. The [chronological test sequence](../../projects/ageing/results/intermittent_tests.csv) was 45, 35, 30, 20, 10 and 25 °C for all four cells. Two calibration chambers thus followed all test chambers. This split evaluates transfer between serials and chamber settings. It cannot establish forward prediction in calendar time or separate temperature effects from test order.

| Estimate, 248 predictions on four cells | MAE, Wh | Worst absolute, Wh | Absolute errors above 0.10 Wh |
|---|---:|---:|---:|
| Earlier 0.1C | 0.09310 | 0.21346 | 106 |
| Pooled multiplier | 0.03263 | 0.11166 | 2 |
| Temperature interpolation | 0.02661 | 0.09715 | 0 |

[Held-out forecasts](../../projects/ageing/results/rate_error_predictions.csv) · [Cell and chamber results](../../projects/ageing/results/rate_error_scores.csv) · [Code](../../projects/ageing/scripts/rate_error.py)

## 5. A23 · How stable is the apparent margin?

Allow independent offsets to the target voltage and the chamber input to the multiplier, keeping the measured prior curve, calibration and target energy fixed. The product of two piecewise-linear interpolants is bilinear on each rectangle between knots. Its absolute error is maximized at a corner, since the absolute value of an affine function is convex in each argument separately. Evaluate endpoints and all enclosed knots. This is an input sensitivity, with no assumed probability or physical change in cell temperature.

| Hypothetical perturbation | Worst absolute error, Wh |
|---|---:|
| ±1 mV | 0.09888 |
| ±5 mV | 0.10580 |
| ±1 °C | 0.10416 |
| ±5 mV and ±1 °C | 0.11280 |

With MJBRe056 held out, omitting PJ011 from calibration alone raised the worst error to 0.10454 Wh. The illustrative maximum of 0.10 Wh is fragile. [Sensitivity results](../../projects/ageing/results/rate_error_sensitivity.csv) · [Calculation](../../projects/ageing/scripts/rate_sensitivity.py) · [Tests](../../projects/ageing/scripts/test_forecast.py)

**Decision.** Prioritize the prespecified A20 comparison for replication. Test on independent lots and unfamiliar pulse schedules, include both endpoints, measure instrument repeatability and report the cost of the prior characterization. Keep A22 exploratory. No device reserve, operating policy or safety limit follows from these measurements.

M. Rehm, M. Fischer, M. Rubio-Gomez, M. Schütte, D. U. Sauer and A. Jossen, [TUM data](https://doi.org/10.14459/2024mp1762675) and [article](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025. J. Bahrke et al., [calendar calibration](https://doi.org/10.14459/2026mp1840745) and [article](https://doi.org/10.1039/D6EB00020G), 2026. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Measurements were extracted, integrated, transformed and scored here.
