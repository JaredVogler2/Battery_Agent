# Can earlier activity explain a smaller voltage dip per ampere?

**C91-94 · 28 December 2026 · Exploratory methods study**

[Analysis sequence](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/manuscripts/pulse-history/PLAN.md) · [Proof](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/manuscripts/pulse-history/bounds.md) · [Code](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/projects/charging/scripts/pulse_history.py) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/projects/charging/tests/test_pulse_history.py)

## Abstract

We compare two current histories without fitting a battery's relaxation spectrum. Backward charge integrals give a response inequality for passive linear circuits. A separate term bounds residual polarization from before the observed rest. One earlier voltage change yields a minimax correction of that free response. Applying the test to data from Rehm et al., we observe smaller voltage loss per ampere at the larger of two nominal currents in 20 of 20 comparisons on five sodium-ion cells at 10 °C. After excluding one interrupted record, 17 of 19 violate the passive model even allowing 5 mV per dip, 5 mA per current reading and 5 V of summed absolute mode voltages at each rest start. The result is sensitive to waveform assumptions and cannot identify a particular reaction. A different comparison after short rests is markedly more sensitive to history and current error.

## C92 · Two long discharges

Take a CY cell at 30% charge and 10 °C, serial PJ002. After roughly 100 ms a 0.571 A load produced a 115.8 mV dip. The 1.714 A load produced a 292.7 mV dip. The larger current drew about three times as much, but the voltage dip grew by a factor of 2.53. Using the measured current envelopes gives a lower multiplier of 2.964 under the linear model. This yields a signed error margin of 12.72 mV. Allowing the larger current and history uncertainties below leaves 10.84 mV.

The same result in a group does not make the settings independent observations. CY contributes two cells with four charge levels each. HAKADI contributes three cells with four levels each. Absolute dips grew in all 20 sodium comparisons. For description we divide each dip by that pulse's median discharge current. The median relative reduction in this ratio was 17.6% for CY and 20.3% for HAKADI. The test uses current over time, including the starting gap.

| At 10 °C, nominal 100 ms | Cells | Settings | Median change, mΩ | Excluded at 1 mV | Excluded under stress |
|---|---:|---:|---:|---:|---:|
| CY sodium-ion | 2 | 8 | -35.84 | 8 | 8 |
| HAKADI sodium-ion | 3 | 12 | -45.70 | 10 | 10 |
| HAIDI lithium iron phosphate | 3 | 12 | -0.64 | 0 | 0 |

**Reading the counts.** Unless specified, allow 1 mV per voltage change, a 1000 mV absolute initial mode voltage budget per pulse, and the recorded current envelopes without added error. Stress means 5 mV, 5000 mV and an extra 5 mA per current reading together. The budgets are hypothetical. A failure concerns the joint circuit and measurement assumptions. A pass is inconclusive. The two HAKADI cases that did not separate had gaps of about 43 and 36 ms before the smaller load. No reverse exclusion occurred at the main allowance.

\newpage

## Coverage and the temperature comparison

[All settings](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/projects/charging/results/pulse_history_coverage.csv) · [Individual comparisons](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/projects/charging/results/pulse_history_primary.csv) · [Temperature matches](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/projects/charging/results/pulse_history_matched.csv)

At the five planned charge labels, 184 of 270 records have three long discharges. The other 86 have one. Triples occur only at 30, 45, 60 and 75%. CY PJ005 has no triple and neither do the other CY cells at 25 °C. Six pairs have no accepted primary time, leaving 178. In PJ008, 60% and 10 °C, one 7762 s timestamp gap interrupts the rest. We keep the original count above and report a second analysis below that excludes rest sampling gaps above 61 s. The remaining 177 settings have no such gap. Sparse rest sampling cannot establish continuous inactivity.

| Screened long rests, 100 ms | Sodium settings | Excluded at 1 mV | Excluded under stress | HAIDI excluded at 1 mV |
|---|---:|---:|---:|---:|
| 10 °C | 19 | 17 | 17 | 0 of 12 |
| 20 °C | 19 | 14 | 0 | 0 of 11 |
| 25 °C | 12 | 2 | 0 | 0 of 11 |
| 30 °C | 19 | 0 | 0 | 0 of 12 |
| 35 °C | 20 | 0 | 0 | 0 of 11 |
| 45 °C | 19 | 0 | 0 | 0 of 12 |

\includegraphics[width=\linewidth]{paired.pdf}

**Figure 1.** Signed margins with a 5 V history budget and 5 mA per current sample. Each line joins the same cell and charge label. Above 5 mV the model fails even allowing 5 mV per dip.

