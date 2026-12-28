# How long must an ideal uptake trace be to distinguish a mixture?

**Theoretical working paper · C45 · 28 December 2026**

[Analysis and certificates](../../projects/charging/scripts/uptake_horizon.py) · [Numerical bounds](../../projects/charging/results/uptake_horizon.csv) · [Tests](../../projects/charging/tests/test_uptake_horizon.py) · [Full-curve comparison](../uptake-amplitude/)

## Abstract

For a spherical concentration step, consider a known mixture of diffusion times and a homogeneous alternative with unknown rate and amplitude. How much bounded reading error can be tolerated before the two explanations overlap? We prove that the optimal tolerance increases strictly with observation duration. Three observations capture all the discrimination of a continuous trace. A free baseline raises the count to four, including time zero. We derive the exponentially small short-duration limit and its first correction. The correction distinguishes the two baseline assumptions.

For a synthetic equal-weight mixture of diffusion times 0.25 and 2.25, a 2% error allowance on each explanation puts the critical observation horizon at approximately 0.590536 with known baseline or 0.935556 with free baseline. For the narrower mixture 0.5 and 1.5 even the entire curve cannot overcome 1% error. All times are in the same reference unit as the diffusion times. These are limits under an ideal model.

## 1. Question and assumptions

Use the classical spherical step solution from J. Crank, *The Mathematics of Diffusion*, 2nd ed. (1975), chapter 6. Domains have uniform initial concentration, independent diffusion at constant diffusivity and a common prescribed concentration step at the surface. A domain's diffusion time is $\tau=L^2/D$ for radius $L$ and diffusivity $D$. Use active-volume weights and a nonconstant distribution supported on $[a,b]$, where $0<a<b<\infty$. Write

$$
G(z)=1-\frac{6}{\pi^2}\sum_{n\ge1}\frac{e^{-n^2z}}{n^2},
\qquad F_r(t)=G(\pi^2rt),\qquad M(t)=E F_{1/\tau}(t).
$$

Compare the known reference $M$ to $B(t)=o+gF_r(t)$ with $r,g>0$ and offset $o=0$ or $o\in\mathbb R$. Time zero and reference step units are known. On $[0,T]$ define

$$
d(T)=\inf_B\max_{0\le t\le T}|M(t)-B(t)|,\qquad
\epsilon_*(T)=d(T)/2.
$$

With closed error boxes of radius $\epsilon$ at every observation under **each** explanation, separation is possible precisely when $\epsilon<\epsilon_*(T)$. At equality a midpoint trace fits both explanations since a minimizer exists. The threshold for an allowance applied only to the homogeneous fit against exact reference values is $d(T)$.

[C41](../path-spread/) introduced both synthetic examples. The labels mean_time and mean_length indicate which moment matched a unit reference there. Here the homogeneous model can adjust its rate freely. [C43](../uptake-timing/) treated known amplitude and [C44](../uptake-amplitude/) allowed unknown amplitude and offset on the full curve. This analysis extends C44 to bounded durations. The kernel and alternation arguments use classical ideas from Karlin and Studden, *Tchebycheff Systems* (1966), Karlin, *Total Positivity*, vol. 1 (1968), and Rice, *The Approximation of Functions*, vol. II (1969). The literature review is preliminary.

### Scope relative to earlier work

