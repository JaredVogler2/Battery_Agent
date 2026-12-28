# What two current windows can and cannot identify

[Study](README.md) · [Source reconstruction](SOURCES.md) · [Computations](analyze.py)

## Current comparisons

Use mA, V and mS. Take positive current into the terminal pair, including any external resistor. Write $g=1000/R$ for a nominal load, $g=0$ for open and $V=4.190$. $I_s(t)$ denotes the median current for run $s$ over integer seconds $t-59,\ldots,t$. The shape and subtraction comparisons were in the [plan](PLAN.md) before extracting numbers. The calibration rotations, alternative weights, finite-history bound, mixture counterexamples, instrument example and patent readout are subsequent explorations.

Reference subtraction adds $(I_s(t)-I_r(t))/V$ to $g_r$. It assumes equal residual current, including intrinsic self-discharge. For the shape calculation put $a_s=I_s(300)$ and $b_s=I_s(600)$. Assume a common relaxation profile with a separate positive scale for each run,

$$I_s(t)=Vg_s-A_s f(t).$$

Then $h=(Vg_r-b_r)/(b_r-a_r)$ and $\hat g_s=[b_s+h(b_s-a_s)]/V$. The amplitude cancels. A fixed unaccounted current survives with the same algebraic role as a load. Even a common intrinsic current $B$ leaves a bias $(1-\mu)B/V$ with $\mu=(b_s-a_s)/(b_r-a_r)$. Thus a good fit to nominal labels cannot establish the internal leakage mechanism.

| Run | 300 s (mA) | 600 s (mA) | Rise / reference rise | First positive vertex (s) | First 30 positive seconds end (s) |
|---|---:|---:|---:|---:|---:|
| 555 Ω | −0.943 | 4.657 | 1.113 | 300 | 329 |
| 990 Ω | −3.535 | 1.498 | 1 | 439 | 468 |
| 3227 Ω | −5.614 | −1.087 | 0.899 | 767 | 802 |
| Open | −11.492 | −3.926 | 1.503 | 2271 | 3479 |

The 990 Ω run gives $h=0.54338$. It rises to 0.69425 at 240/480 s and turns negative at 1200/2400 s as the later reference exceeds nominal shunt current. Applying $a_s+\mu[I_r(t)-a_r]$ to predict other times uncovers a **−0.074 mS** residual for open at 3600 s. [All residuals](transfer.csv). The [retrospective oracle](swaps.csv) minimizes the maximum absolute error on all four labels by intersecting signed affine error lines. It needs the answers. With two known labels one can instead choose $h$ to make the two projected residuals $(1+h)r(600)-hr(240)$ equal, where $r(t)=I(t)-Vg$. Center on that common residual and divide by $V$. Across [all six calibration pairs](dual.csv) the two remaining errors reach 0.136 mS. Errors grow when calibration rises nearly coincide. There are still just four runs.

## A sharp limit when a different starting history is possible

Treat the four $r_i$ as vectors in 361 dimensions, one trailing median at every second from 240 through 600. Let $C$ be their convex hull. This **assumes** any mixture of those background histories can accompany either no external current or the weakest addition $D=4190/3227$ mA. The two sets of noiseless readouts are $C$ and $C+D\mathbf1$. This crosses observed labels with unobserved histories. It preserves the same mixture weights throughout a trace. It allows no load-induced changes beyond the offset except by choosing a different history. Neither independence of those factors nor containment of new cells in $C$ has been demonstrated.

Allow each **reported median** an independent additive error bounded in magnitude by $\epsilon$. This adversarial model permits errors inconsistent with overlapping raw windows. It does not model per-sample noise. For any weights $w$ with $\sum w_t=1$, put $L=\min_i w^\top r_i$, $U=\max_i w^\top r_i$. A midpoint threshold $(L+U+D)/2$ separates all cases whenever

$$\epsilon<\rho(w)=\frac{D-(U-L)}{2\sum_t|w_t|}.$$

