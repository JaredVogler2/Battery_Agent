# Can case temperature account for voltage differences across discharge rates?

**Working paper · A54–A59 · 28 December 2026**

[Matched discharges](../rate-visits/) · [Earlier temperature model](../rate-visits/thermal.md) · [Replay instructions](../../projects/ageing/REPRODUCE.md#shared-windows-and-temperature-audit) · [Data terms](#data-and-terms)

## Abstract

A model that allows temperature to shift the terminal voltage by the same amount per degree over an entire cell history is difficult to reject using average voltages alone. We compared three diagnostic currents at matched delivered charge in 282 visits to six Samsung 30T cells. With independent ±0.5 °C measurement error, adding local voltage tests rejects the model for two histories. Each rejection depends on a single visit with hundreds of abrupt changes in the 1C temperature record. Omitting visits with any step exceeding 2 °C restores agreement with the relaxed constraints in all six histories, but requires coefficients of at least 3.84–25.47 mV/K depending on the history. Even allowing each visit its own coefficient up to 10 mV/K in either direction, **27 of 277 remaining visits still fail**. The coefficient limits are sensitivity scenarios. The observations motivate independent calibration of the temperature response before attributing voltage differences to a specific mechanism.

![Temperature allowances from separate and linked tests, and coefficient bounds after an exploratory jump screen](thresholds.svg)

*Figure 1.* Panel A minimizes the independent reading allowance with unrestricted coefficient size. Panel B fixes the allowance and minimizes the coefficient magnitude after a retrospective quality screen. The panels use the same history order. [Generator](figure.py) · [A](../../projects/ageing/results/shared_models.csv) · [B](../../projects/ageing/results/shared_coefficient.csv)

## Design and scope

We used the same source, matching rules, current ranges and controls as [A46–53](../rate-visits/). The earlier study summarizes prior work on rate, capacity and temperature. The [window plan](https://github.com/JaredVogler2/Battery_Agent/blob/9a0721f/projects/ageing/SHARED_WINDOW_PLAN.md) followed the average-voltage analysis. The [influence plan](https://github.com/JaredVogler2/Battery_Agent/blob/e975b54/projects/ageing/VISIT_SENSITIVITY_PLAN.md) followed inspection of local contradictions. The temperature-jump audit was prompted by the influential visits. The [coefficient plan](https://github.com/JaredVogler2/Battery_Agent/blob/24d506e/projects/ageing/COEFFICIENT_PLAN.md) followed that audit. All comparisons are retrospective and share data.

A visit groups the last pre-1C half-rate discharge, the 1C discharge and the 2C discharge in the same diagnostic schedule. Exclude a visit if any selected case temperature is missing or outside 5–50 °C. This leaves 282 of 287 primary triplets. The first-repeat analysis uses the earliest initial half-rate discharge and retains 281 visits. The compact analysis removes three gaps exceeding four hours from the primary group and retains 279. These groups overlap. A number following # is the 1C filename label. Comparisons at the same delivered charge can differ in initial state, elapsed time, temperature, relaxation and conditioning.

## Necessary voltage inequalities

At charge $q$, take discharge current as positive. Within each visit suppose the low, middle and high rates $L,M,H$ share functions $U(q),R(q)$ with $R(q)\ge0$ and

$$
V_i(q)=U(q)-R(q)I_i(q)+\gamma(T_i(q)+\delta_i(q)).
$$

Here $T$ denotes recorded case temperature and $\delta$ the unknown adjustment. The coefficient $\gamma$ is common within one history. The two functions can vary arbitrarily between visits. This simple model omits internal temperature gradients and explicit dynamics. Its coefficient need not be a thermodynamic entropy coefficient.

Use a fixed recorded time axis and independent ±24 mA and ±2 mV errors per interval, retaining the [original assumptions](../rate-visits/). Hold right-endpoint readings constant on each measured interval. There is no extrapolation through cutoff or simulation of a different controller. The nominal currents are 1.5, 3 and 6 A. Expand each by the maximum recorded absolute deviation on that discharge plus the current allowance. Denote the resulting limits by superscripts $-$ and $+$. Since they are ordered, the weight of the high-rate reading in the interpolation at the middle rate lies between

$$
\alpha=(I_M^- - I_L^+)/(I_H^+ - I_L^+),\qquad
\beta=(I_M^+ - I_L^-)/(I_H^- - I_L^-).
$$

For $Y=V-\gamma(T+\delta)$, each of the following weights satisfies $w\cdot Y\ge0$ pointwise and hence on every charge-weighted mean.

$$
(1,-1,0),\ (0,1,-1),\ (1,0,-1),\
(1-\alpha,-1,\alpha),\ (\beta-1,1,-\beta).
$$

The first three express order. The last two bound the intermediate voltage between the two allowed chords. Each row sums to zero and has absolute sum two. A shared offset on all three thermometers cancels. Independent error bounds are more permissive.

### A54. Matching windows

Let $h_k$ be interval duration in hours and $i_k$ measured current magnitude. Form cumulative lower and upper charges $L_k,H_k$ by summing $h_k(i_k\mp0.024)$. All increments are positive. Sample $k$ can cover $q$ only if $L_{k-1}\le q\le H_k$. This is sufficient for membership when each increment can vary continuously and either adjacent observation can be used at a boundary. Varying all increments from their lower to upper bounds sweeps an interval of possible positions without a gap. For each $q$ the possible indices are contiguous.

Partition charge at all cumulative bounds. Within an open piece, take extrema of voltage and temperature separately over the admissible sample indices. Include both adjacent limits at a knot. Integrate these piecewise bounds over the exact overlap with the requested window and divide by its width. Add the voltage allowance. Intersect the three windows starting at zero with the [sharper prefix bounds](../../projects/ageing/scripts/charge_prefix.py). These operations can admit incompatible assignments of current errors. They enclose every measured path under the assumptions.

Use three elementary segments with edges 0, 0.75, 1.00, 1.50 Ah and all six contiguous unions. For sign $s=\pm1$ write $y=1/|\gamma|$ with $\gamma$ in V/K. For each rate and elementary segment form mean variables

$$
b=s\bar\delta,\qquad z=y(\bar V-3.6)-s(\bar T-25)-b .
$$

Shifting the origins does not change any inequality. Require the five inequalities on each segment's $z$, with $|b|\le t$ for temperature allowance $t$. For each union, require the width-weighted average of $z+b$ to lie in the interval obtained from $y(V-3.6)-s(T-25)$ using that union's measurement bounds. This is linear in $y$ and the mean variables. Every larger window must reuse the same segment values. Minimize $t$ for each sign. A solution at $y=0$ can represent only a limiting infimum. The zero-coefficient case can be checked using voltage alone and is already excluded for each primary history by A51.

[Extraction](../../projects/ageing/scripts/shared_extract.py) · [40,500 bounds across 1,125 traces](../../projects/ageing/results/shared_windows.csv) · [Linear programs](../../projects/ageing/scripts/shared_rate.py)

### A55. Local comparisons

At each 0.05 Ah from 0.05 through 1.50 Ah, construct separate voltage and temperature boxes by the same sample test. Let $c$ be the maximum of $w\cdot V$ and $m$ the maximum of $-s w\cdot T$ over those boxes. Then

$$
c y + m + 2t\ge0
$$

is necessary. Different inequalities can take different extrema. Local assignments need not reproduce the integrals. We test the local grid alone and with the linked segments sharing the same $y$ and $t$. Below are minima across coefficient signs, in °C. Coarse uses linked segments and 0.10 Ah spacing. Later retains linked segments and only the grid from 0.30 Ah onward. Offset uses the full combined comparison with a separate, constant error on every discharge.

| History | A53 prefixes | Linked | Grid | Combined | Coarse | Later | Offset |
|---|---:|---:|---:|---:|---:|---:|---:|
| BCNP1s | 0.104 | 0.105 | 0.287 | 0.287 | 0.287 | 0.105 | 0.327 |
| BOOST | 0.478 | 0.478 | 0.760 | 0.764 | 0.713 | 0.478 | 14.047 |
| CC | 0.447 | 0.447 | 0.825 | 0.872 | 0.872 | 0.872 | 4.411 |
| CC2 | 0.407 | 0.407 | 0.342 | 0.407 | 0.407 | 0.407 | 0.407 |
| NEGPulse | 0.416 | 0.416 | 0.387 | 0.425 | 0.425 | 0.425 | 0.425 |
| RESTPulse | 0.265 | 0.265 | 0.226 | 0.265 | 0.265 | 0.265 | 0.265 |

Linking windows alone changes little. The combined test excludes BOOST and CC at ±0.5 °C in all three cohorts. Removing early local checks restores BOOST alone among those two. The primary grid minima for the two histories involve the following pairs of [supporting inequalities](../../projects/ageing/results/shared_support.csv). The intersection of their two lines lower bounds the maximum required allowance. The full envelope attains that bound.

| History and sign | First label and Ah | Second label and Ah | Grid minimum, °C |
|---|---|---|---:|
| BOOST + | #1085 at 0.05 | #1910 at 1.00 | 0.760 |
| BOOST − | #1085 at 0.10 | #1910 at 1.05 | 0.927 |
| CC + | #1123 at 0.60 | #1873 at 1.05 | 1.241 |
| CC − | #1123 at 0.60 | #1873 at 0.95 | 0.825 |

### A56. Constant bias and variable error

For each trace constrain all its signed adjustments to an interval $[l,h]\subseteq[-0.5,0.5]$ of width at most $2d$. Its midpoint is an offset and $d$ bounds the deviation about it. Segment means obey the same bounds. For local rows maximize $-w\cdot b$ by using $l$ where the weight is positive and $h$ where negative. For the last column above set $l=h$ and minimize the absolute allowance without imposing the cap.

All four surviving primary histories admit a fixed offset per discharge in the relaxation. Large required offsets for the other two are mathematical thresholds. In CC the best sign switches from negative to positive when requiring constant offsets. In the first-repeat cohort, CC2 and NEGPulse require deviations of at least 0.03694 and 0.10856 °C, respectively, at the cap. Choosing a different half-rate repeat can therefore affect the drift conclusion. None of these numbers estimates actual sensor drift.

### A57. Influence of individual visits

For each visit, sign and test at $t=0.5$ project the constraints onto a bounded coordinate

$$
r=\frac{y}{100+y}=\frac{1}{1+100|\gamma|}.
$$

Substitute $y=100r/(1-r)$, eliminate $t$ and multiply by $1-r$, absorbing that factor into the free segment variables. This avoids an unbounded objective near zero coefficient. The right endpoint $r=1$ represents zero coefficient, the excluded left endpoint represents infinite magnitude. The feasible set is an interval or empty. For a given $r$, each visit whose interval misses it must be omitted and all remaining visits can independently satisfy the relaxation. Thus the minimum omission count equals the visit count minus the maximum interval overlap. Evaluate endpoints and interior gaps, testing for ambiguity near tangencies. Check every possible single omission when one suffices.

All 282 primary visits separately admit a positive coefficient. For BOOST, #1085 allows at most 4.31 mV/K to rounding while #1910 requires at least 18.11 mV/K on this branch. For CC the analogous pair is #1123 at most 1.04 and #1873 at least 18.71 mV/K. The intersections are empty. **Only #1085 and #1123**, respectively, can be omitted singly to restore a common positive coefficient within their histories. The finding holds for both the grid and combined tests and for each repeat and gap choice. The negative branch requires at least seven omissions for BOOST and five for CC in the primary combined analysis.

[Algorithm](../../projects/ageing/scripts/visit_influence.py) · [Coefficient intervals](../../projects/ageing/results/shared_projection.csv) · [All omissions](../../projects/ageing/results/shared_influence.csv)

### A58. Temperature record audit

We inspected adjacent temperature changes in the original traces, retaining sample zero and rounding differences to nine decimals before strict comparisons. Of 846 primary discharges, 307 have at least one step larger than 1 °C in magnitude, six exceed 2 °C and four exceed 3 °C. Among the 282 nominal 1C records only the following three exceed 2 °C. A reversal is a sign change in the ordered subsequence of steps exceeding 2 °C in magnitude, ignoring smaller steps. The steps need not be consecutive in the original file.

| History and label | Total intervals | Steps above 2 °C | Reversals | Largest absolute change, °C |
|---|---:|---:|---:|---:|
| BOOST #1085 | 3,022 | 318 | 230 | 4.987 |
| CC #1123 | 3,014 | 188 | 147 | 4.981 |
| CC2 #266 | 3,358 | 105 | 72 | 4.705 |

The largest jumps in the first two rows each took 1.001 s. This raises a measurement question. No sensor fault or physical temperature excursion is established. The CC2 example shows that jumps alone need not prevent a common coefficient. Keep the full primary result and report the following screen separately.

[Audit](../../projects/ageing/scripts/rate_jumps.py) · [Per-discharge counts, signs and timestamps](../../projects/ageing/results/shared_jumps.csv)

### A59. Required size of the correction

For each history compare the full cohort to a sensitivity screen omitting visits if **any** of the three traces changes by more than 2 °C in magnitude in one step. The six flagged traces belong to five primary visits. Keep $t=0.5$ and use the combined test. On either sign the largest common $r$ gives the smallest permitted magnitude $10(1-r)/r$ in mV/K. Also allow the sign and magnitude to change between visits. Count a visit as excluded at a scale limit only if both signs fail there and at every smaller magnitude.

| Primary history | Visits after screen | Minimum common magnitude, mV/K | Limiting label | Individual failures at 1 / 5 / 10 mV/K |
|---|---:|---:|---:|---:|
| BCNP1s | 48 | 25.47 | 1879 | 30 / 13 / 8 |
| BOOST | 50 | 19.83 | 1798 | 25 / 12 / 9 |
| CC | 46 | 20.74 | 1835 | 20 / 8 / 6 |
| CC2 | 49 | 11.67 | 1841 | 24 / 9 / 3 |
| NEGPulse | 47 | 10.34 | 1733 | 22 / 5 / 1 |
| RESTPulse | 37 | 3.84 | 1348 | 12 / 0 / 0 |
| **Total** | **277** | | | **133 / 47 / 27** |

Every screened minimum uses the positive sign. The unscreened counts are 135 / 48 / 27 of 282. With the first half-rate repeat the screened counts are 143 / 61 / 37 of 276. For the compact primary schedule they are 132 / 46 / 27 of 274. The screen removes the contradiction for unrestricted coefficients but does little to the visit counts at fixed limits. No universal upper limit is inferred from this exercise.

[Calculation](../../projects/ageing/scripts/rate_coefficient.py) · [All comparisons](../../projects/ageing/results/shared_coefficient.csv)

## Verification and decision

Cumulative charge bounds are padded outward by $10^{-10}$ Ah and numerical inputs by $10^{-7}$ in V, A and °C to accommodate rounding. The window fits check primal slack, dual objective and complementarity. An affine envelope using rational arithmetic on the calculated grid coefficients reproduces all 36 grid thresholds within $10^{-6}$ °C. An [independent implementation](../../projects/ageing/scripts/check_projection.py) solves directly in voltage units with variable $100|\gamma|$. All 3,368 sign, visit and test projections agree in feasibility and to within $10^{-6}$ in $r$. The omission counts are checked using interval expansion and contraction by $10^{-7}$ in $r$. Reoptimizing the common coefficient on the original scale checks the screened and unscreened minima. [Synthetic checks](../../projects/ageing/scripts/test_shared.py) include nonmonotone signals, partial intervals, opposing sensor adjustments and known feasible ranges. These are numerical checks on a relaxation.

A failure rules out the specified model under its assumptions. A feasible result may still lack a joint current, voltage and temperature trajectory. The fixed diagnostic order, differing histories and one cell per label preclude causal comparison of charge protocols. Repeated visits do not give 282 independent cells.

**Decision.** Keep the equal-charge voltage widening in [A49](../rate-visits/) separate from its possible causes. Recover a second temperature channel or instrument records for the influential visits. Independently measure voltage sensitivity to temperature at matched state and load, including uncertainty and lag. Repeat diagnostics with counterbalanced order and a repeated 1C control. Test a coefficient interval fixed from those independent measurements on held-out histories before attributing the residual to additional electrochemical dynamics.

## Data and terms

Josimar da Silva Duque, Phillip J. Kollmeyer and Mina Naguib, [Fifteen Minute Fast Charge Aging Dataset – Samsung 30T Cells](https://doi.org/10.5683/SP3/UYPYDJ), Borealis v2.0, 2023 with 2025 update. [README](https://borealisdata.ca/api/access/datafile/880402) · [Protocol](https://borealisdata.ca/api/access/datafile/646538). Use the catalog's [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) for the shared_ CSVs, adapted tables and Figure 1. The original README gives CC BY 4.0. Changes on 28 December 2026 include matching, bounds, integration, temperature summaries, optimization, exclusions and visualization. Retain attribution, license links, notices and indications of changes. No endorsement is implied.
