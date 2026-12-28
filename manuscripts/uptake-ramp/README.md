# How many readings distinguish spherical diffusion after a gradual start?

**C50–C53 · Methods working paper · 28 December 2026**

[Earlier step result](../uptake-onset/) · [Plan](../../projects/charging/RAMP_PLAN.md) · [Rational certificates](../../projects/charging/scripts/uptake_ramp.py) · [Rounding analysis](../../projects/charging/scripts/ramp_rounding.py)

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

[Schumacher et al. (1999)](https://scispace.com/papers/determination-of-diffusion-coefficients-from-sorption-1mm3e7bv8p?utm_source=chatgpt&utm_medium=tool) discuss finite gas expansion in sorption measurements. [Chung et al. (2011)](https://scispace.com/papers/implementing-realistic-geometry-and-measured-diffusion-2y9kzkvgoi?utm_source=chatgpt&utm_medium=tool) use particle measurements and realistic geometry. [Levi et al. (2005)](https://scispace.com/papers/the-effect-of-slow-interfacial-kinetics-on-the-5ahhtiub4c?utm_source=chatgpt&utm_medium=tool) address slow interface kinetics. [Richter et al. (2026)](https://scispace.com/papers/extending-the-portfolio-of-combinatorial-electrochemistry-ywx3mmtz08te?utm_source=chatgpt&utm_medium=tool) discuss parallel intermittent titration measurements. Those indexed abstracts and the [earlier design literature](../uptake-onset/) motivate this analysis. No comprehensive priority assessment has been made. An applied potential ramp need not produce a known surface concentration ramp. A practical test would need a boundary model, calibration and integrated-uptake error bounds.

## 2. C50. Why overlapping windows still permit a certificate

Consider two homogeneous fits, numbered 0 and 1. Their unaveraged derivatives are $f_i(t)=g_i r_i F'(r_i(t+b_i))$. The [shifted ratio lemma](../uptake-onset/) proves that $q=f_1/f_0$ is monotone, constant, or has one strict peak or valley, with nonzero derivative on each side in the latter cases. A valley is excluded if $b_0=0$.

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

Use the optimum at $h=w=0$ from [C45](../uptake-horizon/) and [C46](../uptake-delay/). Write its contacts as $0,x_0,y_0,T$, parameters as $o_0,g_0,r_0$ and tolerance as $\epsilon_{00}$. Set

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


## 4. C51–C52. Finite comparisons

Normalize $T=1$. The synthetic reference assigns equal weight to $\tau=0.5,1.5$. We follow the [recorded plan](../../projects/charging/RAMP_PLAN.md) for two histograms measured by [Li et al. (2025)](https://doi.org/10.1038/s41467-025-65068-5). [Supplementary Fig. 17](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM1_ESM.pdf) identifies A as isotropic NMC811, B as anisotropic core–shell. Use each volume percentage from the same named workbook sheet normalized by its column sum (100.00%, 100.01%). Put $\tau=(d/10)^2$ with diameter $d$ in micrometres, assuming the same constant diffusivity. This uses the radius of a 10 µm sphere as reference length. Size bin locations, morphology, active volume, boundary conditions and actual diffusion rates remain uncertain.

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

[All 11 synthetic cases](../../projects/charging/results/uptake_ramp.csv) and [all four powder cases](../../projects/charging/results/ramp_powder.csv) include both sides of each bound, each interval of width at most $1.1\times10^{-9}$. For example, with $h=.001$ and $w=.00001$, 0.5% error per reading admits discrimination in the synthetic case with five readings, and no four readings can guarantee it. The relative tolerance gain is about 2.75%. In the nominal powder models at the same settings the gains are about 0.21% and 0.25%.

**Primary negative finding.** At $h=.0002$, $w=.00001$ both powders fall below the planned $10^{-6}$ relevance threshold for the gain. The synthetic strict advantage does not carry over at that resolution. Overlapping bounds neither prove exact equality nor establish a unique critical width. At $h=.0002$ the synthetic near-optimal four-time witness starts slightly after zero at $w=.02$ and at zero at $w=.025$. These finite observations are separate from the small-$h$ theorem.

### How the certificates work

[Trial parameters](../../projects/charging/scripts/ramp_trials.json) use exact decimals. The first line for a design gives $p,x,y,o,g,r,b$ at $s=h$. Four times are $p,x,y,1$, five prepend zero. To find proposals we numerically equated alternating levels at those times, setting derivative zeros at interior contacts. We first used $b=0$ and then allowed $b>0$ when the first fit exceeded the positive level at zero. A boundary first contact fixes $p=0$ in place of a derivative equation. Floating-point convergence is unnecessary for verification.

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

For earlier ages use the same two slope vectors as in section 4. The hinge now moves with the corrected initial age. Enclose every pre-hinge and post-hinge parameter range separately. Compute mixture slope bounds by the same linear optimization at the age endpoints. The [checker](../../projects/charging/scripts/ramp_rounding.py) verifies the signed derivatives over both rectangles and exports the [rounding bounds](../../projects/charging/results/ramp_rounding.csv).

## 6. Verification, limits and decision

The primitive is $A(t)=t-1/15+(6/\pi^4)\sum_{n\ge1}\exp(-n^2\pi^2 t)/n^4$. Compute $G$ by differencing $A$ and dividing by $wr$. At $t\le1/64$ integrate the Poisson expansion used in C47. Bound the square-root terms of $F$ and $A$ above by multiplying by $1+2^{-89}$, since $\sum_{n\ge1}\exp(-n^2/t)<2^{-90}$. Otherwise use directed repeated squaring, bounding both series tails after mode $n$ by its exponential since $\sum_{j>n}j^{-2}\le1/n$. The checker uses rational parameters and interval arithmetic. Independent decimal sums, perturbed certificates and an exhaustive small rounding example test the implementation.

Use the original [Li et al. source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) with openpyxl. [C38](../channel-order/) documents its provenance. The reader verifies its SHA-256. We include only our model results under the source restrictions discussed there. From the repository root set WORKBOOK to its path.

~~~sh
python3 projects/charging/tests/test_uptake_ramp.py
cd projects/charging/scripts
python3 uptake_ramp.py --check
python3 uptake_ramp.py --workbook "$WORKBOOK" --check
python3 ramp_rounding.py "$WORKBOOK" --check
~~~

**Decision.** Retain this as a mathematical methods paper for independent review. A known ramp removes one idealization, and the primary powder comparison shows why the synthetic example cannot simply be transferred. The small remaining margins make uncertain size locations, nonspherical particles, kinetics and unknown boundary shape immediate concerns. Next test uncertainty in the ramp itself and allow material to move within size channels. A physical validation needs independent timing, measured surface response and errors on cumulative uptake. These calculations alone establish no faster charging, improved material or measured cell advantage.