The projected intervals attain every point between their extremes by convexity. A negative radius means overlap before adding errors. All single coordinates have this defect here. Excluding the differently conditioned open history reverses the result. The best single read with the remaining backgrounds is at 583 s. The blank is then entirely counterfactual.

**Matching upper bound, including nonlinear rules.** [separation.py](separation.py) verifies two witnesses in exact fractions from the rounded medians.

1. At 240, 588 and 600 s choose weights summing to one so open and 990 have equal projections, as do 555 and 3227. This gives approximately $(−0.327069,0.455995,0.871074)$ with $L=-0.462139$, $U=-0.357963$ mA. The radius is **0.3609866593 mA**.
2. Let $P=D\mathbf1+\alpha r_{\rm open}+(1-\alpha)r_{990}$ and $N=\beta r_{555}+(1-\beta)r_{3227}$. Solve for $P-N$ to have equal values at 588 and 600 s and their negative at 240 s. This gives $\alpha=0.429329$, $\beta=0.560043$. Checking all 361 coordinates yields $\|P-N\|_\infty/2=\rho(w)$ exactly. At that radius the same midpoint $(P+N)/2$ is feasible in both cases. No rule on these summaries can separate them all.

The support times were found after examining the curves. The matching certificate proves optimality for this matrix and error model. It says nothing about universal optimal times. The rounded two-read weights $(-1/3,4/3)$ at 240 and 600 s give 0.35701747 mA with a center $(L+U)/2=-0.30735$ mA. [Bounds](hull.csv). If the four residual templates themselves can be wrong by $u$ per coordinate, the sufficient condition becomes $\epsilon+u<\rho(w)$ by the triangle inequality. That distinction matters with reconstructed plots.

## How hiding a load consumes recoverable charge

The hull assumption is substantive. Even a sum of ordinary decaying modes can mimic different final currents. With equally spaced current summaries $a,b,c$, assume $I_j=P-\sum_k w_k q_k^j$ with $w_k>0$ and $0<q_k<1$. Cauchy–Schwarz gives $(P-b)^2\le(P-a)(P-c)$, hence

$$P\ge c+\frac{(c-b)^2}{(b-a)-(c-b)}$$

when successive rises decrease strictly. Equality is the single-exponential extrapolation. For any larger $P$, two modes suffice. Put $m_0=P-a,m_1=P-b,m_2=P-c$. Choose a small positive $q_0$, then $q_1=(m_2-q_0m_1)/(m_1-q_0m_0)$. At zero $q_0$ the second factor is strictly between $m_1/m_0$ and one, so continuity preserves this ordering. Positive weights follow from matching $m_0,m_1$. [Explicit witnesses](inverse.csv) fit all three medians at 300, 450 and 600 s. On open, both zero and +1.298 mA final currents work. The resulting 900 s predictions differ and both miss the actual read. These aliases only fit the three summaries.

**How much extra charge would conceal the weak load continuously?** Keep a baseline trace fixed. Add $D$ and an opposing *additional* positive mixture $F(t)=\sum w_i e^{-t/\tau_i}$. To remain within $e$ mA of baseline throughout $[0,T]$, monotonicity requires and suffices that $F(0)\le D+e$ and $F(T)\ge D-e$. If $0<e<D$ and $(D-e)/(D+e)\ge\exp(-1)$, the minimum extra stock is

$$Q_{\min}=\frac{(D+e)T}{3600\log[(D+e)/(D-e)]}\ \mathrm{mAh}.$$

Normalize the weights by $D+e$, filling any missing probability at zero time constant. As a function of $x=\tau/T$, $\exp(-1/x)$ is bounded above by the concave function that follows $x/\exp(1)$ up to 1 and the exponential thereafter. The line dominates below 1 because $\exp(-1/x)/x$ peaks at 1. Apply Jensen's inequality and invert on the upper branch. One mode of amplitude $D+e$ and $\tau=T/\log[(D+e)/(D-e)]$ attains equality.