[Loughlin, Derrah and Ruthven (1971)](https://scispace.com/papers/on-the-measurement-of-zeolitic-diffusion-coefficients-25v84c4syl?utm_source=chatgpt&utm_medium=tool) related departures from a single spherical diffusion curve to measured zeolite size and shape distributions. [Berens and Huvard (1981)](https://scispace.com/papers/particle-size-distribution-of-polymer-powders-by-analysis-of-4hpdq8aqcj?utm_source=chatgpt&utm_medium=tool) fitted fractions of polymer powders of different diameters from sorption curves. The physical effect of a size distribution and inverse fitting of a mixture have long precedents.

Earlier work also covers [nonlinear uniform approximation of exponential curves](https://scispace.com/papers/vector-valued-approximation-and-its-application-to-fitting-nk9wqi03vk?utm_source=chatgpt&utm_medium=tool), [spacing observations to distinguish competing models](https://scispace.com/papers/optimal-design-for-model-discrimination-choosing-the-best-4sx1zxkews?utm_source=chatgpt&utm_medium=tool) and [support points for exponential regression discrimination](https://scispace.com/papers/optimal-discrimination-designs-for-exponential-regression-9fn13cc1po?utm_source=chatgpt&utm_medium=tool). The last record is listed as posted content. The candidate contribution here is narrower. We characterize the optimal **finite-duration uniform error for this spherical kernel**, with a competing free gain and optional offset, and derive its first baseline-dependent short-time correction. The contact points depend on the specified distribution and horizon. One set of three or four fixed times is not asserted to work optimally for all mixtures.

We screened SciSpace records and abstract excerpts on 28 December 2026 using two questions.

- How does a particle size distribution affect the transient uptake curve and fitted diffusivity in diffusion-controlled sorption in spherical particles compared with a single radius?
- What are the best uniform approximations and optimal experimental designs for discriminating between a mixture of exponential decay curves and a single decay with unknown amplitude and offset?

These excerpts cannot establish novelty. Full-text comparison should address variation-diminishing kernels, nonlinear minimax approximation, sorption kinetics and experimental design. The [companion determinant proof at a fixed revision](https://github.com/JaredVogler2/Battery_Agent/blob/56571977d80ca28ccc64343f8430e807cf420c5b/manuscripts/uptake-amplitude/README.md#5-proof-of-the-kernel-property) supplies the analytic input for the contact count.

## 2. A finite duration has a unique best fit

**Theorem.** For each $T>0$ there is a unique minimizer. Its residual $R=M-B$ reaches its maximum magnitude at exactly the following points, with $0<x<y<T$.

| Baseline | Times | Residuals |
|---|---|---|
| Known | $x,y,T$ | $d,-d,d$ |
| Free | $0,x,y,T$ | $-d,d,-d,d$ |

On these points alone the best error is already $d(T)$. Additional observations cannot increase this separation. Both $d(T)$ curves are continuous and strictly increasing, with the free-baseline curve strictly below the known-baseline one at every positive finite $T$.

**Kernel input.** [C44, sections 2 and 5](../uptake-amplitude/) proves strict negative signs for all order-two and order-three determinants of the spherical kernel with increasing times down the rows and increasing rates across columns. This holds separately for positive cumulative responses, successive disjoint increments and derivatives with respect to log time. Consequently the ratio of a later response to an earlier one strictly decreases with rate. Three such responses of a nonconstant mixture cannot be matched by a single positive multiple of the kernel. Indeed dividing three rows by the first gives $1,X,Y$ with $Y$ strictly convex in $X$. Reweighting the mixture by its first response and applying Jensen shows that a fit to responses 1 and 2 underpredicts 3. Thus the rates matching successive pairs obey $r_{12}>r_{23}$ for all three types of response.

**Existence.** For fixed $T$ put $u=M/M(T)$ and $H_r=F_r/F_r(T)$. At each interior time $H_r$ increases in $r$, and $u$ is an average of $H_r$ weighted by the terminal responses. A rate outside $[1/b,1/a]$ can be moved to the nearest endpoint keeping $c=gF_r(T)$ fixed. This moves $H_r$ toward $u$ everywhere. The new residual lies between the old one and $M-o-cu$, an affine function of $u$ with the same endpoint residuals. The maximum error cannot increase.

Take $c=M(T)$ and $o=0$. Choose the rate matching $H_r=1/2$ at the time where $u=1/2$, possible by the weighted average. Strict monotonicity in time makes the maximum error $e<M(T)/2$. Any fit with error at most $e$ has $|o|\le e$ and $|c-M(T)|\le2e$. Together with the rate restriction this gives a compact search set with $c>0$. There is a minimum, positive by the three-response property.

**Alternation.** The derivative of $R$ has at most two positive zeros. Three would violate the three-response property for log-time derivatives. At a best fit the signed contacts must alternate at least twice for known baseline and three times for free baseline. To see this, put $F=F_r$ and $f=dF/d\log t$. By C44, $f/F$ strictly decreases and $f$ is strictly concave as a function of $F$. Perturbing gain and log rate gives any first-order change in the span of $F,f$. This matches any sign pattern with at most one change on the positive contacts. A free offset adds a constant, allowing two changes by subtracting a secant from $f$ through intermediate points and choosing the overall sign. Fewer changes then need only an affine function of $F$. Matching the residual signs strictly would improve the fit by a sufficiently small perturbation, using continuity near the finite contacts and compactness elsewhere. The artificial rate restriction used for existence does not constrain perturbations in the original problem.

Only the endpoints and at most two interior extrema can be contacts. The initial residual vanishes for known baseline. This forces the stated times. To determine sign, use the three cumulative responses in the first case, or three successive increments between the four contacts in the second. The signs $-,+,-$ of mixture minus fit on these responses would give $r_{12}<r<r_{23}$ by the ratio test, impossible. Thus the terminal residual is positive.

**Optimality and uniqueness.** For any trial curve giving the indicated alternating signs, no rival can have strictly smaller maximum error than the smallest contact magnitude. Otherwise their difference would alternate strictly across the three responses. The ratio of two homogeneous responses is strictly monotone across these rows when rates differ and constant at equal rates. This precludes alternation. Even weak signs $+,-,+$ for a rival minus an optimal fit force identical rates and gains. With free baseline the offset then agrees by the opposite contact signs. The same argument proves finite-set optimality. Equality between the two baseline minima would make a zero-offset fit optimal with free baseline, contradicting the required contact at zero.

**Dependence on duration.** Compactness as above applies locally uniformly in $T$ upon scaling time to $[0,1]$. A fixed strictly sub-half-error trial at a given horizon remains so in a sufficiently small neighborhood. The minimum therefore varies continuously. Equal minima at $T_1<T_2$ would give the same fit by uniqueness. Its terminal contact at $T_1$ would become a third interior extremum, impossible. Moreover, writing $d_\infty$ for the full-curve minimum,

$$
0<d_\infty-d(T)\le 1-M(T)\le e^{-\pi^2T/b}.
$$

The finite-horizon residual continues increasing beyond $T$ because both derivative zeros have already occurred. Its further increase is bounded by that of $M$ since $B$ increases. The last bound uses the positive series weights summing to one. This controls the remaining benefit of extending an already long trace.

## 3. How rapidly short traces lose discrimination

For a **finite** nonconstant mixture let $a$ be its smallest time and $w>0$ its mass there. Put $q=a/T$ and use $s=\sqrt2-1$ for known baseline or $s=1/2$ for free baseline. Write $C=1/(1-s)$. As $q\to\infty$,

$$
\boxed{\displaystyle
\epsilon_*(T)=\frac{3w}{2\sqrt\pi}\,q^{-3/2}e^{-q}
\left[1-\frac{3/2+C(1+\log(q/C))}{q}
+O\!\left(\frac{\log^3 q}{q^2}\right)\right].}
$$

The leading term is identical under either baseline assumption. The ratio of free to known tolerance first falls below unity by $(1-1/\sqrt2)(\log q)/q+O(1/q)$. This is an asymptotic statement for a fixed mixture. For moderate $q$ the certified table below is preferable.

**Proof.** By the Poisson summation formula in C44, with $c=6/\sqrt\pi$,

$$
G(\pi^2u)=c\sqrt u-3u+P(u),\qquad
P(u)=c\int_0^u x^{-1/2}\sum_{n\ge1}e^{-n^2/x}\,dx .
$$

Write $L(t)=E P(t/\tau)$. The first image at the fastest time dominates. Substituting $z=1/x-q$ in that integral gives

$$
L(T)=wcq^{-3/2}e^{-q}
\left[1-\frac{3}{2q}+O(q^{-2})\right],
\qquad
W(v)=\frac{L(Tv^2)}{L(T)}
=v^3e^{-q(v^{-2}-1)}(1+O(1/q)).
$$

The second estimate is uniform for $0<v\le1$. The first image contributes the factor $\int_0^\infty e^{-z}(1+z/q)^{-3/2}dz$, with the expansion above by Taylor's theorem. Other images and slower times are exponentially smaller because of the fixed gap. Also $W$ is increasing and convex in $v$ since differentiating the integral cancels the inverse square root and leaves positive increasing exponentials.

**Reducing to a quadratic.** Write $\mu=E\tau^{-1/2},\ \nu=E\tau^{-1}$. For any bounded coefficients of $p(v)=p_0+p_1v+p_2v^2$ with $p_0=0$ if required, take

$$
o=L(T)p_0,\qquad g\sqrt r=\mu+\frac{L(T)p_1}{c\sqrt T},
\qquad gr=\nu-\frac{L(T)p_2}{3T}.
$$

These define positive $g,r$ for large $q$. The rate tends to $(\nu/\mu)^2<1/a$, so $gP(rTv^2)/L(T)$ is uniformly exponentially small. Therefore $R(Tv^2)/L(T)=W(v)-p(v)$ up to an exponentially small term. It suffices to exhibit one near-optimal trial with alternating contacts. This avoids assuming that every near-optimal fit admits a uniform parameter expansion.

**The terminal layer.** Define

$$
y=1-\frac{\log(q/C)}{2q},\quad z=y-\frac{1}{2q},\quad
e=\frac12\left(\frac{z(1-s)}{1-sz}\right)^2,\quad
p(v)=e\left[2\left(\frac{v-sz}{z(1-s)}\right)^2-1\right].
$$

Then $p(0)$ is zero or $e$ as required, $p(sz)=-e$, $p(z)=e$ and $p(1)=1-e$. At $y$, expansion and direct differentiation of the integral for $W$ give

$$
W(y)=C/q+O(\log^2q/q^2),\qquad W'(y)=2C+O(\log^2 q/q).
$$

Indeed $q(y^{-2}-1)=\log(q/C)+O(\log^2q/q)$ and $W'(y)=2q e^{-q(y^{-2}-1)}(1+O(1/q))$. The quadratic satisfies $p(y)=e+C/q+O(\log q/q^2)$ and $p'(y)=2C+O(\log q/q)$. Hence at $sz,y,1$, adding zero first for free baseline, the residual alternates with magnitudes $e+O(\log^2q/q^2)$ in units of $L(T)$. This gives the lower bound by Section 2.

For the upper bound, on $[0,z]$ we have $|p|\le e$. Here $W$ is exponentially small up to $v=0.9$, and $p$ is positive from 0.9 to $z$ for large $q$, where $W\le W(y)=O(1/q)$. On $[z,1]$ use the tangent of $W$ at $y$ as a lower bound. The derivative difference at $y$ times the interval length is $O(\log^3 q/q^2)$ and $p''$ is bounded. Thus $W-p\ge-e-O(\log^3 q/q^2)$. For the upper side, the chord of $W$ from $z$ to 1 has slope tending to infinity and eventually exceeds $p'$ in slope throughout. Therefore $W-p\le W(1)-p(1)=e$ there. We have proved $d(T)/L(T)=e+O(\log^3 q/q^2)$. Expanding $e$ proves the formula.

## 4. Certified examples

The two mixtures use equal active-volume weights. Entries are critical errors **per reading** as fractions of the reference step, rounded for display. The full-curve row uses C44.

| Horizon | 0.5, 1.5 known | 0.5, 1.5 free | 0.25, 2.25 known | 0.25, 2.25 free |
|---:|---:|---:|---:|---:|
| 0.025 | 6.8723e−12 | 6.6386e−12 | 3.3801e−7 | 3.2070e−7 |
| 0.1 | 0.00008514 | 0.00007879 | 0.00159275 | 0.00144779 |
| 0.2 | 0.00130277 | 0.00118323 | 0.00732928 | 0.00660863 |
| 0.5 | 0.00556368 | 0.00503733 | 0.01850416 | 0.01651636 |
| 1 | 0.00685030 | 0.00622111 | 0.02261617 | 0.02015264 |
| 2 | 0.00690946 | 0.00627668 | 0.02313708 | 0.02061540 |
| Full | 0.00690954 | 0.00627676 | 0.02314366 | 0.02062125 |

By strict increase there is at most one horizon where $\epsilon_*(T)$ equals a specified allowance. Each number below is the center of a certified bracket of radius $10^{-8}$. Guaranteed separation requires a duration **strictly above** the true crossing. A dash means the full curve cannot reach that tolerance.

| Allowance | 0.5, 1.5 known | 0.5, 1.5 free | 0.25, 2.25 known | 0.25, 2.25 free |
|---:|---:|---:|---:|---:|
| 0.1% | 0.18203923 | 0.18811154 | 0.08626633 | 0.08872565 |
| 0.5% | 0.43749515 | 0.49475571 | 0.16081906 | 0.16970953 |
| 1% | — | — | 0.24871697 | 0.27157402 |
| 2% | — | — | 0.59053599 | 0.93555643 |

For the wider mixture the free baseline costs about 4% in duration at 0.1% allowance and about 58% at 2%. The latter lies close to the free-baseline ceiling. The duration penalty can be substantial even when the loss in ultimate tolerance is modest.

### Verification

The [CSV](../../projects/charging/results/uptake_horizon.csv) has 60 fixed horizons and both sides of 12 crossings. A decimal Newton solve proposes interior contacts, rate, gain and error. For inverse searches the horizon replaces the fixed target error among the unknowns. The checker uses only the rounded proposals and rational bounds, independently of convergence accuracy.

* The fields z1 and z2 are exact rational trial locations in $z=\pi^2t$ units. The fields time_1 and time_2 are rounded displays. The terminal horizon uses $t$ units. Trial coefficients describe a comparison curve. Only the lower and upper tolerance fields certify the optimized value.
* The checker uses [C39 integer exponential bounds](../../projects/charging/scripts/diffusivity_order.py), [C43 series enclosures](../../projects/charging/scripts/uptake_timing.py), the [C44 derivative tail](../../projects/charging/scripts/uptake_amplitude.py) and a Machin-series interval for $\pi^2$. The terminal argument is enclosed with that interval. The smallest signed alternating residual provides the lower bound for every fit.
* Opposite derivative signs at relative offsets $\pm10^{-9}$ around both trial locations certify the two stationary-point brackets. Section 2 excludes any further extrema. For the residual in $z$ units, $|R''(z)|\le(1+g)/z^2$ since $x^2e^{-x}\le4/e^2<1$ in each spherical mode and their weights sum to one. Taylor's theorem with the enclosed central slope bounds deviations over each bracket. Including both endpoints gives the uniform upper bound. The critical error intervals after division by two and outward rounding have width at most $3\times10^{-18}$ in reference units.
* Tests independently compare a direct eigenfunction series, check common time rescaling and the tail and crossing inequalities, reject invalid witnesses and exercise the short-time correction against the scaled first image. The numerical short-time test is a check on the expansion. The finite-horizon certificates use the full spherical series.

~~~sh
python3 projects/charging/tests/test_uptake_horizon.py
python3 projects/charging/scripts/uptake_horizon.py
~~~

The second command checks the saved CSV byte for byte. Add --write to regenerate it. Python standard library only.

### Independent short-duration calculation

Run `python3 projects/charging/tests/short_uptake.py` for the following comparison. The [second solver](../../projects/charging/tests/short_uptake.py) uses the original spherical eigenfunction sum with up to 480 decimal digits and scalar updates for rate and extrema. It avoids the image expansion in the fit. It agrees with all six overlapping certified intervals. At $q=320$, another 30 digits change the tolerance by less than $10^{-18}$ relatively. Each entry shows fitted tolerance divided by the leading term, followed by the corresponding two-term prediction. Both mixtures agree at the displayed precision for these rows.

| $q=a/T$ | Known baseline, fit / prediction | Free baseline, fit / prediction |
|---:|---:|---:|
| 80 | 0.887587 / 0.877816 | 0.875692 / 0.864028 |
| 320 | 0.963087 / 0.962058 | 0.958604 / 0.957343 |
| 1,000 | 0.986061 / 0.985914 | 0.984254 / 0.984071 |

At $q=20$ the expansion underestimates the full tolerance by about 11–13%. At $q=1000$ it agrees to within 0.019%. Use the full series to make decisions at moderate durations. The high-precision checks are numerical evidence for the limiting formula. Only the separate rational calculations give the certified intervals.

## Decision and limits

Report observation duration with any amplitude-uncertain claim of distinguishability. Under the model, increasing observation density at a fixed duration cannot surpass the stated threshold. The optimum for free baseline uses the initial level. Excluding that level or imposing an earliest observation time can change attainability. The two examples assume a fixed known reference shape and absolute time scale. Unknown origin, finite surface kinetics, variable diffusivity, correlated discrepancy, and errors in the reference distribution can alter the comparison. Rejecting a homogeneous response does not recover the underlying distribution or establish a particular material mechanism. No empirical cell observations enter this work. A next test is to combine bounded independent gain information with a positive earliest observation time.
