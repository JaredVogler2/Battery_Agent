# A lower bound on current-dependent voltage loss during a cold discharge

**C89-90 · 28 December 2026 · Exploratory methods paper**

[Analysis sequence](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/pulse-kinetics/PLAN.md) · [Source and pulse detection](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/impedance-pulses/README.md) · [Code](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/scripts/pulse_kinetics.py) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/tests/test_pulse_kinetics.py)

## What changed with current?

At 10 °C, in **44 of 44** retained comparisons on two commercial sodium-ion models, a larger discharge gave a smaller voltage drop **per ampere** at 100 ms. Each difference exceeded the 10th-90th percentile range across the smaller repeats. A larger current can still cause a much larger absolute voltage drop. The comparisons comprise five serials, with multiple charge states per cell.

We derive a lower bound on the fraction of apparent resistance contributed by electrode reactions in a specified circuit family. It permits any number of independent symmetric reaction branches and includes charging of the electrical double layer. We then relax the ideal current-step assumption. Under a recorded-current envelope and an illustrative ±5 mΩ allowance per pulse resistance, **43 of 44** comparisons still force some contribution from these branches. These results quantify what that explanation would require. They cannot establish that the mechanism is present.

\includegraphics[width=\linewidth]{cold.pdf}

**Figure 1.** Median apparent resistance at the larger current minus the smaller, compared at nominal 100 ms. Lines connect the observed temperature groups. The cells contributing data can differ with temperature.

\newpage

## C89 · A comparison at any finite time

Assume the voltage loss after a discharge step is a sum of a current-proportional background $I B(t)$, $B(t)\ge0$, and independent reaction voltages in series. Each reaction obeys a symmetric, one-electron Butler-Volmer relation in parallel with a constant double-layer capacitance,

$$
C\dot v=I-a\sinh(v/V_T),\qquad V_T=2RT/F,\qquad v(0)=0 .
$$

Here $a>0$ is twice the exchange current, $T$ is absolute temperature, $R$ is the gas constant and $F$ is Faraday's constant. Keep the parameters and the initially relaxed state fixed between experiments. Allow different parameters by branch. When $C=0$ use the algebraic solution from step onset. Take $J=\alpha I>I>0$ and compare at the same time. Write

$$
G(v)=V_T\operatorname{asinh}(\alpha\sinh(v/V_T)).
$$

This function is increasing and concave for $v\ge0$. Indeed with $x=v/V_T$, its derivative is $\alpha\cosh x/\sqrt{1+\alpha^2\sinh^2 x}$, decreasing from $\alpha$ to 1. For a finite positive $C$ the smaller step voltage grows monotonically. At $G(v_I)$ the right side for the larger step is exactly $\alpha C\dot v_I$, hence at least $C\,dG(v_I)/dt$. At $\alpha v_I$ it is at most $\alpha C\dot v_I$ by convexity of the hyperbolic sine. Scalar comparison gives

$$
G(v_I(t))\le v_J(t)\le\alpha v_I(t).
$$

Equivalently the normalized loss difference $v_I/I-v_J/J$ is nonnegative and nondecreasing in time. Its time derivative has the sign of $\sinh(v_J/V_T)-\alpha\sinh(v_I/V_T)$. The same bounds include the algebraic branch where the lower voltage inequality is an equality.

### Combining branches

Let $S$ and $H$ be the total voltage drops divided by $I$ and $J$ respectively, and $U=\sum v_I/I$. Since $G(0)=0$, concavity gives $\sum G(v_I)\ge G(\sum v_I)$. Thus

$$
0\le S-H\le d(U),\qquad
d(U)=U-\frac{G(IU)}{J},\qquad 0\le U\le S.
$$

For positive $U$, $d'(U)>0$ and $d'(U)<1$. A negative difference or one above $d(S)$ excludes the family. Otherwise

$$
U\ge d^{-1}(S-H),\qquad B(t)\le S-d^{-1}(S-H).
$$

The endpoints are sharp at one time. Take a single algebraic branch with $a=I/\sinh(IU/V_T)$ at the minimum and the rest as linear resistance. For zero difference use only the background. If all capacitances must be strictly positive the equilibrium extremum generally becomes a limit as $C$ tends to zero. No equilibrium assumption was needed for the inequality. This is a bound on a **branch contribution** at the smaller step. It is neither the observed difference itself nor a measure of heat production.

### Allowing measurement error

If each reported resistance may move by $e$, intersect the two intervals first. Overlap permits $U=0$. If the strong-current interval lies entirely above the small-current interval, reject. Otherwise use $S=s-e$ and $H=h+e$ to obtain the smallest $U$, smallest share $U/S$ and largest admissible $B$ for recorded $s,h$. At fixed $H$ the derivative of the minimum $U$ with respect to $S$ exceeds one. Increasing $H$ reduces it. This also establishes the stated extrema for the fraction and background. The script inverts the increasing function numerically in mΩ with $V_T$ in mV.

\newpage

## C90 · What if the current rises slowly?

Apply this extension to a linear background consisting of a nonnegative series resistor, positive parallel RC elements in series and optional blocking storage. Its step voltage is nondecreasing and concave in time, as is each reaction voltage because $\ddot v\le0$ during a constant positive step. Exclude inductive pickup at the readout. Require nonnegative input, no unobserved excursion beyond the assumed envelope and no initial polarization. The result is conditional on those restrictions.

