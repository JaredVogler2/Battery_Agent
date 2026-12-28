# F16 · Measurement model, proofs and checks

[Main results](README.md) · [Study decisions](PLAN.md) · [Secondary comparisons](EXTENSION_PLAN.md) · [Reproduction](SOURCES.md)

## Accounting and signs

The instrument records terminal current in A, positive into the parallel combination. In the shunt model the current into the cell is $I-gV/1000$ for $g$ in mS. Define $Q_c=1000\int_c I\,dt$, $Q_d=-1000\int_d I\,dt$ with time in hours. $Q_d$ includes any reverse pulses with their sign. Let $J_c,J_d$ be the two voltage integrals and $J=J_c+J_d$. Total charge into the electrochemical cell in the recorded windows is

$$
Q_c-Q_d-gJ=\Delta X+P.
$$

Here $\Delta X$ is the sum of changes in an inventory measure over the two intervals and $P$ any net side consumption under that convention. If $\Delta X$ instead refers to the entire elapsed experiment, add a term for the omitted interval. Thus the error of $B=(Q_c-Q_d)/J$ is exactly $(\Delta X+P)/J$ in the ideal meter model. A bypass that switches within a leg contributes its voltage-weighted mean. Unknown conductance and unknown inventory change cannot be separated by this equation alone. Different intrinsic losses, state of charge at cutoff, temperature or omitted currents can all produce bias. Nominal conductance supplied by the experiment is the reference for scoring.

[Replay](replay.py) uses trapezoids on the recorded intervals only. Duplicate timestamps have zero area. There is no synthetic interval before the first sample or beyond the last. The input and output capacity counters are a sensitivity check using their last displayed values for constant discharge only. They are unsafe as net measures across dynamic current reversals. Replacing integrated charge by these counters gives primary MAE 2.595 mS. A crude fixed-duration approximation assumes both legs take $Q_c/(1000\times2.9)$ hours at mean voltage 3.7 V. This gives $10C(2.9)/7.4$ in mS, using the same factor on both chemistries only as a scale check. It fares poorly. The stronger time baseline measures the actual elapsed duration $H$. Its 3.7 V divisor comes from Table S2. The retrospective fitted divisor minimizes absolute error on the 110 strong development examples by taking a weighted median of $g_i H_i/z_i$ with weight $|z_i/H_i|$ for $1/V$. Terms with $z_i=0$ are constant. [Exposure results](exposure.csv)

### Measurement boxes

For any signal $X$ confined between successive endpoint values, the difference between its integral and the trapezoid result is at most

$$
w_X=\tfrac12\sum_j |X_{j+1}-X_j|(t_{j+1}-t_j).
$$

Compute this separately for current and voltage on each leg. First allow the two charge integrals to range between estimate ± their widths. Then multiply each whole signed leg by a separate gain in $[1-\epsilon,1+\epsilon]$. Allow an additional voltage error $\nu H$ in V h. These choices are stress scenarios. Repeated timestamps, missed excursions, unbounded overshoot, uncertain switching times and current offsets do not receive protection from this model. The tables keep nominal timestamp intervals. For any resistance fractional tolerance $\rho$ use $[g/(1+\rho),g/(1-\rho)]$. All boxes can be wider than would be possible with correlated errors.

With $a=Q_c>0,b=Q_d>0$ the fractional loss $100(1-b/a)$ increases in $a$ and decreases in $b$. For $(a-b)/J$ use both endpoints of the numerator and positive denominator because the numerator can be negative. [Implementation](robust.py) · [Perturbations](layers.csv)

## Best possible nondecreasing calibration

The comparator is any one nondecreasing function $f$ of fractional loss alone. No use of cell, policy, time, other observations or the test position. We fit it using the challenge labels as an optimistic lower limit on absolute error. It is fit separately in each reported dose group. The ordinary-only zero fit has no diagnostic meaning.

For ordered distinct inputs $x_1<\dots<x_n$ and ordered distinct target levels $y_1<\dots<y_p$, write $D_{i,j}$ for the minimum total absolute error through input $i$ ending at prediction $y_j$. Then

$$
D_{0,j}=0,\qquad
D_{i,j}=\sum_{r:x_r=x_i}|g_r-y_j|+\min_{k\le j}D_{i-1,k}.
$$

Use the minimum final cost divided by the number of **observations**. Restricting fitted values to the observed target levels loses nothing. Clip all predictions to the target range. A maximal block of equal predictions strictly between target levels has locally linear cost as a function of its common value. Move it without increasing cost until a target level or neighboring block is reached. Iteration gives a minimizer at target levels. This argument includes tied inputs.

### An independent lower bound with simultaneous perturbations

