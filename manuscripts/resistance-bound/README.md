# What does a lower concentration peak cost when resistance varies?

**Working paper · 27 December 2026 · C23 and C24**  
[Fixed resistance analysis](../charge-transport/) · [Proof coefficients](../../projects/charging/results/resistance_proofs.csv) · [Grid results](../../projects/charging/results/resistance_grid.csv) · [Verification](../../tools/README.md#energy-comparisons)

## Abstract

A changing resistance can reverse the modeled loss ranking of two currents that deliver equal charge in equal time. We ask whether lowering peak surface concentration still incurs an unavoidable Joule cost in the planar diffusion model. If the largest resistance is at most 1.2 times the smallest, a 10% peak reduction requires **at least 1.10% more Joule energy** than constant current. A 20% reduction requires **at least 28.33% more**. We obtain these lower bounds by weighting several time windows of the diffusion response and checking the resulting integrals with rational arithmetic. They are necessary conditions. Independent resistance and concentration data are needed before interpreting an actual cell.

| Reduction in modeled peak | Maximum resistance ratio | Lower bound on excess from squared current alone | Lower bound using diffusion windows |
|---:|---:|---:|---:|
| 10% | 1.2 | 0.795% | 1.103% |
| 10% | 1.4 | Inconclusive for sign | 0.081% |
| 20% | 1.2 | 26.579% | 28.337% |
| 20% | 3.2 | Inconclusive for sign | 0.525% |

Table entries round down. The reduction is relative to the peak **rise** in concentration for constant current. Joule energy covers the modeled segment only. The 20% target lies outside the published four-step grid studied here.

## 1. Reference and assumptions

Use the [C05 normalization and diffusion derivation](../charge-transport/). Time runs from zero to one. Current $q\ge0$ has unit integral and finite $H=\int_0^1 q^2$. With uniform initial concentration and reaction, constant diffusivity and a semi-infinite domain, require

$$
F(t)=\frac12\int_0^t\frac{q(s)}{\sqrt{t-s}}\,ds,\qquad
\operatorname{ess\,sup}F\le m .
$$

Let $z(t)=\int_0^t q(s)\,ds$ be the fraction of total delivered charge. Assume the same measurable resistance function $R(z)$ for every current and normalize it to $1\le R\le\kappa$. The ratio of Joule energies to the constant-current reference is

$$
J=\frac{\int R(z(t))q(t)^2\,dt}{\int R(z(t))q(t)\,dt}.
$$

The denominator equals $\int_0^1 R(z)\,dz$ by change of variable, including for currents with pauses. Equal charge is essential. Current-dependent resistance, changing temperature, hysteresis and a different state path for the reference can invalidate the comparison.

## 2. C23 · What the squared current tells us

Divide $R$ by the midpoint of its bounds to write it as $1+\epsilon$ with $|\epsilon|\le d=(\kappa-1)/(\kappa+1)$. Cauchy–Schwarz gives

$$
|H-J|=\left|\int\epsilon q(q-J)\right|
 \le d\sqrt{H(H-2J+J^2)}.
$$

Rearranging the squared inequality gives $(1-d^2)(H-J)^2\le d^2(H-1)J^2$. Consequently

$$
J\ge\frac{H}{1+\alpha\sqrt{H-1}},\qquad
\alpha=\frac{\kappa-1}{2\sqrt\kappa}.
$$

If C05 guarantees $H-1\ge B>0$, the right side exceeds one and increases with $H$ throughout this range when $\alpha<\sqrt B$. To see this, differentiate in $x=\sqrt{H-1}$ and use $2x+\alpha x^2-\alpha>0$. The equivalent condition is $\kappa<(\sqrt{1+B}+\sqrt B)^2$. The [seven C05 values](../../projects/charging/results/resistance_bounds.csv) give thresholds of about 1.339 and 2.996 at 10% and 20%. Above these thresholds this argument alone leaves the sign unresolved.

### Sharpness without a peak constraint

For $\kappa>1$, let $r=\sqrt\kappa$ and $x=\sqrt{H-1}$. When $0<x<r$, the two values $l=H/(1+rx)$ and $u=H/(1-x/r)$ achieve equality. Give $u$ time fraction $(1-l)/(u-l)$ and $l$ the remainder. Then $(1-l)(u-1)=x^2$ verifies the second moment. Set resistance to one on the higher value and $\kappa$ on the lower. This assignment can be expressed in delivered charge. Direct substitution gives the stated bound.

When $H\ge1+\kappa$, a stronger sharp infimum is $1+(H-1)/\kappa$. Indeed

$$
(J-2)\int Rq=\int R(q-1)^2-\int R\ge H-1-\kappa\ge0.
$$

Use $\int Rq\le\kappa$. Taking $l=1-\delta$, $u=1+(H-1)/\delta$ with the same time fraction and resistance rule approaches this bound as $\delta$ decreases to zero. The limits $H=1$ and $\kappa=1$ give $J=1$ and $J=H$, respectively.

The unrestricted equality case can violate the peak limit. For $H=17/16$ and $\kappa=1.21$, equality in both absolute-value and Cauchy steps forces $|q-J|$ proportional to $q$, with the two values $5/6$ and $11/8$. Any ordering gives $F(1)\ge 5/6+(1-5/6)/2=11/12$. A peak cap of 0.9 excludes that case. The terminal inequality follows also from an essential cap by Fatou's lemma along times approaching one. The constrained set is nonempty since the abstract two-level function $5/4$ then $3/4$ on equal halves has the same $H$ and peak $5/4-1/(2\sqrt2)<0.9$. This motivates retaining the time dependence.

## 3. C24 · Use several diffusion windows directly

For $0<r<1$, averaging $F$ against the unit-mass density $1/(2r\sqrt{1-t})$ on $1-r^2<t<1$ gives

$$
\int q K_r\le m,\qquad
K_r(s)=\frac{\arcsin\!\left(\min\{1,r/\sqrt{1-s}\}\right)}{2r}.
$$

This is C05's first window identity with length $r^2$. Choose nonnegative weights $w_i$, a scalar $v$ and a proposed lower ratio $c$. Define $Z(s)=v-\sum_i w_i K_{r_i}(s)$. We have $\int Zq\ge v-m\sum_i w_i$. At each time, minimizing $R q^2-(Rc+Z)q$ over $q\ge0$ gives $-(Rc+Z)_+^2/(4R)$, where $x_+=\max(0,x)$. The positive penalty is a supremum of affine functions of $R$ and hence convex. Its largest value on the interval occurs at an endpoint. Therefore

$$
\begin{aligned}
\int Rq(q-c)&\ge D,\\
D&=v-m\sum_i w_i-\frac14\int_0^1
\max\left\{(c+Z)_+^2,\frac{(\kappa c+Z)_+^2}{\kappa}\right\}\,ds.
\end{aligned}
$$

Whenever $D>0$, dividing by $\int Rq\le\kappa$ yields **$J\ge c+D/\kappa$**. Allowing resistance to take either endpoint pointwise makes this bound conservative. No optimality of these coefficients or joint attainability is claimed.

### Numerical proof and independent check

We explored radii and weights numerically after inspecting C05. Coordinate optimization of midpoint sums suggested coefficients. The proof needs only the [four fixed rows](../../projects/charging/results/resistance_proofs.csv). For the first row, $m=0.9$, $\kappa=1.2$, $c=1.01$, $v=1.5181$, the radii are 0.16, 0.28, 0.38, 0.42 and the respective weights are 0.027, 0.053, 0.2929, 0.1141.

The [verifier](../../projects/charging/scripts/certificate.cjs) divides time into $N=20{,}000$ equal bins. Each kernel increases or stays flat. At the left endpoint $s=i/N$, certify $K_r(s)\ge j/(2Nr)$ by testing

$$
(1-s)\,P_{13}(j/N)^2\le r^2,\qquad
P_{13}(x)=\sum_{a=0}^{6}\frac{(-1)^a x^{2a+1}}{(2a+1)!}.
$$

Use $0\le j/N\le1.57079<\pi/2$. The alternating series bounds sine from above on this interval. Every successful test remains valid later in time. Rounding each weighted kernel **down** at scale $10^{12}$ gives an upper bound on $Z$ and on the increasing penalty over the whole bin. All tests, products and sums use integers. The two final CSV columns round down $10^{12}D$ and $10^9 J$ lower bounds. The argument covers continuous time, including histories varying inside a bin.

| $m$ | $\kappa$ | $c$ | Verified residual floor | Independent numerical residual |
|---:|---:|---:|---:|---:|
| 0.9 | 1.2 | 1.01 | 0.001239317596 | 0.00127670 |
| 0.9 | 1.4 | 1 | 0.001140227603 | 0.00117275 |
| 0.8 | 1.2 | 1.28 | 0.004054086924 | 0.00452833 |
| 0.8 | 3.2 | 1 | 0.016808263672 | 0.01723769 |

A separate quadrature calculation split the integral at kernel plateaus and the switch between resistance endpoints. The verifier also prints the same eight-decimal residuals using midpoint quadrature after a quadratic change of variable at each plateau. Only the integer floors enter the proof.

## 4. Can resistance reverse a ranking?

The [published schedules](https://github.com/petermattia/battery-parameter-spaces/blob/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/policies_all.csv) divide charge into four equal amounts. C05 reconstructs the exact fourth rate from time. The ratio becomes a resistance-weighted mean of the four normalized rates with weights equal to quarter-average resistances. With a shared linear function $R(z)=1+(\kappa-1)z$, evaluate each weight at its quarter midpoint. With the mirror $R(1-z)$, the order-dependent term changes sign. Among 256 pairs sharing the same multiset of rates, **252 reverse rank for every $\kappa>1$**, and four remain tied. The [calculation](../../projects/charging/scripts/resistance.cjs) tests ties by integer cross-products.

At $\kappa=1.5$, [validation groups 2 and 3](../../projects/charging/results/resistance_order.csv) both have $H=1.00833$. Increasing resistance gives $J=1.00333$ and $0.99917$. Decreasing resistance gives $1.01333$ and $1.01750$. Their historical life comparison had only five cells per group. The calculation provides an alternative modeled explanation for an order effect.

For a more permissive test, minimize the ratio separately for each schedule over four weights in $[1,\kappa]$. Holding three fixed, varying the other gives a monotone or constant fractional linear function, so checking all 16 corners suffices. The first possible tie with constant current occurs at the sum of positive rate deviations divided by the magnitude of the negative sum. Among the 33 schedules meeting $m=0.9$, the earliest tie occurs at $\kappa\approx1.632$. At 1.5 all still incur at least 0.673% extra loss. At 2, 16 could have lower loss with individually chosen resistance functions, yet neither shared linear trend gives any such improvement in these 33.

## Decision and limits

Measure resistance versus delivered charge with independent temperature and history controls before attributing an order effect to diffusion. A measured ratio alone cannot establish the shared function assumption. Test the planar approximation against finite-particle diffusion, porous-electrode transport and kinetic constraints. Reject direct use of this bound where the reference follows a different resistance path. The study estimates no actual efficiency, lifetime, plating risk or safe charging limit. No charging procedure was tested or proposed. The inequalities are exploratory research, with priority and publication suitability unresolved.
