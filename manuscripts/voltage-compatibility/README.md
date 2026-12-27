# Can one relaxation model explain the data and guarantee a one-hour battery voltage forecast?

**Working paper · C14–C16 · 27 December 2026**

[Retrospective plan](../../projects/charging/COMPATIBILITY_PLAN.md) · [Data provenance](../../projects/charging/SOURCES.md) · [Reproduction and file guide](../../projects/charging/REPRODUCE.md#model-compatibility) · [Previous study](../voltage-timing/)

## Abstract

A model that promises a small prediction error must also accommodate the measurements it represents. We test that requirement on 248 battery rests using all available two-minute readings through one hour. With ±0.1 mV allowed per reading and at most 200 mV of initial relaxation, **14 rests** exclude every nonnegative sum of decaying exponentials with a free baseline. Removing the amplitude cap resolves ten cases. Four still fail. Two January traces already contradict the model using only four readings in the first 14 minutes.

We then ask whether some other common amplitude and error limits can explain the archive and guarantee a one-hour prediction within 1 mV. We consider exact observation times at 2, 4, 6, 8 and 10 minutes, optionally augmented by one reading on the two-minute grid through minute 58, with bounded voltage error. For every such fixed schedule and every pair of common limits compatible with the archive, the best possible worst-case error exceeds **1.38 mV**. Restricting the compatibility requirement to January records still gives a lower bound over **1.07 mV**. The argument uses a few records selected after looking at the results. It establishes a constraint within the stated model, without estimating the prevalence of such records in other batteries.

![Excluded rests for four amplitude limits and lower bounds on the required tolerance](../../projects/charging/results/compatibility.svg)

**Figure 1.** Panel A counts excluded rests for each initial amplitude cap. Red identifies the four persistent cases. Panel B gives lower bounds on the measurement tolerance required for these cases with unrestricted amplitude. The [individual records](../../projects/charging/results/compatibility_cases.csv) and [group counts](../../projects/charging/results/compatibility_groups.csv) include both sides of the numerical checks.

## 1. A small example from two channels

Here is a direct way to see the problem. Consider an unknown baseline plus decays of positive initial amplitude. Take four readings at equal intervals. For a component whose fractional amplitude remaining after one interval is $z$, its contribution to the following combination is its amplitude at the first reading times a nonnegative factor.

$$
V_1-5V_2+8V_3-4V_4,\qquad 1-5z+8z^2-4z^3=(1-z)(1-2z)^2\ge0.
$$

The coefficients sum to zero, so any common offset drops out. On exact times, errors of at most 0.1 mV per reading can depress the combination by at most 1.8 mV. Two January rests have much larger discrepancies.

| Record | 2 min | 6 min | 10 min | 14 min | Combination | Required tolerance at least |
|---|---:|---:|---:|---:|---:|---:|
| Fast CH15, ID 18 | 18.2371 | 5.7916 | 0 | −2.0905 | −2.3589 | 0.1308 |
| Fast CH16, ID 52 | 18.3201 | 6.1464 | 0 | −2.2430 | −3.4399 | 0.1910 |

**Table 1.** All values in mV relative to the logged ten-minute reading, except that the last column is a bound on the original per-reading error. The last column includes the actual timing deviations using Section 3. Subtracting the reference introduces shared errors, which cancel in the contrast. Counting that reference error separately for each voltage would weaken the check.

We chose this simple contrast after the full analysis. We inspected combinations of four equally spaced readings and squared linear factors, then used small integers for clarity. The [four-reading calculation](../../projects/charging/results/compatibility_four.csv) excludes just these two cases at 0.1 mV. Failure to exclude a curve with this one contrast says little about agreement at the remaining times.

## 2. Records and question

The [previous study](../voltage-timing/) showed that five measured drops contradicted the 200 mV cap even after allowing 0.1 mV at both endpoints. A two-reading drop test cannot detect all possible contradictions. We now use the same seven historical files, 248 eligible rests and the C10 reference convention. Of these rests 247 have 30 observations each. One has 28, missing minutes 16 and 46. We fit all available observations, **including the endpoint**. This is a retrospective consistency test. No data were held out for forecast validation.

In mV and seconds the class is

$$
V(t)=b+\sum_j m_j e^{-t/\tau_j},\qquad m_j\ge0,\quad\tau_j>0,\quad\sum_j m_j\le A.
$$

Each rest may use its own baseline, amplitudes and time constants. A common $A$ and a common error limit $\delta$ define the class. The free case removes the restriction on the sum. For logged times $t_i$ and observations $y_i$, we bracket the infimum of $\max_i|V(t_i)-y_i|$. A constructed curve within tolerance proves compatibility. A lower bound strictly above tolerance proves exclusion. Otherwise we report the case as open.

**Prior work.** [Watson (1990)](https://doi.org/10.1093/imanum/10.4.569) treated uniform approximation by positive exponential sums with linear programming and nonlinear refinement. Exact moment conditions have a substantial history, including [Curto and Fialkow (1991)](https://scispace.com/papers/recursiveness-positivity-and-truncated-eikko12dv3). [Hentunen et al. (2014)](https://doi.org/10.1109/TEC.2014.2318205) extracted equivalent circuit parameters from battery relaxation. A [Zenodo manuscript](https://doi.org/10.5281/zenodo.21903596) also discusses moment checks with deterministic uncertainty. These are abstract-level leads. Its review status and proposed guarantees require independent verification. We make no methodological priority claim.

## 3. Checking the entire model class · C14

**Compatible curves.** We minimize the maximum absolute residual on a finite set of allowed decay factors, refining near active factors. A free baseline is represented by the difference of two nonnegative variables. We round the proposed baseline, amplitudes and decay factors, verify nonnegativity and enforce each finite budget. A decay factor $r$ per 0.0001 s clock tick, with $0<r<1$, defines a real time constant. The logged timestamp in ticks is an integer $T$. Fixed-point interval arithmetic with denominator $10^{24}$ encloses $r^T$ by repeated squaring with outward rounding. The largest enclosed absolute error gives an upper bound at the actual times. A fit may have implausibly large amplitude or cancellation by the baseline. It proves only mathematical feasibility.

**Exclusion with a cap.** Let $k_i$ denote the observed two-minute indices. Choose weights $c_i$ summing to zero. For nominal times $g_i=120k_i$ define

$$
P(x)=\sum_i c_i x^{k_i},\qquad x=e^{-120/\tau}.
$$

If $L$ bounds $P$ from below on the closed unit interval and $L\le0$, every admissible mixture satisfies $c^\top V(g)\ge A L$. Search multipliers only suggest weights. Integer polynomial arithmetic verifies the bound between search nodes. We convert powers to the Bernstein basis, recursively bisect using de Casteljau subdivision to depth 13 and round coefficient bounds outward. A polynomial on a subinterval lies in the convex hull of its Bernstein coefficients.

**Exclusion without a cap.** Anchor the first nominal time at the first logged time and set $g_i=t_1+120(k_i-1)$. The contribution of an individual exponential at $t_1$ is now multiplied by $P_0(x)=\sum_i c_i x^{k_i-1}$. Since $P_0(1)=0$, divide by $1-x$. If the polynomial quotient has certified lower bound $-h$ for $h\ge0$, add $h$ to the first weight and subtract it from the second. All records have the first two consecutive indices. This adds $h(1-x)$ and proves nonnegativity for every decay factor without bounding its amplitude. Use the corrected weights in the measurement comparison.

**Timing correction.** A nonnegative mixture is decreasing and convex. For each observation after the first, let $p$ be the previous available index and define

$$
\gamma_i=\frac{\max(0,c_i(t_i-g_i))}{t_i-t_p},\qquad
d=c+\sum_{i>1}\gamma_i(e_p-e_i).
$$

Here $e_i$ is a coordinate vector. When $c_i>0$ and the nominal point is earlier, the secant between the two logged times bounds $V(g_i)$ from above. When $c_i<0$ and the nominal point is later, extrapolating that secant gives a lower bound and the negative weight reverses the inequality. Favorable shifts use monotonicity. Rounding $\gamma_i$ up is conservative because $V(t_p)\ge V(t_i)$. For the initial observation in the capped model, add

$$
B=\frac{0.37 A\max(0,c_1(t_1-g_1))}{\min(t_1,g_1)}.
$$

This uses the slope bound $A/(et)$ at positive time and $1/e<0.37$. In the free case $B=0$. Writing $F=AL$ for the capped case and $F=0$ for the corrected uncapped case gives

$$
F\le c^\top V(g)\le d^\top V(t)+B\le d^\top y+\delta\|d\|_1+B.
$$

Thus $(F-B-d^\top y)/\|d\|_1$ gives a lower bound when the denominator is positive. The code rounds it down to units of $10^{-7}$ mV. It uses the actual previous available observation across missing samples. No independence assumption enters this argument.

## 4. Which records fail?

| Initial amplitude cap | ±0.05 mV | ±0.1 mV | ±0.25 mV | ±0.5 mV |
|---|---:|---:|---:|---:|
| 200 mV | 114 | 14 | 8 | 5 |
| 302 mV | 103 | 7 | 4 | 2 |
| 400 mV | 102 | 6 | 4 | 1 |
| Unlimited | 102 | 4 | 2 | 0 |

**Table 2.** Counts excluded out of 248 at each assumed tolerance. All 3,968 classifications have either an explicit fitting curve or an exclusion proof. Bounds use nesting of the classes. A curve with checked total amplitude within a smaller cap works there as well. A lower bound on error for a larger class holds for all smaller classes. The largest remaining interval between the combined lower and upper bounds is below 0.0011 mV. That width describes numerical uncertainty in the calculation. The instrument tolerance remains unknown.

At ±0.1 mV and 200 mV the seven file counts in order were 1, 2, 5, 1, 1, 2 and 2, versus five total exclusions by the earlier drop test. The original five (96, 131, 167, 203 and 239) all become compatible without an amplitude cap. IDs 96 and 131 fit at 302 mV, ID 167 fits at 400 mV and the two April cases still fail at 400 mV. C13's pairwise amplitude minima were necessary conditions. Fitting a single mixture to the whole sequence can require more amplitude.

| ID | File | Position in block | Minimum error bracket without amplitude cap (mV) |
|---:|---|---:|---:|
| 18 | January fast CH15 | 1 | 0.25549–0.25575 |
| 52 | January fast CH16 | 1 | 0.28486–0.28518 |
| 59 | January fast CH16 | 9 | 0.11174–0.11190 |
| 230 | April CH33 | 1 | 0.12756–0.12762 |

**Table 3.** Persistent exclusions at ±0.1 mV, with brackets rounded outward. These four occurred among 60 rests in the reconstructed 60-point charge bin, with none among 188 other rests. This clustering is exploratory. The bin represents net charge normalized to a nominal capacity. Starting inventory, true state of charge and temperature history are uncertain. Pulse order is fixed, and repeated observations within files are dependent. CH33 comes from an unused folder. Dropping it leaves the three January exclusions. No mechanism or population rate can be inferred.

## 5. Cost of increasing the amplitude budget · C15

Use the [C11 benchmark](../voltage-timing/). The target is the true voltage at minute 60. The schedule is fixed in advance, with the first five readings at 2, 4, 6, 8 and 10 minutes and optionally one additional reading at an even minute from 12 to 58. All predictions use noisy voltages at exact grid times. The timing correction in Section 3 concerns the separate problem of testing archived data.

For each schedule, two curves with input voltages differing by at most $2\delta$ admit common midpoint observations. Any predictor must err by at least half their target separation on one of them. A linear combination plus a fixed offset provides a matching upper bound by enclosing its residual over all time constants. We reran both integer checks for each amplitude budget. See the [brackets](../../projects/charging/results/calibration_limits.csv).

| Cap (mV) | Five only | Plus minute 56 | Plus minute 58 | First qualifying time |
|---:|---:|---:|---:|---|
| 200 | 33.77890 | 1.15414 | 0.61682 | 58 min |
| 302 | 49.00331 | 1.56317 | 0.81739 | 58 min |
| 400 | 63.07624 | 1.94580 | 1.00539 | None |

**Table 4.** Best worst-case absolute forecast errors in mV, rounded for display, at ±0.1 mV per input. Each crossing decision uses all 25 schedules. At 400 mV the smallest lower bound is 1.005394883075 mV. The excess above 1 mV is numerically certified but small relative to uncertainty about physical assumptions.

## 6. Can we tune both limits together? · Exploratory C16

Consider **any** nonnegative pair $(A,\delta)$, allowing each rest its own curve within that class. If it fits the records listed below, could its worst-case error on the whole class be at most 1 mV? The answer is no for each of the 25 schedules. The proof combines necessary conditions on fitting with lower bounds on forecasting. This analysis and the choice of records and thresholds followed inspection of C14 and C15.

Two facts extend the argument beyond a parameter grid. Enlarging the amplitude cap or the allowed error retains every indistinguishable pair from the smaller class. Also, two constant signals separated by $2\delta$ permit identical observations, so worst-case error is at least $\delta$.

**All seven files.** The following argument needs only records 52 and 203.

1. ID 52 requires $\delta\ge0.2848659$ mV at any amplitude. If $\delta>1.38$ mV, constant signals already prove the claim.
2. Otherwise $A>400$ mV. At $A=400$ ID 203 requires at least 1.416875 mV of allowed error.
3. It therefore suffices to test $A=400$ and $\delta=0.284$ mV. Over all 25 schedules, the smallest certified lower bound there is **1.386003982513 mV**. Thus every parameter pair compatible with these records has worst-case error above 1.38 mV.

**January alone.** ID 52 supplies the same tolerance floor. At $A=270$ mV, January ID 167 requires at least 1.4997747 mV. If $\delta\le1.07$ mV, then $A>270$ mV. At $(270,0.284)$ the smallest lower bound is **1.076109318633 mV**. For larger tolerance the constant-signal argument suffices. This avoids relying on either April file, although the January high-charge record has its own [charge-history caveats](../pulse-accounting/).

**One record alone.** Even if model limits are local to the April CH34 history, ID 203 gives the following example. At unrestricted amplitude it requires at least 0.0526046 mV. At cap 464 mV it requires at least 0.1493425 mV, and at 400 mV at least 1.416875 mV.

| Feasible error range (mV) | Necessary cap | Tested smaller pair (mV) | Smallest forecast lower bound (mV) |
|---|---|---|---:|
| Through 0.14 | Above 464 mV | (464, 0.052) | 1.013166466428 |
| Above 0.14 through 1.01 | Above 400 mV | (400, 0.140) | 1.100599384841 |
| Above 1.01 | Any | Constant signals | Above 1.01 |

**Table 5.** The [joint checks](../../projects/charging/results/calibration_joint.csv) verify the numerical inequalities. A separate rational check using a curvature bound between grid points also gave a tolerance floor above 0.05260 mV for ID 203. The April final blocks recorded [pulse voltages as high as 4.579 V](../../projects/charging/AGED.md). This example cannot establish behavior under ordinary operation.

These are guarantees over all curves allowed by a model whose parameters also accommodate selected historical data. They do not say every data-compatible curve makes a large error, or that forecasting a particular observed rest is impossible. Constraints from known chemistry, charge history or temperature could narrow the admissible class. The result leaves different schedules, additional inputs, and a probabilistic error criterion open.

## 7. Research decisions

- **C14.** Retain the four counterexamples and the two short checks. Independently inspect instrument repeatability, the preceding current, pulse position and thermal drift in the 60-point bin. Include other bins and repeated histories as controls. Check whether the shape discrepancy recurs on separate cells before attributing it to materials or kinetics.
- **C15.** Treat the timing benchmark as conditional on its amplitude assumption. The initial budget affects both agreement with data and the forecast guarantee.
- **C16.** Reject the idea that tuning these two limits alone will deliver a universal 1 mV guarantee on the stated schedules while explaining the archive. Investigate independently measured constraints or additional state variables. Preserve full-length reference measurements.

No cell was operated and no test was shortened. These historical records are unsuitable as operating instructions. The results do not establish safety, performance gains, novelty or patentability. This AI-assisted draft needs human review, independent replication, bibliographic verification and source-rights review before submission.