For any two numbers $a,b$, $|a-b|$ equals the integral over $t$ of the indicator that precisely one number exceeds $t$. With uncertain inputs $[x_r^-,x_r^+]$ and labels $[g_r^-,g_r^+]$, at each threshold the high predictions of any nondecreasing calibration form an upper set in the realized inputs. On a finite set take it to be $x>s$, including the constant rules by choosing $s$ outside the range.

For a given $s$, even favorable choices cannot repair rows with a definitely high label and $x_r^+\le s$, or a definitely low label and $x_r^->s$. Ignoring label endpoints of measure zero, a lower bound on mean absolute error for **every** such calibration and perturbation is

$$
\frac1N\int\min_s
\left(\#\{r:g_r^->t,\ x_r^+\le s\}
+\#\{r:g_r^+<t,\ x_r^->s\}\right)dt .
$$

The relaxation chooses a separate cut and favorable realization at each $t$. Sweep all input endpoints jointly at ties. The integrand is constant between consecutive label endpoints. For the meter with output interval $[B_r^-,B_r^+]$ take the average of $\max(|B_r^--g_r^+|,|B_r^+-g_r^-|)$. A strictly positive difference of lower and upper bounds proves an advantage on the specified records. Overlap is inconclusive. For the point-valued strong groups the layer calculation agrees with the independent dynamic program within $10^{-8}$ mS. The interval computations use binary64 arithmetic on eight-decimal derived features. These are analytical inequalities with numerical evaluations, without directed rounding. The reported margins are far larger than the last retained digit.

## Can a common capacity scale remove endpoint mismatch?

This additional full-cycle comparison followed scoring. Let $a_0,b_0>0$ be the two first ordinary charges. If changes of usable inventory scale the two legs by one common factor $k$,

$$
a=k a_0+gJ_c,\qquad b=k b_0-gJ_d,\qquad
B_*=\frac{a/a_0-b/b_0}{J_c/a_0+J_d/b_0}=g .
$$

It follows that $B_*$ has the same sign as $C-C_0$. Equality of their magnitudes across policies would require extra assumptions. To test whether the full-cycle method could work even with a favorable split of the two integrals, set $K=J_c/a_0+J_d/b_0$. Every possible split gives

$$
J/\max(a_0,b_0)\le K\le J/\min(a_0,b_0).
$$

At the point readings bound $B_*$ at the two endpoints of that interval. The smallest absolute error is bounded below by the distance from $g$ to the interval. The largest is bounded above by the farther endpoint. Thus neither score requires storing the separate voltage integrals. The nominal bounds allow more freedom than the true measurements.

Let $k_c,k_d$ differ instead. Then $k_c-k_d=a/a_0-b/b_0-gK$. [The stress calculation](pair_audit.py) bounds all terms by interval arithmetic, using ±0.1% gains, ±3 mV, interpolation and ±5% resistance. It allows the reference readings to move as well. The distance of that interval from zero, multiplied by 100, lower-bounds the discrepancy in percentage points. Count incompatibilities only above $10^{-5}$ points and one-point exceedances only above $1.00001$ points. Non-rejection is inconclusive. Discrepancy need not be capacity fade. History-dependent offsets or unequal endpoints can produce it. [Paired results](pair_audit.csv) omit the two reference slots and show all complete legs without gating, including a column counting those inside the endpoint band. This analysis makes no assertion about matched interior landmarks.

### Removing smooth order effects

For each of the two arms form $L=B_{10}-2B_{20}+B_{30}$ in the final three consecutive slots. Subtract $L_\text{ordinary}$ from $L_\text{bypass}$. This eliminates an arbitrary common additive slot effect and a separate affine trend in slot number per arm. It leaves the nominal $100-2(50)+100/3=33.33\ldots$ mS signal. Coefficient signs determine interval extremes. The bound concerns the sign of the **measured** contrast. It does not test exact agreement with the nominal value. The [table](contrast.csv) includes every complete sextuple, flagging voltage coverage. Cell 45 lacks the 30 Ω file. For cell 57 the ordinary and bypass differences are 23.75 and 23.16 mS. A nonlinear arm-specific deviation survives, as does any unequal dependence on the previous slot.

## The charge taper screen

At each current threshold 1.20, 0.90 and 0.60 A (multiply by $2.4/2.7$ for NCM523), find the first current at or below the threshold with voltage at least 4.15 V. Require a preceding value above the threshold, three increasing times and decreasing positive currents, each within 4.15–4.25 V. All distinct files in the main set provided all three samples. Denote the high, middle and low readings by $h,m,l$. The screen uses the outer pair. The middle reading tests the model. Set

$$
D=\frac{t_l-t_h}{\log(I_h/I_l)},\qquad
T=100(D/D_0-1),\qquad S=C+T/8 .
$$

$D_0$ is from the first ordinary file of that cell. The score uses the **measured** currents. No subtraction of a labelled shunt occurs in a screen. The secondary single-exponential estimate uses $z_*=\exp(-(t_l-t_h)/D_0)$ and $1000(I_l-z_*I_h)/(V_l-z_*V_h)$ in mS. Its strong primary mean absolute error is 15.30 mS. A single unknown exponential can always match two decreasing positive readings with **zero** shunt by choosing its own decay time $D$ and intercept.

The loaded-voltage comparator is the within-discharge drop between 60 and 600 s relative to the analogous reference drop. Interpolate linearly at each elapsed time. Every screen uses the same eligible records. For $n$ eligible development negatives, sort and take zero-based index $\lceil0.99(n-1)\rceil$, then alert strictly above that value. Repeat with the maximum. The pooled area under the curve compares all positive and negative score pairs with half credit on ties. It does not create new independent units.

Perturb each **selected** current by ±5 mA and time by ±1 s. Increasing duration and decreasing the log ratio maximize $D$, so $D/D_0$ is bounded by opposite extrema. Combine with independent ±0.1% leg charge gains in $C$. This test fixes sample identities and development thresholds. The perturbations can affect the crossing indices in practice. The counts bracket individual switches without asserting simultaneous attainability.

## What an ideal taper would imply

The following tests use the supplied resistor value only **after** scoring to evaluate physical hypotheses. Write $G$ in siemens and intrinsic current $j(t)=I(t)-G V(t)>0$. Suppose it is a positive sum or integral of decaying exponentials at fixed voltage and temperature. Then $\log j$ is convex by Hölder's inequality or the nonnegative tilted variance of the rates. The checks hold for any decreasing log-convex function satisfying their domains. A changing voltage, changing temperature or charge controller may break the premise even on an ordinary cell.

**Within one trace.** Convexity implies $j_m\le j_h^{1-\lambda} j_l^\lambda$ with $\lambda=(t_m-t_h)/(t_l-t_h)$. On a conductance interval take upper outer currents with the smallest conductance and largest possible measured current minus that conductance times the smallest voltage. Take a lower middle current with the opposite choices. The upper high current must dominate the upper low current. Use the smallest possible time fraction, $(t_m-t_h-2\delta_t)/(t_l-t_h)$, attained by moving both outside times later and the middle earlier. A still smaller rational fraction is conservative.

For $\lambda=p/q$ the strict reverse inequality for the lower middle and upper outer currents is tested by integer powers after clearing denominators. [Code](taper.py) uses the decimal representation of parsed measurements and rounds the fraction down to the next multiple of 0.0001 only when its denominator exceeds 10,000. A preliminary floating log check can only return inconclusive. The test must succeed throughout the conductance interval, bisected up to four times. The stress case allows ±5 mA, ±3 mV, ±1 s and ±5% resistance, with zero bypass fixed for ordinary cases. A failed rejection does not prove an exponential representation.

**Across two traces.** Suppose $j(t)=A j_0((t-b)/\theta)$ for an arbitrary shift $b$, amplitude $A\ge A_{\min}>0$ and time-scale ratio $\theta>0$. Assume a common positive strictly decreasing log-convex curve on the relevant domain. For the reference define $p(x)=-dt/d\log x$ at current $x$. Convexity makes the magnitude of $d\log j_0/dt$ nonincreasing in time, hence $p$ nonincreasing in current. The log-span-normalized duration equals the average of $p$ between the log-current endpoints. The new duration divided by $\theta$ averages the same function at corrected endpoints $j_h/A,j_l/A$. If each is at most the corresponding reference current, pairing equal fractional positions in the two log intervals gives

$$
\theta\le
\frac{(t_l-t_h)/\log(j_h/j_l)}{D_0}.
$$

A pure exponential gives equality. To certify endpoint order use the largest possible corrected currents divided by $A_{\min}$ and the smallest reference currents. Otherwise abstain. To bound $\theta$ above, maximize elapsed time, minimize the corrected current ratio and minimize $D_0$. The adverse ratio is affine-fractional in the common conductance, so the minimum is at one endpoint while its denominator is positive. Require ratio above one. The primary test uses $A_{\min}=1$ and rejects $\theta\ge1$ below $1-10^{-7}$. The relaxed test uses $A_{\min}=0.95$ and rejects $\theta\ge0.90$ below $0.90-10^{-7}$. In the primary strong set, 40/50 remain ordered under this relaxation and just one rejects. The remaining ten are inconclusive. A faster intrinsic process is one explanation for a violation, alongside changes of shape or amplitude, imperfect voltage regulation, measurement errors and different initial states. [All counts](mechanism.csv)
