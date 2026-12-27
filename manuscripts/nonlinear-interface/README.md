# A zero-current slope cannot determine the minimum surface peak

**Mathematical working paper · 27 December 2026 · C32–C34**

[Plan](../../projects/charging/NONLINEAR_PLAN.md) · [Linear interface and normalization](../particle-populations/) · [Simulation table](../../projects/charging/results/nonlinear.csv) · [Independent check](../../projects/charging/results/nonlinear_check.csv)

## Abstract

We ask whether the small-signal slope of a particle interface suffices to transfer a lower bound on the largest surface concentration rise from linear to symmetric Butler–Volmer kinetics. In one two-radius example a linear model requires a peak above 2.865 times the final average rise under **any** admissible input. The nonlinear model with the same slope admits constant current with peak below 2.640. We derive a kinetic lower bound that permits signed redistribution between particles and strengthens under a total-current ceiling. A constant-potential comparison proves that the unrestricted peak infimum approaches the equilibrium limit as the exchange-current scale tends to zero at fixed slope. Two separate numerical methods compare the models in 54 cases. All results concern idealized solid diffusion.

## 1. Setup

Use the [C28–C31 units and sphere identities](../particle-populations/). For finitely many classes of spheres let $\alpha_i>0$ be area fractions, $r_i>0$ radii divided by $R=3V/A_{\rm tot}$, and $\sum\alpha_i=\sum\alpha_i r_i=1$. The diffusion time is $\theta=DT/R^2$. Uniform initial excess concentration is zero. In the unit radial coordinate $\rho$, each class obeys

$$
\partial_t c_i=\frac{\theta}{r_i^2}\rho^{-2}\partial_\rho(\rho^2\partial_\rho c_i),
\qquad c_{i,\rho}(0,t)=0,\qquad
\frac{3\theta}{r_i}c_{i,\rho}(1,t)=q_i(t).
$$

Time runs from zero to one. The total normalized current $q=\sum\alpha_i q_i$ is nonnegative, with integral one. Individual currents may change sign. Write $C_i=c_i(1,t)$, $Q_i=\int_0^1 q_i$ and $P=\sup_{i,t} C_i$. Concentrations are measured in units of final volume-average rise. Consider bounded piecewise continuous inputs and the corresponding regular diffusive solutions, with boundary identities in the trace sense at switches.

We compare a shared potential in concentration units,

$$
Y=C_i+\kappa q_i \quad\text{or}\quad
Y=C_i+a\operatorname{asinh}(q_i/b),\qquad a,b>0,\quad \kappa=a/b.
$$

