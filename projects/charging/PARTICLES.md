# Can finite diffusion length repair a short-rest forecast?

**C07 · 27 December 2026** · [Plan](PARTICLE_PLAN.md) · [Companion charge audit](../../manuscripts/pulse-accounting/) · [Reproduction](REPRODUCE.md#pulse-charge-audit) · [Source code](scripts/particles.cjs)

**Decision.** The single-pulse sphere model failed every planned requirement for transfer to slower pulses. Including earlier current reduced average error but did not resolve the largest misses. Keep the data separated by charge history and calibration coverage. No physical change to a rest period is warranted.

## Physical model

[C06](RELAXATION.md) used planar diffusion into an effectively infinite material. Here the solid is a sphere of radius $R$ with initially uniform concentration, constant diffusivity $D$, regularity at the center and inward flux $j$ at the surface. Radial diffusion obeys

$$
\partial_t c=\frac{D}{r^2}\partial_r(r^2\partial_r c),\qquad D\,\partial_r c(R,t)=j(t).
$$

With $\tau=R^2/D$ and $z=\sqrt{s\tau}$, the regular Laplace-domain solution for a concentration increment is proportional to $\sinh(zr/R)/r$. Dividing by the derivative at $R$ gives surface response per unit flux $(R/D)/(z\coth z-1)$. Its expansion is

$$
\frac{1}{z\coth z-1}=\frac{3}{z^2}+2\sum_{n=1}^{\infty}\frac{1}{z^2+\lambda_n^2},\qquad
\tan\lambda_n=\lambda_n,\quad n\pi<\lambda_n<(n+1/2)\pi .
$$

One route is to take the logarithmic derivative of $z\cosh z-\sinh z$ and divide by $z$. The triple zero at the origin gives the first term and paired nonzero roots give the remaining terms. For a rectangular flux $j$ of duration $p$, followed by zero flux, at time $t$ since shutoff the surface increment is

$$
\Delta c_s(t)=\frac{3jp}{R}+\frac{2jR}{D}\sum_{n=1}^{\infty}
\frac{1-\exp(-k_n p)}{\lambda_n^2}\exp(-k_nt),\qquad k_n=\lambda_n^2/\tau .
$$

The first term conserves mean inventory. The other terms decay. Each rest gets its own voltage intercept and slope, absorbing the constant term and scale. The fitted global parameter is the slowest decay time $1/k_1$, where $\lambda_1\approx4.49341$. The intercept, amplitude and timescale can absorb electrode, kinetic or thermal effects. Neither $D$ nor $R$ is identified.

For the history calculation, sum the decaying terms over all recorded steps from the first pulse through the start of the rest. Replace each segment by its signed average current from integrated charge and elapsed step time. Add the time since the segment ended to $t$ in the last exponential. Earlier steps include discharges and transitions. Recorded rests contribute duration with zero current. Inter-step clock differences are omitted. A single homogeneous sphere and an affine voltage relation are substantial simplifications for two composite electrodes.

### Numerical checks

We bisect $\sin\lambda-\lambda\cos\lambda$ 55 times per root. The series uses 56 modes and checks all selected test forecasts against 112 modes within $10^{-7}$ mV. For the slowest candidate decay time of 3600 s and first sample no earlier than 119.9 s, even mode 57 has $k_nt>52$. Terms from earlier steps are skipped after 45 exponential decay times for each mode. We use expm1 for short segments. Self-tests check roots, invariance to current scaling, superposition of adjacent constant steps and an exact exponential example. Numerical agreement validates the calculation within this approximation.

## What was held fixed

- [Charge audit](../../manuscripts/pulse-accounting/) identifies all five January 2019 files. Calibrate separately for sphere, history and exponential by pooled mean absolute prediction error on the 69 eligible January 14 rests. Search dominant times from 60 to 3600 s by 30 s, breaking ties toward shorter times. No shared parameters were fit to January 18.
- Use actual readings within 0.1 s of 120, 240, 360, 480 and 600 s. Fit intercept and slope by ordinary least squares on each rest and evaluate at 3600 s. Subtract the measurement within 0.1 s of that endpoint. The first five times follow the original [timing rules](RELAXATION_PLAN.md). CH15 in the slower series lacked the 360 s sample within tolerance in block 2, position 3. That record retains its one-hour voltage for C08. The three fast exclusions are described in C06.
- The other regressors are $\sqrt{t+p}-\sqrt t$, $1/\sqrt t$, $\log t$ and a single exponential. Additional controls keep the last available voltage or add the median signed change between ten and sixty minutes across fast rests with the same nominal label. The adjusted median uses the net charge bin and abstains outside coverage. The two median methods share the same four [calibration values](results/particle_calibration.csv).
- The primary sphere must achieve MAE at most 1 mV, worst absolute error at most 3 mV and at least 20% lower MAE than the best full-coverage control in **every** test channel. All information from a test rest after the five early readings is withheld from its prediction. Earlier rests contribute durations to the history model. Testing the same recording channels on a different date and rate range does not guarantee independent cells.

## Results

Training selected 420 s for the sphere, 510 s with history and 300 s for the exponential. Mean absolute training errors were 0.848, 0.707 and 0.888 mV. These estimates use the same data that chose the parameters. See [all grid values](results/particle_profile.csv) and [selections](results/particle_choices.csv).

| Model | All 107 MAE | Worst | Within 1 mV | 80 covered MAE | 27 upper MAE |
|---|---:|---:|---:|---:|---:|
| Sphere | 6.042 | 86.726 | 50 | 0.927 | 21.200 |
| Sphere with history | 5.097 | 76.198 | 58 | 0.777 | 17.898 |
| Exponential | 7.251 | 95.614 | 40 | 1.141 | 25.355 |
| Last reading | 12.267 | 116.191 | 0 | 2.347 | 41.658 |
| Planar pulse | 9.348 | 58.708 | 3 | 2.570 | 29.430 |
| Inverse square root | 4.763 | 79.870 | 54 | 0.935 | 16.103 |
| Log time | 9.851 | 42.235 | 18 | 3.101 | 29.850 |
| Nominal median | 10.332 | 114.091 | 70 | 0.468 | 39.558 |
| Charge-bin median | — | — | — | 0.462 | — |

Errors are in mV. The adjusted median covered only 80 observations. Its worst error there was 1.636 mV and 70 were within 1 mV. On that same subset the nominal median already achieved 0.468 mV. The charge correction strongly affected **absolute endpoint comparisons** in C08 but had little effect on the median **change** prediction over the covered levels. These quantities answer different questions.

| Slow channel | Rests | Sphere MAE | Worst | Best full-coverage control | Control MAE |
|---|---:|---:|---:|---|---:|
| 14 | 36 | 6.424 | 74.377 | Inverse square root | 4.652 |
| 15 | 35 | 5.236 | 82.424 | History | 4.391 |
| 16 | 36 | 6.445 | 86.726 | Inverse square root | 5.055 |

The worst miss in every channel occurred on the first pulse of the final block. All 27 upper-bin sphere errors were positive. On the 12 first positions across blocks, sphere MAE was 21.866 mV versus 4.044 mV on the other 95. Rate, preceding current and position are inseparable here. Removing any single rate from scoring left pooled MAE above 4 mV. Calibration on fast CH15 alone selected 390 s and yielded 6.627 mV, while CH16 retained 420 s and 6.042 mV. These changes do not address transfer failure. No independent manufacturing lot or uncertainty in absolute charge state was measured.

[Signed errors](results/particle_errors.csv) · [Pooled and individual results](results/particle_results.csv) · [Criteria](results/particle_gates.csv) · [Position and charge groups](results/particle_sections.csv) · [Rate omissions](results/particle_dropped.csv) · [Calibration sensitivity](results/particle_sensitivity.csv)

## Follow-up

The [April transfer](AGED.md) repeated the test without recalibrating the shared parameters. The [recovery analysis](../../manuscripts/voltage-recovery/) investigates what the voltage samples alone can determine.

## Prior work and next test

[Parhizi and Jain](https://doi.org/10.1149/1945-7111/ab847c) treated spherical diffusion with time-dependent flux. [Bharathraj et al.](https://doi.org/10.1016/j.isci.2025.113769) solved spherical relaxation with a prescribed initial profile. [Kang and Chueh](https://doi.org/10.1149/1945-7111/ac3940) review pitfalls in extracting diffusion coefficients from intermittent titration. [Kirk et al.](https://doi.org/10.1149/1945-7111/ac0bf7) show how particle-size distributions can affect slow relaxation. [Tuchel et al.](https://doi.org/10.1149/1945-7111/aea7e1) study extrapolation in half-cells. This analysis applies established ideas to a specific transfer problem. It does not establish a new transport law.

An independent test should use a separate reference for initial inventory and endpoints, with documented cell age, chemistry, temperature and rated limits. The [commercial-cell relaxation dataset of Fernando et al.](https://doi.org/10.1016/j.xcrp.2023.101754) is a candidate for checking whether the model fails on other histories. Verify the current, timestamps and endpoint definitions first. Retain the unsuccessful full-range comparison.