At 10 and 20 °C, **18** screened sodium settings share a cell and charge label. Under stress the corresponding counts are **16 versus zero**. The matched table retains the interrupted case to show the original comparison, with 19 shared sodium settings and 17 versus zero at 5 mV under the default current and history assumptions. The 20 °C result at 1 mV differs from the [earlier small-pulse test](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/manuscripts/pulse-kinetics/README.md). The new comparison uses larger absolute current changes and different rests.

[All clocks, current pairs and durations](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/projects/charging/results/pulse_history_conditions.csv). The timing check using an earlier small reading and later large reading separates 15 of 15 eligible cold sodium comparisons at 100 ms before the interruption screen, losing five. In the primary clock at 1 s, 17 of 17 eligible cold sodium settings separate at 1 mV and zero of 11 HAIDI settings do. At 5 s, 19 of 19 sodium settings and **9 of 9 HAIDI settings** separate. The contrast with HAIDI at 100 ms does not hold throughout the pulse.

\newpage

## C94 · What changes after a short rest?

The [earlier analysis](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/manuscripts/pulse-kinetics/README.md) compared discharges differing by roughly a factor of ten and assumed relaxed starts. Small discharges followed short charge pulses by about 5 s. The large discharges followed far longer pauses. We revisit the same 44 cold sodium settings with the small repeat closest to the earlier median. This test uses individual baseline and target samples, a new current comparison and a rest window of about 4.05 s before the small pulse. The readout differs from the earlier five-sample medians.

[Correction tests](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/projects/charging/results/pulse_history_adjustment.csv). In the new calculation, removing all unknown initial polarization gives 44 exclusions at 1 mV. Allowing 1 V of summed absolute mode voltages costs up to 8.21 mV in the comparison, and **none** remain. That loss of information motivated a further measurement. Use the baseline and voltage about 250 ms earlier to estimate the free drift of the small pulse, with a coefficient determined solely by time. Account for the current during that interval and the additional voltage uncertainty.

| Short-rest test at 1 mV, 1 V initial budget | No added current error | 1 mA extra | 5 mA extra |
|---|---:|---:|---:|
| No drift correction | 0 | 0 | 0 |
| Extend the previous slope | 38 | 25 | 0 |
| Minimize worst free-decay error | 42 | 29 | 0 |

\includegraphics[width=\linewidth]{short.pdf}

**Figure 2.** Counts out of 44, using the same baseline 250 ms earlier. The uncorrected result was zero at all three settings.

With the minimax correction the corresponding first-column counts for earlier readings at 100, 500 and 1000 ms were 37, 43 and 41. The planned additional check used 250 ms. The timing choice followed inspection of the uncorrected failure. This comparison is less robust than the long-rest finding.

\newpage

## Extraction and error model

