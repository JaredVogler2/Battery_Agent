# When a lower percentage peak masks a higher surface concentration

**Working paper · C28–C31 · 27 December 2026**

[Analysis plan](../../projects/charging/MIXTURE_PLAN.md) · [Single-sphere theory](../sphere-limits/) · [Reproduce](../../tools/README.md#particle-populations-and-changing-diffusivity) · [Prior work](../../research/prior-work.md#particle-populations-and-kinetics)

## Abstract

How does a distribution of particle radii change the least possible peak concentration at fixed charge and duration? Under linear solid diffusion, holding both active volume and exposed area fixed, a distribution of distinct radii **strictly increases** the absolute peak infimum compared with identical particles when surface concentrations equilibrate. This infimum is also a lower bound when the particles share current differently. A larger improvement relative to constant current can coexist with a higher absolute peak. We exhibit this reversal under two independent changes, particle size and the time order of an imposed diffusivity. We also derive a lower bound for particles coupled by a common linearized interfacial law and compare it with radial simulations and discrete optimization.

![Two comparisons of peak rise and constant-current references](../../projects/charging/results/peak_comparisons.svg)

**Figure 1.** Within each panel the two cases deliver the same total charge in the same time. Both have the same final volume-average rise, set to one. The green point is the limiting peak without a ceiling in the upper panel and a numerical estimate of the attainable minimum with a ceiling in the lower panel. A higher orange reference can make the percentage reduction look better even when the green point moves to the right. The distributions and diffusivities are hypothetical.

## 1. Keep area, volume and units consistent

Assume finitely many spherical particle classes, uniform initial concentration, shared chemistry, constant solid diffusivity $D$, uniform radial boundary conditions within each class and no electrolyte gradients. Write $a=3V/A_{\rm tot}$ for total active volume $V$ and exposed area $A_{\rm tot}$. The radius in class $i$ is $ar_i$. Its share of area is $\alpha_i$ and its share of volume is $w_i=\alpha_i r_i$. Thus $\sum\alpha_i=\sum w_i=1$. Keep the material amount, exposed area, elapsed time $T$ and delivered charge fixed. We only consider positive radii and weights.

Normalize time to $[0,1]$, surface flux by the mean flux over area and time, and concentration increments by the **final mean concentration rise**. Let $q_i$ be local flux, $q=\sum\alpha_i q_i\ge0$ and $\int_0^1q=1$. Set $Q_i=\int_0^1 q_i$. We constrain the total surface rise $C_i(t)$ in all classes by a common $P$. We call $P$ absolute to distinguish these shared units from a ratio to each sample's own constant-current reference. It is dimensionless. In [C25](../sphere-limits/) the scale differed by a factor $3\theta$ for a single sphere.

Put $\theta=DT/a^2$, $x_i=\sqrt{\theta}/r_i$. The inverse identity for each sphere yields

$$
Q_i=\int_0^1 k_i(1-t)C_i(t)\,dt,\qquad
k_i(t)=6r_i x_i^2\sum_{n=1}^\infty e^{-n^2\pi^2x_i^2t}.
$$

Indeed the final mean rise in class $i$ is $Q_i/r_i$. Write $u_i=\int_0^1k_i=r_i U(x_i)$ with

$$
U(x)=1-\frac{6}{\pi^2}\sum_{n=1}^\infty
\frac{e^{-n^2\pi^2x^2}}{n^2}.
$$

The inverse kernel is positive. For any sharing law consistent with these diffusion equations and charge balance, $1\le P B$, where $B=\sum_i\alpha_i u_i=\sum_iw_iU(x_i)$. This first inequality needs no assumption of nonnegative **individual** currents, provided the histories give well-defined finite convolutions.

## 2. C28 · What the equivalent radius misses

**Proposition.** When all classes have the same surface rise, the peak infimum is $P_*=1/B$. At fixed $V,A_{\rm tot},D,T$ this value is strictly larger for any nontrivial finite radius distribution than for a single equivalent radius $a$.

To approach the bound, consider a common surface function rising linearly from zero over a short interval and then constant. Convolving its derivative with each $k_i$ gives bounded nonnegative class fluxes. At unit plateau their total charge tends to $B$. Scaling to unit charge proves the infimum. Equality requires $C_i=P_*$ almost everywhere, hence an initial inverse-square-root singularity in total flux. The endpoint is excluded by finite integrated squared current.

For the ordering, $U$ is strictly concave on $x>0$. For $x\ge1/(\pi\sqrt2)$, direct differentiation gives

$$
U''(x)=12\sum_{n\ge1}(1-2n^2\pi^2x^2)e^{-n^2\pi^2x^2}<0.
$$

Below that threshold, Poisson summation gives
$U'(x)=6(1+2\sum_{n\ge1}e^{-n^2/x^2})/\sqrt\pi-6x$.
The positive terms in $U''+6$ are proportional to $n^2 x^{-3}e^{-n^2/x^2}$, increasing there. Since $U''$ is negative at the threshold it is negative throughout. Finally $\sum w_i x_i=\sqrt\theta$, hence Jensen's inequality gives $B\le U(\sqrt\theta)$ with equality only for equal radii. This does not imply the same ordering at equal mass alone.

**Near-limit cost.** For common surface rise, the aggregated inverse kernel $K=\sum\alpha_i k_i$ satisfies $K(t)=A/\sqrt t+O(1)$ near zero and $K(t)\le A/\sqrt t$ with $A=3\sqrt{\theta/\pi}$. It is positive and decreasing. Therefore the [C27 lower test and matching ramp comparison](../sphere-limits/) apply with $K$ in place of $W$ and $B=\int K$. With $\delta=PB-1$,

$$
\inf \int_0^1 q^2=\frac{9\theta}{\pi B^2}\log(1/\delta)+O(1)
\quad\text{as }\delta\downarrow0 .
$$

At equal fractional slack from each population's own infimum, the leading coefficient increases by the square of the absolute peak ratio. This addresses total squared current. Internal redistribution can add losses not represented by that measure.

## 3. C29 · Two boundary conditions and a reference reversal

### Common surface concentration

Let $C_{\rm CC}$ be the highest common surface rise for $q=1$. The transform of the forward response is $\widehat G(p)=1/[p\widehat K(p)]$. The positive exponential expansion makes $\widehat K$ a Stieltjes function. The complete Bernstein and Stieltjes reciprocal theorem gives a nonnegative exponential spectrum for $G$ (Schilling, Song and Vondraček, *Bernstein Functions*, second edition, Theorems 6.2 and 7.3). There is no instantaneous term because $\widehat G(p)\to0$ as $p\to+\infty$. The constant mode is one. Thus constant-current surface rise increases and peaks at the terminal time.

For an analytical check define $L=\sum_i w_i/(15 x_i^2)$ and $\beta=\pi^2\min_i x_i^2$. Then

$$
1+L(1-e^{-\beta})\le C_{\rm CC}\le1+L .
$$

Indeed $\widehat K(p)=1-Lp+O(p^2)$ by expanding the series, so the integral of $G-1$ is $L$. All nonconstant rates are at least $\beta$ because $\widehat K$ is analytic and positive on the real interval $(-\beta,0)$ and has no zeros there. The Stieltjes inversion formula then excludes spectral mass there. Integrating each mode to time one gives the bounds.

At $\theta=1$ compare one radius to two radii $0.25a$ and $1.75a$ with equal area shares. The smaller particles hold 12.5% of the active volume. The direction of the reversal already follows from the nonoverlapping analytical ranges below.

| Population | Absolute peak infimum | Constant-current peak, solver | Range for peak ratio to constant current |
|---|---:|---:|---:|
| Single size | 1.00003 | 1.06667 | 0.93752–0.93754 |
| Equal-area pair | 1.02165 | 1.17893 | 0.86642–0.87170 |

The mixture raises the absolute floor by 2.16% and raises the leading squared-current coefficient by about 4.37%. Its relative peak reduction nevertheless appears about twice as large. See the [54 scenario calculations](../../projects/charging/results/population.csv), [constant-current comparisons](../../projects/charging/results/population_cc.csv) and [refinement checks](../../projects/charging/results/population_refinement.csv). At short times the spectral ranges can be broad. Small solver differences there should not be used to rank distributions.

### Equal flux per unit area

For identical nonnegative local flux on every sphere, the smallest sphere has the largest surface rise at each time. To see this, use the same radial length units for two radii $r<R$. A nonnegative boundary flux gives nonnegative radial derivative of the larger sphere solution by the maximum principle applied to the differentiated radial heat equation. Translate its outer shell inward as $v(\rho,t)=c_R(\rho+R-r,t)$. In the smaller ball

$$
v_t-\theta\Delta v=2\theta\left(\frac1{\rho+R-r}-\frac1\rho\right)
\partial_\rho c_R(\rho+R-r,t)\le0 .
$$

The boundary derivative matches and the initial values agree. At the center the translated function can have a cusp. The singular term is locally integrable and $\rho^2v_\rho\to0$, so comparison applies to the weak subsolution. The result extends from smooth to bounded nonnegative histories by approximation. The worst class therefore fixes the sharp infimum $1/u_{\min}$, with $u_{\min}$ the smallest $u_i$. Equivalently $rU(\sqrt\theta/r)$ increases with $r$ by strict concavity and $U(0)=0$.

At $\theta=0.1$ let 1% of the area belong to radius $0.25a$ and the remainder to $0.9975a/0.99$. The small class holds only 0.25% of the volume. The common-surface floor is 1.30292 and the equal-flux floor is about 4. The latter is sensitive to even a tiny positive weight because the metric is the maximum over all particles. This idealization does not establish how a real electrode partitions current. Signed equal flux can invalidate the comparison.

## 4. C30 · A prescribed time course of diffusivity

For a single sphere let $\bar D$ be the time mean, $\theta=\bar DT/a^2$ and $d(t)=D(t)/\bar D$ be positive, bounded above and away from zero, spatially uniform and specified independently of the current. Change the time variable to $s(t)=\int_0^t d(\tau)\,d\tau$. This maps the physical interval to $[0,1]$ and the imposed current to $v(s)=q(t)/d(t)$. The radial equation now has constant diffusivity. The flux boundary condition transforms by the same factor. Therefore

$$
\int v\,ds=1,\qquad \int q^2\,dt=\int d(t(s))v(s)^2\,ds.
$$

With no current ceiling the admissible transformed fluxes are unchanged. The absolute floor is independent of ordering. If $d(0+)$ exists, the leading logarithmic cost coefficient is multiplied by $d(0+)$, using the early-time localization in C27. The constant-current reference changes because it now drives the transformed problem with $1/d$.

In two equal physical halves with $d_1+d_2=2$, define $b=d_1/2$. Using the [C25 step response](../sphere-limits/) before dividing by $3\theta$, the two possible physical constant-current peaks are

$$
\frac{S(b)}{3\theta d_1},\qquad
\frac{S(1)/d_1+(1/d_2-1/d_1)S(1-b)}{3\theta}.
$$

Take the larger by the C26 step-end argument. For any rearrangement of a given diffusivity history the distribution of $1/d$ in the new clock is preserved because $ds=d\,dt$. At any observation time the convolution weight is the decreasing kernel on past ages and zero elsewhere. Its sorted values are bounded by those for the full interval. The Hardy–Littlewood rearrangement inequality therefore gives the largest possible peak when $1/d$ increases, attained at the terminal time. This maximizes the constant-current reference. Reversing the order minimizes the terminal value but can miss the minimum peak. The [counterexample](../../projects/charging/results/diffusivity_order.csv) at $\theta=0.1$ uses $d=0.25,1.75$ for equal durations. Splitting the slower half into 45% at the start and 5% at the end lowers the peak from 1.864 to 1.823 while raising the terminal value.

### A ceiling in physical time

At twice the mean physical current the transformed ceilings are $c_1=2/d_1$ and $c_2=2/d_2$. First solve C26 with constant ceiling $c_1$. Its candidate peak $P'$ in C25 units is at most $S(1)$. Cap contact occurs at $r<b$ since $c_1b=1$ and $S$ is strictly concave. For a smaller cap the same upper envelope still holds before $b$, and after $b$ the cap itself is the bound. Hence no two-phase solution can do better. Attainment must be checked separately.

The candidate inverse flux after contact is $c_1\int_0^r G(u)W(s-u)\,du$ in C25 notation. It decreases with $s$. If $c_2\ge c_1$ the candidate remains feasible. Otherwise, opposite ordering of $G(u)$ and $W(b-u)$ gives a sufficient test by the integral form of Chebyshev's inequality,

$$
v(b)\le P'\frac{B(b)-B(b-r)}{r}\le c_2 .
$$

If that test fails, a constant ceiling of $c_2$ throughout still gives a feasible upper bound. The numerical test uses the upper bracket for $P'$ and $r$. Both factors in the switch estimate are increasing in these arguments. The [27 comparisons](../../projects/charging/results/diffusivity.csv) use 4,096 bins. Three low-first cases at $\theta=1,3,10$ retain separate bounds. A failed sufficient test does not exclude the candidate.

| Diffusivity order at $\theta=0.3$ | CC reference | No-ceiling infimum | Minimum with ceiling 2 | Fractional reduction with ceiling |
|---|---:|---:|---:|---:|
| 0.5 then 1.5 | 1.14919 | 1.03250 | 1.03656 | 9.80% |
| Constant | 1.22196 | 1.03250 | 1.04955 | 14.11% |
| 1.5 then 0.5 | 1.41143 | 1.03250 | 1.08025 | 23.46% |

The largest relative reduction coincides with the **highest absolute minimum**. These histories are mathematical inputs. A common clock is unjustified if the current changes the diffusivity history through temperature, composition or gradients.

## 5. C31 · A finite interfacial penalty

This extension was developed after the [initial plan](../../projects/charging/MIXTURE_PLAN.md). Consider a shared scalar potential in concentration units, $Y(t)=C_i(t)+\kappa q_i(t)$, with the same nonnegative dimensionless $\kappa$ in each class. This is a local linear approximation with common equilibrium slope and area-specific interfacial resistance. A common potential alone need not imply common surface concentration.

### Two necessary lower bounds

Let $E_i=P-C_i$, $L_i=\int E_i$, $D_i=\int_0^1 k_i(1-t)E_i(t)\,dt$, $h_i=k_i(1)$. Then $Q_i=P u_i-D_i$, $D_i\ge h_iL_i$ and

$$
\int Y=P(1+\kappa u_i)-L_i-\kappa D_i\le P(1+\kappa u_{\min}).
$$

Comparing with the same expression using $L_i\le D_i/h_i$, then summing the charge capacities with area weights, yields

$$
P\ \ge\ \left[\sum_i\alpha_i\left(u_{\min}+
\frac{u_i-u_{\min}}{1+\kappa h_i}\right)\right]^{-1}.
$$

The formula requires only the upper surface cap and the coupling. It tends to the equal-flux floor as $\kappa$ grows. Individual redistributive currents are allowed.

Assume additionally $0\le C_i\le P$. For $\ell=L_i/P$ the smallest possible weighted deficit places all missing concentration at the earliest times because $k_i(1-t)$ is increasing. Thus $D_i/P\ge b_i(\ell)=\int_{1-\ell}^{1} k_i(z)\,dz$. From the potential constraint $D_i/P\ge u_i-u_{\min}-\ell/\kappa$ when $\kappa>0$. One function increases, the other decreases. Their intersection $\ell_i$ solves

$$
\ell_i+\kappa b_i(\ell_i)=\kappa(u_i-u_{\min}).
$$

This has a unique solution in $[0,1]$, with $\ell_i=0$ for $\kappa=0$. Replace each parenthesis in the first bound by $u_i-b_i(\ell_i)$ to obtain the stronger bound. The derivation permits each class to minimize its deficit separately. Compatibility across all times can impose a further cost.

### Numerical stress test

For the 1% area minority at $\theta=0.1$, compare [two analytical bounds and a radial calculation](../../projects/charging/results/population_kinetics.csv) to a [separate time-grid optimization](../../projects/charging/results/interface_grid.csv).

| $\kappa$ | Simple bound | Stronger bound | Grid optimum, 512 intervals | CC radial solution |
|---:|---:|---:|---:|---:|
| 0 | 1.30292 | 1.30292 | 1.30332 | 1.62883 |
| 1 | 1.49661 | 1.54707 | 1.82005 | 2.30675 |
| 10 | 2.47942 | 2.96819 | 3.27913 | 3.72818 |
| 100 | 3.69131 | 3.85766 | 3.90697 | 4.11704 |

At $\kappa=10$ the refined necessary floor increases by 0.489 over the simpler one. The grid estimate remains about 0.311 higher. Do not treat the estimate as a certified upper or lower bound for the continuous problem. The dimensionless kinetic parameters were selected for sensitivity and have no assigned material values.

**Radial check.** The [finite-volume code](../../projects/charging/scripts/population.cjs) uses the C25 shell balance with backward Euler. Each block solve has an affine dependence on that class's outer concentration. Eliminate the outer values using the linear interfacial equations and solve one scalar balance for $Y$ so that $\sum\alpha_i q_i=1$. Verify the potential equation, charge in each class, total inventory and signs for these constant-current cases. Compare 64 shells with 1,024 steps and 128 shells with 4,096 steps. The common-surface comparisons also include 32 shells. Report last changes as diagnostics, without assuming a convergence order or certifying continuum error.

**Independent check.** The [grid code](../../projects/charging/scripts/check_interface.py) uses a temporal convolution and a linear program. It solves the radial eigenvalue equation by Brent's method for 320 modes. Each class's response to piecewise constant local flux uses differences of its exact step function at grid times. For each interval solve the common potential and total flux equations at its right endpoint to form the causal response of every class to total input. Maximize mean total input with all endpoint rises at most one and nonnegative total currents. Scaling gives the minimum discrete peak at unit charge. Check primal and dual residuals and constant-current predictions independently over 64, 128, 256 and 512 intervals. Only aggregate metrics are retained. Instantaneous potential equality inside an interval is not enforced, and the solver permits redistribution. Grid agreement with the analytical bound at zero penalty provides a baseline.

## 6. Evidence and next decision

[Kirk et al.](https://doi.org/10.1137/20M1344305) analyze narrow and bimodal particle distributions. [Röder et al.](https://doi.org/10.1002/ente.201600232) and [Castro and Ocon](https://doi.org/10.1149/1945-7111/ad9d80) compare effective sizes for other electrode outputs. The [PyBaMM many-particle equations](https://github.com/pybamm-team/PyBaMM/blob/60648aa888a9129f1931e1450850f5212f5aefc7/docs/source/examples/notebooks/models/MPM.ipynb) use size-dependent interfacial currents at a shared potential. The [source map](../../research/prior-work.md#particle-populations-and-kinetics) records review depth and missing size data. We did not infer a particle distribution from a median or convert a number-weighted histogram without area and volume information.

Report active volume, accessible area, absolute peak and reference response together before ranking designs. Obtain size-resolved current data and an area-weighted distribution with traceable units. Test whether one linear interfacial coefficient fits both classes across held-out currents. If the equilibrium slope is near zero or the coefficient changes materially with state, compare a nonlinear model before transferring these bounds. A separate theoretical question is whether enforcing the common potential continuously closes the finite-penalty gap.

Particles here have no electrolyte gradients, size-dependent diffusivity, cracking, phase separation, hysteresis or thermal coupling. The tested cases establish no charge rate, safe threshold, lifetime change, material improvement, priority or patentability.