**Backward averages.** At each target sample, consider the last $\tau$ milliseconds. Compare actual current $i(s)$ on that interval with a constant $J_*$ starting from zero. If the average current over **every suffix** of that interval is at least $J_*$, the measured branch voltage at the end is at least its ideal response to $J_*$ for duration $\tau$.

For a dynamic reaction branch the voltage difference $w$ satisfies $C\dot w+k(s)w=i(s)-J_*$ with $k\ge0$ the divided difference of the reaction current. The initial difference is nonnegative. In the integrating-factor solution the input weight $\exp(-\int_s^\tau k(u)\,du/C)$ increases with $s$. Integration by parts against $\int_s^\tau(i(u)-J_*)\,du\ge0$ gives the assertion. It holds also for a linear RC branch, blocking storage and an instantaneous increasing voltage law if endpoint current is at least $J_*$. For piecewise constant current the minimum backward average occurs at a boundary or its one-sided limit, since adding an interval of constant current changes the average monotonically.

**How the records enter.** Use the small discharge repeat nearest its median resistance and the retained large discharge. Measure discharge current relative to the median of the five preceding resting samples. For each adjacent pair in the larger pulse assume current is at least the smaller recorded discharge magnitude in between. Compute the least backward average across all suffixes for each of the five target samples, and take the minimum across samples including instantaneous endpoints. Use $\tau$ equal to the time from the first recorded large-current sample to the earliest target sample. This allows earlier onset without treating the whole preceding gap as energized.

For the small step, assume the current never exceeds its recorded maximum $I_*$ through the window, including any onset gap. Let $t_+$ be the interval from the last resting sample to the last target sample. Let $i_s,i_h$ be the magnitudes of the local measured current changes used for the voltage ratios. At the ideal common duration $\tau$, with $J_*>I_*$,

$$
S_* \ge (s-e)\frac{i_s}{I_*}\min(1,\tau/t_+),\qquad
H_* \le (h+e)\frac{i_h}{J_*}.
$$

The first relation uses comparison and time concavity. The second follows from the backward-average inequality. Both survive the voltage median because the corresponding bounds hold at every contributing sample. Use these favorable endpoints in C89. The result concerns the smaller **reference** step $I_*$ over the common interval. It need not equal the measured waveform's branch fraction.

## Application to commercial cells

