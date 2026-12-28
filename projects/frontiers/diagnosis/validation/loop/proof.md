# Cumulative charge, active load and the number of transitions

[Results and interpretation](README.md) · [Observation model from the earlier study](../contrast/METHODS.md)

## What is compared

[Extraction](integrate.py) keeps 1,567 distinct recorded cycles across 56 cells. Use the earlier duplicate exclusion on cell 30 and leave out cell 45 entirely. Cycle 1 is a reference. For every later cycle compare with the latest available earlier odd-numbered cycle, stepping back if the immediate ordinary cycle is missing. This gives 1,511 comparisons. Ordinals are inferred from the source design. Only post-measurement scoring uses the nominal 1,000 through 10 Ω assignments on even-numbered cycles. The choice of ordinary comparison requires external information.

Integrate current and voltage with the trapezoidal rule, charging positive and discharging negative. Omit the gap between legs. Interpolate the cumulative integrals linearly at the first crossing. Require a preceding sample. On charging use rising voltage, or declining current in the taper after reaching 4.15 V. The columns headed ci use mA thresholds scaled by 2.4/2.7 on NCM523. The c columns store amounts remaining until the last charge sample. The d columns store cumulative delivered quantities with current sign reversed. The p markers, for dynamic discharges, instead use the [matched rest states](../contrast/landmarks.csv). Times are hours, charges mAh, exposures V h, currents mA, voltage thresholds mV. Columns b and i where present store the current-quadrature half-width and current at the marker.

Let $C$ denote charge in a rising segment, $D$ positive delivered discharge, $J$ the integral of voltage over the chosen test segment, and let $a,b$ denote ordinary and test records. Charge alone estimates $(C_b-C_a)/J$, discharge alone uses $(D_a-D_b)/J$ and the return adds the numerators and exposures. The full "net" uses $(C_b-D_b)/J_b$ without subtraction. [Definitions and coverage](compare.py). The "early" and "taper" methods use the charge segment ending at 4.15 V and at the first 1.2 A taper marker, respectively. "end" uses only what follows that taper marker. The ordinary and large error columns are calculated over available estimates. FP counts estimates at least 10 mS for nominal values below 10, miss the reverse.

A parallel load of $g$ mS can displace the cell state at constant terminal voltage. Use a local taper time $\tau=(t_{0.60}-t_{0.90})/\log(1.5)$ from the reference, applying the same chemistry scaling to the thresholds. In a single exponential approximation the extra charge remaining in the cell at external cutoff is $4.2g\tau$. A crossing may also be shifted in charge by $g R p$, with $R$ the median reference pulse jump divided by the nominal step in A (4.725 or 4.2). Use $p=10^{-3} v |dQ/dv|$ with volts on both sides and $Q$ in mAh, using a centered 100 mV span on the indicated reference curve. [Endpoint calculation](correction.py). The increment to each exposure is

| Segment | At taper | At outer markers |
|---|---:|---:|
| Charge from 3.90 | $4.2\tau$ | $-R p_{3.90,c}$ |
| Discharge to 3.50 | $-4.2\tau$ | $R p_{3.50,d}$ |
| Entire return | 0 | $R(p_{3.50,d}-p_{3.90,c})$ |
| Discharge segment | 0 | $R(p_{3.50,d}-p_{4.00,d})$ |

