# How long must a battery rest to predict its one-hour voltage?

**Mathematical and retrospective study · C11–C13 · Working draft · 27 December 2026**

[Fixed-schedule plan](../../projects/charging/TIMING_PLAN.md) · [Continuous observation plan](../../projects/charging/DENSITY_PLAN.md) · [Source records](../../projects/charging/SOURCES.md) · [Reproduce](../../projects/charging/REPRODUCE.md#voltage-timing)

## Abstract

Can extra measurements substitute for waiting? We study the voltage one hour after a charge pulse. In a model with positive exponential relaxation, an unknown constant, at most 200 mV of initial relaxation and ±0.1 mV reading error, even continuous observation for **46 minutes** cannot guarantee a prediction within 1 mV. With readings at minutes 2, 4, 6, 8 and 10 plus a single later reading, the first successful two-minute grid point is **58 minutes**. That conclusion concerns the best achievable worst-case error in the model.

Across 247 complete historical rests, the estimator at minute 58 missed the measured endpoint by at most 0.519 mV. Reusing the last observation missed by up to 1.988 mV but had less than half the mean absolute error. The proposed estimator failed the planned average-error criterion in every file. Five measured drops also contradict the assumed amplitude and measurement limits taken together. Retain full reference measurements for validation.

![Model error against time and measured errors for the three methods](../../projects/charging/results/timing.svg)

**Figure 1.** The left panel plots upper bounds from [100 certified comparisons](../../projects/charging/results/timing_limits.csv), omitting the five-reading baseline. Its vertical axis is logarithmic. The right panel shows errors against recorded endpoints for the primary common sample at ±0.1 mV. Dashed lines mark 1 mV. The [data table](../../projects/charging/results/timing_summary.csv) includes both cohorts and all time points.

## 1. What the guarantee covers

The target is the true terminal voltage at a fixed time, 3,600 seconds. Equilibrium voltage may differ. The [previous analysis](../voltage-recovery/) found that the best five-reading worst-case error even with noiseless observations was about 20.12 mV at the assumed amplitude. Here we allow bounded measurement errors and examine the value of observation time.

Write voltage in mV, time in seconds and

$$
V(t)=b+\sum_i m_i e^{-t/\tau_i},\qquad \tau_i>0,\quad m_i\ge0,\quad\sum_i m_i\le A=200.
$$

The constant $b$ is unrestricted. Observations differ from true values by at most $\delta$ mV each. The guarantee must hold for every admissible signal and every allowed set of errors, including correlated errors. No distribution or instrument calibration is implied. The model can describe passive relaxation with a range of time constants. Temperature drift, hysteresis, opposing relaxation amplitudes and changing conditions may invalidate it.

## 2. Fixed sample times under bounded error · C11

Let $x=\exp(-120/\tau)$. A decay contributes $x^k$ at time $120k$. We always include indices 1 through 5, then optionally one index from 6 through 29. The target is index 30. For each set of indices $K$, we bound the minimum over all predictors of the maximum absolute error. Two concrete constructions suffice.

**Lower bound.** Represent the normalized difference between two feasible signals by $D_k=d+\sum_j w_j x_j^k$. Positive and negative weights each have total magnitude at most one. Allocate positive weights to one signal and the absolute negative weights to the other, multiplying by $A$. Their baselines differ by $Ad$. If $A|D_k|\le 2\delta$ at all observations, their midpoint is compatible with either. Any prediction on those data errs by at least $A|D_{30}|/2$ on one signal.

**Upper bound.** Let the weights $c_k$ sum to one. Enclose $r(x)=\sum_{k\in K}c_k x^k-x^{30}$ on the full unit interval by $[L,U]$ including zero. The baseline cancels and the weighted noiseless error lies in $[AL,AU]$. Subtracting the midpoint of that range from the weighted observations gives an error bound

$$
E=\frac{A}{2}(U-L)+\delta\sum_{k\in K}|c_k|.
$$

A finite linear program searches for separated pairs on a grid of decay factors. Differences of the multipliers on opposing observation constraints suggest weights for the upper bound. The search refines near active nodes and approximate stationary points. We round candidates to integers in units of $10^{-12}$, restore the unit sum, then verify both bounds independently of solver convergence. The lower check shrinks baseline and weights together until the mass budgets and overlap inequalities hold exactly. The upper check converts the residual to the degree-30 Bernstein basis. On each subinterval the polynomial lies between its smallest and largest Bernstein coefficients. Midpoint subdivision to depth 18 with exact integers and outward rounding gives an enclosure. All 100 bracket widths are below $10^{-7}$ mV. This precision describes the computation alone.

| Extra reading (min) | Lower bound (mV) | Upper bound (mV) |
|---|---:|---:|
| None | 33.77890305 | 33.77890309 |
| 20 | 17.62668012 | 17.62668017 |
| 30 | 11.03511096 | 11.03511100 |
| 40 | 6.40995492 | 6.40995495 |
| 50 | 2.90463981 | 2.90463983 |
| 56 | 1.15414340 | 1.15414341 |
| 58 | 0.61681710 | 0.61681711 |

**Table 1.** Selected results at ±0.1 mV rounded outwards. The earliest qualifying grid times at ±0.05, ±0.1 and ±0.25 mV were 56, 58 and 58 minutes. No tested time qualified at ±0.5 mV. Each decision uses all tested points, without assuming monotonicity. These are results for specified sampling schedules. They do not establish a best schedule with unrestricted times.

## 3. Could continuous early observations suffice? · C13

Suppose a deterministic predictor could inspect every instant from zero through minute $T$, possibly choosing future queries in response to previous readings. Put $y=2^{-t/3600}$. A normalized difference $h(y)=b_0+\sum_j w_j y^j$ with positive integer exponents corresponds to time constants $3600/(j\ln 2)$ seconds. For $\delta=0.1$ mV it suffices to exhibit

$$
|h(y)|\le 0.001\quad\text{on }[2^{-T/60},1],\qquad |h(1/2)|>0.01
$$

with the same two mass budgets. The midpoint function is a possible continuous observation for both signals. Even an adaptive strategy then sees the same history, but the two one-hour values differ by more than 2 mV.

**A checkable pair for 46 minutes.** Divide every coefficient below by 1,015,237,611,000. The constant is the baseline difference before multiplying by 200 mV. The first and second signals use the positive and negative parts of the other entries as in Section 2.

| Power | Signed numerator |
|---:|---:|
| 0 | 225876370488 |
| 1 | −563969491614 |
| 3 | 550536709842 |
| 8 | −366910919394 |
| 16 | 213902105437 |
| 32 | −69119588992 |
| 50 | 8684552275 |

The search sampled whole minutes. The proof covers the continuum. With $P=587773953140$ and $S=10^{12}$, integer comparison gives $2^{46}P^{60}\le S^{60}$. The interval $[P/S,1]$ therefore contains the required range. Substituting $y=1+(P/S-1)z$ and enclosing the numerator on $0\le z\le 1$ by Bernstein subdivision to depth 15 gives lower and upper limits −1,015,237,611 and 1,002,196,798. At one hour the exact rational evaluation implies a worst-case error of at least **1.110945002546 mV**, rounded down.

As a cross-check, partition the same interval into 1,024 equal segments. For the numerator polynomial $H$ the interpolation error on each segment of length $s$ is bounded by $s^2\max|H''|/8$. The sum of absolute coefficients times $j(j-1)$ bounds the second derivative. Evaluating segment ends exactly and rounding absolute values up gives a maximum of 1,015,234,074 and a remainder bound of 3,343,069. The more conservative divisor 1,018,577,143,000 still proves a lower bound of 1.107302631017 mV.

The 46-minute example also excludes every shorter observation interval. The [continuous bounds](../../projects/charging/results/timing_density.csv) contain separate witnesses for each even cutoff from 10 through 58 minutes. A lower bound below 1 mV is inconclusive. This public analysis reports the impossibility result and the fixed-schedule upper bounds only. Any separate application requires disclosure review.

## 4. Measured endpoints · C12

We used the [January and April pulse records](../../projects/charging/SOURCES.md#april-pulse-records) and C10 eligibility. We knew results from earlier analyses of the same records. The [comparison plan](../../projects/charging/TIMING_PLAN.md) preceded this calculation. The [density and amplitude checks](../../projects/charging/DENSITY_PLAN.md) followed it. These are retrospective tests. No coefficients were fitted to the one-hour outcomes.

Of 252 rest segments, 248 met the original timing criteria. One of those lacked readings within 0.1 s of minutes 16 and 46. Our primary comparison uses 247 complete rests at every time. A sensitivity analysis includes each eligible rest with the required samples at each time. We compare the calculated bound's estimator with the last observation and a straight line through the last two selected readings using logged times. We report forecast minus observation. A common voltage reference cancels because the weights sum to one.

| Time (min) | Method | Bias (mV) | Mean absolute (mV) | Maximum absolute (mV) | Within 1 mV |
|---:|---|---:|---:|---:|---:|
| 56 | Model | −0.599 | 0.650 | 1.117 | 246/247 |
| 56 | Last value | 0.265 | 0.268 | 4.064 | 229/247 |
| 56 | Line | −0.426 | 0.426 | 5.687 | 219/247 |
| 58 | Model | −0.288 | 0.318 | 0.519 | 247/247 |
| 58 | Last value | 0.133 | 0.141 | 1.988 | 241/247 |
| 58 | Line | −0.203 | 0.205 | 2.771 | 234/247 |

**Table 2.** Including all 248 available rests at minute 58 gave mean absolute errors of 0.318, 0.141 and 0.205 mV in the same order, with unchanged maxima. The planned criterion required a maximum at most 1 mV and mean absolute error at least 20% below both controls in each file at the first theoretical crossing. All seven files met the maximum criterion and **zero** met the mean criterion in either cohort. See [per-file decisions](../../projects/charging/results/timing_gates.csv) and [individual errors](../../projects/charging/results/timing_errors.csv). The 27 complete rests in the highest reconstructed charge bin averaged 0.112 mV absolute model error. The other bins ranged from 0.294 to 0.384 mV. Charge bins describe reconstructed net input, with uncertain starting inventory.

### What an apparent failure means

At positive time $t$ the largest magnitude of an exponential's derivative over all time constants is $1/(et)$. We allow $A|t'-t|/(e\min(t,t'))$ mV for shifting a sample to its logged time. Multiply by the absolute forecast weight, sum, and add the corresponding endpoint allowance and 0.1 mV for target measurement uncertainty to $E$. A residual above this total by more than $10^{-6}$ mV challenges at least one assumption.

The [four violations](../../projects/charging/results/timing_violations.csv) involved two April records, IDs 203 and 239. With five readings alone, their absolute errors were 57.34 and 47.35 mV against allowances near 33.89 mV. ID 203 also exceeded the allowance with the additional reading at minute 12 or 14. Later agreement does not validate the assumptions.

### A direct amplitude test · C13

For any pair of actual positive times $t_1<t_2$, write $r=t_1/t_2$. A unit exponential's drop is $u^r-u$ for $u=\exp(-t_2/\tau)$. Its maximum on the unit interval occurs at $u=r^{1/(1-r)}$. A nonnegative mixture therefore requires the measured drop to obey

$$
Y_1-Y_2 \le A(1-r)r^{r/(1-r)}+2\delta.
$$

Solving for the required amplitude with the two-minute and hour readings gives five contradictions. All five are first rests of the final nominal block. The last column extends the test to all available time pairs after seeing those results.

| ID | Record | Drop to hour (mV) | Minimum cap from endpoints (mV) | Strongest pair minimum (mV) |
|---:|---|---:|---:|---:|
| 96 | January slow CH14 | 187.66 | 218.06 | 218.06 |
| 131 | January slow CH15 | 190.22 | 221.04 | 221.04 |
| 167 | January slow CH16 | 209.00 | 242.88 | 242.88 |
| 203 | April CH34 | 240.86 | 279.93 | 300.68 |
| 239 | April CH33 | 214.45 | 249.21 | 278.57 |

**Table 3.** Necessary amplitudes at ±0.1 mV, rounded to nearest 0.01 mV. These lower bounds need not be sufficient to fit a whole trajectory. The strongest pair in each April case was minutes 2 and 4. Two January drops below 200 mV still violate the constraint because no single exponential can use its entire initial amplitude over that finite interval.

We also checked monotonicity and convexity at available times as exploratory diagnostics. A rise or a middle reading above the chord between two outer readings by over twice the tolerance would contradict the shape assumptions, independently of the amplitude cap. No such violation occurred. Passing these weaker checks does not prove a positive mixture is adequate. The [audit](../../projects/charging/results/timing_caps.csv) reports all 248 records.

## 5. Scope and decision

[Ettehad and Foucart](https://doi.org/10.1137/20M1328476) consider optimal recovery with bounded errors. [Hauser and Shahverdyan](https://arxiv.org/abs/1501.04243) discuss optimization over measures. [Brown and Grabovsky](https://arxiv.org/abs/2401.15178) study extrapolation of completely monotone functions with approximate agreement on an interval. The finite witnesses here avoid requiring a general duality or attainment result. Battery studies by [Ko and Chen](https://doi.org/10.1016/j.apenergy.2023.122488) and [Narayanan et al.](https://doi.org/10.1109/ITEC63604.2025.11097970) examine relaxation windows and dependence on measurement conditions. Empirical accuracy within a cell population and a uniform error bound over an entire signal class answer different questions. These initial comparisons use indexed abstracts and require full-text review.

**C11 and C13.** Retain the timing bounds as mathematical benchmarks. Assess sensitivity to wider amplitude budgets, drift and physically justified time scales. The lower bounds assume access only to voltage readings within the specified interval. Additional knowledge about charge, temperature, prior trajectories or a baseline can change them.

**C12.** Reject the fixed-schedule estimator under the planned criterion. A reduced maximum error may be useful where rare misses are expensive, but cost and error tolerances need independent justification. Check repeatability, timing, charge balance, temperature and pulse order on independent records. Observations within a file share history. Seven files cannot establish population maxima or a universal error distribution. CH33 appears in an unused directory and its exclusion history is unknown.

The archive contains [high pulse voltages](../../projects/charging/AGED.md). No operating instructions, test shortening, physical experiment, safety finding or cell-performance improvement follows from these calculations. This AI-assisted draft needs independent technical reproduction, human authorship and disclosure review, rights clearance and broader literature comparison before submission. No priority or patentability assessment has been made.
