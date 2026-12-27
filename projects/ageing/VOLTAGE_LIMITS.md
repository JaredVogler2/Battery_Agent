# What can one rested voltage tell us about available watt-hours?

**A07 supplementary analysis · 2026-12-27**

Two commercial sodium-ion cells measured within 1.79 mV of each other differed in delivered energy by **0.32153 Wh** before recharge. If a reading can be in error by ±1 mV, the same indicated voltage is compatible with either record. A single voltage-only curve must then miss at least one of these energies by at least 0.16077 Wh in the worst case. This is a limit on a uniform error guarantee under the stated assumptions. It does not imply that average error must be that large.

| Check | Cell 042, final visit | Cell 044, ninth visit |
|---|---:|---:|
| Nominal storage | 25 °C, 70% | 25 °C, 90% |
| Earlier checks in archive | None between initial and final | Repeated |
| Channel | 1164 CH14 | 1164 CH04 |
| Temperature at discharge | 25.57 °C | 25.45 °C |
| Rest | 4 h | 4 h |
| Last voltage during rest | 3.234583372 V | 3.232796610 V |
| Available energy | 1.940581135 Wh | 1.619048944 Wh |

For example, 3.23369 V lies inside both hypothetical reading intervals. Even allowing an overestimate of 0.25 Wh would force a possible underestimate of at least 0.07153 Wh. The arithmetic uses the exported precision. Actual measurement uncertainty remains unknown. The records come from different dates and channels. The histories, charge targets and cell conditions differ. This example cannot identify which difference caused the energy gap.

## Calculation and proof

Take the observed pairs $(x_i,y_i)$ of rested voltage and delivered Wh. Treat each $y_i$ as fixed. For a hypothetical reading tolerance $\epsilon$, let $I_i=[l_i,u_i]$ be the closed interval $[x_i-\epsilon,x_i+\epsilon]$. Consider a single curve $f$ that must work for every allowed indication in every interval. Require

$$ y_i-a \le f(v) \le y_i+b \quad\text{for all } v\in I_i, $$

where $a$ is the permitted peak underestimate and $b$ the permitted peak overestimate. Both are nonnegative.

For an unrestricted curve, set $D$ to the maximum of $y_i-y_j$ over ordered pairs with intersecting intervals, including self-pairs. At a shared indication, $y_i-a\le y_j+b$, so $a+b\ge D$ is necessary. It is also sufficient. At each covered voltage choose the largest lower bound $y_i-a$ among covering intervals. All covering upper bounds are at least that large. Values elsewhere are free.

For a nondecreasing curve, take the maximum instead over $l_i\le u_j$. Monotonicity implies $y_i-a\le f(l_i)\le f(u_j)\le y_j+b$. Conversely, choose the running maximum of $y_i-a$ over all $l_i\le v$, starting at $\min_i y_i-a$. For every interval covering $v$, the same pair condition guarantees its upper bound. This gives a nondecreasing feasible curve. In either case linear interpolation between feasible values at adjacent interval endpoints also gives a continuous solution, since the admissible output bands are convex.

Thus the smallest possible worst absolute error on this finite table is $D/2$. With a fixed overestimate cap $b$, the smallest possible peak underestimate is $\max(0,D-b)$. The constructions use the outcomes themselves. They describe feasibility and are unsuitable as validation scores.

## Sensitivity and scope

The main illustration pools 22 ninth visits and 33 final four-hour records, including 22 repeated serials. We excluded the two short rests in [A06](../../manuscripts/calendar-checks/). We searched the pairs after inspecting the results. The tolerance is hypothetical. No calibration certificate, error distribution or independence assumption is supplied.

| Reading tolerance | Best possible peak absolute error, unrestricted | Best possible peak absolute error, nondecreasing |
|---|---:|---:|
| Exact exported voltage | 0 Wh | 0.04532 Wh |
| ±1 mV | 0.16077 Wh | 0.16077 Wh |
| ±5 mV | 0.16077 Wh | 0.16077 Wh |
| ±10 mV | 0.16077 Wh | 0.16077 Wh |
| ±20 mV | 0.20515 Wh | 0.20515 Wh |

Pooling histories matters. At ±1 mV the unrestricted bounds using only visit nine or only final records are much smaller, about 0.0003 and 0.0307 Wh respectively. Without tolerance, arbitrary curves can memorize distinct voltages. The bounds concern one fixed mapping. A07 used different calibrations for held-out serials. A method using recorded history, channel or temperature can distinguish observations that share an indicated voltage. No inference about population risk, discharge lifetime or a universal property of sodium chemistry follows.

[All 50 scenarios and supporting pairs](results/voltage_bounds.csv) · [First and ninth visits](results/voltage_inputs.csv) · [Final visits](results/arrival_cells.csv)

## Sensitivity to calibration cells

We repeated the [A07](VOLTAGE.md) visit-nine lookup after removing each of 24 first-visit calibrators in turn, keeping all 22 tests fixed. Every target's own serial remains excluded. Missing calibration points can change which observations bracket a voltage. Mean absolute error ranged from 0.05598 to 0.07003 Wh. Removing **038** raised the largest overestimate on cell 044 from 0.23413 to 0.28792 Wh. This was the only deletion to cross the 0.25 Wh threshold. The aggregate result conceals dependence on a single calibration point.

[Calibration deletions](results/voltage_deletions.csv) · [Prior-error comparison](HISTORY.md) · [Reproduce](REPRODUCE.md#calibration-and-history-checks)

For replication, compare a fixed calibration against models supplied with separately measured history. Include cells spanning the same voltage range at different health states. Log traceable voltage uncertainty and verify discharge energy on an independent channel.

Derived from [Bahrke et al., TUM ageing measurements](https://doi.org/10.14459/2026mp1840745), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The interval calculations and comparisons are our analysis. [Related work](../../research/prior-work.md)
