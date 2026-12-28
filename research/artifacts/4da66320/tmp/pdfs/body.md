# How many readings distinguish spherical diffusion after a gradual start?

**C50-C53 · Methods working paper · 28 December 2026**

[Earlier step result](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/uptake-onset/README.md) · [Plan](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/charging/RAMP_PLAN.md) · [Rational certificates](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/charging/scripts/uptake_ramp.py) · [Rounding analysis](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/charging/scripts/ramp_rounding.py)

## Abstract

An uncertain time origin can make a fifth observation more informative than any four in a spherical diffusion experiment. Does this depend on imposing an instantaneous surface step? We prove an alternation result for every fixed width of a linear ramp, including overlapping averaging windows. When both ramp width and uncertainty are small, their ratio determines whether the first useful observation should be delayed. At larger uncertainty, five fixed observations tolerate strictly more error than any four in a two-time example and in models of two published NMC811 size distributions. The result holds in a worst-case comparison allowing simultaneous rounding errors in every volume share. For both powders at the primary, smaller uncertainty, four readings recover the full-window tolerance to within $1.1\times10^{-9}$ of the step. These are predictions about ideal discrimination experiments. The powders provide measured sizes only.

## 1. Model and context

Consider uniform initial concentration, dense spheres and linear diffusion with a constant coefficient in each particle. The normalized step response at unit rate is the classical spherical solution (Crank, *The Mathematics of Diffusion*, 2nd ed., chapter 6). For rate $r>0$ and a prescribed linear surface concentration ramp of duration $w>0$, define

$$
F(t)=1-\frac6{\pi^2}\sum_{n\ge1}\frac{e^{-\pi^2 n^2t}}{n^2},\qquad
G(t;r,w)=\frac1w\int_t^{t+w}F(rv)\,dv.
$$

The second formula follows by adding infinitesimal steps of equal weight. Time $t$ is elapsed time **after completion**. Each particle sees the same boundary history. The ramp has finished when the clock starts. Both explanations know $w$. Let the specified volume distribution of diffusion times $\tau$ be nonconstant with compact support in $(0,\infty)$. Write $M_w(t)=E G(t;1/\tau,w)$. A single-time explanation may fit its gain $g>0$, rate $r>0$ and offset $o\in\mathbb R$. On clock $[0,T]$, $0<T<\infty$, take

$$
R(t)=M_w(t+s)-o-gG(t+b;r,w),\qquad
\epsilon(E)=\frac12\inf_{s,b,o,g,r}\sup_{t\in E}|R(t)|.
$$

The elapsed ages $s,b$ at clock zero range independently over $[0,h]$, each constant for a whole trace. There is one actual start, but different explanations can fit different ages. With absolute errors under **each** explanation bounded below the threshold $\epsilon(E)$ the traces are distinguishable. Above it a midpoint can fit both. We compare the supremum $\epsilon_j$ over fixed sets $E$ of $j$ readings with $\epsilon_*$ for the whole interval. In section 5 the infimum also includes uncertainty in volume shares. No timing jitter, random errors, adaptive readings or current transients enter this definition.

### Relation to experiments