Mathias Rehm, Marco Fischer, Manuel Rubio Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, [*Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries*](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025, [TUM archive](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transformed the GEIS_RDC current and voltage series into the five tables linked here. The published 0.5, 1 and 1.5 C labels refer to rates scaled by measured capacity. Their actual currents differ by product and temperature. Our table labels 1, 2 and 3 refer to positions in the sequence.

Select contiguous discharges above 0.3 A lasting 8-12 s. Require exactly three at the planned labels and medians within 2% of 1:2:3 relative to the middle current. Use the last recorded resting sample as baseline. Take the shortest recorded pre-window spanning at least 3000 s before it for long rests or 4 s for short rests. Require absolute resting samples at most 0.03 A. Time is measured from the first active sample. Take the nearest sample within 10 ms of the target. For the alternate clock, take the last smaller-pulse sample by the target time after baseline and the first larger-pulse sample at or beyond the target time after its first active sample, each within 10 ms on its own clock. The tolerance includes a 10 ns rounding guard.

Assume rest current remains inside the recorded range including zero. Assume active current between samples stays between adjacent readings. In the onset gap allow current from the lesser of zero and the last resting current up to the largest discharge observed through readout, including the baseline. Widen these bounds by the stated current error. The instantaneous resistor uses endpoint differences. We treat timestamps as accurate. Each voltage **change** gets a separate error allowance. A uniform bound of half that size per voltage reading would suffice.

## Interpretation and next test

The [original paper](https://d-nb.info/1370379285/34) describes the ascending amplitudes in section 2.2. Its resistance figures compare positive and negative 1 C pulses over duration. [Ludwig et al.](https://doi.org/10.1016/j.jpowsour.2021.229523) already observed smaller resistance at higher current at 1 s in lithium-ion cells. The candidate contribution is the quantitative comparison under uncertain prior polarization, including an optimal recovery calculation for one free-decay observation. [Prior work and scope](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/research/prior-work.md) · [Replay](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/projects/charging/REPRODUCE.md).

Ascending current order is confounded with elapsed time. Temperature, state of charge, open-circuit voltage, hysteresis, instrument behavior and the relaxation spectrum can change between pulses. Rejecting one fixed passive model does not establish a chemical mechanism. Repeat on new serials with randomized order, synchronized channels, matched charge and temperature, an independent current monitor, a passive reference and calibrated error bounds. Test both rest durations. The present study reuses a single public archive.


\clearpage

# Bounds on a voltage change after partial rest

**C91 and C93 · Mathematical appendix**

[Study](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/manuscripts/pulse-history/README.md) · [Implementation](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/projects/charging/scripts/pulse_history.py) · [Independent checks](https://github.com/JaredVogler2/Battery_Agent/blob/5708e90d650833995a09031a0ef3c67d083219a6/projects/charging/tests/test_pulse_history.py)

## C91 · How much memory can survive a rest?

Take discharge current as positive and let a voltage loss be positive. The observed dip is terminal voltage immediately before the pulse minus terminal voltage at readout. Assume a fixed linear circuit with nonnegative series resistance, independent parallel RC elements in series, optional ideal blocking storage and no inductive or unrelated voltage changes. Treat constant open-circuit voltage as an offset, or a linear local charge effect as part of blocking storage. Allow different starting voltages. The arguments extend to positive mixtures with finite response and summable absolute initial voltage.

An RC element of resistance $R$ and rate $k>0$ satisfies $\dot v=k(Ri-v)$. Suppose its voltage is $v_0$ at time $-L$, with baseline at zero and readout at $T>0$. Its contribution to the dip is

$$
R\int_0^T k e^{-kx}\{i(T-x)-b_k\}\,dx-v_0 F(k),
\qquad b_k=\int_{-L}^0 k e^{ku}i(u)\,du,
\qquad F(k)=e^{-kL}(1-e^{-kT}).
$$

The unknown voltage can have either sign. If $\sum |v_0|\le M$, the absolute free response is at most $M A(L,T)$, where

$$
A(L,T)=\frac{T}{L+T}(1+T/L)^{-L/T}.
$$

Differentiating gives the unique maximum at $k=\log(1+T/L)/T$. One mode attains it. This is a bound on hidden **absolute mode voltages**, which can cancel at the terminals. A terminal reading of 1 V would not establish $M=1$ V.

\includegraphics[width=\linewidth]{memory.pdf}

**Figure 3.** Maximizing over all decay rates gives a 9.08 mV allowance after 4 s and about 0.0123 mV after 3000 s. Current during the rest is accounted for separately.

\newpage

## Comparing two measured currents

Write $l\le0\le h$ for bounds including zero and all rest currents. Then $l\le b_k\le h$. Use the upper active current minus $l$ for the smaller pulse, and the lower active current minus $h$ for the larger. These bounds also include the ideal blocking term, whose kernel is constant and whose starting value cancels. Treat the instantaneous resistance separately using the change from the measured baseline current.

In backward time let $u$ be this upper profile for pulse 1 and $v$ the lower profile for pulse 2. Extend each by zero after its own duration. Use corresponding upper and lower bounds $u_e,v_e$ for the instantaneous current changes. Assume $u_e>0$, $u>0$ on its duration and a positive multiplier

$$
q=\min\left(\frac{v_e}{u_e},
\inf_{x>0}\frac{\int_0^x v(z)\,dz}{\int_0^x u(z)\,dz}\right).
$$

For every nonnegative nonincreasing memory kernel $w$, $\int w(v-qu)\ge0$ because each prefix integral is nonnegative. Integrate by parts or express $w$ as a positive mixture of indicators of initial intervals. Thus it holds for all RC modes and blocking storage. The ratio is sharp over the larger class of nonincreasing kernels with the specified envelopes because an interval indicator can test any prefix. It can be conservative for exponential modes. For piecewise constant profiles the ratio is fractional linear between successive breakpoints, so scanning both sets of endpoints, including the last, suffices. This comparison allows different lengths, gaps and rise shapes. It does not use a fitted spectrum.

Let $d_j$ denote the measured dips and $A_j=A(L_j,T_j)$. For a common allowance $e$ on each dip, a necessary condition is

$$
q(d_1-e-M A_1)\le d_2+e+M A_2.
$$

The reported signed margin is $[q d_1-d_2-M(q A_1+A_2)]/(1+q)$. A margin **above** the allowance excludes the model in the downward direction. Swap pulses and recompute all envelopes to test the other direction. A nonpositive margin is inconclusive. Satisfying both inequalities does not establish that one common circuit fits.

\newpage

## C93 · One earlier voltage reading

Take a further sample at time $-s$, with $0<s<L$, and form the earlier dip $y$ from $-s$ to zero. Its free term is $-v_0 G(k)$, where

$$
G(k)=e^{-k(L-s)}-e^{-kL}.
$$

Correct $d$ by subtracting $c y$. The worst initial-state error becomes $M\|F-cG\|_\infty$. We first solve the ideal estimation problem with an exact observation of the earlier **free** change. We then account separately for current during rest and measurement error.

**Result.** For $M>0$, a unique $0<c<T/s$ equalizes the positive and negative peaks of $F-cG$. Its worst error is optimal over all estimators of this one free increment, including nonlinear functions of that increment.

**Proof.** The ratio $F/G=(1-e^{-kT})/(e^{ks}-1)$ strictly decreases from $T/s$ to zero. This follows by dividing numerator and denominator by $k$ and integrating their respective decaying and growing exponentials. In the interior range of $c$, both signs occur. The positive peak decreases strictly and the magnitude of the negative peak increases strictly by positivity of $G$ at their interior maximizers. The peaks vary continuously and the dominant sign switches between the endpoints. Outside this range a multiplier cannot improve the maximum.

To compute both peaks without a rate grid, multiply the derivative of $F-cG$ by $e^{k(L-s)}$. Its sign is that of

$$
c(L-s)-(1+c)L e^{-ks}+(L+T)e^{-k(s+T)}.
$$

This expression starts positive and tends to a positive limit. It has a unique minimum at $\log((L+T)(s+T)/((1+c)Ls))/T$ and its value there is negative because the residual changes from positive to negative. Bracket the two roots on either side and solve for equal absolute peaks. For the slope choice $c=T/s$ only the later root is needed.

Let $a,b$ be the positive and negative peak locations at the optimum, with absolute height $E$. Assign signed initial amplitudes $M p$ and $-M(1-p)$ at the two rates, with $p=G(b)/(G(a)+G(b))$. Their earlier free changes cancel exactly. Their future free change has magnitude $M E$. Reversing the signs leaves the input unchanged and reverses the target. No estimate based on this observation alone can have smaller worst error. The multiplier attains it. This construction uses independent signs, which particular histories might restrict.

\newpage

## Returning to measured data

\includegraphics[width=\linewidth]{peaks.pdf}

**Figure 4.** Signed residual for a 1 V starting mode with a 4 s rest, 100 ms pulse and 250 ms earlier reading. Reversing the initial sign reverses the error.

For the earlier dip the forced RC contribution is bounded in magnitude by $(h-l)R(1-e^{-ks})$. The same reasoning applies to blocking storage. Since $1-e^{-kt}$ is concave in $t$, enlarge the main current envelopes by

$$
c\max(1,s/T)(h-l)
$$

on the corrected side only. For the resistor use $i(T)-(1+c)i(0)+c i(-s)$ with a worst-case current error of $2(1+c)$ times the sample allowance. The corrected voltage-difference error is at most $(1+c)e$. This does not require independent random noise. For pulse 1 corrected and pulse 2 unchanged, replace $d_1$ by $d_1-cy$, $A_1$ by $E$, and the denominator $1+q$ by $1+q(1+c)$. Use the appropriate side for the reverse inequality.

For $L=4$ s, $T=0.1$ s, $s=0.25$ s and $M=1000$ mV, uncorrected free decay can change the dip by 9.08 mV to rounding. Slope extrapolation uses $c=0.4$ and leaves 0.608 mV. The minimax coefficient is 0.377086 and leaves 0.275 mV. This optimality concerns the free term only. The best total test with noise, known currents or additional samples is a different problem.


### Independent arithmetic check

For this example set $x=\exp(-k/20)$. The residual is $(1+c)x^{80}-x^{82}-c x^{75}$. With $c=0.3770861046006758$ its derivative after dividing by $x^{74}$ has at most two positive roots by Descartes' rule. Both can be isolated by rational bisection. Bounding both peaks from above and using the two signed amplitudes on page 7 for a lower bound gives

$
0.2750250108 < \text{optimal worst error in mV} < 0.2750250109 .
$

The review bundle includes the standalone Python check. These digits quantify the mathematical example only.