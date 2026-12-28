# Can one discharge law explain two powders across six rates?

**C60–62 · 28 December 2026 · Exploratory secondary analysis and a mathematical test**

[Analysis plan](PLAN.md) · [Shift comparisons](../../projects/charging/results/rate_collapse.csv) · [Mass bounds](../../projects/charging/results/scaling_bounds.csv) · [Robustness](../../projects/charging/results/scaling_stress.csv) · [Tests](../../projects/charging/tests/test_rate_scaling.py)

## Main finding

Differences in particle sizes and a common weighing error per powder cannot reproduce the twelve NMC811 block averages under a broad class of monotone discharge laws. At least one average must miss by **more than 4.36 mAh/g**, even with arbitrary positions inside the assumed size channels, rounded powder shares and a generous allowance for mass error. The same test excludes exact agreement for **all 25** ways to compare individual cells across the powders.

A separate multiplier on the effective discharge rate has a different signature. With a factor of **0.685** for powder B and no change in reported capacity, one common law fits **all twelve means exactly**. This construction needs flexible diameter locations and a response with sharp changes. Its twelve chosen steps cannot even be refitted to any of the 25 paired deletions. It demonstrates how much a fit can hide. It does not measure an intrinsic speed, a facet effect or a new material property.

## Data and prior observation

