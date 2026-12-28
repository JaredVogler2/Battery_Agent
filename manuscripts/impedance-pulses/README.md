# Predicting the voltage drop of a discharge pulse from six impedance readings

**C81–84 and C87–88 · 28 December 2026 · Mathematical method and commercial-cell test**

[Plan and extensions](PLAN.md) · [Mathematical certificate](bounds.md) · [Frequency check](../impedance-extrapolation/) · [Reaction bound](../pulse-kinetics/)

## Main finding

On nine commercial cells, a rule using six complex impedance readings predicted the apparent resistance of small discharge pulses with **2.26 mΩ mean absolute error at 100 ms**, compared with **3.48 mΩ** using the real impedance nearest $1/(2\pi t)$. The six-frequency rule uses no pulse training data. It overpredicted in 577 of 592 conditions.

**The stronger benchmark changes the ranking.** Choosing a single frequency on a first cell per model reduced 100 ms error to 1.33 mΩ on the other six cells. The six-frequency rule gave 2.22 mΩ on the same held cells. At 10 ms the six-frequency rule did better overall. Short-pulse agreement did not extend reliably to higher current.

## C81 · From a periodic test to a sudden load

A current step probes many frequencies at once. Assume linear response from rest with a series resistor, lead inductance, optional blocking capacitance and a nonnegative distribution of parallel RC relaxations connected in series. Fit the time response of each possible mode using a weighted combination of complex impedance measurements. Match the pure resistor and blocking terms and cancel lead inductance.

For time $t$ in seconds, use the readings nearest in log frequency to $2\pi f t=0.2,0.5,1,2,5,10$. Write $\widehat P=\sum_j(a_j\Re Z_j-b_j\Im Z_j)$. The [proof](bounds.md) and [exact coefficients](../../projects/charging/results/impedance_pulses_rules.csv) certify a worst relative error of **at most 0.18%** before measurement error, for the 12 combinations used in this study to displayed precision. At 100 ms the bound is at most 0.085%. Component error of $\eta$ mΩ adds at most $2.5\eta$ mΩ. The proof applies to any finite step response in this class. The empirical errors test the applicability of these assumptions.

## Source and measurement

