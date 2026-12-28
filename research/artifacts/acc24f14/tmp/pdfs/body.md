# Predicting voltage while a battery rests

C95-98 · Methods study and retrospective tests · 28 December 2026

After a device stops drawing power, battery voltage can continue to change. At four seconds into a rest, how much can the last two seconds of readings tell us about voltage at five seconds?

**Theoretical result.** For a specified family of exponential relaxations and bounded sample errors, three readings predict almost as well in the worst case as continuous measurement. In one certified example, the smallest possible worst error falls from 11.33 mV with the present and one past reading to 5.97 mV with the present and two past readings. Extra readings close to the present alone give no such gain. The [proof](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/bounds.md) locates the transition for a third reading. A [fourth reading](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/four.md) lowers worst error to 5.61 mV when 2.3 seconds of history are available.

**Battery result.** A [follow-up test](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/rounded.md) found that four readings beat three on the LFP cells and lost on the sodium cell. A different two-reading rule, trained on separate cells, had smaller average errors on measured records than either theoretical rule. Our forecasts concern a recorded voltage one second later. They do not establish equilibrium voltage, remaining charge or a gain in cell performance.

## C97 · Fixed comparisons

Mean absolute error in mV after roughly ten-second discharges. Smaller is better. The sodium column represents one cell.

| Prediction | A123 LFP | HAKADI sodium |
|---|---:|---:|
| Hold present voltage | 3.894 | 0.517 |
| Continue last slope | 0.632 | 0.589 |
| Linear in square root of time | 0.360 | 0.550 |
| Fit a line over the last second | 1.026 | 0.310 |
| Noiseless design at nominal 250 ms lag | 0.368 | 0.697 |
| Pair designed for bounded error | 0.330 | 0.509 |

The bounded-error pair beat holding and slope on average in each of the four cells at this timing. In sodium it beat holding in just 16 of 48 pauses and lost on average to the fitted line. For LFP it beat the slope in 2,739 of 4,324 pauses but beat the square-root and noiseless alternatives in only 2,009 and 1,586. These are strict unweighted wins. Large misses and different weights can change the ordering by average error.

\newpage

## C98 · Testing a learned rule

We added two comparisons [after the main test](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/PLAN.md). Use the nearest past readings for the theoretical three-reading predictor, keeping its ideal coefficients. Separately, learn a lag and multiplier for the last voltage change from other cells. In every training split the best lag was **0.9 seconds**.

| Test cell | Pauses | Multiplier | Learned MAE | Three-reading MAE |
|---|---:|---:|---:|---:|
| SN0030 | 1,793 | 0.89706 | 0.170 | 0.503 |
| SN0756 | 1,660 | 0.89796 | 0.169 | 0.529 |
| SN1140 | 871 | 0.89655 | 0.156 | 0.532 |
| HAKADI 2 | 48 | 0.89744 | 0.261 | 0.538 |

\includegraphics[width=\linewidth]{learned}

**Figure 1.** Each test cell is excluded from both lag and coefficient selection. Repeated pauses come from the same physical cells.

All errors are in mV. Use both other LFP cells to predict each held-out LFP cell. Use all three to predict sodium. For each lag from 100 to 2,000 ms in steps of 100 ms, let $x$ denote the last change and $y$ the future change. Minimize weighted absolute error with a weighted median of $y/x$ for $x\ne0$, multiplying the observation weight by $|x|$ and clipping the coefficient below at zero. Select the least training error, breaking ties toward shorter lags.

The [held-out mean](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_transfer.csv) was 0.165 mV across LFP cells. The three-reading design averaged 0.521 mV. A worst-case guarantee protects against unusual combinations of decay rates, signs and error. Such combinations may be rare. Rounded timings further change the problem. The strong learned result prompted a [test of a known diffusion formula](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-diffusion/README.md) against alternative curves at the same lag.

\newpage

## Sampling and limitations

Time starts at the first resting reading. Choose the nearest anchor to 4 s and next reading to one second after that anchor, each within 65 ms. Maximum delay deviations were 26 ms in LFP and 11 ms in sodium. Require strictly increasing timestamps with gaps at most 200 ms and absolute recorded current at most 0.03 A through the target. Eligibility depends on continued rest. The predictor uses readings through the anchor and a scheduled horizon. Average over pauses per file, files per cell, then cells per source equally.