With 20 µA allowed mismatch the minimum for a **full 600 s** continuous record is **7.13 mAh**, 0.57% of rated minimum, with a 5.41 h time constant. For 4200 s it rises to **49.93 mAh**. Over the 359 s spanned by the earliest and latest underlying grid points it is **4.27 mAh** if the same pointwise constraint is imposed throughout that span. [Sensitivity](stock.csv) includes equivalent capacitance $3.6Q/0.0043$ if all that charge arose from just a 4.3 mV linear step. This stock is hypothetical. Independent evidence excluding such recoverable charge would rule out this nested rival. Different signed modes, changing side reactions and separate prehistories need other bounds.

## Measurement sensitivity

[Current boxes](stress.csv) use whole-trace clock shifts chosen independently from 0, ±1, ±2, ±3, ±5, ±10 s up to the stated cap. At each choice the two reads share a shift. Independent median errors are added afterward. The resistance calibration may vary by ±1% and divisors by ±0.1 mV. Only numerical scale changes are modeled. Changes in the actual held voltage could also change kinetics.

For the shape method the reference rise stays positive. Its linear-fractional coefficient is monotone or constant in any one input given the others. Thus independent box corners suffice, followed by corners of the test calculation. The additive and rounded versions project each run separately in mS and subtract. Bisection locates the limiting error for the three **observed assignments** and one reference. This is different from the four-history separation radius.

Common errors can cancel. For shared gain $a$ and offset $b$ in mA, the shape estimate transforms as $\mu g_r+a(\hat g_s-\mu g_r)+(1-\mu)b/V$. The final rows isolate that effect. For the illustrative [INA228](https://www.ti.com/lit/ds/symlink/ina228.pdf), SLYS021A §6.5, consider just 1 µV independently signed offset and 0.05% gain. These are specified at different test points, offset at 0 or 48 V common mode with conversion time above 280 µs, gain at 24 V. They are scenario inputs here. With $I$ the peak absolute selected median in mA and $E$ the 3 s error limit in mA, the offset budget implies $R>1/(E-0.0005 I)$ mΩ. An assumed 100 µV uncompensated burden cap implies $R\le100/I$ mΩ. For the rounded score these yield **6.98 versus 6.81 mΩ**, already incompatible under these assumptions. [Arithmetic](burden.csv). This ignores transients before the reads, temperature, tolerance, common-mode effects, noise and compensation. It does not characterize the paper's meter or specify a circuit.

## What can the earlier voltage data add?

For the preceding voltage traces set $z_s(t)=v_{\rm open}(t)/v_s(t)-1$. Compare $g_r z_s/z_r$ with the same ratio after subtracting each trace's $z(290)$. The offset correction reduces the largest nominal error on the two loaded tests at 600 s from **0.194 to 0.094 mS**. It estimates 0.318 mS for 3227 Ω. The five earlier pseudo-events use the same 600 s reference denominator. Since open is calibration, these do not provide independent negative replication.

Using just $v_s(290)/v_s(t)-1$ instead of $z_s$ needs no open calibration. At 600 s open gives 0.157 mS, just above the threshold. At 420 s it is just below. With open calibration, ±0.1 mV per read and shifts up to 3 s, the offset-corrected 3227 Ω estimate spans −0.006 to 0.649 mS. The corner calculation reuses identical open reads in numerator and denominator. [Voltage reads](voltage_rows.csv) · [Perturbations](voltage_stress.csv)

An exploratory local extrapolation also fails. Let $a,b,c,d$ be four 60 s windows centered approximately symmetrically around the event, with nominal spacing 70 s. Compare the voltage drop $b-c$ with $1.5(b-c)+0.5(d-a)$ and one-sided slope corrections. Scale each by its counterpart for the 990 Ω switch. The raw pair falsely flags all four pre-switch pseudo-events at 150 s. Two-sided correction removes those flags but places the real weak step at **0.145 mS**, below threshold. [All spacings](jump.csv) include rounding the end times to integer seconds. A trial pseudo-event at 180 s was excluded because its final window overlaps the real switch.