Mathias Rehm, Marco Fischer, Manuel Rubio-Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, [*Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries*](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025, [TUM archive](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transformed GEIS_RDC current and voltage traces into comparisons at nominal 100 ms. See [selection and timing](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/impedance-pulses/README.md) for all 347 matched comparisons and the pulse eligibility rules. Temperature is the label, without a measured uncertainty. Only two CY serials and three HAKADI serials contribute at 10 °C.

The median large-minus-small resistance difference at 10 °C was **-29.35 mΩ for CY**, **-42.08 mΩ for HAKADI** and **+0.076 mΩ for HAIDI**. For the nominal step analysis we represent each pulse type by its median resistance and plateau current magnitude. The smaller sodium-ion steps were 0.123-0.126 A, the larger 1.143-1.260 A to rounding. Differences at 20 °C were substantially smaller in both sodium models.

\newpage

| 10 °C model | Pairs | Median lower share, exact steps | Median lower share, ±5 mΩ | Median lower share, waveform and ±5 mΩ | Positive under waveform test |
|---|---:|---:|---:|---:|---:|
| CY sodium-ion | 22 | 42.8% | 34.6% | 26.6% | 22 |
| HAKADI sodium-ion | 22 | 45.0% | 39.2% | 36.7% | 21 |
| HAIDI LFP | 15 | 22.6% of 7 compatible | 0% | 0% | 0 |

[Temperature](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/pulse_kinetics_temperature.csv) · [Serials](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/pulse_kinetics_serial.csv) · [Clock sensitivity](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/pulse_kinetics_gap.csv) · [Waveform checks](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/pulse_kinetics_envelope.csv)

\includegraphics[width=\linewidth]{shares.pdf}

**Figure 2.** Median lower bounds under a 5 mΩ error allowance per apparent resistance. A zero leaves this test inconclusive.

Eight of 15 HAIDI pairs have an increase incompatible with the exact idealization. At ±5 mΩ all 15 allow zero. Every nominal sodium comparison at 10 °C still requires at least 29.17% for CY or 31.85% for HAKADI under that allowance. Neither the available small-step 10 ms resistance nor the near-1 kHz real impedance exceeds the maximum linear contribution for those cold sodium comparisons. This absence of contradiction does not identify the background.

**What changed in the waveform test.** A first, more conservative approach used the minimum current from 2 ms onward, reducing the duration by 2 ms. With ±5 mΩ this produced a positive bound for 21 HAKADI comparisons and none for CY. The suffix construction was developed after seeing that failure. At the same allowance the minimum lower bound for CY is 19.09% to rounding. The bound is zero for one HAKADI record. Some HAKADI common durations are as short as 56.4 ms. The waveform bound is zero for every retained comparison from 20 through 45 °C at this allowance. A zero bound is inconclusive. These five temperatures provide an internal contrast, with varying coverage.

\newpage

## How accurate must the voltage changes be?

\includegraphics[width=\linewidth]{precision.pdf}

**Figure 3.** The amount of voltage error allowed changes which comparisons exclude a linear response. The bars show the two sodium-ion models at 10 °C.

The same error in mΩ allows a larger voltage error at higher current. Consider instead a common allowance $\epsilon$ in **mV per voltage change**. Keep currents, times and the selected repeats fixed. Write $V_s=s i_s$, $V_h=h i_h$, $f=\min(1,\tau/t_+)/I_*$ and $g=1/J_*$. Strict separation of the reference bounds survives all such errors exactly when $f(V_s-\epsilon)>g(V_h+\epsilon)$. The smallest nonnegative allowance that removes this strict separation is therefore

$$
\epsilon_*=\max\left(0,\frac{fV_s-gV_h}{f+g}\right).
$$

The endpoints come from decreasing the small dip and increasing the large dip independently. This threshold is exact for the **one-sided comparison**, which can rule out the stated linear background alone without using a particular reaction law. Failure to separate does not exhibit a circuit matching the traces. For an error bound $\delta$ on each voltage sample, including the baseline, the median changes by at most $\delta$, giving a conservative $2\delta$ per voltage change. A shared constant offset cancels. Neither allowance has been calibrated here.

| Per change, mV | 0 | 0.5 | 1 | 2 | 3 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| CY at 10 °C, of 22 | 22 | 22 | 22 | 15 | 0 | 0 |
| HAKADI at 10 °C, of 22 | 21 | 21 | 21 | 21 | 20 | 0 |
| HAIDI at 10 °C, of 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| All at 20-45 °C, of 288 | 32 | 0 | 0 | 0 | 0 | 0 |

[Thresholds by cell and temperature](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/pulse_kinetics_voltage.csv). At 10 °C the 43 strictly positive sodium thresholds range from 1.552 to 4.986 mV. The smallest is on CY cell PJ002. All 43 remain separated at 1 mV per dip, 36 remain at 2 mV, and none at 5 mV. All 32 positive thresholds at warmer temperatures occur at 20 or 25 °C and fall below 0.5 mV. These counts measure the sensitivity of a test, conditional on the current envelopes. They do not measure the proportion of batteries with a particular chemical process.

## Interpretation and checks

The result is a quantitative requirement on one kinetic explanation. Asymmetry, transport limitations, hysteresis, electrode heterogeneity, local temperature changes, background relaxation, rest history or instrument response can violate it. A fixed fractional contribution across cells would be unjustified. The model and refinements were selected after examining the data. Test independently with synchronized current and voltage, common relaxed starts, randomized amplitudes, thermal monitoring and new serials. The no-excursion assumption needs its own instrument check.

[Reproduction](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/REPRODUCE.md) · [Prior work](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/research/prior-work.md). The lower bound and waveform extension are candidates for technical review. The reaction law and current dependence of battery impedance have long precedents. No electrode-specific chemistry, increased capacity or lifetime gain has been established.


\clearpage

# Predicting the voltage drop of a discharge pulse from six impedance readings

**C81-84 and C87-88 · 28 December 2026 · Mathematical method and commercial-cell test**

[Plan and extensions](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/impedance-pulses/PLAN.md) · [Mathematical certificate](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/impedance-pulses/bounds.md) · [Frequency check](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/impedance-extrapolation/README.md) · [Reaction bound](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/pulse-kinetics/README.md)

## Main finding

On nine commercial cells, a rule using six complex impedance readings predicted the apparent resistance of small discharge pulses with **2.26 mΩ mean absolute error at 100 ms**, compared with **3.48 mΩ** using the real impedance nearest $1/(2\pi t)$. The six-frequency rule uses no pulse training data. It overpredicted in 577 of 592 conditions.

**The stronger benchmark changes the ranking.** Choosing a single frequency on a first cell per model reduced 100 ms error to 1.33 mΩ on the other six cells. The six-frequency rule gave 2.22 mΩ on the same held cells. At 10 ms the six-frequency rule did better overall. Short-pulse agreement did not extend reliably to higher current.

## C81 · From a periodic test to a sudden load

A current step probes many frequencies at once. Assume linear response from rest with a series resistor, lead inductance, optional blocking capacitance and a nonnegative distribution of parallel RC relaxations connected in series. Fit the time response of each possible mode using a weighted combination of complex impedance measurements. Match the pure resistor and blocking terms and cancel lead inductance.

For time $t$ in seconds, use the readings nearest in log frequency to $2\pi f t=0.2,0.5,1,2,5,10$. Write $\widehat P=\sum_j(a_j\Re Z_j-b_j\Im Z_j)$. The [proof](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/impedance-pulses/bounds.md) and [exact coefficients](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_pulses_rules.csv) certify a worst relative error of **at most 0.18%** before measurement error, for the 12 combinations used in this study to displayed precision. At 100 ms the bound is at most 0.085%. Component error of $\eta$ mΩ adds at most $2.5\eta$ mΩ. The proof applies to any finite step response in this class. The empirical errors test the applicability of these assumptions.

## Source and measurement

Mathias Rehm, Marco Fischer, Manuel Rubio-Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, [*Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries*](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025, [TUM measurements](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We processed GEIS_RDC MATLAB files into new estimates and comparisons. This study is independent of the optical study on a particle. The same archive supplied different files for our [voltage-rest study](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/rest-information/README.md).

Use three serials per model, temperatures 10, 20, 25, 30, 35 and 45 °C and 11 charge levels. HAKADI and CY are sodium-ion cells. HAIDI is lithium iron phosphate. Match by model, serial, temperature and stated charge level. Of 594 possible combinations, 592 have both required tables. Two HAKADI conditions lack spectra and one of those lacks the pulse trace. Seven HAIDI sweeps lack a single finite point around 0.04 Hz. Drop only those rows. The CY export adds 66 pairs labeled x_10_GC and x0_GC, interpreted as likely -10 and 0 °C. They are absent from the README's temperature list and [scored separately](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_pulses_extra.csv).

[Coverage](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_pulses_coverage.csv) · [Reader](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/scripts/rehm_impedance.py) · [Analysis](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/scripts/impedance_pulses.py). Convert hours to ms and impedance in Ω to mΩ. Check nested table IDs, row and column labels and variable names. Pairing does not establish identical internal states or fixture properties.

\newpage

### Defining a pulse

Select contiguous $|I|>0.05$ A runs. Small pulses last 120-180 ms with median magnitude strictly between 0.06 and 0.4 A. Larger discharges run longer than 180 ms up to 12 s, exceed 0.45 A and have a median magnitude from 8.5 to 11.5 times the median small discharge magnitude. Require five pre-step samples within 275 ms, each at most 0.03 A in magnitude. Use their separate current and voltage medians as baselines.

Time zero is the first active sample. Use five samples centered nearest the target within the run, with center error at most the larger of 0.51 ms and 1% of target time. Require the change in median current to agree with the run median within 3%. Compute $1000\,\Delta V/\Delta I$ from median differences and take the median across eligible repeats per condition. Filters were implemented after examining file structure and example current sequences. Only the center time is constrained. Sparse samples can widen the window, which motivates the [waveform check](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/pulse-kinetics/README.md).

## C82 · Comparison with single-frequency methods

[By serial](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_pulses_cells.csv) · [Equal-cell averages](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_pulses_errors.csv). Average absolute errors across available conditions within serial, then across serials. Use nearest real impedance in log frequency. For a trained comparator, choose a nominal frequency from the first sweep of the alphabetically first eligible serial per model, pulse class and duration. Minimize mean absolute error on that serial and freeze the choice before scoring the remaining serials. Each model contributes two held serials in the main comparison. This is retrospective transfer within one archive.

| Discharge, mean absolute error in mΩ | Conditions | Six | $1/(2\pi t)$ | $1/t$ | 1 kHz | Trained |
|---|---:|---:|---:|---:|---:|---:|
| Small, 100 ms | 592 | 2.257 | 3.476 | 29.486 | 55.464 | - |
| Small, 100 ms held | 394 | 2.223 | 3.528 | 29.567 | 55.453 | 1.328 |
| Small, 10 ms | 570 | 0.715 | 6.928 | 20.457 | 26.165 | - |
| Small, 10 ms held | 380 | 0.630 | 6.968 | 20.444 | 26.142 | 1.771 |

\includegraphics[width=\linewidth]{predictions.pdf}

**Figure 4.** The same six held cells supply each comparison. The trained frequency uses small-pulse results from another cell of each model. The other methods require no pulse calibration.

There were 6,512 eligible small discharge pulses at 100 ms, eleven per condition. Mean absolute percentage error was 2.19% with six readings. The 35.1% improvement over the fixed angular-frequency rule passes the planned 10% criterion. The trained single frequency does better on all three held model averages at 100 ms. At 10 ms the six readings beat the trained choice for both sodium models and lose for HAIDI. The early comparison loses some CY conditions through the current and timing filters. Small charge at 100 ms gives 2.315 mΩ with six and 3.390 mΩ with the angular rule.

\newpage

## C83 · Sensitivity to current and duration

| Larger discharge | Eligible conditions | Cells | Six, mΩ | $1/(2\pi t)$, mΩ | $1/t$, mΩ |
|---|---:|---:|---:|---:|---:|
| 10 ms | 296 | 6 | 4.232 | 11.224 | 24.157 |
| 100 ms | 347 | 8 | 8.327 | 3.613 | 27.780 |
| 1 s | 490 | 8 | 11.258 | 10.783 | 6.944 |
| 5 s | 512 | 8 | 12.833 | 12.806 | 14.878 |

At 100 ms the fixed angular rule now beats the six-frequency estimate. The [paired results](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_pulses_matched.csv) compare identical conditions. On 86 HAKADI pairs the six-reading mean error rises from 3.69 to 15.43 mΩ. On 121 CY pairs it rises from 3.54 to 9.40. On 140 HAIDI pairs it falls from 0.354 to 0.258. These three comparisons weight conditions equally within model. CY contributes no qualifying large 10 ms observation. A measured current still rising at the target can fail the 3% filter. Selection and changes in the load waveform can affect both rankings.

## C84 · An error larger than approximation alone

[Sensitivity](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_pulses_sensitivity.csv). At 100 ms the six-reading small discharge estimate is high on 194/196 HAKADI, 196/198 CY and 187/198 HAIDI pairs. Replacing the pre-step median by the last resting sample gives 194, 189 and 177. Reading 0.4 ms later gives 194, 196 and 175 among available cases. A common direction survives these changes. First and last pulse checks expose variation across repeats.

Let $P$ be the ideal step resistance, $z$ the measured result and $\delta$ the approximation bound. Suppose each impedance component and the measured pulse resistance have absolute error at most $\eta$ mΩ. Then

$$
|\widehat P-z|\le\delta |z|+(3.5+\delta)\eta.
$$

At 100 ms, 586 of 592 small discharge pairs exceed the approximation term alone. Even $\eta=1$ mΩ leaves 129 conflicts. These tolerances are scenarios. A conflict challenges the joint assumptions. It cannot isolate nonlinearity, instrument error, imperfect rest or shape of the applied pulse. The [independent triplet checks](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/impedance-extrapolation/README.md) find whole-spectrum failures at high frequencies. Our six inputs are all below 171 Hz, and a lower-band fit to a few readings need not extend to one global circuit.

\newpage

## C87-88 · What time did the pulse begin?

After seeing larger 10 ms errors with longer pre-step gaps, we tested two alternative clocks. Subtract half the interval between the last resting and first active samples from the target, or subtract $3.6\times10^6 Q_0/|I|$ ms, where $Q_0$ is the first active step-discharge counter in Ah and $I$ is median pulse current in A. Require a preceding counter within $10^{-9}$ Ah of zero, nonnegative inferred time and consistency with the gap within 0.05 ms. This is an equivalent duration at constant current. A ramp or counter convention might give it a different physical meaning.

[Clock comparison](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_pulses_clock.csv). The table gives 10 ms mean absolute errors in mΩ among the **same** larger discharges for all three clocks. Short gaps are at most 1 ms.

| Model and gap | Used / nominal | First sample | Midpoint | Counter |
|---|---:|---:|---:|---:|
| HAKADI long | 60 / 101 | 5.430 | 6.308 | 0.976 |
| HAIDI long | 18 / 37 | 0.992 | 1.045 | 0.247 |
| HAKADI short | 27 / 27 | 0.672 | 1.319 | 1.137 |
| HAIDI short | 131 / 131 | 0.103 | 0.138 | 0.124 |

\includegraphics[width=\linewidth]{timing.pdf}

**Figure 5.** Mean absolute error after adjusting the effective start time of larger discharges. The counter comparison is retrospective. The longer recording gaps exceed 1 ms.

The counter improves 44/60 long-gap HAKADI and 16/18 long-gap HAIDI comparisons. It worsens the short-gap averages and offers no mean improvement at 100 ms in any model and gap group. Inclusion depends on timing, including whether the adjusted target has already passed at the first sample. Independent synchronization is needed to establish the cause. The [reaction comparison](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/pulse-kinetics/README.md) treats the current-dependent 100 ms changes separately.

[Reproduction](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/REPRODUCE.md) · [Prior work](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/research/prior-work.md). The most direct validation would record impedance and synchronized pulses on additional serials at identical temperature, state of charge and rest history. A small-signal comparison cannot establish safe current, ageing or energy performance.


\clearpage

# A uniform approximation to pulse resistance

**C81 · 28 December 2026** · [Study](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/impedance-pulses/README.md) · [Code](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/scripts/impedance_step.py) · [Coefficient tests](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/tests/test_impedance_pulses.py)

## Physical model

Let $s=i\omega$ with $\omega=2\pi f$ and write the series impedance as

$$
Z(s)=R+Ls+\frac{D}{s}+\int_0^\infty\frac{d\mu(\lambda)}{\lambda+s}.
$$

All coefficients and the measure are nonnegative. Assume the step response is finite. For a unit current step from zero at time zero, at $t>0$ the voltage per ampere is

$$
P(t)=R+Dt+\int_0^\infty\frac{1-e^{-\lambda t}}{\lambda}\,d\mu(\lambda).
$$

The series inductance contributes only an impulse at onset. For a nonideal input its voltage may persist. The integral permits continuous positive distributions. Material properties need not be inferred separately.

## Six readings

For $x=\lambda t$ and $u_j=\omega_j t$, let

$$
K(x)=\sum_j\frac{a_j x+b_j u_j}{x^2+u_j^2},\qquad
F(x)=\frac{1-e^{-x}}{x},\quad F(0)=1.
$$

The single-mode contribution in $\widehat P=\sum(a_j\Re Z_j-b_j\Im Z_j)$ is $tK(x)$. Enforce

$$
\sum a_j=1,\quad\sum b_j/u_j=1,\quad\sum b_j u_j=0,
\qquad\sum(|a_j|+|b_j|)\le2.5.
$$

The equalities handle $R,D,L$ exactly. If $|K-F|\le\delta F$ everywhere, positivity gives $|\widehat P-P|\le\delta P$, uniformly over all such mixtures. A single mode shows why uniform control of the kernel matters. Measurement errors are separate. With absolute error at most $\eta$ in each real and imaginary component, the last constraint limits additional error to $2.5\eta$.

The candidate rule minimizes maximum relative discrepancy over 1,200 geometrically spaced points from $10^{-5}$ to $10^5$. Solve a linear program with positive and negative coefficient parts and budget 2.49999. Frequencies were selected by comparing ideal kernels before pulse scoring. No global optimality is claimed. Round free weights to ten decimals and solve for the last real weight and first and last imaginary weights as fractions. Test a tolerance one to two increments of 0.00005 above the gridded discrepancy. An independent rational calculation then checks every rate.

\newpage

## Proof between the grid points

Put $N/D_0=xK(x)$, clearing the positive product $D_0=\prod(x^2+u_j^2)$. For $m=56$ use $E=\sum_{k=0}^m x^k/k!$. Taylor's inequality gives $E\le e^x\le E+x^{m+1}e^x/(m+1)!$. Consequently

$$
\frac{E-1}{E}\le 1-e^{-x}\le
\min\left(1,\frac{E-1+x^{m+1}/(m+1)!}{E}\right).
$$

For the upper bound on $NE$ use $(1+\delta)D_0(E-1)$ everywhere. For the lower use $(1-\delta)D_0(E-1+x^{m+1}/(m+1)!)$ through 16 and $(1-\delta)D_0 E$ above 16. At zero use continuity. The check rescales each polynomial difference to integer coefficients, substitutes $x=16z/(1+z)$ or $16+z$ for the split, then recursively covers $[0,\infty)$ by $z=w/(2+w)$ and $1+2w$. Clear positive denominators. Nonnegative coefficients on every final interval prove the signs. The [table](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_pulses_rules.csv) gives all rational weights and terminal counts.

The computation uses the decimal 6.283185307179586 for $2\pi$ and decimal representations of the stored frequencies. This amounts to evaluating at a slightly rescaled time. The step response is nonnegative, increasing and concave, so its fractional change is bounded by the fractional time change. Use an extra $10^{-14}$ on the relative error for that conversion. Individual impedance readings, observed cell behavior and generator timing are outside this numerical argument.

[Checks on the measured records](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/impedance-pulses/README.md) show why approximation error alone is insufficient to describe practical accuracy.


\clearpage

# What do two complex impedance readings imply at a higher frequency?

**C85-86 · 28 December 2026 · Theory and within-sweep checks**

[Plan and post hoc addendum](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/impedance-extrapolation/PLAN.md) · [Code](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/scripts/impedance_extrapolation.py) · [Checks](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/tests/test_impedance_extrapolation.py)

**In every one of 196 HAKADI sweeps, a real-only extrapolation bound fails while the measured real part is still positive**, even allowing ±0.1 mΩ per reading. Two imaginary inputs can tighten the admissible range at lower frequencies. We derive both sharp endpoints without imposing a fastest relaxation or a known lead inductance. The frequency scan was added after inspecting the primary 100 kHz failure.

## C85 · A finite-frequency target

At frequencies $f_1<f_2<F$, given the two lower complex readings, find the sharp range of $\Re Z(F)$. High-frequency resistance is difficult to identify because arbitrarily fast relaxation can mimic a resistor on a finite band. A finite target avoids prescribing an inaccessible high-frequency limit.

Rescale frequency to $s=f/F$. Consider a nonnegative distribution of parallel RC relaxations in series with a resistor, a lead inductance and a blocking capacitance,

$$
Z(s)=R+i s L+D/(i s)+\int_{t>0}\frac{d\mu(t)}{t+i s}.
$$

All coefficients and the measure are nonnegative. They absorb frequency units, including $2\pi F$. Allow arbitrary finite rates and arbitrarily large $L$, assuming the displayed impedances converge. Here $L$ is the scaled coefficient, in impedance units. This class is narrower than all passive circuits. In particular it imposes frequency-independent series resistance and inductance. The calculation uses classical moment bounds by polynomial majorants, as in Bertsimas & Popescu, [*Optimal Inequalities in Probability Theory*](https://doi.org/10.1137/S1052623401399903) (2005). See also the positive relaxation construction in [C65-66](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/manuscripts/optical-relaxation/README.md). Priority for the special formulas below has not been assessed.

\newpage

### Feasibility of the two inputs

Write $u=f_1/F$, $v=f_2/F$, $a=u^2$, $b=v^2$. Put $A_j=\Re Z(s_j)$ and $B_j=-\Im Z(s_j)/s_j$, where $s_1=u,s_2=v,s_3=1$. Define

$$
q=\frac{B_1-B_2}{b-a},\quad p=\frac{A_1-A_2}{b-a},\quad
\ell=\frac{bB_2-aB_1}{b-a},\quad k=A_2-ap .
$$

Divide $\mu+D\delta_0$ by $(t^2+a)(t^2+b)$ to get a measure $\nu$. Its zeroth through third moments are $q,p,\ell+L,k-R$. Thus two exact complex readings are compatible **if and only if**

$$
q,p,k\ge0,\qquad p^3\le q^2 k,\qquad (\ell_+)^2\le p k .
$$

Necessity follows from Jensen and Cauchy-Schwarz. For $p>0$, put mass $p/t_*$ at $t_*=\sqrt{k/p}$ and the remaining mass $q-p/t_*$ at zero. Take $R=0$ and $L=\sqrt{pk}-\ell$. Multiplying back by the two factors recovers the physical spectrum, with any zero atom assigned to $D$. For $p=0$ use only the zero atom, $R=k$, $L=-\ell$, and $A_3=A_2$.

### Lower endpoint, elementary upper bounds and the role of phase

For $p>0$ set $d=(A_2-A_3)/(1-b)$ and $h(t)=t/(1+t^2)$. Then

$$
d=\int t\frac{t^2+a}{t^2+1}\,d\nu=p-(1-a)\int h\,d\nu.
$$

Weighting by $t\,d\nu/p$, the mean of $t^2$ is at most $k/p$. Concavity and monotonicity of $(x+a)/(x+1)$ give $d\le pA_2/(A_2+(1-a)p)$, attained by the previous two-atom construction. Equivalently,

$$
A_3\ \ge\ \frac{(b-a) A_1 A_2}{(1-a)A_1-(1-b)A_2}.
$$

This sharp lower bound uses **only real readings** once the inputs are compatible. Conversely $d\ge ap$, sharp as an infimum with just the real inputs by taking the positive rate toward zero. This gives the real-only upper endpoint. Monotonicity alone gives $0\le A_3\le A_2$.

Now normalize $\nu$ by $q$, and put $m=p/q$, $l=\ell/q$, $K=k/q$. A quick upper bound for $A_3$ uses $E h\le h(\min(m,1))$, by concavity up to one and the global maximum there. This is sharp given just mass and mean, allowing a limiting high rate when $m>1$. It eliminates $L$ completely. The full bound next retains the restrictions from $R,L\ge0$.

\newpage

### Exact maximum of $E h$, hence of $A_3$

The normalized first moment is $m$, the second at least $l$ and third at most $K$. If $K=m^3$, the distribution is forced to a single point. If $m\le1$ and $l\le m^2$, the point mass at $m$ attains the quick bound. Otherwise choose a second moment $w$ as follows.

1. Start with $w=\max(l,m^2)$. For $w>m^2$ set $S=(K-mw)/(w-m^2)$ and $P=mS-w$. Use the right limit at $m^2$.
2. If $P>1$ and $P(P-1)>S^2$, increase $w$ until equality. There is one such crossing. Indeed $P(P-1)/S^2=(m-w/S)^2(1-1/P)$ decreases to zero as $P$ decreases to one. Its right limit at $m^2$ is $m^2$. Here $S$ decreases and $P$ reaches zero by $w=\sqrt{mK}$.
3. If instead $P\le1$, reset $P=1$, $S=(K+m)/w$ and permit an additional atom at zero.

Without the additional atom use the two roots of $t^2-St+P$ with weights giving mean $m$. They are positive and straddle $m$ since $m^2-Sm+P=m^2-w<0$. The recursion gives second moment $w$ and third $K$. With the additional atom the two roots straddle $w/m$, because $w^2\le mK$. Assign weights proportional to the probabilities giving that mean, divided by their positive rates and multiplied by $m$. Their sum is $mS-w\le1$ by the reset condition. Place the remainder at zero. The repeated-root case uses mass $m$ at one. The resulting expectations are respectively

$$
E h=\frac{SP+(1-P)m}{S^2+(1-P)^2},\qquad E h=m-w/S .
$$

**Certificate.** Put $D_0=S^2-(P-1)^2>0$, $z=2(P-1)S/D_0$, $M=D_0+2z(P-1)S$. The following function is a cubic polynomial, by cancellation at $t=\pm i$.

$$
J(t)=h(t)+\frac{(t+z)(t^2-St+P)^2}{M(1+t^2)}.
$$

It majorizes $h$ on $[0,\infty)$ with equality on the support. Its cubic coefficient is positive and its quadratic coefficient $(z-2S)/M\le0$ by $P(P-1)\le S^2$. When the second-moment constraint is slack the coefficient vanishes. Thus the constructed distribution maximizes $E h$. The upper endpoint is $A_2-(1-b)[p-(1-a)q E h]$. Convex combinations attain every intermediate real target.

The code uses rationals from shortest decimal strings. At an irrational crossing it bisects toward equality on the side with nonpositive quadratic coefficient. An attainable expectation and a majorant bound using $l,K$ differ by at most $10^{-14}$ in normalized expectation. The CSV records the corresponding largest impedance gap. Analysis stops if a target lies inside the unresolved gap.

### Independent absolute errors

Each component $A_1,\Im Z_1,A_2,\Im Z_2,A_3$ can move by up to $e$. For a necessary linear inequality $c\cdot y\ge0$ in these five readings, exclude when $c\cdot y+e\|c\|_1<0$. Combine coefficients **before** taking absolute values. All contrasts are chosen from input readings only. In addition to signs, the input checks use $K$-type moment bounds in unnormalized form,

$$
k-3x^2p+2x^3q\ge0,\qquad k-2x\ell+x^2p\ge0\qquad (x\ge0),
$$

from $(t-x)^2(t+2x)$ and $t(t-x)^2$. For the target, test $ap\le d\le p$, the tangent inequality $d\le(1-s)^2p+s^2 A_2/(1-a)$ for $s\in[0,1]$, and $d\ge p-(1-a)\sum_j J_j(q,p,\ell,k)_j$ from the majorants. Also evaluate the real-only lower endpoint at $A_1+e$ and $\max(0,A_2-e)$, since it decreases in its first argument and increases in its second. Compare against $A_3+e$. These are rigorous exclusions. At nonzero error a pass is inconclusive since different contrasts can favor different perturbations.

\newpage

## C86 · What happens in the archive?

M. Rehm, M. Fischer, M. Rubio-Gomez, M. Schütte, D. U. Sauer and A. Jossen, [*Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries*](https://doi.org/10.1016/j.jpowsour.2025.236290) (2025), [TUM measurements](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We extracted the GEIS_RDC spectra, computed new intervals and aggregated the comparisons. These are our model checks. They need not reflect the authors' use of the data.

Use all GEIS_raw sweeps, three recorded serials per model. The main set spans 10, 20, 25, 30, 35 and 45 °C and eleven stated charge levels. HAKADI has 196 available sweeps out of 198, CY and HAIDI 198 each. The high-energy HAKADI and high-power CY models are sodium-ion. HAIDI is lithium iron phosphate. The CY export has 66 additional sweeps under labels x_10_GC and x0_GC, interpreted as likely -10 and 0 °C but absent from the source README's temperature list. We retain them as CY_extra. Seven HAIDI sweeps lack a point near 0.04 Hz, outside the selected bands.

For each nominal target $F_0$ take the closest log-frequency records to $F_0/10,F_0/\sqrt{10},F_0$, all within a factor 1.15. No triplet was skipped. Use actual frequencies and convert Ω to mΩ. Only the two inputs and their frequencies determine the exact interval and all contrast directions. The target imaginary part is unused. These are held-out components of the **same** sweep. The triplets overlap, and each can use a different feasible spectrum.

[Exact intervals and misses](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_extrapolation_exact.csv) · [Robust exclusions](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_extrapolation_robust.csv)

| Nominal target | HAKADI | CY | HAIDI |
|---|---:|---:|---:|
| 1, 10, 100 and 1,000 Hz individually | 0 / 196 | 0 / 198 | 0 / 198 |
| 10 kHz | 0 / 196 | 198 / 198 | 198 / 198 |
| 100 kHz, primary | 196 / 196 | 198 / 198 | 198 / 198 |

Entries are excluded triplets / available triplets. Counts are identical for exact inputs and all three absolute error scenarios, ±0.01, ±0.1 and ±1 mΩ per component. The CY extra subset follows the main CY pattern. The point at which a test fails matters.

* At 100 kHz every CY and HAIDI input pair already has **rising** real impedance, even after allowing ±1 mΩ. In HAKADI the two inputs are compatible but every target is negative. The nominal 100 kHz check therefore fails for elementary reasons across the entire set.
* At 10 kHz all CY pairs are compatible and the higher target rises too far. Of 198 HAIDI input pairs, 33 fail exactly and the remaining 165 miss high. At ±0.1 or ±1 mΩ none of the HAIDI inputs is separately excluded, but every target rise still violates the model.
* At 10 Hz the median admissible width in HAKADI falls from **29.09 to 20.27 mΩ** on including the imaginary inputs. For CY it falls from 28.44 to 18.52 and for HAIDI from 9.30 to 8.97 mΩ. The comparisons use the sharp real-only closure and full interval. These intervals can remain wide. The imaginary channels add no exclusions on the six nominal targets.

\newpage

### Does the model fail before a negative real reading?

The HAKADI sign result motivated a [retrospective scan](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_extrapolation_transition.csv) fixing the same nominal 10 and 31.6 kHz input pair and testing **every** higher recorded real part in ascending frequency order. Require each observed target to exceed the error allowance. Stop counting before the first one whose lower endpoint reaches zero. CY and HAIDI already fail the input checks.

[First exclusions](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/results/impedance_extrapolation_onset.csv). At ±0.1 mΩ, **all 196 HAKADI sweeps** violate the real-only lower bound while still strictly positive. The median first exclusion is 73.35 kHz, with range 58.78-85.64 kHz. The three serials contribute 66, 64 and 66 such sweeps. No simple decreasing-slope check $0\le d\le p$ alone accounts for these positive-target failures at this allowance. Raising the allowance to ±1 mΩ leaves **74 of 196** with a certified positive-target failure.

## Decision and limits

Separate instrument and fixture effects from cell behavior before using these high bands for series resistance estimates. Frequency-dependent lead losses, non-RC dynamics, shifts in operating point, compensation and calibration all warrant scrutiny. The exclusions cannot identify the cause. They apply to the exported readings under the stated class and budgets. They do not invalidate general passive models. Passing every lower triplet separately does not establish one global spectrum. Error scenarios lack independent calibration, and serial count limits population inference. A next check needs independently calibrated complex uncertainty and transfer to new serials and fixtures.

## Replay

Download the three GEIS_RDC MATLAB files from the linked archive into one directory. The [shared reader](https://github.com/JaredVogler2/Battery_Agent/blob/b8c32439471e34ae38b0d81f10ffd0c871065a7d/projects/charging/scripts/rehm_impedance.py) pins file names, SHA-256 hashes, table structure and labels. Use Python 3.11+, NumPy, SciPy and h5py. Only the standard library is required for the offline tests. With REHM_GEIS set, tests add a full replay and eight independent linear programs over direct complex impedances, using a 5,000-rate grid on four synthetic examples. The gridded LP is a numerical check. The derivation and certified endpoint comparisons do not depend on a rate grid.

~~~sh
python3 -B projects/charging/tests/test_impedance_extrapolation.py
export REHM_GEIS=/path/to/GEIS_RDC
python3 -B projects/charging/scripts/impedance_extrapolation.py --root "$REHM_GEIS"
python3 -B projects/charging/tests/test_impedance_extrapolation.py
~~~

The script checks all four CSVs byte for byte. Add the write flag only to regenerate. The exact table separates input failures and target misses, the robust table lists further exclusions among remaining inputs, and the scan tables record frequency ranges, ordinals and per-sweep counts. The labels in the transition table apply input, negative, slope, stronger real, then full complex tests in that order.