Use $M=1000$ mV and $\epsilon=0.5$ mV as scenarios. Select the nearest available past sample to the ideal lag and recompute the pair multiplier with the actual anchor and lag. Mean lags were 319 and 303 ms. Use the same lag for slope and square-root extrapolation. The [design table](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_design.csv) assumes exact times and a noise-free target. The recorded errors include future measurement error and possible departures from free decay. The assumed bounds are uncalibrated.

- **A123**. Of 118 exports, 114 have distinct data. Of 4,810 return pauses at steps 3, 13, 23 and 33, 486 fail the 9.95-10.05 s discharge protocol. All 4,324 retained pauses pass the primary screens. Restricting to 110 complete unflagged files gives 0.330 mV for the bounded-error pair on 4,174 pauses.
- **HAKADI**. Five room-temperature runs on cell 2 give 50 mode 2 discharge pauses and 50 charge pauses. Two discharge pauses fail the current screen at the main timing. Keeping all 50 gives 0.493 mV. Charge gives 0.449 mV versus 0.232 mV for the fitted line. Current and voltage channels differ in time by roughly 20 ms.
- **Other schedules**. At 100 ms ahead after 4 s on sodium, holding wins 0.147 to 0.175 mV. At 5 s ahead after 4 s the pair wins 1.036 to 2.038 mV. The ordering depends on horizon. Repeated pauses share histories. Independent cells, calibrated timestamps and predefined forecasts are needed for a performance claim.

[Timings](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_times.csv) · [Cells and error budgets](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_noise.csv) · [Loads](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_pulses.csv) · [Files](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_files.csv) · [Exclusions](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_coverage.csv) · [Sensitivity](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_sensitivity.csv) · [Reproduction](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/REPRODUCE.md)

## Data and rights

