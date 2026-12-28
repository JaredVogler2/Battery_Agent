# A lower bound on current-dependent voltage loss during a cold discharge

**C89–90 · 28 December 2026 · Exploratory methods paper**

[Analysis sequence](PLAN.md) · [Source and pulse detection](../impedance-pulses/) · [Code](../../projects/charging/scripts/pulse_kinetics.py) · [Tests](../../projects/charging/tests/test_pulse_kinetics.py)

**Update after a rest audit.** The small discharges followed a charge by about five seconds. The long discharges followed much longer rests. The [follow-up](../pulse-history/) bounds residual polarization and compares two long discharges. See also [prior work](../../research/prior-work.md) on the static reaction transformation.

## What changed with current?

At 10 °C, in **44 of 44** retained comparisons on two commercial sodium-ion models, a larger discharge gave a smaller voltage drop **per ampere** at 100 ms. Each difference exceeded the 10th–90th percentile range across the smaller repeats. A larger current can still cause a much larger absolute voltage drop. The comparisons comprise five serials, with multiple charge states per cell.

We derive a lower bound on the fraction of apparent resistance contributed by electrode reactions in a specified circuit family. It permits any number of independent symmetric reaction branches and includes charging of the electrical double layer. We then relax the ideal current-step assumption. Under a recorded-current envelope and an illustrative ±5 mΩ allowance per pulse resistance, **43 of 44** comparisons still force some contribution from these branches. These results quantify what that explanation would require. They cannot establish that the mechanism is present.

## C89 · A comparison at any finite time

Assume the voltage loss after a discharge step is a sum of a current-proportional background $I B(t)$, $B(t)\ge0$, and independent reaction voltages in series. Each reaction obeys a symmetric, one-electron Butler–Volmer relation in parallel with a constant double-layer capacitance,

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

Mathias Rehm, Marco Fischer, Manuel Rubio Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, [*Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries*](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025, [TUM archive](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transformed GEIS_RDC current and voltage traces into comparisons at nominal 100 ms. See [selection and timing](../impedance-pulses/) for all 347 matched comparisons and the pulse eligibility rules. Temperature is the label, without a measured uncertainty. Only two CY serials and three HAKADI serials contribute at 10 °C.

The median large-minus-small resistance difference at 10 °C was **−29.35 mΩ for CY**, **−42.08 mΩ for HAKADI** and **+0.076 mΩ for HAIDI**. For the nominal step analysis we represent each pulse type by its median resistance and plateau current magnitude. The smaller sodium-ion steps were 0.123–0.126 A, the larger 1.143–1.260 A to rounding. Differences at 20 °C were substantially smaller in both sodium models.

| 10 °C model | Pairs | Median lower share, exact steps | Median lower share, ±5 mΩ | Median lower share, waveform and ±5 mΩ | Positive under waveform test |
|---|---:|---:|---:|---:|---:|
| CY sodium-ion | 22 | 42.8% | 34.6% | 26.6% | 22 |
| HAKADI sodium-ion | 22 | 45.0% | 39.2% | 36.7% | 21 |
| HAIDI LFP | 15 | 22.6% of 7 compatible | 0% | 0% | 0 |

[Temperature](../../projects/charging/results/pulse_kinetics_temperature.csv) · [Serials](../../projects/charging/results/pulse_kinetics_serial.csv) · [Clock sensitivity](../../projects/charging/results/pulse_kinetics_gap.csv) · [Waveform checks](../../projects/charging/results/pulse_kinetics_envelope.csv)

Eight of 15 HAIDI pairs have an increase incompatible with the exact idealization. At ±5 mΩ all 15 allow zero. Every nominal sodium comparison at 10 °C still requires at least 29.17% for CY or 31.85% for HAKADI under that allowance. Neither the available small-step 10 ms resistance nor the near-1 kHz real impedance exceeds the maximum linear contribution for those cold sodium comparisons. This absence of contradiction does not identify the background.

**What changed in the waveform test.** A first, more conservative approach used the minimum current from 2 ms onward, reducing the duration by 2 ms. With ±5 mΩ this produced a positive bound for 21 HAKADI comparisons and none for CY. The suffix construction was developed after seeing that failure. At the same allowance the minimum lower bound for CY is 19.09% to rounding. The bound is zero for one HAKADI record. Some HAKADI common durations are as short as 56.4 ms. The waveform bound is zero for every retained comparison from 20 through 45 °C at this allowance. A zero bound is inconclusive. These five temperatures provide an internal contrast, with varying coverage.

## How accurate must the voltage changes be?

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
| All at 20–45 °C, of 288 | 32 | 0 | 0 | 0 | 0 | 0 |

[Thresholds by cell and temperature](../../projects/charging/results/pulse_kinetics_voltage.csv). At 10 °C the 43 strictly positive sodium thresholds range from 1.552 to 4.986 mV. The smallest is on CY cell PJ002. All 43 remain separated at 1 mV per dip, 36 remain at 2 mV, and none at 5 mV. All 32 positive thresholds at warmer temperatures occur at 20 or 25 °C and fall below 0.5 mV. These counts measure the sensitivity of a test, conditional on the current envelopes. They do not measure the proportion of batteries with a particular chemical process.

## Interpretation and checks

The result is a quantitative requirement on one kinetic explanation. Asymmetry, transport limitations, hysteresis, electrode heterogeneity, local temperature changes, background relaxation, rest history or instrument response can violate it. A fixed fractional contribution across cells would be unjustified. The model and refinements were selected after examining the data. Test independently with synchronized current and voltage, common relaxed starts, randomized amplitudes, thermal monitoring and new serials. The no-excursion assumption needs its own instrument check.

[Reproduction](../../projects/charging/REPRODUCE.md) · [Prior work](../../research/prior-work.md). The lower bound and waveform extension are candidates for technical review. The reaction law and current dependence of battery impedance have long precedents. No electrode-specific chemistry, increased capacity or lifetime gain has been established.
