# Does case temperature explain the curvature across discharge rates?

**Mathematical supplement · A51–A53 · 28 December 2026**

[Study, data credit and reuse terms](README.md) · [A51–52 plan after seeing A50](https://github.com/JaredVogler2/Battery_Agent/blob/b0f02e3/projects/ageing/THERMAL_RATE_PLAN.md) · [Calculation](../../projects/ageing/scripts/rate_thermal.py) · [Independent linear programs](../../projects/ageing/scripts/check_rate_lp.py)

A straight line in nominal current misses 133 of 287 mean 1C voltages over the first 1.50 Ah even with bounded meter errors. Allowing current to vary still leaves 112 contradictions. An additive temperature correction with a fixed coefficient per history also fails in all six histories if the recorded case temperatures are exact. If each temperature can vary independently by 0.5 °C, these necessary conditions leave every history undecided.

## A51. A broader resistance model

At each delivered charge $q$ in a single visit, assume

$$
V_i(q)=U(q)-R(q)I_i(q)+\gamma T_i(q),\qquad R(q)\ge0.
$$

The three rates share $U$ and $R$ at that $q$ but these functions may change arbitrarily across charge and across visits. $T$ is measured case temperature and $\gamma$ is in V/K. Start with $\gamma=0$. Discharge currents are positive. For each rate, bracket every current by nominal magnitude plus or minus the maximum observed absolute deviation and an additional 24 mA. Denote lower and upper bounds by superscripts $-$ and $+$. The low, middle and high current intervals $L,M,H$ are ordered and disjoint.

The weight $\theta=(I_M-I_L)/(I_H-I_L)$ on the high-rate voltage lies in

$$
\alpha=\frac{I_M^--I_L^+}{I_H^+-I_L^+}
\ \le\ \theta\ \le\
\beta=\frac{I_M^+-I_L^-}{I_H^--I_L^-}.
$$

The ratio increases with middle current and decreases with either endpoint current. Let $Y_i$ denote mean $V_i-\gamma T_i$ over the prefix. Since the corrected voltage is nonincreasing with current pointwise, integration implies

$$
Y_L\ge Y_M\ge Y_H,\qquad
(1-\beta)Y_L+\beta Y_H\le Y_M\le(1-\alpha)Y_L+\alpha Y_H .
$$

Use these two chord tests and all three pairwise orders. For each inequality $w\cdot Y\ge0$, maximize the left side over the component intervals. A negative upper bound rejects the model. All five weight vectors sum to zero and have absolute sum two. An additional unknown voltage discrepancy bounded by $d$ in each trace can improve any left side by at most $2d$. Thus half the largest violation lower bounds the extra discrepancy required.

[Current results](../../projects/ageing/results/rates_current.csv) give 133, 125 and 112 primary rejections at 0.75, 1.00 and 1.50 Ah, respectively. All place 1C below the lower chord. At 1.50 Ah there are 24, 23, 18, 20, 18 and 9 rejections in BCNP1s, BOOST, CC, CC2, NEGPulse and RESTPulse. The largest required additional discrepancy is at least 13.27 mV to rounding. This result challenges a common memoryless model. Temperature and recent charge history could break the assumed common state.

## A52. Temperature as a nuisance variable

The [charge-prefix algorithm](../../projects/ageing/scripts/charge_prefix.py) also bounds mean temperature under current uncertainty. Add an independent error of up to $t$ °C per reading. A constant offset shared by all three temperature series cancels because the weights sum to zero. The independent scenario permits much more than one common calibration error.

Take $\gamma=sg$, with sign $s$ and magnitude $g\ge0$. For each inequality let $c$ maximize $w\cdot\bar V$ over the voltage box and $m$ maximize $-s w\cdot\bar T$ over the temperature box before adding $t$. Then require

$$
c+(m+2t)g\ge0.
$$

The implementation pads each input box outward by $10^{-7}$ in its measurement units. Intersect the resulting half-lines in $g$ separately for each sign, first within visit across all three prefixes, then within a history across all eligible visits. One sign with a nonempty intersection keeps the test inconclusive. A surviving fit in the relaxed calculation need not correspond to any joint measurement history. Voltage and temperature share an uncertain charge coordinate, and each longer prefix contains the shorter ones. We relax those dependencies.

[Feasible coefficient intervals](../../projects/ageing/results/rates_thermal.csv) give magnitudes in mV/K. Empty upper endpoints denote unbounded intervals. When the lower requirement exceeds the upper cap the branch fails. Witnesses list the 1C cycle, Ah and inequality. With exact reported temperatures 31 of 282 individual visits fail across prefixes. With one coefficient held fixed per history all six fail. At ±0.5 °C no individual visit or history is excluded. The alternate first half-rate cohort gives 25 of 281 individual rejections and all six histories at zero allowance, none at ±0.5 °C.

## A53. How much independent temperature uncertainty changes the test?

This extension followed the two A52 sensitivity runs. A fixed correction at $g=0$ passes if every $c\ge0$. Otherwise divide by $2g$ and write $y=1/g$. For each sign the infimum allowance is

$$
t_*=\inf_{y>0}\max\left(0,\ \max_j[-m_j/2-c_j y/2]\right).
$$

The upper envelope is convex and piecewise linear. Sort by slope and keep the largest intercept at a repeated slope. Pop lines dominated before their first active point. The first active segment with positive slope begins at a minimizer on $y\ge0$. A positive slope must occur because some $c_j<0$. Two supporting lines of opposite or zero and positive slopes certify an interior minimum. At $y=0$ a positive supporting slope certifies a limiting value approached only as $g$ diverges. The code verifies all lines at the solution using rational arithmetic on decimal representations of the calculated coefficients. The preceding integrations and box endpoints use floating point.

| History | Positive branch, °C | Negative branch, °C | First half-rate repeat, best branch, °C |
|---|---:|---:|---:|
| BCNP1s | 0.104¹ | 0.240 | 0.114¹ |
| BOOST | 0.478 | 0.547 | 0.407 |
| CC | 0.447 | 0.538 | 0.394 |
| CC2 | 0.407 | 0.482 | 0.345 |
| NEGPulse | 0.416 | 0.50002 | 0.310 |
| RESTPulse | 0.265 | 0.491 | 0.282 |

¹ Infimum at infinite coefficient. Use [higher-precision results and witnesses](../../projects/ageing/results/rates_threshold.csv) for decisions near a boundary. NEGPulse illustrates sensitivity to rounding. Its negative branch misses 0.5 °C by roughly 0.000021 °C, while the positive branch passes. Removing the three long gaps leaves all six primary history thresholds unchanged.

An independent linear program minimizes $t$ for each branch with variables $y$ and one corrected mean per rate, visit and prefix scaled by $y$. It brackets these means between the scaled voltage bounds minus signed temperature with allowance $t$, imposing order and chord constraints directly. All 36 history comparisons across three cohorts and two signs agree within $10^{-6}$ °C. The individual tests are much weaker. A 0.1 °C allowance suffices to leave all 282 primary visits individually undecided, while each full history still fails at that allowance.

**Decision.** These infima describe when independent uncertainty can defeat a particular rejection test. They are not estimates of thermometer accuracy or temperature coefficients. The calculation allows large coefficients, ignores within-trace temperature correlations and uses case readings rather than internal temperature. A useful next test is to preserve common errors over overlapping discharge windows, bound drift independently and check a history in which discharge order is reversed.