Pier Giuseppe Anselma, Phillip Kollmeyer, Jeremy Lempert and Ziyu Zhao, [Battery Aging Dataset for HEV Drive Cycles applied to 2.5Ah A123 LFP Cells](https://doi.org/10.5683/SP3/23MFNE), Borealis v1.1 (2023). The A123 adaptations here and in the diffusion study, including derived tables and plots, are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We deduplicated tables, selected pulses and computed predictions and errors. [Source notices](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/ageing/A123_DATA.md). No endorsement implied.

Mönikes, [HAKADI sodium-ion measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/tree/a13c42d6191927a813bdb9e4ea525579c1c8a130/Measurement_Data/HPPC_Test), [CC0 1.0](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/blob/a13c42d6191927a813bdb9e4ea525579c1c8a130/LICENSE). We extracted rests and compared their voltage changes. Raw files remain with their sources.


\clearpage

# How many past voltages can help?

C95-96 · Deterministic optimal recovery · 28 December 2026

## Model and error criterion

Let $t=0$ start an ideal rest and let
$$
 V(t)=B_0+\int_{(0,\infty)} e^{-kt}\,d\mu(k),\qquad \|\mu\|_{\rm TV}\le M.
$$
Here $B_0$ is unrestricted and $M>0$ bounds the sum of the absolute initial mode voltages. Both signs are allowed. Each observed voltage $U(t)$ differs from $V(t)$ by at most $\epsilon$. Errors may vary arbitrarily within the bounds. Estimate the true voltage at $L+T$, where $L,T>0$. Minimize maximum absolute error over signals and errors. All observation times are fixed and exact. No current flows during the interval.

Define future and preceding drops of a unit mode by
$$
 F(k)=e^{-Lk}(1-e^{-Tk}),\quad G_s(k)=e^{-(L-s)k}-e^{-Lk},
 \qquad q=2\epsilon/M .
$$
Use the present and one earlier time $0<s<L$ seconds back. The rule $U(L)+c[U(L)-U(L-s)]$ for $c\ge0$ has exact risk
$$
 \epsilon+M\big(\|F-cG_s\|_\infty+qc\big).
$$
A signed atom at a maximal absolute residual and errors at opposite limits attain this expression. Conversely, any signed measure $\nu$ of total variation at most one with $0\le\int G_s\,d\nu\le q$ and $\int F\,d\nu\ge0$ gives a lower bound
$$
 \epsilon+M\int F\,d\nu.
$$
Use $\mu=M\nu$, shift the baseline to make $V(L)=-\epsilon$, then negate the entire signal for a second possibility. Both can give zero at both observations, with opposite targets. Every predictor, including a nonlinear one, must incur at least the stated error on one of them. For additional observations require the same inequalities on each preceding drop with the **same** measure.

## Related questions

[Brown and Grabovsky](https://scispace.com/papers/on-feasibility-of-extrapolation-of-completely-monotone-49ows6162r) study how far completely monotone functions can separate outside an interval of relative agreement. [Belforte, Bona and Frediani](https://scispace.com/papers/optimal-sampling-schedule-with-unknown-but-bounded-2qlb6i447w) and [Micchelli](https://scispace.com/papers/optimal-sampling-design-for-parameter-estimation-and-p-2dxvadga8i) study sampling under bounded errors. Here we ask how many readings, including the present, suffice when relaxation modes have either sign and the voltage offset is unknown. Priority remains open.

\newpage

## C95 · Best coefficient for a fixed lag

Let $c_0$ be the [noiseless balanced multiplier](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/pulse-history/bounds.md) with residual $+E,-E$ at rates $a<b$. Put $A=G_s(a)$, $B=G_s(b)$, $k_F=\log(1+T/L)/T$. Then the following choices are minimax.

1. For $q\le A$, use $c_0$. Put mass $p=(q+B)/(A+B)$ at $a$ and mass $-(1-p)$ at $b$. The preceding drop equals $q$, so the lower and upper errors agree.
2. For $A<q<G_s(k_F)$ choose the unique $a<k<k_F$ with $G_s(k)=q$. Use $c=F'(k)/G_s'(k)$. A single unit mass at $k$ attains the lower bound.
3. For $q\ge G_s(k_F)$ just hold the present voltage. A unit mass at $k_F$ attains the bound.

\includegraphics[width=\linewidth]{regimes}

**Fixed-lag example.** With increasing uncertainty, first the balanced coefficient persists, then the coefficient falls and holding becomes optimal.

To check case 2, $G_s$ increases up to $\log(L/(L-s))/s>1/L>k_F$. For $0<c<T/s$ the residual starts positive, becomes negative and returns to zero from below. Its derivative has at most two zeros, since it is a sum of three distinct exponentials. These are the positive maximum and the negative minimum. Their heights both decrease strictly with $c$. The larger absolute peak switches exactly once as $c$ increases from zero to $T/s$, where the residual is negative at every positive rate. The positive maximum occurs before $k_F$ since the derivative is negative there. Its location moves continuously leftward from $k_F$ to $a$ as $c$ increases to $c_0$, by implicit differentiation with derivative $G_s'/(F-cG_s)''<0$ at the maximum. Thus the selected rate is the controlling peak. The term $qc$ cancels $cG_s(k)$, proving equality.

\newpage

## Optimal lag and the value of extra readings

At the balanced peaks define
$$
 u=a e^{-(L-s)a},\qquad v=b e^{-(L-s)b},\qquad
 q_*(s)=\frac{Av-Bu}{u+v}.
$$
Whenever $q=q_*(s)$, the lag $s$ is uniquely optimal among all interior choices. Indeed $0<q_*<A$ since $k/(1-e^{-sk})$ increases. With $p=v/(u+v)$ define
$$
 h(z)=pG_z(a)-(1-p)G_z(b).
$$
This witness has $h(0)=0$, $h(s)=q$, $h'(s)=0$. Its derivative is a difference of exponentials with the faster growing term negative. It has a unique maximum of $h$ at $s$. Integrating any residual $F-cG_z$ against the two signed masses gives
$$
 \|F-cG_z\|_\infty+qc\ \ge\ E+c_0 q+c[q-h(z)] .
$$
This is strict relative to the optimum for $z\ne s$ and $c>0$. Holding is strictly worse too, since the witness integrates $F$ to strictly less than its maximum. The fixed-lag result covers arbitrary predictors. Hence $q_*$ is injective. It is continuous by the unique balancing and simple extrema and tends to zero as $s$ decreases to zero since $q_*<A$ and $a<1/L$. It is therefore increasing. The [numerical solver](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/scripts/rest_design.py) brackets interior solutions for the [60 reported scenarios](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_design.csv).

\includegraphics[width=\linewidth]{cutoff}

**Figure 2.** The signed two-mode history in the example below fits between 0 and 1 mV up to the threshold. The same history cannot stay hidden at an earlier time.

Now allow **all** lags $0\le z\le H$ with $s\le H<L$. If $h(H)\ge0$ then $0\le h(z)\le q$ throughout. The same pair of hidden signals proves that observing the full interval cannot improve on two readings.

If $h(H)<0$, set $r=[G_H(a)+G_H(b)]/(A+B)$. Use coefficients $c_0+\theta r$ and $-\theta$ on the differences at $s$ and $H$, respectively. For small positive $\theta$ the coefficient on the present remains positive. The error in excess of $\epsilon$, divided by $M$, is
$$
 \|F-(c_0+\theta r)G_s+\theta G_H\|_\infty+q(c_0+\theta r).
$$
At zero the two active signed residuals have equal directional derivatives by choice of $r$. The derivative of the norm is that common value. Indeed the rate domain compactifies by adding zero and infinity, and every limit point of maximizing rates as $\theta$ decreases to zero is active at zero. Weighting the derivatives by $p,1-p$ and adding $qr$ gives $h(H)<0$. Thus an extra reading strictly helps. In the example below the cutoff is about 0.66287743 s back and the optimum pair uses about 0.34595326 s back.

\newpage

## C96 · A certified two-second history example

Set $L=4$ s, $T=1$ s, $M=1000$ mV, $\epsilon=0.5$ mV. Let $R_2$ denote optimal risk using the present plus one past time, and $R_{\rm all}$ the optimum using the entire interval from 2 to 4 s. In millivolts,
$$
 11.3306114667<R_2<11.3306114668,
 \qquad 5.9695947178<R_{\rm all}<5.9695947179 .
$$

\includegraphics[width=\linewidth]{hidden}

**Figure 3.** The lower-bound examples can both be recorded as zero from 2 to 4 s with half a millivolt of error per reading. They diverge by almost 12 mV at the target.

The upper bound for the full interval needs just **three** readings. Write $\Delta_z=U(4)-U(4-z)$ and predict $U(4)+C\Delta_X-D\Delta_Y$. Approximately,
$$
 (X,Y)=(0.65180984661,1.66448001894),\quad (C,D)=(2.40520710034,0.39371045744).
$$
Use the full rationals in the [standalone verifier](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/scripts/rest_certificate.py). The upper bound is $1000\|F-CG_X+DG_Y\|_\infty+0.5+C$. The lower witness places signed weights $P,-R,1-P-R$ at rates near 0.083968, 0.457158 and 1.338772 per second, with $P$ near 0.371096 and $R$ near 0.289686.

To find candidates, equate the alternating residuals to $E,-E,E$ with zero rate derivatives at those three rates. Set the weighted drops at $X,Y$ to $q,0$ with zero lag derivatives. These ten equations determine candidate values of the three rates, two independent masses, two lags, two coefficients and $E$. The proof only requires the checks below.

\newpage

## Checking both sides on continuous domains

A sum of $n$ nonzero terms with distinct real exponential rates has at most $n-1$ zeros. Divide by one exponential, differentiate and use Rolle's theorem inductively. The residual derivative therefore has at most three zeros. The weighted voltage derivative as a function of time has at most two. For each, the verifier isolates that many sign changes in disjoint intervals of radius $10^{-20}$. It encloses values throughout those intervals using monotonicity term by term and includes endpoints. At zero and infinite rate the residual vanishes. For the time domain both derivative brackets are inside $[2,4]$. All exponential arguments $-x$ used in this verification satisfy $0\le x\le8$. The rational Taylor sums through orders 101 and 100 bound $e^{-x}$ from below and above because the remaining terms alternate and decrease.

With $\eta=10^{-17}$ the computed normalized past increments lie within $[-\eta,q+\eta]$. Scale the measure by $\alpha=q/(q+2\eta)$ and set the present voltage to $-\epsilon+M\alpha\eta$. This places every observed true voltage in $[-\epsilon,\epsilon]$. The verifier conservatively subtracts $M\eta$ in the lower bound. Thus even continuous access to noisy history leaves two admissible opposite targets. The gap below $10^{-10}$ mV certifies near equality. No exact three-reading identity is required.

For the pair certificate repeat with two rates and one lag. The unscaled witness has past increment at most $q+\eta$ over $[0,4]$. Scale by $q/(q+\eta)$. If the increment at the single selected lag is negative, reduce the negative mass until that increment is zero. This can only increase the future drop and decrease total absolute mass. Set the present to $-\epsilon$. The two-signal argument now covers every choice of one earlier time.

These digits describe a mathematical model. They carry no claim about instrument precision. [Archive tests](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/README.md) include rounded sample times, recorded targets and possible residual currents.


## Comparison with earlier extrapolation results

[Brown and Grabovsky, equations 2.1 to 2.4 and Theorem 2.1](https://arxiv.org/abs/2401.15178v2), use differences of completely monotone functions. Their error is relative to the sum of the two curve norms, with squared differences integrated over an interval. Their local problem in section 7 fixes a reference curve. The support discussed in Theorem 7.1 is the support of a measure over decay rates.

Here the number of **voltage observation times** is constrained. The norm bound applies to the total absolute amplitude of the initial modes. The error limit holds separately at each observation time. The offset is arbitrary. Differences of positive measures can also be signed, so the sign of a mode alone is an insufficient distinction. The three versus four reading result on pages 12 to 14 needs a separate review against prior optimal sampling theory.


\clearpage

# Does a diffusion curve explain the forecast?

C99-100 · Exploratory tests across three archives · 28 December 2026

## An observed numerical match

After an ideal rectangular flux of duration $D$, diffusion into a semi-infinite medium gives a residual surface concentration proportional to
$$
 f_D(t)=\sqrt{t+D}-\sqrt t ,
$$
by superposition of the start and end of the flux. Assume voltage is affine in this concentration. Its offset and gain cancel when predicting the future change from the previous change. At rest time $L$ with lag $s$ and forecast horizon $T$, multiply the previous change by
$$
 w=\frac{f_D(L)-f_D(L+T)}{f_D(L-s)-f_D(L)}.
$$

For $(L,T,s,D)=(4,1,0.9,10)$ seconds this gives **0.89482**. Training on pairs of A123 cells independently of the formula gave **0.89655 to 0.89796**. The [training result](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/README.md) motivated this [follow-up plan](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-diffusion/PLAN.md). The match was known before fixing the additional comparisons.

The square-root difference is established in relaxation analysis, including [Kang et al., Part II](https://scispace.com/papers/galvanostatic-intermittent-titration-technique-reinvented-grroetrvlp93). A voltage ratio over one short window can match many physical models. No diffusion coefficient is identified by the ratio.

## C99 · A test with other cells

We applied the 10 s curve to the nearest 0.9 s lag with actual recorded times up to the anchor. Alternatives continue the voltage trend linearly in time, log time, square root of time or inverse square root of time. The last two are the long- and short-pulse limits of the ratio. The first forecast uses voltage at 4 s to predict 5 s.

| Source and cell type | Pauses | Hold | Slope | Log time | 10 s curve |
|---|---:|---:|---:|---:|---:|
| A123 LFP | 4,324 | 3.894 | 0.919 | 0.182 | 0.164 |
| Mönikes HAKADI | 48 | 0.517 | 0.346 | 0.255 | 0.259 |
| Rehm CY | 259 | 0.429 | 0.129 | 0.091 | 0.090 |
| Rehm HAIDI | 339 | 1.355 | 0.267 | 0.142 | 0.132 |
| Rehm HAKADI | 341 | 0.515 | 0.179 | 0.129 | 0.130 |

Mean absolute errors in mV. The first two rows reuse the discovery records. Rehm contributes nine different cells. Its HAKADI records and the single Mönikes HAKADI cell are separate. The fitted 0.89743590 comparison in these tables uses all regular A123 pauses for training. For held-out A123 estimates use the [earlier splits](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_transfer.csv).

\newpage

## Where the comparison changes

\includegraphics[width=\linewidth]{temps}

**Figure 4.** Error using the ten-second curve minus error using log time, 4 s predicting 5 s. Small differences can depend on clock and meter error.

Against log time the 10 s curve wins at all six temperatures on HAIDI, five on CY and four on Rehm HAKADI at the main timing. It loses on both sodium products at 10 °C. At that temperature on Rehm HAKADI it overpredicts the rise by 0.072 mV on average, while on HAIDI it underpredicts by 0.075 mV. Several differences in absolute error are below 0.003 mV. These rankings lack independent calibration.

At 2 s predicting 7 s on HAIDI, the curve beats log time 0.902 to 1.823 mV, but underpredicts by 0.882 mV on average. At the same timing on Rehm HAKADI, log time wins 0.762 to 0.851 mV. At 8 s predicting 13 s the Rehm archive has no eligible targets. The two other archives support this comparison.

## Which observation would distinguish the curves?

The HAKADI product illustrates why one second can be too short to distinguish explanations. At the main timing, the two product averages differ by about one microvolt in absolute error. At 2 s predicting 7 s the difference is about 89 microvolts. These values are differences in prediction scores and do not measure instrument accuracy.

A stronger test would hold out entire cell lots, randomize pulse duration within comparable starting conditions and record an independent voltage reference with a shared clock. Fix coefficients and time windows before observing the test voltages. Compare signed and absolute errors per cell at each temperature. A systematic sign change across temperatures would challenge a fixed shape even when mean absolute errors look similar.

\newpage

## C100 · Change the pulse duration

For 422 shortened A123 discharges (1.032-9.894 s) and 50 longer Mönikes HAKADI discharges (184.522-540.228 s), compare a fixed duration of 10 s with the recorded duration. Keep the same lag and comparable timing corrections.

| Anchor to target | Short, fixed | Short, recorded | Long, fixed | Long, recorded |
|---|---:|---:|---:|---:|
| 2 to 7 s | 15.29 | 9.19 | 5.03 | 7.60 |
| 4 to 5 s | 0.579 | 0.368 | 0.357 | 0.465 |
| 4 to 9 s | 3.56 | 1.87 | 1.84 | 2.54 |
| 8 to 13 s | 0.436 | 0.592 | 0.892 | 1.119 |

Using recorded duration improves mean absolute error in three of four short-pulse comparisons and **none** of the long ones. On the short group at 2 s predicting 7 s, log time still does better at 6.32 mV. Including the A123 elapsed time before the first resting reading moves the 4 to 5 s error from 0.368 to 0.401 mV.

These data weigh against a general duration rule. Shortening may reflect voltage limits, and duration changes with cell state, pulse amplitude, instrument and preceding history. Changing duration within the same cells under controlled initial conditions would better distinguish explanations. Compare the entire curve of ratios with shape alternatives using independent cells and clocks.

## Sampling and sources

Use the [forecast study](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/README.md) screens for continuing rest, timing and averaging. Read duration from final discharge step time on A123 and the active timestamp span on the other sources. Of 4,810 A123 candidates, 63 fail the expanded protocol before tabulation. Of 423 short candidates one fails timing. Long sodium rests follow mode 3 discharges. Time starts at the first rest sample.

In the Rehm files take discharges above 0.3 A lasting 9.9-10.1 s at 10, 20, 25, 30, 35 and 45 °C. Require current magnitude at most 0.03 A within 100 ms after discharge and through the target. At the first three schedules 19 of 958 candidates fail the current screen, all on CY. At the final schedule all 958 fail timing first. Missing scores are blank. The same pauses recur across schedules.

[External records](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_diffusion_external.csv) · [Rehm](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_diffusion_commercial.csv) · [Temperatures](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_diffusion_temperatures.csv) · [Cells](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_diffusion_cells.csv) · [Reproduction](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/REPRODUCE.md) · [Literature](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/research/prior-work.md)

Mathias Rehm, Marco Fischer, Manuel Rubio Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, [Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries](https://doi.org/10.1016/j.jpowsour.2025.236290), [TUM data](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected post-discharge rests and computed forecast errors. A123 adaptations use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and Mönikes data use CC0. See [full attribution and changes](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/README.md#data-and-rights).


\clearpage

# When a fourth voltage reading helps

C101 · A separation for bounded errors · 28 December 2026

## Result

Use the [C95-96 model and notation](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/bounds.md) with a one-volt absolute mode budget, a free constant offset, errors bounded by 0.5 mV on each reading, and no applied current. Predict true voltage at 5 s. Let $R_j(H)$ be the best worst-case error using the present at 4 s and $j-1$ earlier readings of choice within the last $H$ seconds. Let $R_\infty(H)$ allow the entire interval. The following **strict bounds** are in mV. Each row applies to every risk in that row.

| History $H$ in seconds | Risks | Lower | Upper |
|---|---|---:|---:|
| 2 through 2.3 | $R_3$ | 5.9695947178 | 5.9695947179 |
| 2 through 2.06894933 | $R_\infty$, $R_4$ | 5.9695947178 | 5.9695947179 |
| 2.069 | $R_\infty$, $R_4$ | 5.9695946718 | 5.9695946719 |
| 2.3 | $R_\infty$, $R_4$ | 5.6117642180 | 5.6117642181 |

\includegraphics[width=\linewidth]{lag}

**Figure 5.** Dots are measurement times. Diamonds are forecast targets. Errors summarize the best guarantee at each history length. The displayed times are rounded.

Through 2.06894933 s of history in this table, a fourth observation can improve the guarantee by less than $10^{-10}$ mV. At 2.069 s the gain exceeds $4.59\times10^{-8}$ mV. The same rule remains available through 2.3 s, where a new four-reading design improves the guarantee by more than 0.35783 mV, about 6%. Even changing both earlier times cannot close the gap with three readings. These are mathematical guarantees at exact clock times. The first difference is far below practical meter resolution. The brackets do not locate an exact point of first strict improvement.

The [verifier](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/scripts/rest_four.py) checks rational witnesses for both sides. Its three-reading lower bound requires the present. We make no claim here about three freely placed observations omitting the present.

\newpage

## Why all earlier pairs are covered

Write the two earlier lags as $0\le x\le y\le2.3$. If $y\le2$, the C96 continuous-history lower bound applies. Its three-reading upper bound remains available for every $H\ge2$. For $y\ge2$ the key is to allow a different pair of hidden signals for different choices of the two lags. No single pair need hide at every possible observation time.

Use rates 0.084, 0.457 and 1.34 per second. The signed amplitudes below are normalized by the initial budget. In each row the same witness covers both specified ranges.

| Range of $x$ | Range of $y$ | First | Second | Third |
|---|---|---:|---:|---:|
| 0 to 1.2 | 2 to 2.1 | 0.372347684 | -0.288982796 | 0.324709520 |
| 0 to 1.2 | 2.1 to 2.2 | 0.376014618 | -0.290982404 | 0.319042978 |
| 0 to 1.2 | 2.2 to 2.3 | 0.380192300 | -0.293268938 | 0.312578762 |
| 1.2 to 2.3 | 1.2 to 2.3 | 0.339461626 | -0.250069320 | 0.246298856 |

\includegraphics[width=\linewidth]{coverage}

**Figure 6.** Each colored region has its own pair of hidden histories. Numbers refer to table rows. The triangle covers every pair of permitted lags.

For each row write $h(z)=\sum_i w_i G_z(k_i)$. The absolute masses sum to at most one. The verifier checks $0\le h(z)\le0.001$ over the union of the two intervals. It tests their endpoints and isolates both derivative roots with rational sign brackets. Each row gives $0.5+1000\sum_i w_i F(k_i)>6$ mV. Thus two opposite signals can produce three zero readings while their targets are more than 12 mV apart. The argument also covers deterministic adaptive sampling with a mandatory present reading. Follow the all-zero observation path and choose its corresponding witness.

\newpage

## Four observations and a continuous lower bound

For history $H$ use
$$
 U(4)+c\Delta_X-d\Delta_Y+e\Delta_H,\qquad \Delta_z=U(4)-U(4-z).
$$
For $H=2.3$ the lags $X,Y$ are approximately 0.705200 and 1.836041 s and $(c,d,e)$ is about $(3.137612,1.196618,0.405730)$. The present coefficient $1+c-d+e$ is positive. The true worst error in mV is
$$
 0.5+c+e+1000\|F-cG_X+dG_Y-eG_H\|_\infty .
$$
The maximum includes the fourth stationary rate, even though the first three nearly determine the result. The derivative has five exponential terms and at most four zeros. The verifier isolates four. For $8<x\le96$ it bounds $e^{-x}$ by enclosing $e^{-x/12}$ as in C96, rounding outwards at 60 decimal places and taking twelfth powers.

\includegraphics[width=\linewidth]{extra}

**Figure 7.** Both witnesses use three signed modes. At 2.3 seconds the earlier witness has left that band.

To generate candidates, enforce alternating equal residual magnitudes and zero derivatives at three rates. For a signed unit-mass budget with signs $+,-,+$, require $h(X)=h(H)=0.001$, $h(Y)=0$ and $h'(X)=h'(Y)=0$. These eleven equations leave the last residual extremum to be checked. The solver output is only a starting point for the exact proof.

For each of the two specified lengths the verifier checks the weighted increments on the entire interval using its two stationary points and endpoints. Rescale and shift as in C96 to produce two signals indistinguishable even with continuous noisy history. Compare this lower bound with the four-reading upper bound. The shorter interval ending at a lag of 2.06894933 s uses the C96 witness with that endpoint. Monotonicity in available history gives the intermediate bounds.

[Reproduce the certificates](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/REPRODUCE.md) · [Related extrapolation and sampling results](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/research/prior-work.md) · [Tests on recorded voltages](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/README.md). This extension is a model result developed after the archive comparisons. A [subsequent check](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/rounded.md) reuses the original cells. We have not tested the four-reading rule on new cells.


\clearpage

# Does the fourth reading help on recorded batteries?

Supplement to C101 · Exploratory test after the proof · 28 December 2026

On these same four cells, the pair trained on other batteries still gave the smallest mean errors.

Predict the change from 4 to 5 seconds after a roughly ten-second discharge. The numbers below are mean absolute errors in millivolts. Each file gets equal weight within a cell. The two-reading rule learns both the lag and the multiplier on other LFP cells. The three- and four-reading rules use their fixed theoretical coefficients with the nearest available earlier timestamps.

| Test cell | Pauses | Learned pair | Three | Four, inside | Four, nearest |
|---|---:|---:|---:|---:|---:|
| SN0030 | 1,793 | 0.170 | 0.503 | 0.303 | 0.305 |
| SN0756 | 1,660 | 0.169 | 0.529 | 0.311 | 0.310 |
| SN1140 | 871 | 0.156 | 0.532 | 0.311 | 0.315 |
| HAKADI 2 | 48 | 0.261 | 0.538 | 0.626 | 0.626 |

\includegraphics[width=\linewidth]{rounded}

**Figure 8.** Each pair of bars uses the same test pauses. The weights and times change between rules. HAKADI 2 is a single sodium-ion cell.

**Inside** restricts readings to the preceding 2.3 seconds. **Nearest** allows a reading just before the boundary if it is closer. This happens on 1,994 of 4,324 LFP pauses and all 48 sodium pauses. The inside rule places its oldest reading about 2.25 s back on LFP and 2.223 s back on sodium. It beats three readings in 2,911 LFP pauses and 22 sodium pauses, counting strict wins without weighting. Both schedules include the present and may use up to 2.3 s of history for the inside comparison.



Averaging equally over the three LFP cells gives 0.521 mV for three and 0.308 mV for four inside. The corresponding errors for the single sodium cell are 0.538 and 0.626 mV. We changed the other observation times and weights as well as the number of observations. This comparison does not isolate a causal effect of adding one sample.

These tests reuse the same archives, use rounded times and score a noisy target. They cannot validate the [exact-clock guarantee](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/four.md). New cells and a calibrated reference should test both schedules under matched initial conditions. [Script](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/rounded.py) · [Output](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/rounded.txt) · [Training splits](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/projects/charging/results/rest_forecast_transfer.csv) · [Data and attribution](https://github.com/JaredVogler2/Battery_Agent/blob/acc24f14b2a5c4640b5e2f2d1860411649af7af4/manuscripts/rest-forecast/README.md#data-and-rights). A123 results are adaptations under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