This is the symmetric inverse Butler–Volmer form with constant equilibrium slope and exchange current. The derivatives with respect to current agree at zero. Changing $b$ at fixed $\kappa$ changes **both** kinetic scales across examples. This mathematical comparison does not treat them as independently adjustable in a cell. The [many-particle model equations in PyBaMM](https://github.com/pybamm-team/PyBaMM/blob/60648aa888a9129f1931e1450850f5212f5aefc7/docs/source/examples/notebooks/models/MPM.ipynb) and [Kirk et al.](https://doi.org/10.1137/20M1344305) provide context for size-dependent current sharing. Exchange current and open-circuit slope can vary substantially with composition in actual materials.

Define the positive decreasing inverse kernel and primitives

$$
k_i(t)=\frac{6\theta}{r_i}\sum_{n\ge1}e^{-n^2\pi^2\theta t/r_i^2},\quad
A_i(x)=\int_0^x k_i(t)\,dt,\quad u_i=A_i(1),\quad
B_i(x)=u_i-A_i(1-x),\quad m=\min_i u_i.
$$

Then $q_i=\partial_t(k_i*C_i)$ and $Q_i=\int_0^1 k_i(1-t)C_i(t)\,dt$. In particular $u_i\le r_i$ and the common-surface lower bound is $P_0=1/\sum\alpha_i u_i$. The kernel is integrable despite its initial singularity.

### Positivity and order

For fixed instantaneous total current, $Y$ is unique and increases with each $C_i$, by strict monotonicity in the implicit total-current equation. The flux $q_i$ increases with other surface values and decreases with its own. The common boundary law therefore preserves order. For detail, take two solutions at the same input and integrate the equation for their difference against its componentwise positive part. At a positive boundary difference, increasing all other surface differences to their positive parts only increases that component's flux difference. Local Lipschitz continuity bounds the positive boundary contribution by a constant times the sum of squared positive boundary differences. The trace inequality on the balls absorbs an arbitrarily small multiple of gradient energy, leaving a constant times the positive-part volume norm squared. Grönwall gives order preservation for ordered initial states. For bounded total input the boundary maps have bounded derivatives on bounded sets. They can also be obtained by solving the scalar potential equation in the causal sphere integral equation, locally by contraction with its integrable kernel.

Zero is a subsolution for $q\ge0$, so $C_i\ge0$ and $Y\ge0$. Equivalently the negative-part energy has boundary contribution proportional to $-\sum\alpha_i C_{i,-}q_i\le0$ because $C_{i,-}=\max(-C_i,0)$ and $q_i$ are both decreasing functions of $C_i$ at a common $Y$, and $q\ge0$. For constant total current, comparison with any positive time shift gives nondecreasing $C_i$. In that special case $q_i=k_i*dC_i\ge0$ and $q_i\le1/\alpha_i$ for $q=1$.

## 2. C32 · A counterexample with constant current

Take $(\alpha_s,r_s)=(0.01,0.25)$, $(\alpha_l,r_l)=(0.99,0.9975/0.99)$, $\theta=1$, $\kappa=10$. In the linear model $Q_s\le0.25P$ and $q_l-q_s=(C_s-C_l)/\kappa\le P/\kappa$. Consequently

$$
1\le P(0.25+0.99/10),\qquad P\ge 2.8653295\ldots
$$

for every input. The [C31 rearrangement](../particle-populations/#5-c31--a-finite-interfacial-penalty) sharpens this to approximately 2.8760.

For the nonlinear model use $a=0.4$, $b=0.04$ and constant total current one. By positivity of the direct surface kernel, each surface is bounded above by its response to constant local input $1/\alpha_i$. The unit-flux step at time one is

$$
S_i(1)=\frac{r_i}{3\theta}
\left[\frac{3\theta}{r_i^2}+\frac15-
2\sum_{n\ge1}\frac{e^{-\lambda_n^2\theta/r_i^2}}{\lambda_n^2}\right],
\qquad \tan\lambda_n=\lambda_n,\quad\lambda_n>0 .
$$

The step is increasing. Dropping the nonnegative sum being subtracted and using $C_j\le Y$ gives

$$
P_{\rm CC}\le \min_i\left[
\frac{1/r_i+r_i/(15\theta)}{\alpha_i}
+a\operatorname{asinh}\left(\frac{1}{\alpha_i b}\right)\right].
$$

The large class alone gives 2.639343 rounded upward. Thus the two feasible sets differ even with an imposed total-current ceiling of twice the mean. This inequality requires neither numerical optimization nor a simulated trajectory. The example extends the original plan after considering the constant-potential comparison below.

## 3. C33 · A lower bound with nonlinear current sharing

Let $E_i=P-C_i$, $x=\int_0^1 E_i/P$ for the class under consideration and $D_i=P u_i-Q_i$. Placing the surface deficit as early as possible minimizes its integral against the increasing function $k_i(1-t)$. Thus $D_i/P\ge B_i(x)$.

### A second inequality from passivity

The identity $q_i=P k_i-\partial_t(k_i*E_i)$ yields

$$
\int_0^1 E_i q_i\le P\int_0^1 k_i E_i\le P^2 A_i(x).
$$

Indeed, for each kernel mode put $z=e^{-\beta t}*E_i$ with causal convolution. Then $\int E_i z'=\int (z')^2+\beta z(1)^2/2\ge0$. For a smooth deficit vanishing at the origin, one may pass from the positive finite sums to the kernel in $L^1$ by differentiating the deficit. For the general bounded deficit, extend by zero to negative times, smooth with a causal approximate identity, and then take its width to zero. The smoothed deficits are uniformly bounded and converge almost everywhere, and their convolved derivatives converge in $L^1$ since $\partial_t(k_i*E_i)=Pk_i-q_i\in L^1$. The second inequality places all missing concentration against the largest early kernel values.

Take a class j with $u_j=m$. For $0\le z\le E_i$, put $v=(Y-C_i)/a$. Then

$$
b\cosh(v-z/a)\le b\sinh(v)+b e^{P/a}=q_i+b e^{P/a}.
$$

This follows by expanding into exponentials, using $z\ge0$ and $-v+z/a\le P/a$. Since $C_j\le P$, integration gives

$$
q_i-q_j\le q_i-b\sinh((Y-P)/a)
\le \frac{E_i}{a}(q_i+b e^{P/a}).
$$

Using $Q_j\le Pm$ and the preceding integral bound,

$$
D_i/P\ge u_i-m-F_i(P,x),\qquad
F_i(P,x)=\frac{P}{a}A_i(x)+\frac{b}{a}e^{P/a}x .
$$

### Additional ceiling

For $q\le L$ we have $0\le Y\le P+a\operatorname{asinh}(L/b)$. The difference $b[\sinh((Y-P+E_i)/a)-\sinh((Y-P)/a)]$ is nonnegative and convex in $Y$, so use the larger endpoint bound. At zero use the maximum derivative in $E_i$. At the upper endpoint the function is convex in the deficit and vanishes at zero, so use its full secant. With $v_L=\operatorname{asinh}(L/b)$ we can replace $F_i$ by

$$
\min\{F_i(P,x),\,H(P)x\},\qquad
H(P)=\max\left\{\frac b a\cosh(P/a),
\frac b P [\sinh(v_L+P/a)-\sinh(v_L)]\right\}.
$$

Both bounds permit signed local fluxes. The additional condition limits only the total input.

### Scalar calculation

For either choice of $F_i$, let $x_i(P)$ solve

$$
B_i(x_i)+F_i(P,x_i)=u_i-m.
$$

The intersection minimizes the larger deficit bound. The left side increases strictly from zero to at least $u_i$, giving a unique root. A necessary condition is therefore

$$
\boxed{P\sum_i\alpha_i A_i(1-x_i(P))\ge1.}
$$

Each $F_i$ increases weakly with $P$ and hence $x_i$ decreases weakly. The boxed left side increases strictly. Its unit crossing lies between $P_0$ and $1/m$, strictly above $P_0$ for unequal $u_i$. At fixed $\kappa$ and $b\to\infty$, the loss function tends to $x/\kappa$ and the bound converges to C31. This limit concerns the bound. The intersection does not establish that one history attains every class's extremum.

## 4. C34 · A comparison from above and a limiting result

Without a current ceiling, hold $Y=p>0$ fixed. Each sphere now has an independent monotone Robin boundary law. Comparison with zero, the constant p and time shifts gives nondecreasing $0\le C_i\le p$, so local currents are nonnegative. Chebyshev's integral inequality for the two increasing functions and concavity of asinh on nonnegative inputs imply

$$
Q_i\ge u_i\int_0^1 C_i(t)\,dt
\ge u_i[p-a\operatorname{asinh}(Q_i/b)] .
$$

Define $z_i(p)$ by $z_i/u_i+a\operatorname{asinh}(z_i/b)=p$. Then $Q_i\ge z_i(p)$. Find p such that $\sum\alpha_i z_i(p)=1$. There is some potential at most p delivering exactly one. Indeed, increasing p by h increases each surface by between zero and h, by comparison with the earlier solution and that solution plus h. The inverse identity makes total charge continuous in p, and zero potential delivers zero. Thus p is an **upper bound** on the unrestricted infimum.

At fixed $\kappa$ and $b\downarrow0$, $\kappa b\operatorname{asinh}(z/b)\to0$ uniformly on bounded nonnegative z. At the comparison root each $z_i\le1/\alpha_i$, so $z_i=u_i(p-o(1))$. The comparison upper tends to $P_0$ and the unrestricted infimum is squeezed to $P_0$. The associated currents need not obey a common ceiling in this limit.

For the minority example now at $\theta=0.1$, $a=0.4$, $b=0.04$, the upper estimate is 2.86910 rounded upward against a linear floor of 2.96819. A check with looser numerical tolerances follows directly from $u_l>0.77$ and $x=1/0.99$. Then $x/0.77+0.4\operatorname{asinh}(x/0.04)<2.90$, so the large class alone exceeds unit weighted dose at p = 2.90.

## 5. Numerical checks and limits

The [planned grid](../../projects/charging/NONLINEAR_PLAN.md) has two geometries, $\theta=0.1,0.3,1$, $\kappa=0.1,1,10$ and $b=0.1,1,10$. The second geometry has equal area fractions and radii 0.25 and 1.75. We added 18 large-b cases at $10^6$ and the separate analytical examples above. The table shows selected results in units of final mean rise. CC denotes constant current.

| Geometry | $\theta$ | $\kappa$ | b | Linear floor | Nonlinear floor | Floor with $L=2$ | Constant-potential upper | CC peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Equal areas | 0.1 | 1 | 0.1 | 2.10584 | 1.74057 | 1.74057 | 2.05738 | 2.26273 |
| Equal areas | 0.1 | 1 | 1 | 2.10584 | 1.76517 | 1.80089 | 2.76567 | 2.74412 |
| Equal areas | 1 | 10 | 0.1 | 3.33995 | 1.05026 | 1.07702 | 4.28622 | 2.39589 |
| Minority | 1 | 10 | 0.1 | 2.87603 | 1.00008 | 1.00031 | 4.00179 | 2.11391 |

In five of 54 cases the constant-potential upper estimate fell below the linear floor. The two numerical solvers both put eight constant-current peaks below the linear floor, with the largest margin about 0.944 for equal areas at $\theta=1,\kappa=10,b=0.1$. The capped lower bound improved on the unrestricted one by as much as 0.6102. Even the strengthened bound can sit well below the CC response. For large b the unrestricted bound differed from C31 by at most 0.00000334. Very small strict differences can round to zero.

- [Finite volumes](../../projects/charging/scripts/nonlinear.cjs) use 64 shells with 1,024 backward Euler steps and 128 shells with 4,096 steps. The implicit surface response is affine in each local flux at a fixed step. Eliminate one current by conservation and solve the increasing scalar potential mismatch by bisection, allowing signed redistribution. Peak change was below 0.000578. Fine-grid inventory and potential mismatches stayed below $5\times10^{-12}$ and $4\times10^{-14}$. A synthetic step exercises negative redistribution. The linear cases reproduce C31.
- [Independent spectral check](../../projects/charging/scripts/check_nonlinear.py) integrates the exact sphere step on 256 and 1,024 constant-flux intervals. Use 400 roots, with the smallest last-mode exponent above 45, and enforce common potential at right endpoints via Brent's method. The largest spectral refinement change was 0.001341 rounded up. Maximum fine-grid discrepancy from finite volumes was 0.000404 rounded up. These checks measure agreement and sensitivity, without a certified continuum error.
- The primitive uses the [short-time image expansion](../sphere-limits/) for $\theta x/r_i^2<0.02$, with leading terms $6\sqrt{\theta x/\pi}-3\theta x/r_i$ and image exponent above 50. Otherwise sum the exponentially decaying series for the deficit through exponent 48. Bounds are analytical, decimal calculations use ordinary floating point.

Run the following offline commands from the root with Node.js 20+, Python 3.11+, NumPy and SciPy. Append `--write` to regenerate each result table.

~~~sh
node projects/charging/scripts/nonlinear.cjs
OPENBLAS_NUM_THREADS=1 python3 projects/charging/scripts/check_nonlinear.py
~~~

**Decision.** Reject transfer of a finite-current peak limit using only a slope at zero current. Next test whether independently measured nonlinear response and size-dependent exchange current narrow the admissible peak range. No cell parameter, energy saving, plating threshold or lifetime gain is inferred. The numerical inputs and mathematical comparison functions are unsuitable as charging instructions.