[Schumacher et al. (1999)](https://scispace.com/papers/determination-of-diffusion-coefficients-from-sorption-1mm3e7bv8p?utm_source=chatgpt&utm_medium=tool) discuss finite gas expansion in sorption measurements. [Chung et al. (2011)](https://scispace.com/papers/implementing-realistic-geometry-and-measured-diffusion-2y9kzkvgoi?utm_source=chatgpt&utm_medium=tool) use particle measurements and realistic geometry. [Levi et al. (2005)](https://scispace.com/papers/the-effect-of-slow-interfacial-kinetics-on-the-5ahhtiub4c?utm_source=chatgpt&utm_medium=tool) address slow interface kinetics. [Richter et al. (2026)](https://scispace.com/papers/extending-the-portfolio-of-combinatorial-electrochemistry-ywx3mmtz08te?utm_source=chatgpt&utm_medium=tool) discuss parallel intermittent titration measurements. Those indexed abstracts and the [earlier design literature](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/uptake-onset/README.md) motivate this analysis. No comprehensive priority assessment has been made. An applied potential ramp need not produce a known surface concentration ramp. A practical test would need a boundary model, calibration and integrated-uptake error bounds.

\newpage

## 2. C50. Why overlapping windows still permit a certificate

Consider two homogeneous fits, numbered 0 and 1. Their unaveraged derivatives are $f_i(t)=g_i r_i F'(r_i(t+b_i))$. The [shifted ratio lemma](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/uptake-onset/README.md) proves that $q=f_1/f_0$ is monotone, constant, or has one strict peak or valley, with nonzero derivative on each side in the latter cases. A valley is excluded if $b_0=0$.

**Lemma.** The same turning-point restrictions hold for the ratio of ramp derivatives, for every common width $w>0$.

Put $u=t+w$, $B=\int_t^u f_0(v)\,dv$, $Q=\int_t^u f_1(v)\,dv/B$. For $t>0$,

$$
BQ'=f_0(u)(q(u)-Q)-f_0(t)(q(t)-Q).
$$

A monotone $q$ gives the same direction for $Q$. For a single peak any stationary interval must straddle the peak strictly. The two endpoint terms then equal a common $K<0$ since the smaller endpoint value of $q$ lies strictly below its weighted mean. At such a point

$$
BQ''=f_0(u)q'(u)-f_0(t)q'(t)+K[(\log f_0)'(u)-(\log f_0)'(t)]<0 .
$$

Indeed the first two terms are negative and the bracket is nonnegative. The second logarithmic derivative of the positive exponential sum $f_0$ is the variance of its decay rates with instantaneous weights. For a valley all signs reverse. Two strict maxima would require some other stationary point between them, and likewise for minima. The averages extend continuously to zero by integrability. This proves the lemma.

At fixed mixture age a trial fit with $b=0$ and residual signs $-,+,-,+$ of magnitude at least $d$ precludes a fit with smaller maximum error. Otherwise the rival minus the trial has those same signs. Its derivative would force the ratio above, below, then above one, requiring a valley. Five alternating residuals allow **any** trial age, since four successive intervals require at least three crossings. These arguments use only the mean value theorem. Lower bounds for unknown mixture age require the same reading times over the entire age range.


## 3. C50. When to take the first reading

Use the optimum at $h=w=0$ from [C45](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/uptake-horizon/README.md) and [C46](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/uptake-delay/README.md). Write its contacts as $0,x_0,y_0,T$, parameters as $o_0,g_0,r_0$ and tolerance as $\epsilon_{00}$. Set

$$
c=6/\sqrt\pi,\quad \mu=E\tau^{-1/2},\quad \nu=g_0\sqrt{r_0},
\quad k=\nu/\mu\in(0,1),\quad \rho_*=\frac{4k^2}{(1-k^2)^2}.
$$

**Theorem.** Fix $\rho>0$ and take $w=\rho h$. For all sufficiently small $h>0$ four times $p_h,x_h,y_h,T$ attain $\epsilon_*$. With $\omega_0$ the first normalized minor weight defined below,

$$
\begin{aligned}
\Gamma_\rho(L)&=\frac1\rho\int_0^\rho
   [\mu\sqrt{L+1+v}-\nu\sqrt{L+v}]\,dv,\\
p_h/h&\longrightarrow L_*=\arg\min_{L\ge0}\Gamma_\rho(L),\\
\epsilon_{00}-\epsilon_*&=\tfrac12 c\omega_0\Gamma_\rho(L_*)\sqrt h+o(\sqrt h).
\end{aligned}
$$

For $\rho<\rho_*$ the minimizer is positive and solves

$$
\frac{\sqrt L+\sqrt{L+\rho}}{\sqrt{L+1}+\sqrt{L+1+\rho}}=k .
$$

For $\rho>\rho_*$ the first reading is exactly at zero for small $h$. At equality $L_*=0$ and a finer scale can matter.

**Proof.** The left side increases strictly to one because the logarithmic derivative of $\sqrt L+\sqrt{L+\rho}$ is $1/(2\sqrt{L(L+\rho)})$. At zero equality with $k$ gives the stated threshold. The derivative of $\Gamma_\rho$ has the sign of this ratio minus $k$.

Put $a=\sqrt h$, $p=hL$, and initially fix $s=h,b=0$. Solve four equations $R(t_i)=\sigma_i d$ with $\sigma=(-1,1,-1,1)$ at $p,x,y,T$, together with $R'(x)=R'(y)=0$. For fixed $L$ near the proposed limit, the six unknowns are $o,g,\log r,d,x,y$. The short-time expansion $F(t)=c\sqrt t-3t$ up to exponentially small terms gives, uniformly on bounded $L$,

$$
\begin{aligned}
R(p)&=-o+c a\,\Gamma_\rho(L;g\sqrt r)+O(a^2),\\
aR'(p)&=\frac{c\mu}{\sqrt{1+L}+\sqrt{1+L+\rho}}
 -\frac{cg\sqrt r}{\sqrt L+\sqrt{L+\rho}}
 -3a(E\tau^{-1}-gr)+O(e^{-C/a^2}).
\end{aligned}
$$

Here the extra argument replaces $\nu$ in $\Gamma_\rho$. Some $C>0$ works by compact support and Poisson summation. The equations extend smoothly from $a\ge0$ at zero, using $\ell=\sqrt L$ near the boundary. This follows by integrating the square roots explicitly and differentiating the exponentially small remainder, which stays flat at zero. The first four equations have zero $x,y$ derivatives at the limit. For the limiting rows

$$
(1,F(r_0t_i),r_0 t_i F'(r_0 t_i))
$$

use third entry zero at $t_i=0$. Their three-row minors are nonzero with the same sign by C46. Normalize the absolute minors deleting row $i$ to sum to one, obtaining $\omega_i$. Then $\sigma_i\omega_i$ annihilate the three columns and have nonzero product with the sign column. The two remaining equations have nonzero diagonal derivatives in $x,y$ by simplicity of the two stationary points. This proves local solvability by the implicit function theorem. If $L_*>0$, append $aR'(p)=0$, which has a simple limiting root. Above the transition take $p=0$.

**At the transition.** On the six-equation branch at prescribed $\ell$, write $D=aR'(h\ell^2)$, and let $\nu_1$ be the derivative of $g\sqrt r$ in $a$ at $a=\ell=0$. The limit of the branch is independent of $\ell$. Thus

$$
D=A\ell+B a+O((a+\ell)^2),\quad A=c\nu/\rho_*,
\quad B=-c\nu_1/\sqrt{\rho_*}-3(E\tau^{-1}-g_0r_0).
$$

Use $\ell=0$ if $D(a,0)\ge0$, otherwise use the nearby positive root. Strict increase in $\ell$ holds locally on the branch and for fixed fitted parameters by $A>0$. Consequently

$$
\lim_{h\downarrow0}p_h/h^2=\left(\frac{\max(0,-B)}{A}\right)^2 .
$$

In particular $B>0$ pins the first reading to zero and $B=0$ gives $p_h=O(h^3)$. One can compute $\nu_1$ by solving the limiting four linearized level equations. Their explicit right side comes only from the first contact.

**Global checks.** With the fitted parameters held fixed, the scaled derivative on bounded $L$ has precisely the local sign pattern just derived by convergence in value and first derivative near any zero (in $\ell$ at the boundary). For $t/h$ large and $t$ small, the leading derivative is positive uniformly. Indeed the positive term is at least $c\mu/(2\sqrt{t+h+w})$ and the negative term has magnitude at most $cg\sqrt r/(2\sqrt t)$ up to bounded corrections. Away from zero the two simple extrema persist and no others occur by uniform convergence of the first two derivatives. The value at zero stays negative and lies at or above the first minimum. Hence the entire interval lies within the four levels.

At these fixed times solve just the four levels at each $s\in[0,h]$, still at $b=0$. The level Jacobian stays invertible uniformly by continuity, including the first row. The perturbed signed minor weights annihilate the columns for $o,g,\log r$. Differentiation gives $d'(s)=\sum_i\sigma_i\omega_i(s)M_w'(t_i+s)$. The first term is negative of order $h^{-1/2}$ uniformly, while the other terms are bounded. Thus $s=h$ gives the smallest level. Section 2 excludes every improved fit. Differentiating the limiting levels in $a$ and summing with the signed weights gives the tolerance expansion, since only the first row contributes at order $a$. At the transition either branch has the same first-order term. This proves the theorem.


\newpage

## 4. C51-C52. Finite comparisons

Normalize $T=1$. The synthetic reference assigns equal weight to $\tau=0.5,1.5$. We follow the [recorded plan](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/charging/RAMP_PLAN.md) for two histograms measured by [Li et al. (2025)](https://doi.org/10.1038/s41467-025-65068-5). [Supplementary Fig. 17](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM1_ESM.pdf) identifies A as isotropic NMC811, B as anisotropic core-shell. Use each volume percentage from the same named workbook sheet normalized by its column sum (100.00%, 100.01%). Put $\tau=(d/10)^2$ with diameter $d$ in micrometres, assuming the same constant diffusivity. This uses the radius of a 10 µm sphere as reference length. Size bin locations, morphology, active volume, boundary conditions and actual diffusion rates remain uncertain.

The table gives rigorous bounds in fractions of the total concentration change. For $\epsilon_*$ the lower endpoint is attained as a bound with the indicated number of readings. The four-reading upper endpoint covers **every** fixed four-reading schedule.

| Sample | $h$ | $w$ | Upper $\epsilon_4$ | Lower $\epsilon_*$ | Readings |
|---|---:|---:|---:|---:|---:|
| Pair | .0002 | .0000100 | .0055381697 | .0055428006 | 5 |
| Pair | .0002 | .0000190 | .0055381696 | .0055381950 | 5 |
| Pair | .0002 | .0000191 | .0055381696 | .0055381685 | 4 |
| Pair | .001 | .0000100 | .0048693340 | .0050030201 | 5 |
| A | .0002 | .0000100 | .0099189042 | .0099189031 | 4 |
| B | .0002 | .0000100 | .0098018111 | .0098018100 | 4 |
| A | .001 | .0000100 | .0084695885 | .0084870777 | 5 |
| B | .001 | .0000100 | .0082782911 | .0082988604 | 5 |

[All 11 synthetic cases](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/charging/results/uptake_ramp.csv) and [all four powder cases](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/charging/results/ramp_powder.csv) include both sides of each bound, each interval of width at most $1.1\times10^{-9}$. For example, with $h=.001$ and $w=.00001$, 0.5% error per reading admits discrimination in the synthetic case with five readings, and no four readings can guarantee it. The relative tolerance gain is about 2.75%. In the nominal powder models at the same settings the gains are about 0.21% and 0.25%.

**Primary negative finding.** At $h=.0002$, $w=.00001$ both powders fall below the planned $10^{-6}$ relevance threshold for the gain. The synthetic strict advantage does not carry over at that resolution. Overlapping bounds neither prove exact equality nor establish a unique critical width. At $h=.0002$ the synthetic near-optimal four-time witness starts slightly after zero at $w=.02$ and at zero at $w=.025$. These finite observations are separate from the small-$h$ theorem.

### How the certificates work

[Trial parameters](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/charging/scripts/ramp_trials.json) use exact decimals. The first line for a design gives $p,x,y,o,g,r,b$ at $s=h$. Four times are $p,x,y,1$, five prepend zero. To find proposals we numerically equated alternating levels at those times, setting derivative zeros at interior contacts. We first used $b=0$ and then allowed $b>0$ when the first fit exceeded the positive level at zero. A boundary first contact fixes $p=0$ in place of a derivative equation. Floating-point convergence is unnecessary for verification.

**Age coverage.** The remaining lines give slopes of $o,g,r,b$ in $s$. We chose the first three slopes to target signed residual derivative $-0.2$ at $x,y,1$ for a selected age slope. Continue backward from $h$, switching at fitted age zero to a four-sign certificate for the last four times. The checker verifies all signed derivatives are negative by interval bounds, so the minimum signed residual at $h$ is a uniform floor. For example, with $v=t+b$ in $[v_l,v_u]$, rates in $[r_l,r_u]$, and $\Delta=v_u-v_l$, the bounds used include

$$
\begin{aligned}
r_l G_t(v_u;r_u)/r_u &\le G_t(v;r)\le r_u G_t(v_l;r_l)/r_l,\\
G_r(v_u;r_u)-\Delta G_t(v_u;r_u)/r_u &\le G_r(v;r)\\
&\le G_r(v_l;r_l)+\Delta G_t(v_l;r_l)/r_l .
\end{aligned}
$$

These follow by bounding $F'$ pointwise under the integral. Width is suppressed. The mixture time derivative decreases.

**Time coverage.** At $s=h$ a single fit certifies a full-window upper bound. On an interval $[l,u]$, both constituent slopes decrease. Use monotonicity if the endpoint slopes force a derivative sign. Otherwise put $K=M_w'(l+h)-gG_t(u+b;r,w)$, an upper bound for $R'$. Then $\max(R(l),-R(u))+K(u-l)$ bounds the absolute residual when $K>0$. Bisect when necessary.

**Four-time upper bound.** If the four-time fit covers the whole window, use it directly. Otherwise partition the clock into five bins at the listed edges. Any four readings miss at least one bin, assigning shared boundaries to one bin. For each omission verify a fit on the closed complement pieces including their cut boundaries. Omission of the first bin uses the four-time fit. The remaining four rivals were proposed by matching four of the five signed levels at a slightly smaller target. A different rival for each omission is allowed because the design is fixed before fitting.


## 5. C53. Can rounding erase the five-reading advantage?

We extended the sensitivity analysis after examining the nominal fits. Keep every diameter fixed. Allow each percentage to change by up to 0.005 percentage points, require nonnegative shares summing to one, and either keep printed zeros fixed or allow the same rounding interval there. The reported normalized distributions are feasible in both versions. For $h=.001,w=.00001$ use the five nominal times for each powder. The comparison now uses the worst admissible distribution for each schedule.

| Sample | Upper $\epsilon_4$ | Lower $\epsilon_5$, zeros fixed | Lower $\epsilon_5$, zeros free |
|---|---:|---:|---:|
| A | .0084695885 | .0084763744 | .0084706868 |
| B | .0082782911 | .0082876858 | .0082818237 |

Thus even allowing zeros to hide material, a common five-time design **within each powder** beats the best four-time guarantee. The two powders have different designs. The remaining margins are only about 1.1 and 3.5 parts per million of a full step. This compares worst cases, without asserting that the same strict gain holds separately for every exactly known distribution.

**Proof and algorithm.** A nominal admissible distribution suffices for the four-time upper bound. To obtain a uniform five-time lower bound, adjust the trial independently for each vector of share changes $z$. At $s=h$ let $V_{ij}$ be the ramp response for channel $j$ at time $i$, and $J$ have rows

$$
(1,G,gG_r,gG_t,\sigma_i),\qquad \sigma=(1,-1,1,-1,1).
$$

With all entries taken at certified interval midpoints, solve exactly

$$
J(\delta o,\delta g,\delta r,\delta b,\delta d)^\top=Vz.
$$

This choice cancels the first-order shape change, adding $\delta d$ to all five signed residuals. Each coordinate is linear in shares. Its extrema follow by filling from lower bounds to upper bounds in coefficient order until the total is met. A pairwise exchange proves optimality. No independence assumption about individual share errors enters this calculation.

Let $D_g,D_r,D_b$ bound the absolute parameter changes. Under the integral the old argument $X=r(t+b+v)$ changes by $(t+b+v)\delta r+r\delta b+\delta r\delta b$ for $0\le v\le w$. Allow the following residual loss for cross terms, in addition to outward rounding of midpoint errors,

$$
D_g(G_tD_b+G_rD_r)+(g+D_g)D_rD_b G_t/r .
$$

The tangent to concave $F$ bounds the response from above, sufficient for positive signs. At negative signs also allow

$$
(g+D_g)\frac{11}{40}\left(\frac{\eta}{1-\eta}\right)^2,\qquad
\eta=D_r/r+(1+D_r/r)D_b/(t+b)<1.
$$

Indeed $|\delta X|\le\eta X$ and $X^2|F''(X)|\le4/e^2<0.55$ by bounding each series term with $\sup_{u\ge0}u^2e^{-u}$ and summing $6/(\pi^2n^2)$. Taylor's formula gives the stated bound. Using concavity at the positive first contact avoids paying the largest curvature cost.

For earlier ages use the same two slope vectors as in section 4. The hinge now moves with the corrected initial age. Enclose every pre-hinge and post-hinge parameter range separately. Compute mixture slope bounds by the same linear optimization at the age endpoints. The [checker](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/charging/scripts/ramp_rounding.py) verifies the signed derivatives over both rectangles and exports the [rounding bounds](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/charging/results/ramp_rounding.csv).

## 6. Verification, limits and decision

The primitive is $A(t)=t-1/15+(6/\pi^4)\sum_{n\ge1}\exp(-n^2\pi^2 t)/n^4$. Compute $G$ by differencing $A$ and dividing by $wr$. At $t\le1/64$ integrate the Poisson expansion used in C47. Bound the square-root terms of $F$ and $A$ above by multiplying by $1+2^{-89}$, since $\sum_{n\ge1}\exp(-n^2/t)<2^{-90}$. Otherwise use directed repeated squaring, bounding both series tails after mode $n$ by its exponential since $\sum_{j>n}j^{-2}\le1/n$. The checker uses rational parameters and interval arithmetic. Independent decimal sums, perturbed certificates and an exhaustive small rounding example test the implementation.

Use the original [Li et al. source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) with openpyxl. [C38](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/channel-order/README.md) documents its provenance. The reader verifies its SHA-256. We include only our model results under the source restrictions discussed there. From the repository root set WORKBOOK to its path.

~~~sh
python3 projects/charging/tests/test_uptake_ramp.py
cd projects/charging/scripts
python3 uptake_ramp.py --check
python3 uptake_ramp.py --workbook "$WORKBOOK" --check
python3 ramp_rounding.py "$WORKBOOK" --check
~~~

**Decision.** Retain this as a mathematical methods paper for independent review. A known ramp removes one idealization, and the primary powder comparison shows why the synthetic example cannot simply be transferred. The small remaining margins make uncertain size locations, nonspherical particles, kinetics and unknown boundary shape immediate concerns. Next test uncertainty in the ramp itself and allow material to move within size channels. A physical validation needs independent timing, measured surface response and errors on cumulative uptake. These calculations alone establish no faster charging, improved material or measured cell advantage.


### Five contacts in the synthetic example

\includegraphics[width=\linewidth]{contacts.pdf}

**Figure 1.** The orange dots mark five readings at which the two-time model and its fitted single-time rival differ by approximately 1.0006% of the step, with alternating signs. The shaded band extends to ±1%, twice the allowed 0.5% error under each explanation. The dots clear its edges by less than the thickness of the line. The interval bounds in section 4 establish the strict comparison.

The clock axis expands early times. The plotted fit uses $h=s=.001$, $w=.00001$, $b\approx.000225$. Values on the horizontal axis are rounded. The exact trial parameters are in the [certificate file](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/charging/scripts/ramp_trials.json).


\clearpage

# Can four energy readings capture the benefit of sodium compensation?

**M09-10 · 28 December 2026 · Exploratory test against 200 discharge profiles from a second study**

[Analysis](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/materials/scripts/sodium_profiles.py) · [Offline tests](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/materials/tests/test_sodium_profiles.py) · [Sparse energy study M07-08](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/sodium-throughput/README.md)

## What changed

M08 bounded cumulative discharge energy from cycling capacities and four energy readings. Its simplest assumption was that the mean voltage of every intervening discharge stays between the means at the two neighboring readings. A second study lets us check all 93 omitted cycles per arm.

**The pointwise assumption fails in the exported data.** The two largest departures in the authors' average-voltage series are 0.34 and 0.20 mV, small enough to leave both cumulative totals inside the predicted ranges. Across the aligned 97 discharges, reconstruction from the full voltage profiles gives **56.40% more energy per combined active mass** in the presodiated arm. Including the original sodium oxalate mass alongside those active materials reduces the comparison to **45.78%**. These are cumulative outputs on stated material bases, without charging energy, packaging or a lifetime extrapolation.

## Evidence and independence

Nan Qin, Yifan Li and colleagues, [*Integrating dry-processing and pre-sodiation enables high-energy sodium ion batteries*](https://doi.org/10.1038/s41467-025-66492-3), *Nature Communications* 16, 11474 (2025). We inspected the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12748663/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM1_ESM.pdf) and [Source Data workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx). Figure 7 and the methods on PDF pp. 9-11 describe sodium vanadium phosphate (NVP) positive electrodes and hard carbon (HC) negative electrodes in dry-processed full cells, with and without sodium oxalate. The study reports 0.2 C cycling after 0.1 C precycling and defines 1 C as 100 mA/g. The methods describe three tests and a single cell shown in the graphs. Each trajectory therefore represents one reported history. Supplementary Table 14 gives negative-to-positive capacity ratios of 1.17 and 1.14 and positive electrode thicknesses of 410 and 425 µm, respectively. These differences limit attribution of the energy difference to the additive alone.

Qin et al. supplied both voltage profiles and cycling summaries. We test their numerical alignment, separate energy over the shared discharge window, and challenge M08's assumption by withholding energy observations. The observations come from a different team and additive than Wu et al. in M08. The two data series within Qin's workbook share provenance. The check is retrospective, with no independent test set for optimizing the observation times.

## M09 · Match the cycles before comparing energy

The Source Data sheets use different cycle indices. Sheet `Figure 7e` provides discharge capacity in B and E against the cycle numbers in A and D. In `Figure 7f`, 100 pairs of capacity and voltage columns per arm start at A and GT. A blank row in each pair separates charge from a new capacity origin at discharge. We retain all discharge points, including repeated capacity coordinates. In `Figure 7g` we take mean voltages from B and D and energies from G and I only where corresponding labels in A, C, F and H exist. The extra unlabeled values are excluded.

We integrated each discharge as a piecewise-linear voltage curve using the reported capacity coordinates. Equal successive capacities contribute zero work. The 200 branches have 2,586,756 points, with increments of 0 or 0.01 mAh/g. Mean voltage is work divided by the endpoint capacity. We read the capacity basis as NVP using the Figure 7 caption, active-material convention and Supplementary Table 14 conversions. One mWh/g equals one Wh/kg.

For each arm, compare every nonnegative integer shift retaining at least 90 profiles. Match profile endpoints to 7e by the smallest maximum absolute capacity difference. Independently match integrated means to 7g by the same criterion in volts. Write $f$ for the 7f index.

| Arm | 7e index | Capacity matches | Next-best maximum gap, mAh/g | 7g index | Matched means | Maximum gap, mV | Next-best maximum gap, mV |
|---|---:|---:|---:|---:|---:|---:|---:|
| Control | $f+5$ | 100/100 | 1.54 | $f+3$ | 98 | 0.322 | 6.085 |
| Oxalate | $f+3$ | 100/100 | 0.63 | $f$ | 100 | 0.209 | 1.928 |

[Alignment audit](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/materials/results/profiles_alignment.csv). Every matched endpoint capacity agrees at the exported precision. The offsets identify numerical correspondences without proving file chronology or individual cell identity. Using the 7e cycle number minus three as working index $k$, we select $k=4,\ldots,100$ to reproduce M08's 97-cycle spacing. This is 7e cycles 7-103, control 7f profiles 2-98 and treated profiles 4-100. The shift by three is an indexing convention based on the common early capacity transition and the first treated 7f trace. No exact precycle count is needed for the comparison.

### How much came from extra capacity?

For each $k$ the control delivered less charge per gram of NVP. Split the treated voltage integral at that control endpoint. Over the 97 cycles the total work increases from 16,288.74 to 25,291.34 Wh/kg NVP. The treated work up to the control endpoints is 18,111.92 Wh/kg. Consequently 1,823.18 Wh/kg of the gain lies on common capacity intervals and **7,179.42 Wh/kg (79.75%)** lies beyond them. This partitions observed work by delivered charge. It cannot assign that charge to particular sodium atoms or distinguish sodium inventory from changes in polarization and accessible capacity.

[Work integration](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/materials/results/profiles_work.csv). Using left or right samples throughout in place of trapezoids changes each cumulative work by less than 0.47 Wh/kg NVP. This is a quadrature check only.

### Which electrode mass?

Supplementary Table 14, printed p. 51, gives the following **cycle-test** masses. The separate rate-test columns and Table 15 pouch simulation are excluded.

| Arm | NVP, mg | HC, mg | Oxalate, mg | Overall positive, mg | Overall negative, mg |
|---|---:|---:|---:|---:|---:|
| Control | 59.49 | 31.94 | 0 | 72.72 | 33.62 |
| Oxalate | 61.43 | 32.30 | 6.83 | 75.09 | 34.00 |

Multiply work per kg NVP by NVP mass divided by each chosen total. For overall electrodes we take both tabulated totals directly, counting the additive once. Both positive electrodes imply about 81.8% NVP, even though only one includes oxalate. We avoid inferring the control's other constituents from the treated recipe. The charged and discharged cells need not retain the original additive mass.

| Reference mass | Control cumulative Wh/kg | Oxalate cumulative Wh/kg | Gain | Predicted range using four checkpoints |
|---|---:|---:|---:|---:|
| NVP | 16,288.74 | 25,291.34 | 55.27% | 54.37-56.48% |
| NVP + HC | 10,598.46 | 16,575.77 | 56.40% | 55.49-57.61% |
| NVP + HC + initial oxalate | 10,598.46 | 15,449.95 | 45.78% | 44.93-46.91% |
| Both overall electrodes | 9,112.44 | 14,241.88 | 56.29% | 55.39-57.51% |

[All denominators and sensitivities](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/materials/results/profiles_gains.csv). As a cross-check, the ratio of 7g energy to 7e capacity times 7g mean voltage, $E/(Q\bar V)$, lies within 0.0000012 of 0.65 for controls and 0.66 for treated cells. Table 14 instead gives 0.650662 and 0.655393 for NVP divided by combined active mass. With the apparent rounded factors removed, 7g and integrated energies agree within 0.019 Wh/kg NVP per matched discharge. Summing the original 7g energies gives a 57.66% gain. The `reported` method keeps those energies directly for the active basis and removes the inferred factors before converting to other denominators. We cannot determine why the factors differ.

## M10 · What the missing cycles reveal

Keep every discharge capacity $Q_k$ and only the energies at $k=4,20,50,100$. Compute $V_k=E_k/Q_k$ on the NVP basis. For missing $k$ between observed $a,b$, predict the interval

$$
Q_k\min(V_a,V_b) \le E_k \le Q_k\max(V_a,V_b).
$$

Sum these endpoints and the four measured energies per arm. Compare opposite cumulative endpoints to bound relative gain. The [withheld-cycle audit](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/materials/results/profiles_anchors.csv) records individual violations, even if they cancel or have little weight in the total. The [gain table](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/materials/results/profiles_gains.csv) gives the common fractional excursion needed to erase the worst-case cumulative advantage using the formula in [M08](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/sodium-throughput/README.md).

- **Integrated profiles** violate the bracket at control $k=5,19$ and treated $k=21$. Left and right quadrature give the same three failures. The largest relative excursion is 0.00766% with trapezoidal integration and 0.00767% with right endpoints.
- **Reported mean voltages** violate it at control $k=19$ and treated $k=21$. The control falls 0.34 mV below its next checkpoint. The treated cell rises 0.20 mV above its preceding checkpoint. Using 7g energies and 7e capacities also flags these two indices.
- **Cumulative work** falls inside the predicted ranges for both arms in all five calculations. Individual coverage and cumulative accuracy are different tests.

### Could finite display precision explain the failures?

We tested two separate hypothetical rounding models. Neither describes instrument accuracy. For 7g mean voltages, allow ±0.005 mV independently at every point. Each arm still has one unavoidable miss. For the profiles, allow ±0.005 mAh/g in capacity and ±0.00005 V in voltage. Hold the initial capacity at zero and require nondecreasing capacity within every discharge. Both arms then admit simultaneous choices with **no misses**.

For the latter calculation, mean voltage is a capacity-weighted average of successive voltage midpoints. Its minimum or maximum over voltage boxes takes all voltages to the same lower or upper side. For fixed voltages the numerator and denominator are linear in the capacity coordinates, with positive denominator. A ratio on any segment lies between its endpoint ratios, so an extreme is attained at a vertex. Adjacent distinct capacity levels have touching or disjoint boxes. Within a block of identical capacities a vertex has a lower prefix and upper suffix. We evaluate the cuts of each block, including the cases of all lower and all upper. Interior blocks affect only the numerator. We handle the last block separately because it changes the denominator as well. Connectedness gives the full interval between extrema.

Let each resulting interval be $[L_k,U_k]$. All anchor boxes are separated in decreasing order. A missing point between chosen anchor values $v_a>v_b$ fits exactly when $v_a\ge L_k$ and $v_b\le U_k$. Intersect these constraints at **each shared anchor**. The [rounding results](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/materials/results/profiles_rounding.csv) report the narrowest remaining width or negative shortfall. In both arms $k=20$ is limiting. Voltage-only shortfalls are 0.33 and 0.19 mV. Profile boxes leave 0.322 and 0.395 mV of minimum width.

**Sensitivity to cycle indexing.** We repeated the test at the original 7e labels 4, 20, 50 and 100 over 7e cycles 4-100, applying the inferred 7g offsets of -2 and -3. This [summary-only comparison](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/materials/results/profiles_index.csv) includes two early control cycles lacking corresponding 7f traces. The control average voltages miss the bracket at cycles 17, 19, 21 and 49 and the treated averages at 5 and 99. All six misses survive the average-voltage rounding allowance. Both cumulative 7g totals remain inside their ranges. Their ratio gives a 58.25% gain compared with 57.66% using the primary window on the same published basis. Timing affects the individual failures more than the aggregate conclusion here.

**Decision.** Retain the sparse calculation as a sensitivity analysis. Exact pointwise bracketing is too strong for the reported values. The small deviations seen here do not establish a universal allowance for Wu's cells or any other chemistry. Obtain independent cells with synchronized unrounded discharge records, explicit mass ledgers and replicate identifiers before estimating transfer error. Test the same four indices on those histories. A change of rate, temperature or protocol inside an interval requires separate evaluation.

## Reproduction and reuse

The source article is credited to Qin et al. under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). The repository includes our analysis and aggregate calculations only. No source workbook, figures, individual traces or adapted source files are distributed. Consult the publisher's terms for reuse.

Python 3.10+ and the standard library suffice. The first command works offline. The workbook is 135,929,374 bytes. The script pins its SHA-256 to {\footnotesize\texttt{c508eb4ecb3bfb0666223d036f25d073aceab8c18e5321cd4c232ee063a6324d}} and compares all six CSVs byte for byte. Add `--write` to regenerate them.

~~~sh
python3 -B projects/materials/tests/test_sodium_profiles.py
host=https://pmc-oa-opendata.s3.amazonaws.com
curl -fL $host/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx -o /tmp/qin.xlsx
python3 -B projects/materials/scripts/sodium_profiles.py --source /tmp/qin.xlsx
~~~


\clearpage

# Can changes in stored energy explain a reversal between repeats?

**S10-11 · 28 December 2026 · Exploratory secondary analysis**

[Plan and follow-up](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/storage-inventory/PLAN.md) · [Equal-output budgets](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/results/inventory_budgets.csv) · [Raw checks](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/results/inventory_boundaries.csv) · [Measured comparisons](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/results/inventory_contrasts.csv) · [Calculation](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/scripts/inventory.py)

At the [S09](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/output-match/README.md) example of 3.365 Wh delivered per CY cell at 25 °C, the first charge-discharge pair favored constant current (CC) and the second favored constant power (CP). Allowing **2.618 mWh per pair per cell** in either direction for stored energy is enough to lose that guaranteed reversal. This is about 0.078% of the delivered energy. A larger allowance of **5.355 mWh** can make the two pooled mode differences identical.

We also checked the measured sequence, where stored charge links consecutive pairs. A simple energy credit per net Ah can erase the average repeat change separately at each temperature. Constraining that credit using rest voltages can even reverse the estimated change. How accurately the readings track marginal stored energy, and how meter errors co-vary, matter enough to prevent a conclusion about an intrinsic mode advantage.

## Evidence and scope

Rehm, Fischer, Rubio-Gomez, Schütte, Sauer and Jossen published the [data](https://doi.org/10.14459/2024mp1762675) and [comparison](https://doi.org/10.1016/j.jpowsour.2025.236290). Derived data use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We filtered the [25 °C](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/results/cycles.csv) and [10 °C](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/results/cold_cycles.csv) extracts, checked raw counters, recovered rest boundaries and calculated alternative energy balances. The authors have not endorsed this analysis. Earlier work examined [CP charge trimming](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/COLD.md) and [energy decomposition](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/ENERGY.md). Here we allow signed changes in both modes and account for shared endpoints.

We use the same four high-power sodium-ion CY identifiers MJBRe012, MJBRe036, PJ001 and PJ003 at each chamber setting. CC and CP describe both halves of each pair. Rates of 0.1, 0.2, 1/3, 0.5 and 2/3 per hour scale nominal Ah for CC and nominal Wh for CP. Observations within cells are dependent. We knew the S09 pattern before S10. The rest-voltage constraints and cross-setting stress tests followed inspection of the first results.

## S10 · Equal delivered energy

At the selected 25 °C output, take the attainable input Wh interval per cell, repeat and mode from [S09's inverse bounds](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/manuscripts/output-match/README.md#inverting-the-shape-bounds). As discharge duration increases, input and output are nondecreasing, positive loss and mean discharge power are nonincreasing, output is concave and loss convex. Independent admissible curves may use different durations and settings.

Write $C_-,C_+$ and $P_-,P_+$ for the mean input extremes of CC and CP. Let each input have a residual multiplicative error within $1\pm s$ **after** the shape fit. Define adjusted input as that scaled value minus the signed change in stored energy from pair start to end. With no inventory correction, the CC minus CP input difference lies in

$$
[L,H]=[(1-s)C_--(1+s)P_+,\ (1+s)C_+-(1-s)P_-].
$$

Positive means CP needs less input. Independent stored energy changes bounded in magnitude by $B$ expand this interval by $2B$ at each end. Hence the first budget allowing a tie or loss of either strict sign, and the first allowing equal mode differences on repeats 1 and 2, are

$$
B_{\rm erase}=\tfrac12\max(0,\min(-H_1,L_2)),\quad
B_{\rm equal}=\tfrac14\max(0,L_2-H_1,L_1-H_2).
$$

Both are attainable because the input intervals and inventory corrections can be chosen independently. A differential correction identical on both repeats cannot change the swing.

| Input scale allowance | First, mWh | Second, mWh | Second minus first, mWh | Erase / equalize, mWh |
|---|---:|---:|---:|---:|
| 0 | [-34.645, -16.183] | [5.236, 25.262] | [21.418, 59.907] | 2.618 / 5.355 |
| ±0.1% | [-41.682, -9.146] | [-1.758, 32.258] | [7.387, 73.940] | 0 / 1.847 |

These are pooled means per cell. With no scale error the separate cells require 1.593-3.329 mWh to erase and 2.112-8.273 mWh to equalize. The budgets are break-even values. The interpolated pairs need not form one physically contiguous history.

\newpage

## S11 · Can one stored-energy function fit the recorded sequence?

Now use actual nominal settings, allowing different delivered Wh and durations. This tests a related question and cannot correct S10 directly. [Raw replay](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/scripts/inventory_extract.py) verifies eight source hashes and 160 full pairs against the extracts. Each block runs CC1, CC2, CP1, CP2 with no intervening pause. The first two rates use lines 34/35 and 38/39, the rest 53/54 and 57/58. We checked six two-hour zero-current pauses per record at block boundaries. End voltages increase across pauses in each record. They span 1.674-2.080 V overall. A pause does not ensure equilibrium.

Each block's cumulative counter changes agree with summed signed step counters to the displayed ten decimal places. Right-endpoint integration of logged current and power instead differs by up to 2.339 mAh and 4.638 mWh per block. These are parsing and quadrature checks, without an independent calibration reference.

For each repeat $j$, use pooled sums of input and output Wh. Define

$$
G_j=I_{CC,j}/O_{CC,j}-I_{CP,j}/O_{CP,j},\qquad \Delta=G_2-G_1.
$$

Positive $G$ favors CP. Report values multiplied by 1,000 in Wh per delivered kWh. Let $x$ accumulate signed input minus output Ah from an arbitrary origin, assuming no parasitic or idle charge loss. For each cell separately subtract $U(x_{end})-U(x_{start})$ from each input. An unknown initial energy constant cancels. Assume slopes between 1.5 and 3.8 Wh/Ah, a scenario motivated by the file's nominal voltage limits. Neither this range nor path independence is guaranteed by the measurements. Adjusted input remains above output throughout the inventory scenarios before additional energy-scale stresses.

The correction to $\Delta$ sums each cell's increments of $U$ with chronological weights

$$
w=(1/O_{CC,1},-1/O_{CC,2},-1/O_{CP,1},1/O_{CP,2}).
$$

For one setting optimize that contrast alone. The sweep uses one function per cell across all 20 pairs and concatenates the five weight vectors divided by five. A zero sweep means the average change can vanish. Individual changes may remain.

### Sharp bounds

* A common linear $U(x)=Vx$ cancels the change at $V=-\Delta/\sum w_i\Delta x_i$, summing over cells and pairs when the denominator is nonzero.
* Sort all visited charge levels and any rest anchors. Each segment contributes its slope times its length times the signed sum of weights traversing it, reversing the sign for backwards travel. With bounded slopes alone each segment can take either extreme independently.
* For convex $U$ the segment slopes are nondecreasing. Optionally require some subgradient at rest coordinate $z$ to lie within $V_z\pm b$ of its measured voltage. On segment $[l,r]$ impose lower bound $L=\max(1.5,\max_{z\le l}(V_z-b))$ and upper bound $H=\min(3.8,\min_{z\ge r}(V_z+b))$, ignoring empty sets. These are necessary by convexity and sufficient by piecewise linear interpolation. At each anchor the interval between left and right slopes intersects the allowed band. At outer endpoints extend with slopes 1.5 and 3.8.

For exact convex extrema, represent each slope as 1.5 plus the integral of its exceedance indicator over levels $y$ from 1.5 to 3.8. Above each level the selected segments form a suffix, skipping between $\#\{H\le y\}$ and $\#\{L\le y\}$ segments. Integrate the least or greatest eligible suffix coefficient sum over each strip between bounds. Both cut limits move right as $y$ increases, so the leftmost minimizers and rightmost maximizers move weakly right as well. The suffixes nest, attaining the bounds. Interpolating extremizers fills the interval. An independent dynamic program checks the ordered slope vertices.

\newpage

### Measured contrasts and proxy sensitivity

| Chamber | First $G$ | Second $G$ | Change | Linear break-even V | Convex change | With ±50 mV anchors | Smallest band allowing zero |
|---|---:|---:|---:|---:|---:|---:|---:|
| 25 °C | -12.549 | -0.041 | 12.508 | 1.74789 | [-16.147, 1.901] | [-1.581, -0.368] | 100.703-100.704 mV |
| 10 °C | -16.054 | 0.216 | 16.270 | 1.91968 | [-18.198, 3.675] | [-1.433, 0.063] | 42.659-42.660 mV |

Across ten separate pooled setting comparisons, zero change is possible in eight with a common linear value per comparison, all ten with unrestricted bounded slopes and nine with convexity. Adding rest bands of 0, 25, 50 and 100 mV to convexity allows zero in 2, 2, 3 and 8 comparisons respectively. At 25 °C every setting has a negative corrected change under ±50 mV. These counts use step counters. The sweep thresholds use monotone feasibility bisection to 1 µV numerical resolution.

**Fragility checks.** Right-endpoint integration moves the 25 °C sweep threshold to 96.583-96.584 mV and changes the uncorrected second $G$ to +0.381. At ±100 mV even the exclusion of zero changes with integration convention. Scaling input and output Ah in opposite directions by ±0.01% with Wh fixed moves that threshold to about 101.70 or 99.54 mV.

At ±50 mV, independent input Wh scale changes of only ±0.008781% permit zero for the 25 °C sweep. A common input gain requires about 2.946%. Holding outputs, Ah and anchors fixed, divide the corrected interval's distance from zero by the mean across settings of the sum of the four raw $I/O$ ratios for independent errors, or by the absolute raw sweep change for a common error. This sensitivity describes error correlation under a hypothetical input-only perturbation.

The one unanchored convex exclusion at 10 °C and 0.1 per hour has upper endpoint -0.159 Wh/kWh. Allowing independent net charge discrepancies up to $d=0.1$ mAh per pair gives a conservative outer upper bound of +0.708. A common displacement of both endpoints by at most $id$ after $i$ preceding pairs changes an increment by at most $(3.8-1.5)id$, and its own net error adds at most $3.8d$. Sum these limits times absolute weights over pairs and cells. The outer bound alone leaves feasibility unresolved.

A further constructive check settles this particular case. Hold Wh fixed and add net Ah errors of $(+d,-d,-d,+d)$ in chronological order on each cell. The initial and final charge levels stay fixed. Recomputing the unanchored convex interval yields a negative lower endpoint and upper endpoint **+0.08899 Wh/kWh**. Thus zero is attainable under that stress. The [independent vertex check](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/scripts/test_inventory.py) verifies the witness. It does not estimate the actual instrument errors.

## Decision and replay

Do not attribute the reversal to a control-mode benefit. Charge balance can account for much of the repeat change under simple assumptions. Hysteresis, varying temperature, relaxation, side reactions and systematic metering differences could violate those assumptions. The decisive independent evidence would be recoverable energy at pair boundaries, charge and energy calibration with correlated errors characterized, and comparisons with counterbalanced order, matched output and recorded duration. We cannot separate charge from discharge effects or extrapolate to packs or other cells.

From repository root, Python 3.11+ standard library only. The first two commands verify saved results and run seven tests offline. The optional third checks raw data under the [source directory layout](https://github.com/JaredVogler2/Battery_Agent/blob/4da663208a5fafcfb01c0b65be00cdc79c0975ff/projects/stationary/REPRODUCE.md). Add `--write` to the corresponding calculation or extraction command to regenerate its tables. Bounds use exact fractions of exported decimals and outward rounding. Raw integration uses floating point. Display precision describes the computation only.

~~~sh
python3 -B projects/stationary/scripts/inventory.py
python3 -B projects/stationary/scripts/test_inventory.py
python3 -B projects/stationary/scripts/inventory_extract.py /tmp/bat
~~~
