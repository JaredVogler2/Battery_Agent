# What five early voltage readings can tell us about an hour of relaxation

**Working paper · C10 · 27 December 2026**

[Analysis plan](https://github.com/JaredVogler2/Battery_Agent/blob/28845f7bcf99b4572d85bb19c2dd66776688cb9c/projects/charging/IDENTIFIABILITY_PLAN.md) · [Exact calculation](../../projects/charging/scripts/recovery.cjs) · [Search on measurements](../../projects/charging/scripts/ambiguity.cjs) · [Reproduction](../../projects/charging/REPRODUCE.md#aged-cells-and-forecast-limits)

## Abstract

Consider a relaxation voltage given by an unknown constant plus a nonnegative mixture of exponential decays. Suppose their initial amplitudes sum to at most $A$. We ask for the smallest worst-case error of **any** forecast of the voltage at 60 minutes from exact observations at 2, 4, 6, 8 and 10 minutes. For $A>0$, we bound this error between $0.100598372745 A$ and $0.100598372746 A$ using integer arithmetic. The lower bound comes from two curves with exactly equal early values. The upper bound uses a polynomial enclosure over every positive decay time.

Separately, we searched a restricted two-exponential model on 248 published battery rests. With a hypothetical ±0.1 mV tolerance and a 200 mV cap, 190 rests admitted two fits with one-hour values more than 2 mV apart. In 179 of those, a fit was also compatible with the measured endpoint. This identifies a limitation of a guarantee based on early voltage alone. Additional physical information or calibration can narrow the class. No physical test was shortened here.

![Two curves with identical early observations diverge at one hour, alongside two fits to an April measurement](../../projects/charging/results/ambiguity.svg)

**Figure 1.** A shows the exact construction at $A=200$ mV. B is an illustrative large-gap case selected after analysis. At each of five early times the two fitted curves in B lie within 0.1 mV of the reading. They differ by 24.00 mV at an hour. The diamond is the recorded change from ten minutes to one hour, −3.891 mV. The extreme fits need not predict the observed endpoint. Intermediate plotted values show model curves.

## 1. Why ask about a worst case?

A forecast can have small average error in one study and large errors outside its calibration range. That happened in a [transfer test with a spherical diffusion model](../../projects/charging/PARTICLES.md). A separate [April check](../../projects/charging/AGED.md) used the same decay times on records labeled aged. Those tests evaluate particular estimators. Here we ask whether a different estimator could **guarantee** small error with only five samples and a broad model constraint.

Let $\Delta=120$ seconds, $x=\exp(-\Delta/\tau)$ and

$$
V_k=b+\int_0^1 x^k\,d\mu(x),\qquad \mu\ge0,\quad \mu([0,1])\le A .
$$

Each atom has a decay time $\tau$ and amplitude equal to its mass. The unknown offset $b$ may differ across curves. The time-zero voltage is unobserved. The bounds below use interior atoms for the examples and a closed interval for the upper bound. They hold also for arbitrary finite mixtures with unrestricted positive time constants. We do not assume the equilibrium voltage or the total mass is known exactly.

For $Y=(V_1,\dots,V_5)$ define the best worst-case absolute error

$$
E(A)=\inf_g\ \sup_{b,\mu}|g(Y)-V_{30}|.
$$

The infimum includes nonlinear predictors. This is a deterministic error in the stated function class. It differs from a sample average, confidence interval or statement about all real cells.

## 2. Exact lower and upper certificates

**Result.** For five equally spaced observations as above,

$$
0.100598372745\le E(A)/A\le0.100598372746.
$$

At a hypothetical $A=200$ mV, this is a worst-case error of approximately **20.12 mV**, even with exact samples. The proof does not require exact exponential or logarithm evaluation.

### 2.1. Lower bound from two indistinguishable inputs

Take the following five numbers as exact terminating decimals.

$$
(x_1,x_2,x_3,x_4,x_5)=(0.088089951054,0.318743143763,0.604068364951,0.838129020380,0.963550664180).
$$

Let $P(x)=\prod_{i=1}^5(x-x_i)$ and set

$$
v_i=\frac{1}{x_i(1-x_i)P'(x_i)},\qquad
w_i=\frac{v_i}{\sum_{j:v_j>0}v_j},\qquad M_k=\sum_i w_i x_i^k.
$$

The positive weights sum to 1 and the negative magnitudes sum to approximately 0.52829, checked to be below 1 by exact integer comparison. Define the first curve using amplitudes $A[w_i]_+$ and offset $-AM_1$. Use $A[-w_i]_+$ and zero offset for the second. A common voltage shift may be added freely. Their difference at step $k$ is $A(M_k-M_1)$.

For $k=1,\dots,4$ the difference $M_k-M_{k+1}$ is proportional to $\sum_i x_i^{k-1}/P'(x_i)=0$. To see this, interpolate the polynomial $x^{k-1}$ on the five nodes and compare the coefficients of $x^4$. Thus all five inputs coincide. At step 30 the two curves differ by $A|M_{30}-M_1|$. Any prediction must miss at least one by half this distance. The [integer check](../../projects/charging/scripts/recovery.cjs) clears the node denominators and rounds that half-distance down at scale $10^{12}$.

### 2.2. Upper bound by enclosing a polynomial

Take $q(x)=\sum_{i=1}^5 c_i x^i$ with the following exact integer numerators over $10^{15}$.

| Power | Numerator |
|---:|---:|
| 1 | 5452669718065234 |
| 2 | −47288873567626844 |
| 3 | 143553951165504500 |
| 4 | −177900446282702550 |
| 5 | 77182698966759660 |

They sum to $10^{15}$, so the constant offset cancels in the error of $\sum c_i V_i$. Over the closed interval $[0,1]$ the residual satisfies

$$
L=-10^{-12}\le q(x)-x^{30}\le0.201196745491=U.
$$

We enclose the residual in the Bernstein basis of degree 30. The coefficient at index $j$ is

$$
\beta_j=\sum_{k=1}^5 c_k\frac{\binom{j}{k}}{\binom{30}{k}}-\mathbf1_{j=30}.
$$

For $j<k$ use zero in the numerator. The Bernstein basis is nonnegative and sums to one, so the coefficient range bounds the polynomial. Bisect at the midpoint using de Casteljau subdivision whenever this range exceeds the stated enclosure. Exact integer arithmetic with common denominators verifies the bound on 86 terminal intervals, with maximum subdivision depth 19. The test covers the full interval between nodes.

Since $L\le0\le U$ and the mass is at most $A$, the error before centering lies in $[AL,AU]$. The estimator $\sum c_i V_i-A(L+U)/2$ therefore has absolute error at most $A(U-L)/2$. This proves the upper bound. Candidate coefficients and nodes were obtained by alternately fitting equal residual peaks and troughs and updating the stationary points. The displayed certificates can be verified without trusting that search.

**Noise caveat.** The sum of the absolute coefficients exceeds 451. Independent bounded perturbations of size 0.1 mV could add over 45 mV to the worst-case error of this particular estimator. The upper certificate addresses exact inputs. It is unsuitable as an unqualified voltage estimator for noisy cells.

[Certificate](../../projects/charging/results/recovery_certificate.csv) · [Illustrative amplitudes and time constants](../../projects/charging/results/recovery_nodes.csv) · [Sample values](../../projects/charging/results/recovery_example.csv)

## 3. Measurement-specific checks under bounded error

The preceding example uses three modes on one side and two on the other. For a more restrictive empirical test, allow **at most two modes per curve**. Each curve has its own parameters. Fix the initial amplitude cap at 200 mV and use time constants of 60, 120, 180, 240, 360, 480, 600, 900, 1200, 1800, 3600, 7200 and 14400 seconds. These choices are assumptions for testing sensitivity. We have no independent instrument certificate justifying the tolerances and no evidence that every record belongs to this class.

Use the [January records](../../manuscripts/pulse-accounting/) and [April files](../../projects/charging/AGED.md) with the same eligibility rules as the earlier studies. They give 69 fast, 107 slow and 72 April rests. These are repeated observations in seven channel files from two experiments in January and one in April. Use actual early sample times and nominal 3600 seconds for prediction. The reference reading is within 0.1 seconds of that endpoint. Subtracting the ten-minute reading from every voltage changes only the unconstrained intercept. The original reading errors can still vary independently within the stated bound.

For each pair of time constants, intersect the constraints

$$
|d+m\exp(-t_i/\tau_1)+n\exp(-t_i/\tau_2)-y_i|\le\delta,\qquad
m,n\ge0,\quad m+n\le200\ \text{mV}
$$

at the five early readings. The hour forecast is linear in $(d,m,n)$. We enumerate triples of active planes to obtain extreme forecasts over the feasible polytope for each pair, then retain two curves giving the largest separation overall. The code shrinks the tolerance and amplitude cap by $10^{-6}$ mV for rounding margin, skips nearly singular systems and directly rechecks the saved coefficients. We count a gap above $2.000001$ mV as a witness against a guaranteed 1 mV error. A smaller separation gives no general guarantee outside the search.

**Held-back endpoint check.** Only after choosing these curves do we compare the measured hour voltage with each feasible pair's interval expanded by $\delta$. The union may have gaps. Compatibility means at least one fit, potentially a third curve, simultaneously fits the five readings and the endpoint. A second implementation eliminates the intercept by requiring residual spread at most $2\delta$ and clips the amplitude triangle by each resulting pairwise inequality. Using unshrunk limits, the two methods agreed on early and full feasibility in all 992 cases. These numerical checks are separate from the exact proof.

| Tolerance per reading | No early fit found | Fit without a gap above 2 mV | Gap above 2 mV | Hour compatible | Both gap and hour compatible |
|---:|---:|---:|---:|---:|---:|
| ±0.05 mV | 54 | 87 | 107 | 91 | 80 |
| ±0.10 mV | 29 | 29 | 190 | 180 | 179 |
| ±0.25 mV | 4 | 4 | 240 | 214 | 214 |
| ±0.50 mV | 2 | 0 | 246 | 241 | 241 |

At ±0.1 mV the median separation among the 219 early fits was 11.65 mV. Removing both time constants longer than one hour in an additional sensitivity left the count of 190 unchanged. The largest January charge bin deserves caution. Only 9 of 27 rests there admitted early fits, and only one also matched the endpoint. Failure of the model class can dominate uncertainty within it.

| File | Rests | Early fits | Gap above 2 mV | Hour compatible | Both |
|---|---:|---:|---:|---:|---:|
| January fast 15 | 34 | 33 | 28 | 29 | 28 |
| January fast 16 | 35 | 33 | 31 | 31 | 31 |
| January slow 14 | 36 | 29 | 27 | 27 | 27 |
| January slow 15 | 35 | 29 | 29 | 26 | 26 |
| January slow 16 | 36 | 31 | 30 | 28 | 28 |
| April 34 | 36 | 31 | 20 | 17 | 17 |
| April 33 (unused directory) | 36 | 33 | 25 | 22 | 22 |

These counts describe observed inputs. They do not estimate an independent population prevalence or show that fitted alternatives represent real electrodes. In particular, relaxation with competing prior currents can violate the nonnegative amplitude assumption. Quantization, drift, a known baseline, independently measured time scales and nonlinear electrode behavior would all change the feasible set.

[Centered readings](../../projects/charging/results/ambiguity_samples.csv) · [Every comparison](../../projects/charging/results/ambiguity_cases.csv) · [Two curves per fit](../../projects/charging/results/ambiguity_witnesses.csv) · [Summary by tolerance](../../projects/charging/results/ambiguity_summary.csv)

## 4. Prior work and decision

The mathematical tools have substantial precedent. [Skibinsky (1967)](https://doi.org/10.2307/3212220) studied the next moment on a bounded interval. [Wu and Yang](https://arxiv.org/abs/2104.07317) review moment matching and polynomial approximation. [Newman and Rivlin (1976)](https://doi.org/10.1007/BF01835995) studied monomial approximation. [DeVore et al.](https://doi.org/10.1007/s00365-018-9433-7) address optimal recovery from observations. [Brown and Grabovsky](https://arxiv.org/abs/2401.15178) examine extrapolation of completely monotone functions given approximate agreement on an interval. Here the inputs are five discrete observations with unknown baseline and bounded total amplitude. The numerical bracket concerns these particular constraints and time indices. A full comparison with earlier optimal recovery results remains necessary.

Battery studies including [Li et al.](https://doi.org/10.3390/batteries2020007) and [Tuchel et al.](https://doi.org/10.1149/1945-7111/aea7e1) use relaxation data for characterization and extrapolation. Calibration, chemistry and end times differ. The result here cannot invalidate a predictor with additional information. It rules out a universal high-accuracy guarantee from these five readings alone in the specified class.

**Decision.** Retain the mathematical bracket as a benchmark. Before claiming a shorter characterization test, measure the uncertainty in the voltage differences and validate baseline or time-scale constraints independently. Test whether an additional later observation materially narrows the range on a separate archive. Keep long-rest reference measurements for validation. Nothing here establishes a shorter safe protocol, a life improvement or a particular electrode mechanism.

This AI-assisted working draft needs human technical review, independent reproduction, verification of attribution and reuse permissions, and a fuller prior-work review before submission. No claim of novelty, patentability or regulatory significance is made.