Terms follow from subtracting inventory at the start and adding it at the end of a signed-current interval. Ignore charge through the gap and hysteresis or temperature changes. These are hypotheses tested for usefulness. The [taper checks](../METHODS.md#what-an-ideal-taper-would-imply) show why they cannot serve as physical identities.

## A binary load with continuous switching times

For the discharge window take eleven markers $v_i=4-0.05i$ V, $i=0,\ldots,10$. Work in an exposure coordinate $x_i=g(J_i-J_0)$, so continuous conduction advances one mAh per unit of $x$. Define $y_i=D_{a,i}-D_{b,i}$. In a separate clock check replace both charge integrals by elapsed hours times the nominal 720 or 640 mA. Use reference secants as above, one-sided at both window edges in this calculation. With marker conduction state $s_i\in\{0,1\}$ put

$$y_i=z_i+h s_i p_i+e_i,\quad |e_i|\le E,\quad z_j-z_i=\int_{x_i}^{x_j}s(x)\,dx.$$

Here $z_0$ is free. In the active model $h=gR$ for an unknown nonnegative resistance (in Ω). Zero shift is included. This first-order expression will generally fail for very large $R$. A separate static variant uses $hp_i$ regardless of the state and allows signed $h$. A freely adjustable steady conductance, with $h=0$, simply fits a straight line of slope in [0,1] in the nominal exposure coordinate.

In each gap, zero transitions impose the unique increment $s_i\Delta x$. One transition changes state and permits any increment between 0 and $\Delta x$. Two keep the state and also permit that whole interval. Endpoints use the closure, allowing transitions arbitrarily close together or to a marker. Extra transitions cannot enlarge the set. For a fixed word let $L_i,U_i$ denote prefix sums of minimum and maximum increments and put $f_i=s_i p_i$ (or $p_i$ in the static variant). With $r_i=y_i-h f_i$, a fit exists if and only if for all $i<j$

$$L_j-L_i-2E\le r_j-r_i\le U_j-U_i+2E.$$

Necessity follows by subtraction. For sufficiency take $z_j$ to be the maximum over all $i$ of $r_i-E$ plus $L_j-L_i$ if $i\le j$, otherwise $U_j-U_i$. Each candidate respects the increment limits, as does their pointwise maximum. The term at $i=j$ imposes the lower observation bound and the inequalities impose the upper bound. Independent marker radii add to $E$ at their respective endpoints. [switch.py](switch.py) minimizes the upper envelope of all affine lower bounds on $2E$ over the allowed scalar $h$. [paths.py](paths.py) enumerates words and reports switching locations in the exposure coordinate. No time lattice is needed.

As a continuous check, suppose $y(x)=a x$ exactly on $[0,X]$, $0<a<1$, with no shift. On each constant-state piece residuals have slope $a$ or $-(1-a)$. Denote the smaller absolute slope by $u$. With at most $k$ switches, let $n=k+1$. An error limit $E$ permits length at most $2E/u$ per slow piece and $2E/(1-u)$ per fast piece. Alternation therefore gives the sharp bound

$$E\ge X\big/\left[2\left(\lceil n/2\rceil/u+\lfloor n/2\rfloor/(1-u)\right)\right].$$

Start with the slower slope and let the residual alternate between the two extremes, taking the entire possible length on each piece. This attains the bound. For $a=0,1$ the optimum is zero. The result tends to zero as the permitted switch count increases. A finite marker set can already fit exactly with one event per gap when every observed rise is strictly between zero and the available exposure.

## Exact certificates for cell 53

[audit.py](audit.py) uses fractions on the published decimal data. In the ±5% resistance case let $g_*=1000/31.5$ mS. It is the smallest possible conductance. A bound valid for every $g\ge g_*$ and attained there also settles the two-sided interval.

**At most one transition.** List both choices of initial state and all eleven cuts. Within an uninterrupted off block any two markers require $2E\ge|y_j-y_i|$. In an on block where $p_j\ge p_i$ they require $2E\ge g_*(J_j-J_i)-y_j+y_i$. Use the worst applicable pair for each cut and the best cut overall. For boxed inputs choose the adverse endpoints and require the ordering of $p$ to hold throughout the boxes. These necessary conditions ignore crossing pairs. For these specific data [witnesses](solutions.csv) attain the bounds. At $h=0$ intersect the corridor for the intercept of the sloping line and separately the corridor for the off plateau. Their intersection in the voltage-exposure coordinate falls inside the transition gap. The [per-cut obstructions](cuts.csv) include the always-on and always-off cases. The independent-box witness need not correspond to any one raw measurement history.

**At most nine transitions.** Take the central values, and write $d_i=y_i-y_{i-1}$, $t_i=g_*(J_i-J_{i-1})$, $a_i=p_i-p_{i-1}$. Index gaps from 1. Set

$$E_*=\tfrac12\min_{i\le8}(t_i-d_i)=391123565347/126000000000\ \mathrm{mAh}.$$

All $d_i>2E_*$, so an uninterrupted off gap is impossible below this error. On gaps 1–8, $a_i\ge0$. An uninterrupted on gap there would require at least $E_*$. Thus the first eight gaps each need at least one switch. With at most nine there must be an uninterrupted late gap. Both late gaps have $a_i<0$ and touch marker 9. Hence $s_9=1$ and

$$h\ge\min_{i=9,10}(t_i-d_i-2E_*)/(-a_i)=2.28884\ldots.$$

If all states through marker 9 were on, the first eight gaps would need at least sixteen events by parity. Some gap through 9 thus goes from off to on. Its nonnegative rise in $z$ requires $h\le\max_{i\le9}(d_i+2E_*)/p_i=2.04312\ldots$, a contradiction.

Equality is possible. Use $g_*,h=0$, start off and switch once per gap except gap 6, which stays on. Set $z_i=y_i$ except $z_5=y_5-E_*$ and $z_6=y_6+E_*$. The sixth rise equals $t_6$ and all others are strictly between zero and $t_i$. At ten switches use the original $y_i$ in every gap. The [same comparisons for the clock](frontier.csv) hold with different constants. [oracle.py](oracle.py) independently solves a mixed-integer model over all intermediate budgets. Two binary variables per gap allow one event of each direction. The error of an always-off fit and the observed range of $p$ bound the continuous coefficient used to linearize $h s_i$. Numerical solutions serve as checks. Only the analytic certificates above assert exactness.

## Why a shared error matters

[moments.py](moments.py) keeps the pulse detector fixed. In the [earlier stress model](../contrast/METHODS.md#allowances-and-stress), each interval uses trapezoid ± half the adjacent-value change times elapsed hours. Widen current by another 0.1% and ±1 mA, and integrated voltage by ±3 mV times elapsed hours. Interpolate cumulative upper and lower sums linearly between accepted rest events. No hidden overshoot, clock error or pulse change is covered.

Independent prefix bounds spend error on the same early samples twice. Instead let $Q^\pm$ be cumulative sums of upper and lower **increments** at each event. These sums are monotone on the four traces. If two event positions lie in ordered ranges $[a,b]$ and $[c,d]$, the amount between them is bounded by $Q^-(c)-Q^-(b)$ and $Q^+(d)-Q^+(a)$. The same rule holds for interpolated positions because each partial event step uses a proportional part of that step. Apply it to both charges, exposure and the secants for the displacement. At a positive slope difference the adverse active shift can be zero. If the slope difference can be negative and $R$ is unbounded, discard that direction of the constraint. The reverse inequality uses the opposite signs. This gives a lower bound without asserting simultaneous attainability.

[resolution.py](resolution.py) tests thresholds displaced by a common additive bias plus independent residuals. Split the bias interval into equal **closed intervals**, widen each by the residual and invert the recorded monotone rest voltages. Test either the same bias bin for both runs or every pair of bins. Take the minimum lower bound over all bins and cuts. Finer partitions may improve a bound. The unpartitioned voltage allowance on the integral stays ±3 mV, even for perfect threshold location. These are floating-point sensitivity calculations using [rounded rest summaries](moments.csv). Rounding effects are negligible at the displayed two decimals for these traces. The earlier ±3 mV figure and all proposed error splits are hypothetical. The observations do not establish the error law.
