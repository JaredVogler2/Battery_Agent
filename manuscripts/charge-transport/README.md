# A resistive cost of limiting surface concentration during fast charging

**Working paper · 27 December 2026 · C03–C05**
[Evidence and negative results](../../projects/charging/TRANSPORT.md) · [Reproduction](../../projects/charging/REPRODUCE.md#transport-and-resistive-loss) · [Numerical bounds](../../projects/charging/results/transport_bounds.csv)

## Abstract

How far can current shaping reduce the largest diffusion-driven surface concentration rise at fixed time and charge? We combine a weighted integral of the semi-infinite diffusion response with a second integral that constrains its curvature. For any nonnegative current with finite squared integral, a 10% peak reduction requires at least **2.1418%** extra resistive loss relative to constant current at fixed resistance. A 20% reduction requires at least **33.2418%** extra. These are necessary conditions. Of 224 published schedules, 33 reached the first target in simulation, with a minimum excess of 4.03%. None reached the second. In two archive partitions with repeated measurements the peak ranked mean cycle life worse than the squared-current integral. The bound describes a physical tradeoff under ideal assumptions. The life comparison rules out using the peak alone as a decision rule on these data.

![Resistive cost versus reduction in peak surface response, with a shaded excluded region and nine validation schedules marked](../../projects/charging/results/transport.svg)

**Figure 1.** Both axes show relative changes from a constant current delivering the same charge in the same time. The region above the line is excluded by the inequalities below. The line samples the basic bound at 9,999 window lengths, the seven strengthened witnesses in Table 1 and the whole-interval limit. Interpolation is for display. Points use the exact ten-minute constraint in the [published grid](../../projects/charging/results/transport_grid.csv). Rings mark the validation subset. The area below the line may also contain unattainable points.

## 1. Question and scope

A current pulse leaves a concentration gradient after it ends. In one-dimensional semi-infinite diffusion, the surface still responds to earlier flux with a weight that decays as the inverse square root of elapsed time. Front-loading charge can lower the final surface rise. It also changes the highest earlier rise and incurs an electrical cost. A constraint on the **highest** rise and a constraint on the **integral** of squared current capture different engineering concerns.

For a uniform initial concentration, positive inward molar flux $j$ and constant diffusivity $D_s$, the surface rise at physical time $u$ is

$$
\Delta c_s(u)=\frac{1}{\sqrt{\pi D_s}}\int_0^u\frac{j(v)}{\sqrt{u-v}}\,dv.
$$

Assume flux proportional to nonnegative cell current with spatially uniform reaction. Let $t=u/T$ and $q(t)=I(Tt)/\bar I$, with nonzero mean current $\bar I$ over a duration $T$. Then $\int_0^1 q=1$. Divide the response by the terminal rise for constant current. Define

$$
F(t)=\frac12\int_0^t\frac{q(s)}{\sqrt{t-s}}\,ds,\qquad
M=\operatorname*{ess\,sup}_{0<t<1}F(t),\qquad H=\int_0^1 q(s)^2\,ds .
$$

Constant current gives $F(t)=\sqrt t$ and $M=H=1$. At fixed resistance $R_0$, Joule energy is $R_0 T\bar I^2 H$. The excess factor $H-1=\int_0^1(q-1)^2$ is the squared coefficient of variation of current in time. These ratios describe neither total cell losses nor absolute concentration. We assume $H<\infty$ and test a finite cap $M\le m$.

## 2. A necessary inequality

For $0<h<1$ choose a window ending at time 1. Write $a=1-h$ and

$$
\mu=\tfrac12\left(\sqrt a+\frac{\arcsin\sqrt h}{\sqrt h}\right),\qquad
V=\frac{h-1-\log h}{4},\qquad
R=\frac23\left(\frac{\sqrt h}{1+\sqrt a}\right)^3 .
$$

**Proposition.** For every $0\le z\le1/6$, a feasible cap requires

$$
\boxed{\displaystyle H-1\ \ge\ \frac{[\mu-m+zmR]_+^2}{V+\pi^2 z^2/12}} .
$$

Here $[x]_+=\max(0,x)$. Choosing $z=0$ gives the simpler window bound. All choices hold simultaneously, so selecting a strong witness does not require fitting any cell data.

### 2.1. Average the late response

Let $\lambda(t)=1/(2\sqrt h\sqrt{1-t})$ on $(a,1)$ and zero elsewhere. This density integrates to one. Interchange the integrals by nonnegativity and substitute $u=(1-t)/(1-s)$. This gives

$$
\int_0^1 \lambda F=\int_0^1 qK,\qquad
K(s)=\frac{1}{2\sqrt h}\arcsin\sqrt{\min(1,h/(1-s))}.
$$

The mean of $K$ equals $\int\lambda(t)\sqrt t\,dt=\mu$ by testing constant current. For $\alpha=\arcsin\sqrt h$, set $x=1-s$, integrate by parts on $[h,1]$ and substitute $y=\sqrt{x-h}$. The second moment is

$$
\int_0^1 K^2
=\frac{h\pi^2/4+\int_h^1\arcsin^2\sqrt{h/x}\,dx}{4h}
=\frac{\alpha^2+2\alpha\sqrt{ha}-h\log h}{4h}.
$$

Subtracting $\mu^2$ yields $V>0$. Cauchy–Schwarz applied to $q-1$ and $K-\mu$ already gives $m\ge\mu-\sqrt{(H-1)V}$.

### 2.2. Add a second constraint

A second integration removes the square-root memory. For any $t$,

$$
A(t)=\int_0^t\frac{F(s)}{\sqrt{t-s}}\,ds
=\frac{\pi}{2}\int_0^t q(s)\,ds .
$$

Indeed, the inner integral after swapping order is $\int_v^t[(s-v)(t-s)]^{-1/2}ds=\pi$. Define twice the trapezoidal integration error by $Lf=h[f(a)+f(1)]-2\int_a^1 f(t)dt$. Applying it to both sides gives

$$
LA=\int_0^1 G(s)F(s)ds=\int_0^1 B(s)q(s)ds,\qquad
B(s)=\tfrac\pi2(2s-1-a)\mathbf1_{s>a}.
$$

Here $G(s)$ is $L$ applied in $t$ to the function equal to $(t-s)^{-1/2}$ for $t>s$ and zero otherwise. Values at isolated singularities do not affect the integrals. Apply Tonelli to the three terms of $L$ separately. All are finite under the cap, including the term at time 1. For $s<a$ the kernel is convex on the window, so $G(s)\ge0$. For $a<s<1$,

$$
G(s)=\frac{h}{\sqrt{1-s}}-4\sqrt{1-s}\ \ge\ -6h^{3/2}\lambda(s).
$$

Moreover $\int G=L(2\sqrt t)=-2(1-\sqrt a)^3/3=-h^{3/2}R$. Thus $\lambda+zG/h^{3/2}$ is nonnegative with mass $1-zR$. Integrating $F\le m$ against this weight gives

$$
\int_0^1 q\left(K+zB/h^{3/2}\right)\le m(1-zR).
$$

The mean of $B$ vanishes, $\int B^2=\pi^2 h^3/12$ and $\int BK=0$ because $K$ is constant on the support of $B$. Centering both factors and using Cauchy–Schwarz proves the proposition. When $\mu>m>0$, the right side initially increases with $z$, which explains the improvement over a single average. For $z>0$ and positive numerator, equality would require $F=m$ almost everywhere because the weight is positive almost everywhere. This forces $q(t)=2m/(\pi\sqrt t)$, incompatible with finite $H$. We make no assertion of sharpness.

### 2.3. Whole-interval limit

At $h=1$ the first kernel is constant at $\pi/4$ and has zero variance. The original average therefore gives $M\ge\pi/4$ directly. Equality requires $F=\pi/4$ almost everywhere. The identity for $A$ then forces $q(t)=1/(2\sqrt t)$ almost everywhere, whose squared integral diverges. Finite resistive loss excludes that endpoint. This recovers the inverse-square-root diffusion limit and provides a consistency check.

## 3. Results and numerical audit

**Table 1.** Necessary extra resistive loss in percent for a reduction $100(1-m)$ in peak response. Each analytical entry is rounded down. The last column is the smallest excess among qualifying schedules from the finite grid, rounded to nearest. A dash means no schedule qualified. Grid membership is a simulation result.

| Target reduction | Single window | Strengthened | Qualifying schedules | Grid minimum |
|---:|---:|---:|---:|---:|
| 1% | 0.007865% | 0.007865% | 211 | 0.2976% |
| 2% | 0.038109% | 0.038113% | 198 | 0.2976% |
| 5% | 0.340083% | 0.340254% | 148 | 1.5625% |
| 10% | 2.136520% | 2.141868% | 33 | 4.0337% |
| 15% | 7.824688% | 7.897452% | 0 | — |
| 20% | 31.683535% | 33.241820% | 0 | — |
| 21% | 52.131205% | 57.040104% | 0 | — |

The 10% result excludes, for example, meeting that cap within a 2% excess budget under this model. The 4.03% grid minimum leaves a gap. The analysis does not establish whether a lower-cost solution exists in that gap. The grid's largest reduction was 14.22%. The $\pi/4$ limit alone could not have ruled out the 10% target under a small loss budget.

**Selection.** For each target, search $h=i/10000$, $i=1,\ldots,9999$, separately for the basic and strengthened inequalities. For fixed $h$ and $\mu>m$, differentiating gives $z=\min(1/6,12mRV/[\pi^2(\mu-m)])$. Otherwise take the endpoint $1/6$. Round $z$ down to a multiple of $10^{-9}$ for certification. For 10% use $(h,z)=(0.1812,0.026262395)$ and for 20% use $(0.7858,0.021056584)$. Search precision cannot invalidate a bound at a checked witness.

**Rounding.** The [script](../../projects/charging/scripts/transport.cjs) re-evaluates each selected witness with integer arithmetic at scale $10^{18}$. It bounds $\sqrt{1-h}$ in a one-unit interval by integer square root. It rounds down 512 positive terms for $\arcsin\sqrt h/\sqrt h$ with coefficients $\binom{2k}k/[4^k(2k+1)]$ multiplying $h^k$. It rounds up 2,048 terms of $-\log h=2\sum_{k\ge0}x^{2k+1}/(2k+1)$ with $x=(1-h)/(1+h)$. For the remaining tail use $2x^{2N+1}/[(2N+1)(1-x^2)]$ with $N=2048$. Using a lower bound on $R$, an upper bound $\pi<3.141592653589793240$ and directed division gives a lower bound on $H-1$ in multiples of $10^{-9}$. The [CSV](../../projects/charging/results/transport_bounds.csv) uses ratios before multiplying by 100. The first row's small improvement is visible at that precision. Numerical integration checks the two moments independently. The figure and schedule estimates use floating point.

### Why checking step ends suffices

For a finite piecewise constant current the response is continuous and smooth in the interior of each step. Suppose its positive global maximum $M$ is attained at an interior point $\tau$ of a step. Then $A$ is affine nearby. Write

$$
A(t)=2M\sqrt t+\int_0^t\frac{F(s)-M}{\sqrt{t-s}}\,ds .
$$

Take the centered second difference at $\tau$ with small increment $u>0$. The first term contributes $-Mu^2/(2\tau^{3/2})+o(u^2)$. In the integral, contributions from $s<\tau-u$ are nonpositive by convexity of the kernel and $F(s)\le M$. The new contribution at $\tau+u$ from the remaining interval is nonpositive too. The only possible positive remainder comes from subtracting twice the integral over $(\tau-u,\tau)$ at time $\tau$. It is $O(u^{5/2})$ because $F'(\tau)=0$ and $M-F(s)=O((s-\tau)^2)$ locally. The second difference is strictly negative for small $u$, contradicting affinity. Hence an end of a step realizes the peak. This justification was developed after the original comparison plan. It applies to the ideal kernel and finite steps.

## 4. How the model performed against measured life

The [companion analysis](../../projects/charging/TRANSPORT.md) used published lifetimes from 171 cell records, of which 139 met the time criterion. Each schedule received equal weight within its partition. In two partitions where every schedule had replicates, lower $M$ predicted longer mean life in 18 of 28 pairs and 14 of 36 pairs. Lower $H$ earned 23 and 34.5 respectively with half credit for ties. A peak-rate comparison earned 26 and 32.5. The two less-replicated partitions showed a modest advantage for $M$ over $H$ near ten minutes. Reusing schedules, differences in selection and unequal replication limit inference. These outcomes cannot distinguish the degradation mechanisms.

The mathematical question and empirical question have different answers. Timing affects the modeled surface rise at identical $H$. The available lifetime observations do not justify selecting a protocol on the basis of that rise. The peak here is a change from the initial surface concentration. It is distinct from the gradient relative to the particle average and from the potential of the graphite electrode.

## 5. Relation to other work and limits

- [Feldberg (2007)](https://doi.org/10.1021/jp0688963) treats inverse-square-root current in semi-infinite diffusion. [Mannattil and Mahadevan](https://arxiv.org/abs/2609.00849) report approximately 27% greater charge under a fixed-time diffusion limit, consistent with $4/\pi-1$. We make no priority claim for that limit. Here the question includes a finite squared-current budget. Full comparison with the preprint and related bounds remains open.
- [Al-Refai (2012)](https://doi.org/10.14232/EJQTDE.2012.1.55) studies fractional derivatives at extrema. [Parhizi and Jain (2020)](https://doi.org/10.1149/1945-7111/ab847c) treat time-varying flux in spherical particles. Finite diffusion lengths and particle geometry change the kernel. The peak proof and constants would need rechecking.
- [Attia et al. (2020)](https://doi.org/10.1038/s41586-020-1994-5) established the charging optimization study. [Konz et al. (2023)](https://doi.org/10.1038/s41560-023-01194-y) address lithium plating. Real cells add electrolyte transport, kinetics, graphite staging, reaction heterogeneity, temperature, state-dependent resistance and capacity imbalance. We omit the final 20% of charge. No measured heating, plating threshold, safe rate, cycle-life improvement or pack-level efficiency follows from this inequality.

## 6. Decision and reproducibility

Retain C05 as a mathematical constraint for testing future models. The [C06 follow-up](../../projects/charging/RELAXATION.md) found that extrapolating a single diffusion response underestimated voltage in all 69 eligible rests. Next examine finite-particle predictions and the role of earlier current. Keep C03 closed as a standalone predictor. The results do not authorize a hardware trial.

The [dated plan](https://github.com/JaredVogler2/Battery_Agent/blob/20a16cbccea8bbc180e479afa1509390b3326d82/projects/charging/TRANSPORT_PLAN.md) covered C03–C04. C05 and the peak proof are subsequent theory. This AI-assisted working draft is for technical review. Independent human reproduction, prior-art review, source rights, authorship, funding and competing interests remain to be verified before submission. No new experiments or filings were made.