[Li et al., Nature Communications (2025)](https://doi.org/10.1038/s41467-025-65068-5) studied crystal facets, kinetics and transport. In the [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) we use Supplementary Fig. 17 for agglomerate size and volume and Supplementary Fig. 23 for half-cell capacities, with panel assignments from the [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM1_ESM.pdf), pp. 18 and 24. A denotes isotropic, B anisotropic core–shell. See [the source audit](../facet-kinetics/) for the conflicts in the separate Figure 4g and 4h export. Those two panels supply no primary outcome here. Confirmation of the mapping and current schedule is still needed.

Within each cell, average the ten consecutive discharges at each of 0.1, 0.5, 1, 3, 5 and 10 C, then give the five cells equal weight. The repeated 0.1 C block tests history. On the outbound sequence, the B minus A contrast grows from 1.28 to 62.60 mAh/g. [C57](../facet-kinetics/) found that opposite mass errors just over 0.50% per arm could admit a fit to the last rate by itself in a permissive model. That earlier test allowed an abrupt rate effect independent of diameter scaling. Here we require one law across rates. The data and prior contrasts were known at planning. The contrasts, placements and shift values below were selected after inspection.

Treat volume as active mass within each powder, a constant-density assumption. Set boundaries at geometric midpoints between reported diameters in micrometres and extrapolate the end half-channels using adjacent log spacing. Each group may distribute its mass differently inside the same channel. Nominal fits normalize each reported histogram separately. The rounding stress allows each entry, including reported zeros, to move by 0.005 percentage points subject to nonnegativity and a 100% total. It covers reporting precision only. The true interval convention, accessible mass and relative densities are unknown.

## C60 · An adjustable effective rate

First fix both mass scales. Put $h_A=1$, $h_B=h>0$. At nominal rate $r$, predict the mean as

$$
\widehat q_{ir}=E_i f(h_i r d^p),\qquad 0\le f\le 280,\quad f\ \text{nonincreasing}.
$$

For similar shapes at fixed material properties, $p=1$ represents a current per surface area scale and $p=2$ a diffusion time scale. Both simplify electrode transport. They assume additive delivered capacities and omit a common dynamic voltage cutoff. We minimize the largest absolute error among the twelve reported means, in mAh/g.

| Diameter information | Power | Equal rate factors | Best possible with any positive factor |
|---|---:|---:|---:|
| Label values | 1 | 29.399963–29.399964 | 1.507304–1.507305 |
| Label values | 2 | 29.288813–29.288814 | 5.990019–5.990020 |
| Anywhere inside channels | 1 | At least 19.764280 | Exactly 0 |
| Anywhere inside channels | 2 | At least 17.864481 | 0.130578–0.131450 |

These bounds use nominal shares. The squared-diameter limitation already occurs for A alone. Moving B along the rate axis cannot repair that discrepancy. The 0.13 lower bound for uncertain positions is small compared with the effect of cycling history. The observations cannot choose between surface control and diffusion.

### Proof and construction

Any bounded nonincreasing response on a finite ordered set of loads is a sum of downward steps with nonnegative heights totalling at most the capacity ceiling. At a threshold, the vector $v$ of mass fractions passing the threshold has one component per observation. Equal loads enter together. For any vector $w$ and target $y$, a lower bound on the uniform error is

$$
\frac{w\cdot y-280\max(0,\sup_v w\cdot v)}{\sum_j |w_j|},\qquad w\ne 0 .
$$

This follows by applying the contrast to every step, then bounding the effect of the residuals. To cover arbitrary $h$, square the load so all channel edges and rate ratios can be handled with rational arithmetic. Over a closed interval of $h^2$ use the low end to maximize B's passing mass and the high end to minimize it. Unknown positions give upper and lower cumulative mass from channel starts and ends. At any threshold maximize the contrast over that box, taking the upper bound for positive weights. This may combine placements or shifts that cannot coexist, so it only gives an exclusion. The finite sweep includes all upward and downward events, with the state just before a tie represented by the preceding interval. A zero lower endpoint and an infinite upper endpoint give conservative limiting boxes. The [cover](../../projects/charging/results/rate_cover.csv) spans every positive ratio.

We use linear programming to propose contrasts and step heights. Exact fractions check the proposed lower bounds, all constructed errors and the ceiling. At fixed label diameters the step states are attainable. For uncertain diameters, [the stored trials](../../projects/charging/scripts/rate_staircases.json) instead encode model thresholds and relative allocation choices. For each channel, split $d^{2p}$ at every interior squared threshold divided by $(h_i r)^2$. Put mass at the midpoints of the resulting intervals, with the listed relative weights or all in the first interval by default. A particle keeps its position for all six rates. We located candidate thresholds by alternating searches over step heights and within-channel allocations. Only the final witnesses are needed for verification.

For $p=1$ the resulting twelve threshold vectors form a nonsingular square matrix. Solving for the heights with rational elimination gives all positive entries, smallest about 0.106, with sum 216.6513 mAh/g. Direct substitution gives zero residual. No sample lies on a jump, so each jump could also be smoothed over a sufficiently narrow unsampled interval. No slope bound was imposed. For $p=2$ eight steps suffice for the stated upper error. Shifting B while relocating its particles to keep the same threshold indicators preserves each fit over a [nonzero interval](../../projects/charging/results/rate_intervals.csv). For each occupied piece the preceding squared cut must remain below the upper channel limit and the next cut above the lower one. Intersecting these requirements yields, for example, $0.68496\le h\le0.68504$ for the exact construction. This is a sufficient range, with no claim of uniqueness.

We froze the first construction's positions and twelve step locations and solved again for all heights separately for each cell pairing and each deletion of one cell per group. None of the 25 pairings or 25 deletions permits this same basis to interpolate the new targets within the constraints. Other locations or more steps may still work. This is a sensitivity analysis on previously used data.

## C61 · A weighing error changes two quantities

If the same estimated active mass set the current and normalized the capacity, the ratio $g_i$ of estimated to true mass multiplies **both** reported quantities to obtain their corrected values. Let $k=g_B/g_A$, let $C$ be the physical capacity ceiling and take $H\ge C/g_A$. Use any common function $F$ in the box $[0,C]$, nonincreasing in each argument, with

$$
g_i q_{ir}= E_i F(g_i r d,\ g_i r d^2).
$$

This includes arbitrary monotone interactions and every single power $1\le p\le2$ by combining arguments as $x^{2-p}y^{p-1}$. It requires neither differentiability nor a known rate curve. It still imposes a common size scaling. An independent time scale, powder-dependent slopes, common electrode cutoff, spatial concentration gradients or rate history could violate this model.

### Two inequalities for all such functions

Write $A_r,B_r$ for reported block averages. Suppose the predictions in reported units differ by at most $e$ per average. For a diameter cut $d$, let $U_i(d)$ maximize the mass of channels whose left boundary is at most $d$, and let $L_i(d)$ minimize the mass of channels ending strictly below $d$. Use the rounded-share constraints for each extreme. Maxima of the following contrasts, including a possible value zero, are [bounded by](../../projects/charging/results/scaling_support.csv)

$$
\begin{aligned}
\tfrac58 U_A(d)+\tfrac38 U_A(d/\sqrt5)-L_B(d/\sqrt{0.98}) &\le S=0.00129375,\\
U_B(d)-0.24 L_B(\sqrt{10}d)-0.985 L_A(0.89d) &\le T=0.00120000 .
\end{aligned}
$$

Only upward jumps of positive terms need checking. At a tie, count the positive mass and omit the tied negative mass. This convention can only enlarge an upper bound.

To see why these are relevant, fix a capacity level and ask which diameters achieve at least this level. Each qualifying set is an initial interval. For $k\le0.98$, denote the supremum of the qualifying A diameters at 0.1 C by $d$. The qualifying A diameters at 0.5 C cannot exceed $d/\sqrt5$. Indeed a qualifying particle at 0.5 C would still qualify if enlarged by $\sqrt5$ at 0.1 C, since neither load increases. B at 0.1 C qualifies up to at least $d/\sqrt{0.98}$, apart from a possible endpoint. This gives the first contrast.

For $k\ge0.89$ let $d$ instead be the qualifying limit for B at 10 C. B at 1 C qualifies through at least $\sqrt{10}d$, and A at 10 C through at least $0.89d$, again allowing open endpoints. This gives the second contrast. Empty anchor sets have no positive contribution. Infinite limits follow by monotonicity. Integrate the indicators from zero to $C$ and divide by $g_A$. Every block error costs at most its absolute coefficient times $e$.

Define
$$
P=\tfrac58 A_{0.1}+\tfrac38 A_{0.5}-HS,\quad Y=B_{0.1},\quad
Z=B_{10}-0.24B_1,\quad X=0.985A_{10}+HT.
$$

We obtain
$$
e\ge\frac{P-kY}{1+k}\quad(k\le0.98),\qquad
e\ge\frac{kZ-X}{0.985+1.24k}\quad(k\ge0.89).
$$

The first bound decreases with $k$, the second increases. Split all positive ratios at any $k_0$ in the overlap. Use the smaller of the two values at $k_0$ as a universal lower bound. Rational bisection locates a useful split. Validity requires only that the split is in the overlap. The hand-sized contrasts were selected after exploring numerical separations on these data. They need not be optimal.

### What this rules out

At $H=640$, the low-rate test demands $k\ge0.97866$ in its domain for an exact fit. The high-rate test demands $k\le0.83560$ in its domain. No positive ratio works. A split near 0.93864 gives **$e>4.3637$ mAh/g**. For example, this covers $C\le320$, $g_A\ge0.5$ and any positive $g_B$. For $g_A=g_B=1$ and $C=280$, the second inequality alone gives **$e>6.9184$**. With both gains within 1% of unity and $C=280$, use $H=320$ and $k\ge99/101$ to get **$e>6.1548$**. The gap concerns at least one average. It does not estimate cell variability or the likelihood of the model.

A separate horizontal multiplier $h$ on B changes the second inequality's domain to $kh\ge0.89$ while leaving its capacity coefficients unchanged. Thus for the 1% mass case, fitting within 6 mAh/g requires $h<0.89(101/99)<0.908$ under these assumptions. This is a necessary condition. The exact example at 0.685 shows sufficiency at one candidate value.

## C62 · Replication and history sensitivity

For rounded shares and $H=640$, we obtained these conservative lower bounds on maximum error, in mAh/g. Each test allows its own gains, placements and law. For the two sets of 25 comparisons the table gives the **smallest** bound across the set.

| Low-rate comparator | Group means | All cross-group pairs | Delete one per arm |
|---|---:|---:|---:|
| Initial 0.1 C | 4.3637 | 1.1089 | 3.2749 |
| Returning 0.1 C | 4.1992 | 0.8318 | 3.0818 |

The 25 comparisons share cells. They are sensitivity checks, with no independent replication claim. If the initial and returning 0.1 C means must both be fitted, even a separate history-free law for A misses by at least 1.4716 mAh/g from half its observed change. This is a direct warning against extrapolating the exact six-rate construction.

## Relation to prior work and testable next step

Published work on [multi-particle intercalation](https://scispace.com/papers/insight-into-the-charge-discharge-behaviour-of-intercalation-2snjiniia1), [diffusion-limited rates](https://scispace.com/papers/diffusion-limited-c-rate-a-criterion-of-rate-performance-for-30ot5gfg), [characteristic times](https://scispace.com/papers/quantifying-the-factors-limiting-rate-performance-in-battery-51ibio1b8p), [electrode loading](https://scispace.com/papers/quantifying-the-trade-off-between-absolute-capacity-and-rate-1w94gwppiy) and [reaction-limited scaling](https://scispace.com/papers/scaling-and-analytical-approximation-of-porous-electrode-7ef8pdc026jo) already motivates these rate variables. We screened indexed abstracts. The proposed contribution is a distribution-based incompatibility test separating a shared weighing error from an independent shift of the rate axis. Priority remains open, especially for equivalent tests in shape-constrained regression and distributional moment bounds.

Repeat on new powder lots with verified active masses, independently logged currents, measured size fractions and matched electrode loading and porosity. Randomize the rate sequence across cells and revisit reference rates. Use the contrasts above unchanged and report each exclusion margin against independently estimated uncertainty. Test any inferred horizontal shift on held-out rates. Individual-particle measurements, including contact resistance and a separate diffusion measure, are needed before a mechanism can be assigned.

## Reproduction

Use Python 3.10+, NumPy, SciPy and openpyxl. The shared reader verifies SHA-256 of the source and checks the sheet layout. The [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12635391/) carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). The repository supplies original analysis, model witnesses and aggregate calculations. Obtain the workbook from the publisher. Add --write to either calculation to rebuild its three tables. The error intervals in the shift table round outward. Other tables round to nearest for display. Solver versions can change the proposed weights, partition or last digits.

~~~sh
python3 -B projects/charging/tests/test_rate_scaling.py
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx -o /tmp/li.xlsx
python3 -B projects/charging/scripts/scaling_bounds.py /tmp/li.xlsx
python3 -B projects/charging/scripts/rate_collapse.py /tmp/li.xlsx
LI_FACET_WORKBOOK=/tmp/li.xlsx python3 -B projects/charging/tests/test_rate_scaling.py
~~~
