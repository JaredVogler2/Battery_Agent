# How nonlinear must a voltage response be to explain four battery rests?

**Working paper · C20–C22 · 27 December 2026**

[Study plan](../../projects/charging/RESPONSE_PLAN.md) · [Original discrepancies](../voltage-compatibility/) · [Thermal checks](../voltage-mechanisms/) · [Reproduction](../../projects/charging/REPRODUCE.md#response-and-temperature-lag)

## Abstract

A constant plus a positive sum of decaying exponentials failed to fit four of 248 archived battery rests at an assumed ±0.1 mV per reading. We allow voltage to depend nonlinearly on such a relaxing internal variable. How much variation in voltage sensitivity is necessary? For two January records the largest secant slope must exceed the smallest by at least **12.06%** and **17.03%**, respectively. Explicit curves suffice with increases of **12.10%** and **17.06%**. The other two records require much less variation.

Adding a freely scaled, exponentially smoothed version of the logged temperature cannot by itself reconcile any of the four records. Even with that term, slope variation through 10% is insufficient on both strong cases. The result constrains a class of models. It cannot locate the source of a voltage change within the cell.

![Required voltage sensitivity and bounds with a first-order temperature filter](../../projects/charging/results/response.svg)

**Figure 1.** In A each point is the midpoint of a numerical bracket. In B an open endpoint marks an excluded ratio. Each solid endpoint uses an explicit feasible example. Neither interval represents sampling uncertainty. [Static results](../../projects/charging/results/response_summary.csv) · [Joint results](../../projects/charging/results/lag_joint.csv)

## 1. Internal state and voltage

[Fuller, Doyle and Newman (1994)](https://doi.org/10.1149/1.2054868) modeled relaxation driven by electrolyte gradients and charge-dependent solid potentials. [Yang et al. (2018)](https://doi.org/10.3390/en11123444) used a Nernst relation with time-dependent concentration polarization to extrapolate voltage. [Skurtveit et al.](https://doi.org/10.1021/acsmaterialslett.4c02058) observed structural relaxation in graphite and lithium iron phosphate. [Deng et al. (2024)](https://doi.org/10.1021/acsnano.3c09742) investigated redistribution within and among LFP particles. These comparisons use indexed abstracts plus a methods excerpt for Yang et al. Full texts need review.

Consider an unobserved variable

$$
u(t)=b+\sum_j m_j e^{-t/\tau_j},\quad m_j\ge0,\quad \tau_j>0,
$$

with unrestricted total amplitude. Let $v=h(u)$ for a time-independent increasing function. If its secant slopes are positive and bounded away from zero, a choice of internal units puts the slopes in $[1,R]$. The ratio $R$ is invariant to shifts and linear rescaling. A nonlinear redefinition of the internal variable can change it. We fix the form of that variable above.

At the logged times, in decreasing order of $u$, impose

$$
\Delta u_i\le v_i-v_{i+1}\le R\Delta u_i,\qquad \Delta u_i=u_i-u_{i+1}.
$$

Linear interpolation between successive points then suffices. We do not require a smooth equation of state. Each rest can have a separate function and spectrum. No charge state or electrode-specific derivative is inferred.

## 2. Minimum slope ratios · C20

The four exceptions have all 30 readings each through one hour. The other 244 C14 rests have verified linear fits at ±0.1 mV. Their minimum ratio is one. All comparisons use the endpoint in fitting and cannot assess predictive accuracy.

| ID | Record | ±0.05 mV | ±0.10 mV | ±0.20 mV |
|---|---|---:|---:|---:|
| 18 | January CH15, position 1 | 1.18729–1.18763 | 1.12069–1.12093 | 1.03139–1.03162 |
| 52 | January CH16, position 1 | 1.25303–1.25327 | 1.17032–1.17053 | 1.05258–1.05272 |
| 59 | January CH16, position 9 | 1.08865–1.08893 | 1.01537–1.01559 | 1 |
| 230 | April CH33, position 1 | 1.09113–1.09137 | 1.02873–1.02886 | 1 |

**Table 1.** Bounds on the infimum of feasible ratios, rounded outward. Unrounded widths are below 0.00033, inside the planned target of 0.02. The uncertainty in instrument accuracy matters more than this numerical precision. The four primary examples use four or five latent decays and interpolate the [voltage knots](../../projects/charging/results/response_knots.csv). Their local slopes need not be unique.

### Lower bound for every admissible function

Use a signed vector $d$ with zero sum and $d^\top u\ge0$ for every allowed signal. The [C14 verification](../voltage-compatibility/) proves this over all decay factors, correcting for actual times with preceding secants. Only the latent variable needs that correction.

Let $D_i=\sum_{j\le i}d_j$. Define $P(v)=\sum_i[D_i]_+\Delta v_i=p^\top v$ and $N(v)=\sum_i[-D_i]_+\Delta v_i=n^\top v$. Summation by parts gives

$$
0\le d^\top u=\sum_i D_i\Delta u_i\le P(v)-N(v)/R .
$$

If $y_i$ is the measured voltage with error at most $\delta$, a positive denominator gives

$$
R\ge\frac{N(y)-\delta\|n\|_1}{P(y)+\delta\|p\|_1}.
$$

Differencing the prefix weights before applying the error allowance accounts for voltage readings shared by adjacent intervals. Additional positive linear relaxation $z$ is covered since $u+z$ is in the latent class. Each slope of $h(u)+z$ against $u+z$ is a weighted average of a slope of $h$ and one. Opposing signed contributions require separate analysis.

### Upper bound from a feasible function

At a trial ratio the search adds an extra drop from zero through $(R-1)\Delta u_i$ between adjacent points to the linear C14 program. It refines decay factors near active nodes. Multipliers suggest lower-bound contrasts. Verification does not depend on convergence.

1. Enclose each candidate latent drop by $[A_i,B_i]$ with positive lower endpoint using integer interval powers at the observed times. Allow a positive latent scale $s$.
2. Require voltage drops in $[sB_i,sRA_i]$. For every pair of times the sum of minimum drops must be at most the measured difference plus $2\delta$. Choose the resulting upper limit on $s$ rounded down. Require the sum of maximum drops to be at least the measured difference minus $2\delta$ and each individual interval to be nonempty. Round the required ratio up.
3. Starting at the first voltage error interval, subtract each allowed drop interval and intersect with the next measurement interval. All intersections must stay nonempty. Backtrack to obtain consistent voltages at every knot. C14 supplies the two linear examples at ±0.2 mV.

## 3. Is a temperature lag enough? · C21 and exploratory C22

We also test

$$
y_i=h(u_i)+\alpha w_i+e_i,\quad |e_i|\le\delta,\quad
w_1=0,\qquad w_i=q w_{i-1}+(1-q)(T_i-T_1).
$$

The retention $q$ is constant within a rest and may take any value from zero to one. Zero recovers the instantaneous case and one gives a constant temperature term. The coefficient $\alpha$ is unrestricted. This index-based filter uses the logged temperature and a particular initial condition. It cannot model arbitrary thermal lag, unmeasured core temperature, time-varying sensor bias or a separate free startup transient. Actual times still enter the decay calculation.

**C21.** At $R=1$, no retention and no constant coefficient reconcile any of the four records at ±0.1 mV. This includes the planned absolute coefficient limits of 1 and 5 mV/°C. The result covers the logged input with numerical rounding. It does not override the [C17 sensitivity](../voltage-mechanisms/) to independent temperature shifts.

**C22.** After examining the separate checks we combined both effects and selected additional contrasts and ratios to test. These intervals are conservative. The lower endpoints are strictly excluded. Upper endpoints are achieved or rounded up.

| Record | Excluded through | Example fits by | Temperature term for the example |
|---|---:|---:|---|
| 18 | 1.100 | 1.12093 | Zero |
| 52 | 1.100 | 1.14836 | Retention 0.65, coefficient −3.6 mV/°C |
| 59 | 1.002 | 1.01559 | Zero |
| 230 | 1.010 | 1.02886 | Zero |

**Table 2.** For ID 52 a lagged term admits a response with less slope variation than Table 1 permits without it. This is a mathematical example. Its coefficient has no independent calibration. The other examples reuse zero temperature coefficient and do not determine the optimal lag.

### How we checked continuous ranges

For each contrast set $a=Rp-n$. The bound in Section 2 gives $a^\top h(u)\ge0$. Put $w=(1-q)f(q)$ where $f_i$ is the sum of $q^{i-j}(T_j-T_1)$ over $2\le j\le i$. Its degree is at most 28. For either sign $\sigma$ of the coefficient and any retention interval, compute a lower bound $m$ on

$$
\sigma a^\top f(q)-2\eta\|a\|_1\sum_{k=0}^{28}q^k .
$$

The retained temperature differs from the logged value by at most $\eta=10^{-7}$ °C. The factor two allows rounding of the sample and initializing temperature. Convert to Bernstein coefficients, round downward and bisect intervals with exact integer operations. The minimum coefficient bounds the polynomial from below. Every compatible signal then requires

$$
-a^\top y-\delta\|a\|_1+x m\le0,\qquad x=|\alpha|(1-q)\ge0 .
$$

The same $x$ must satisfy all contrasts on that interval. Opposing lower and upper requirements or a single impossible inequality exclude the interval. At $q=1$ the true multiplier is zero and the check even allows all nonnegative multipliers. The [partitions](../../projects/charging/results/lag_partitions.csv) cover both signs and every retention value. Search probes, some extreme, only propose contrasts. The inequalities are independent of any assumed physical plausibility of those probe values.

## 4. Decision and limits

Retain the slope bounds as a benchmark for proposed physical explanations. Test the predicted range of voltage sensitivity using independently measured potential curves and thermal response. To evaluate prediction, freeze a response function before scoring held-out cells and different current histories. C20 permits each trace its own function and cannot show transfer.

The same charge bin contains all four records. They were selected for previous failures, and CH33 was in an unused folder. Sensor accuracy, initial inventory and history remain uncertain. A flexible map can absorb unmodeled effects. These data alone do not identify phase transitions or plating. This AI-assisted draft needs human review, source-rights checks, independent reproduction and a fuller literature comparison. No operating change, physical performance gain, novelty claim or filing follows from the analysis.
