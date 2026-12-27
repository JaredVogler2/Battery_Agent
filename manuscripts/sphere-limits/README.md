# The energy cost of approaching a surface concentration limit in a spherical particle

**Working paper · 27 December 2026 · C25–C27**  
[Calculation plan](../../projects/charging/SPHERE_PLAN.md) · [Reproduction](../../tools/README.md#finite-particles-and-storage-measurements) · [Numerical results](../../projects/charging/results/sphere_summary.csv) · [Integer verification](../../projects/charging/scripts/sphere_proof.cjs)

## Abstract

A finite particle fills as it accepts charge. This changes the smallest possible peak **total surface concentration rise** relative to constant current. For a uniform sphere with constant diffusivity we obtain the exact peak infimum, a scalar feasibility test for any finite current ceiling and the leading cost of approaching that infimum. At fixed diffusion time, minimum integrated squared current diverges logarithmically as the permitted peak approaches its lower limit. For a continuous resistance law shared with the reference, the leading Joule coefficient depends on the initial resistance divided by its charge average.

At dimensionless diffusion time 0.1, lowering the peak by 20% is mathematically possible. It requires a peak-to-mean current ratio above 33. Even without a current ceiling, the infimum of the squared-current cost is between 3.539 and 4 times the constant-current value. With resistance varying by a factor no larger than 1.2, the Joule ratio must exceed 3.115. At diffusion times of 0.1005 or more, the 20% target is impossible. These are model constraints. They provide no evidence of a safe operating rate or a measured cell improvement.

![Peak reduction at nine diffusion times for unrestricted current, a finite current ceiling and the published grid](../../projects/charging/results/sphere.svg)

**Figure 1.** The vertical axis reports $100(1-M)$, with larger values indicating greater peak reduction. The upper series is a supremum. Lines connect nine scenarios for readability. The [source table](../../projects/charging/results/sphere_limits.csv) distinguishes attained minima from unbounded-current limits.

## 1. Geometry, reference and inverse response

Use the radial diffusion equation and [surface transfer function from C07](../../projects/charging/PARTICLES.md). Let $a$ be radius, $D$ diffusivity, $T$ duration and $\theta=DT/a^2>0$. Normalize time to $t\in[0,1]$ and inward surface flux by its positive mean. The resulting current $q\ge0$ satisfies $\int_0^1q=1$. Set $Q(t)=\int_0^t q$, $H=\int_0^1q^2$. With uniform initial concentration and spatially uniform imposed flux, normalize concentration rise by mean flux times $a/D$. Write

$$
C=G*q,\qquad
G(t)=3\theta+2\theta\sum_{n\ge1} e^{-\lambda_n^2\theta t},\qquad
\tan\lambda_n=\lambda_n,\quad n\pi<\lambda_n<(n+1/2)\pi .
$$

The star denotes causal convolution. The constant-current response is

$$
S(t)=\int_0^t G(u)\,du
=3\theta t+\frac15-2\sum_{n\ge1}\frac{e^{-\lambda_n^2\theta t}}{\lambda_n^2}.
$$

The constant $1/5$ follows by expanding the transfer function at zero. The changing mean contributes $3\theta Q(t)$ to $C(t)$. Subtracting it would pose a different constraint. Let $M=\operatorname{ess\,sup}C/S(1)$. A relative cap $m$ means $C\le P=mS(1)$ almost everywhere.

**Inverse identity.** Put $A=1/\sqrt{\pi\theta}$ and

$$
W(t)=2\sum_{n\ge1}e^{-n^2\pi^2\theta t},\qquad
B(t)=\int_0^t W(u)\,du
=\frac{1}{3\theta}-\frac{2}{\theta}\sum_{n\ge1}
\frac{e^{-n^2\pi^2\theta t}}{n^2\pi^2}.
$$

In Laplace variable $p$ with $z=\sqrt{p/\theta}$, the radial solution gives $\widehat G=1/(z\coth z-1)$. The partial fraction expansion of $\coth$ gives $\widehat W=(z\coth z-1)/p$. Thus $W*G=1$ and $W*C=Q$. Nonnegativity allows interchange of the integrals, including at the terminal time.

Integral comparison bounds $W(t)\le A/\sqrt t$. Poisson summation for the Gaussian gives

$$
W(t)=\frac{A}{\sqrt t}\left(1+2\sum_{n\ge1}e^{-n^2/(\theta t)}\right)-1 .
$$

In particular $W(t)\ge A/\sqrt t-1$. Bounding the roots between $n\pi$ and $(n+1/2)\pi$ and comparing decreasing Gaussian sums to integrals gives

$$
\frac{\theta A}{\sqrt t}\le G(t)\le 3\theta+\frac{\theta A}{\sqrt t}.
$$

For the lower estimate the missing integration range from zero to $3/2$ has length $3/2$ and integrand at most one. These bounds also explain the integrable initial singularities.

## 2. C25 · Exact unrestricted peak infimum

At the terminal time,

$$
1=\int_0^1 W(1-t) C(t)\,dt\le P B(1),\qquad
M_*=\frac1{S(1)B(1)}.
$$

Equality forces constant surface rise almost everywhere, hence $q=W/B(1)$ by the inverse identity. This flux is integrable but has infinite $H$. Bounded truncations of $W$ normalized to unit charge have peak at most $1/[S(1)\int_0^1\min(W,n)]$ for truncation level $n$, by positivity and $G*W=1$. Thus $M_*$ is the sharp infimum even for finite $H$, and finite $H$ requires $M>M_*$.

The small-$\theta$ estimates above give $S(1)\sim2\sqrt{\theta/\pi}$ and $B(1)\sim2/\sqrt{\pi\theta}$, recovering [the planar limit](../charge-transport/) $\pi/4$. At large $\theta$, $S(1)\sim3\theta$ and $B(1)\sim1/(3\theta)$, so $M_*\to1$.

**Uniform exclusions.** A reduction of 20% is impossible for every $\theta\ge0.1005$, and a reduction of 10% is impossible for every $\theta\ge0.58931$. To check these statements without assuming monotonicity of the product, observe that $S(1)$ increases with $\theta$ and $B(1)$ decreases, directly from their series or integral definitions. On $[l,u]$, upper-bound their product by $S_u(1)B_l(1)$, where subscripts indicate the parameter. The [integer checks](../../projects/charging/results/sphere_proofs.csv) cover 838 and 795 consecutive intervals up to 0.267 and 0.6, respectively. Beyond these endpoints use $M_*>3\theta/(3\theta+1/5)$. These are sufficient cutoffs, without a claim about all smaller values.

## 3. C26 · Exact feasibility at bounded current

Let $1\le L<\infty$ cap the normalized current. Define $V(t)=\min\{LS(t),P\}$. Then the greatest deliverable normalized charge is

$$
\mathcal Q(L,P)=\int_0^1 W(1-t)V(t)\,dt .
$$

Indeed every admissible response satisfies $C\le V$. Conversely $0\le V'\le LG$ almost everywhere, $V(0)=0$, and $V$ is absolutely continuous. Therefore $q_V=W*V'$ is nonnegative, bounded by $L$ and satisfies $G*q_V=V$. This proves attainability. Scaling down if needed shows that unit charge is feasible exactly when $\mathcal Q\ge1$. For $L=1$ only constant current works. For $L>1$ the minimum peak follows from the unique crossing in $0<P<LS(1)$, since the integral increases strictly there.

| $\theta$ | Peak infimum without ceiling | Minimum at $L=5/3$ | Best peak on grid | Of 224 meeting 10% |
|---:|---:|---:|---:|---:|
| 0.0001 | 0.78541 | 0.81991 | 0.85546 | 31 |
| 0.001 | 0.78550 | 0.82027 | 0.85750 | 32 |
| 0.01 | 0.78646 | 0.82196 | 0.85223 | 36 |
| 0.03 | 0.78892 | 0.82483 | 0.86386 | 35 |
| 0.1 | 0.79992 | 0.83454 | 0.87378 | 19 |
| 0.3 | 0.84495 | 0.86638 | 0.91987 | 0 |
| 1 | 0.93753 | 0.93847 | 0.97116 | 0 |
| 3 | 0.97826 | 0.97826 | 0.97826 | 0 |
| 10 | 0.99338 | 0.99338 | 0.99338 | 0 |

Numbers are approximate. No [grid member](../../projects/charging/results/sphere_grid.csv) reached 20% in any scenario. At $\theta=0.3$ the ceiling alone permits 10%, yet the four-step family misses it. At $\theta=0.1$ the unrestricted 20% target disappears even at $L=10$. The [published grid](https://github.com/petermattia/battery-parameter-spaces/blob/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/policies_all.csv) has ceiling $8/4.8=5/3$. The dimensionless times are scenarios, with no parameter assignment to those experimental cells.

**Why grid peaks occur at step ends.** If a positive global maximum $C_0$ occurred inside a step at $\tau$, write $Q(t)=C_0B(t)-(W*(C_0-C))(t)$. The first term has strictly negative second derivative there. For the convolution's centered second difference with spacing $h$, the contribution before $\tau-h$ is nonnegative by convexity of $W$. The only negative contribution left is bounded in magnitude by $2\int_{\tau-h}^\tau W(\tau-s)(C_0-C(s))\,ds=O(h^{5/2})$, since $C$ is smooth inside a step and $C'(\tau)=0$. The resulting strictly negative second difference of $Q$ contradicts affine cumulative charge on the step. This extends the [planar argument](../charge-transport/).

## 4. C27 · Cost of approaching the infimum

Fix $\theta>0$ and let $\delta=PB(1)-1=m/M_*-1>0$. Without a fixed current ceiling, define $H_{\min}$ as the infimum of $H$ for the given cap and unit charge. We obtain

$$
\boxed{H_{\min}=\frac{A^2}{B(1)^2}\log(1/\delta)+O_\theta(1)}
\qquad(\delta\downarrow0).
$$

### Lower bound and a finite-slack test

Let $E=P-C\ge0$. Then $PB-Q=W*E$ and $\int E\le\delta/W(1)$ by terminal charge balance. Use $\phi(t)=1/\sqrt{t+h}$, $h>0$. Integration by parts gives

$$
\int_0^1 q\phi=P\int_0^1 W\phi-\delta\phi(1)-\int_0^1|\phi'|(W*E)
\ \ge\ P\int_0^1 W\phi-\frac{\delta}{\sqrt{1+h}}-\frac{\delta A}{hW(1)} .
$$

For the last term, interchange the integrals and use
$\frac12\int_0^\infty v^{-1/2}(v+s+h)^{-3/2}\,dv=1/(s+h)$.
Put $b=\min(1,A^2)$ and bound $W$ below by $(A/\sqrt t-1)_+$. The resulting lower bound on $\int q\phi$ is

$$
K=P\left[2A\operatorname{asinh}\sqrt{b/h}-2(\sqrt{b+h}-\sqrt h)\right]
 -\frac{\delta}{\sqrt{1+h}}-\frac{\delta A}{hW(1)} .
$$

With $\mu=2(\sqrt{1+h}-\sqrt h)$, center both $q$ and $\phi$ before applying Cauchy–Schwarz. This gives a test valid for every positive $h$,

$$
H\ge1+\frac{(K-\mu)_+^2}{\log(1+1/h)-\mu^2}.
$$

Taking $h=\delta$ gives $K=PA\log(1/\delta)+O_\theta(1)$ and the required lower asymptote. The [finite comparisons](../../projects/charging/results/sphere_losses.csv) try $h=10^{j/20}$ for integer $-220\le j\le20$. For 10% reductions the test gives only $H\ge1$ wherever feasible in the selected scenarios. Its failure to strengthen that bound leaves the cost open. Empty cost fields denote excluded targets. The resistance comparison uses [C23](../resistance-bound/) where monotone, with $J\ge H/1.2$ as a fallback. The asymptote alone cannot bound the cost at a specified positive slack.

### Matching upper asymptote

As an analytical comparison use the continuous surface function $C_\epsilon(t)=P\min(t/\epsilon,1)$. The drop in delivered charge relative to constant surface value $P$ is

$$
P\int_0^\epsilon W(1-t)(1-t/\epsilon)\,dt
=\tfrac12 PW(1)\epsilon+O_\theta(\epsilon^2).
$$

It increases continuously from zero, so for small $\delta$ choose the drop equal to $\delta$, giving $\epsilon\sim2\delta B(1)/W(1)$. The inverse current $W*C_\epsilon'$ is nonnegative and bounded by $2PA/\sqrt\epsilon$. For $t\ge2\epsilon$ it is bounded by $PA/\sqrt{t-\epsilon}$. Integrating the squared bounds yields $H\le P^2 A^2[\log(1/\epsilon)+8]$, which proves the upper asymptote.

### Resistance that depends on delivered charge

Let $R$ be fixed, continuous and positive on $[0,1]$, shared by test and reference, with $\bar R=\int_0^1R(z)\,dz$. As in [C23](../resistance-bound/), the Joule ratio is $J=\int R(Q)q^2/\bar R$. Then

$$
\lim_{\delta\downarrow0}\frac{\inf J}{\log(1/\delta)}
=\frac{A^2}{B(1)^2}\frac{R(0)}{\bar R}.
$$

For each fixed $s>0$, the contribution of $[s,1]$ to $\int q\phi$ is at most $1/\sqrt{s}$. Cauchy–Schwarz on $[0,s]$ therefore forces the full leading squared-current cost there. Since $Q(t)\le PB(t)$, the resistance is uniformly close to $R(0)$ on this interval as $s\downarrow0$. The upper comparison has bounded cost on $[s,1]$ for fixed $s$. First take the slack to zero, then take $s$ to zero. Continuity gives this ratio limit without an asserted bounded remainder for $J$.

## 5. A certified near-limit case

Set $\theta=0.1$ and $m=0.8$. Then $0<\delta<0.0001055$. The 20% target is just attainable in the mathematical sense, with a much larger cost than the planar result. The following are separate optimizations. The current ceiling and loss bounds need not be attained together.

**Minimum current ceiling lies between 33 and 35.** The deficit from the maximum surface cap is at least the integral of $W(1-t)(P-LS(t))_+$. At $L=33$ integrate only up to $b=0.032^2$. Using the upper bound on $G$ gives a deficit of at least

$$
W(1)\left[Pb-33\left(\tfrac32\theta b^2+\tfrac43\theta A b^{3/2}\right)\right]>\delta .
$$

At $L=35$, $LS(t)\ge70\theta A\sqrt t$ reaches $P$ by $b=0.001$. The total deficit of the attainable envelope is at most $W(1-b)Pb/3<\delta$. The assertion follows by continuity. These dimensionless ratios highlight the impracticality of the target.

**Squared-current infimum lies between 3.539 and 4.** The finite test at $h=0.001$ certifies the lower bound. For the upper comparison use $\epsilon=0.00067$. The ramp deficit is at most $P W(0.999)\epsilon/2<\delta$, so scaling down to unit charge is allowed. Poisson summation gives $W(t)\le A/\sqrt t-c$ with $c=0.999$ on $(0,1]$, since the positive correction is at most $2Ae^{-10}/(1-e^{-10})$. Put $f(t)=2(\sqrt t-\sqrt{(t-\epsilon)_+})/\epsilon$. The comparison current is bounded above by $P(Af-c)$. Direct integration with $t=\epsilon\cosh^2 u$ above $\epsilon$ gives

$$
\int f^2=\tfrac32+2U+\tfrac12e^{-4U}
\le\tfrac32+\log(4/\epsilon)+\tfrac12\epsilon^2,\qquad
U=\operatorname{arcosh}(1/\sqrt\epsilon).
$$

Also $\int f\ge2\sqrt{1-\epsilon}$ by averaging the translated inverse square root. Substitution gives $P^2\int(Af-c)^2<4$. For resistance ratio at most 1.2 the high-$H$ branch of C23 gives $J\ge1+(H-1)/1.2>3.115$.

## 6. Verification and limits

The [integer verifier](../../projects/charging/scripts/sphere_proof.cjs) brackets the first four roots in intervals of width $10^{-9}$ using signs of $\sin x-x\cos x$ with Taylor remainder bounds. It uses consecutive decimal bounds on $\pi$ at scale $10^{24}$. For $N=2^{40}$, bracket $e^{-x}$ by $(1-x/N)^N$ and $(1+x/N)^{-N}$ for $0\le x<N$. Round outward at every squaring. Dropping the remaining subtractions in $S,B$ gives upper bounds. For lower bounds multiply their full coefficient sums by $e^{-25\pi^2\theta}$ to bound the omitted tails at time one. At 0.999 the omitted $W$ terms have consecutive ratios below one half. The checks include the finite test's logarithm and inverse hyperbolic sine bounds via exponentials.

The [scenario script](../../projects/charging/scripts/sphere.cjs) uses floating point. Terms with $n^2\pi^2\theta t\ge48$ are discarded. For the step and integrated inverse the tail is bounded by $e^{-48}$ times the total coefficient sum. For $W$ one can divide the first omitted term by one minus the ratio to the next. Fourth rates follow the [fixed-time grid reconstruction](../charge-transport/). The planar column agrees with C05 to ten decimal places.

To integrate $WV$ with reversed weight $W(1-t)$, split time into 4,096 bins. On a bin of width $d$ with weight mass $w$, concavity of $V$ and increasing weight give a lower bound $w(V_l+V_r)/2$. The upper bound is the smaller of $wV_r$ and $wV_{\rm mid}+d\,\Delta V\,\Delta W/4$. This uses the midpoint concavity bound on the ordinary average and the range bound on covariance, which follows from Cauchy–Schwarz and variance at most one quarter the squared range. On the terminal bin use the first upper bound if the weight is singular. Repeat with 1,024 bins, check nesting, confirm unit-current charge lies within the brackets and use 36 bisections. The reported numerical brackets address integration error, with floating-point and output rounding separate.

**Independent spatial check.** A [second solver](../../projects/charging/scripts/sphere_pde.cjs) uses neither convolution nor eigenvalues. Divide the unit sphere into $N$ equal-width shells, integrate the radial diffusion equation over each using volume weights $(r_+^3-r_-^3)/3$, and advance by backward Euler for $N^2/4$ steps. At the center the area vanishes. Impose either unit outer flux and extrapolate the last value by half a shell to estimate $S(1)$, or unit surface concentration with a half-shell difference. In the latter case the final integrated inventory divided by $\theta$ estimates $B(1)$ by mass balance. Flux-case conservation error stayed below $10^{-8}$. The [12 runs](../../projects/charging/results/sphere_pde.csv) also check $S$ and $B$ separately to guard against cancellation.

| Shells | Time steps | Estimated $M_*$ at $\theta=0.1$ | Does it appear below 0.8? |
|---:|---:|---:|---|
| 32 | 256 | 0.80033737 | No |
| 64 | 1,024 | 0.80002093 | No |
| 128 | 4,096 | 0.79994198 | Yes |
| 256 | 16,384 | 0.79992225 | Yes |
| Analytical series | — | 0.79991568 | Yes |

Two coarse meshes would wrongly exclude the near-limit case despite conserving mass. The finest mesh differs from the series by less than $10^{-5}$ in peak ratio across $\theta=0.01,0.1,0.3$. [Six separate refinements](../../projects/charging/results/sphere_resolution.csv) isolate the direction of error. Holding 256 shells fixed, 256 and 1,024 time steps wrongly exclude the target, whereas 4,096 and 16,384 steps admit it. With 16,384 steps even 32 shells give the correct sign, though the peak is biased low by 0.000291. The two errors can partially cancel. Vary both resolutions independently before drawing a feasibility conclusion. This checks the same physics with two numerical approaches.

**Scope.** No diffusivity, radius, temperature or resistance profile was inferred from the archive. Earlier single-particle [C07 forecasts](../../projects/charging/PARTICLES.md) transferred poorly. C03 found that a modeled peak did not rank observed lifetimes reliably. Finite kinetics, particle distributions, electrode porosity, electrolyte transport, state-dependent diffusivity, thermal history, nonuniform reaction, nonuniform initial concentration and current-dependent losses can invalidate these conclusions. The analysis excludes reverse current.

## 7. Relationship to prior work and next decision

- [Parhizi and Jain](https://doi.org/10.1149/1945-7111/ab847c) analyze diffusion with time-dependent flux. The spherical series here follows the radial solution used in C07.
- [Ji and Wang](https://doi.org/10.1149/ma2014-01/1/150) already describe constant current followed by a bound on surface stoichiometry. We make no priority claim for the shape of the limiting response.
- [Mannattil and Mahadevan](https://arxiv.org/abs/2609.00849) address maximizing diffusion-limited transport under boundary constraints, including finite and multilayer settings. [Bouchaara et al.](https://arxiv.org/abs/2609.26524) consider a bulk-to-surface difference constraint. The two records are preprints. See [review depth](../../research/prior-work.md). A full-text check of the spherical geometry and near-limit loss asymptote remains open.

**Decision.** First compare the logarithmic coefficient, bounded-current test and finite-slack inequalities against prior optimal-control results and reproduce the convergence reversal with a higher-order time integrator. Then test sensitivity to a distribution of particle sizes and to changing diffusivity at fixed inventory. A population of particles with uniform local flux differs from one sharing a common potential. Resolve the boundary condition before applying the result to a porous electrode. Stop using the scalar model for quantitative cell predictions if measured transport does not support it. No novelty, experimental validation or hardware recommendation is implied.