Mathias Rehm, Marco Fischer, Manuel Rubio-Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, [*Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries*](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025, [TUM measurements](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We processed GEIS_RDC MATLAB files into new estimates and comparisons. This study is independent of the optical study on a particle. The same archive supplied different files for our [voltage-rest study](../rest-information/).

Use three serials per model, temperatures 10, 20, 25, 30, 35 and 45 °C and 11 charge levels. HAKADI and CY are sodium-ion cells. HAIDI is lithium iron phosphate. Match by model, serial, temperature and stated charge level. Of 594 possible combinations, 592 have both required tables. Two HAKADI conditions lack spectra and one of those lacks the pulse trace. Seven HAIDI sweeps lack a single finite point around 0.04 Hz. Drop only those rows. The CY export adds 66 pairs labeled x_10_GC and x0_GC, interpreted as likely −10 and 0 °C. They are absent from the README's temperature list and [scored separately](../../projects/charging/results/impedance_pulses_extra.csv).

[Coverage](../../projects/charging/results/impedance_pulses_coverage.csv) · [Reader](../../projects/charging/scripts/rehm_impedance.py) · [Analysis](../../projects/charging/scripts/impedance_pulses.py). Convert hours to ms and impedance in Ω to mΩ. Check nested table IDs, row and column labels and variable names. Pairing does not establish identical internal states or fixture properties.

### Defining a pulse

Select contiguous $|I|>0.05$ A runs. Small pulses last 120–180 ms with median magnitude strictly between 0.06 and 0.4 A. Larger discharges run longer than 180 ms up to 12 s, exceed 0.45 A and have a median magnitude from 8.5 to 11.5 times the median small discharge magnitude. Require five pre-step samples within 275 ms, each at most 0.03 A in magnitude. Use their separate current and voltage medians as baselines.

Time zero is the first active sample. Use five samples centered nearest the target within the run, with center error at most the larger of 0.51 ms and 1% of target time. Require the change in median current to agree with the run median within 3%. Compute $1000\,\Delta V/\Delta I$ from median differences and take the median across eligible repeats per condition. Filters were implemented after examining file structure and example current sequences. Only the center time is constrained. Sparse samples can widen the window, which motivates the [waveform check](../pulse-kinetics/).

## C82 · Comparison with single-frequency methods

[By serial](../../projects/charging/results/impedance_pulses_cells.csv) · [Equal-cell averages](../../projects/charging/results/impedance_pulses_errors.csv). Average absolute errors across available conditions within serial, then across serials. Use nearest real impedance in log frequency. For a trained comparator, choose a nominal frequency from the first sweep of the alphabetically first eligible serial per model, pulse class and duration. Minimize mean absolute error on that serial and freeze the choice before scoring the remaining serials. Each model contributes two held serials in the main comparison. This is retrospective transfer within one archive.

| Discharge, mean absolute error in mΩ | Conditions | Six | $1/(2\pi t)$ | $1/t$ | 1 kHz | Trained |
|---|---:|---:|---:|---:|---:|---:|
| Small, 100 ms | 592 | 2.257 | 3.476 | 29.486 | 55.464 | — |
| Small, 100 ms held | 394 | 2.223 | 3.528 | 29.567 | 55.453 | 1.328 |
| Small, 10 ms | 570 | 0.715 | 6.928 | 20.457 | 26.165 | — |
| Small, 10 ms held | 380 | 0.630 | 6.968 | 20.444 | 26.142 | 1.771 |

There were 6,512 eligible small discharge pulses at 100 ms, eleven per condition. Mean absolute percentage error was 2.19% with six readings. The 35.1% improvement over the fixed angular-frequency rule passes the planned 10% criterion. The trained single frequency does better on all three held model averages at 100 ms. At 10 ms the six readings beat the trained choice for both sodium models and lose for HAIDI. The early comparison loses some CY conditions through the current and timing filters. Small charge at 100 ms gives 2.315 mΩ with six and 3.390 mΩ with the angular rule.

## C83 · Sensitivity to current and duration

| Larger discharge | Eligible conditions | Cells | Six, mΩ | $1/(2\pi t)$, mΩ | $1/t$, mΩ |
|---|---:|---:|---:|---:|---:|
| 10 ms | 296 | 6 | 4.232 | 11.224 | 24.157 |
| 100 ms | 347 | 8 | 8.327 | 3.613 | 27.780 |
| 1 s | 490 | 8 | 11.258 | 10.783 | 6.944 |
| 5 s | 512 | 8 | 12.833 | 12.806 | 14.878 |

At 100 ms the fixed angular rule now beats the six-frequency estimate. The [paired results](../../projects/charging/results/impedance_pulses_matched.csv) compare identical conditions. On 86 HAKADI pairs the six-reading mean error rises from 3.69 to 15.43 mΩ. On 121 CY pairs it rises from 3.54 to 9.40. On 140 HAIDI pairs it falls from 0.354 to 0.258. These three comparisons weight conditions equally within model. CY contributes no qualifying large 10 ms observation. A measured current still rising at the target can fail the 3% filter. Selection and changes in the load waveform can affect both rankings.

## C84 · An error larger than approximation alone

[Sensitivity](../../projects/charging/results/impedance_pulses_sensitivity.csv). At 100 ms the six-reading small discharge estimate is high on 194/196 HAKADI, 196/198 CY and 187/198 HAIDI pairs. Replacing the pre-step median by the last resting sample gives 194, 189 and 177. Reading 0.4 ms later gives 194, 196 and 175 among available cases. A common direction survives these changes. First and last pulse checks expose variation across repeats.

Let $P$ be the ideal step resistance, $z$ the measured result and $\delta$ the approximation bound. Suppose each impedance component and the measured pulse resistance have absolute error at most $\eta$ mΩ. Then

$$
|\widehat P-z|\le\delta |z|+(3.5+\delta)\eta.
$$

At 100 ms, 586 of 592 small discharge pairs exceed the approximation term alone. Even $\eta=1$ mΩ leaves 129 conflicts. These tolerances are scenarios. A conflict challenges the joint assumptions. It cannot isolate nonlinearity, instrument error, imperfect rest or shape of the applied pulse. The [independent triplet checks](../impedance-extrapolation/) find whole-spectrum failures at high frequencies. Our six inputs are all below 171 Hz, and a lower-band fit to a few readings need not extend to one global circuit.

## C87–88 · What time did the pulse begin?

After seeing larger 10 ms errors with longer pre-step gaps, we tested two alternative clocks. Subtract half the interval between the last resting and first active samples from the target, or subtract $3.6\times10^6 Q_0/|I|$ ms, where $Q_0$ is the first active step-discharge counter in Ah and $I$ is median pulse current in A. Require a preceding counter within $10^{-9}$ Ah of zero, nonnegative inferred time and consistency with the gap within 0.05 ms. This is an equivalent duration at constant current. A ramp or counter convention might give it a different physical meaning.

[Clock comparison](../../projects/charging/results/impedance_pulses_clock.csv). The table gives 10 ms mean absolute errors in mΩ among the **same** larger discharges for all three clocks. Short gaps are at most 1 ms.

| Model and gap | Used / nominal | First sample | Midpoint | Counter |
|---|---:|---:|---:|---:|
| HAKADI long | 60 / 101 | 5.430 | 6.308 | 0.976 |
| HAIDI long | 18 / 37 | 0.992 | 1.045 | 0.247 |
| HAKADI short | 27 / 27 | 0.672 | 1.319 | 1.137 |
| HAIDI short | 131 / 131 | 0.103 | 0.138 | 0.124 |

The counter improves 44/60 long-gap HAKADI and 16/18 long-gap HAIDI comparisons. It worsens the short-gap averages and offers no mean improvement at 100 ms in any model and gap group. Inclusion depends on timing, including whether the adjusted target has already passed at the first sample. Independent synchronization is needed to establish the cause. The [reaction comparison](../pulse-kinetics/) treats the current-dependent 100 ms changes separately.

[Reproduction](../../projects/charging/REPRODUCE.md) · [Prior work](../../research/prior-work.md). The most direct validation would record impedance and synchronized pulses on additional serials at identical temperature, state of charge and rest history. A small-signal comparison cannot establish safe current, ageing or energy performance.
