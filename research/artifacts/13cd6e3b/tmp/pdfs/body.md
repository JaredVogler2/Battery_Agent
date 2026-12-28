# Can one discharge law explain two powders across six rates?

**C60-62 · 28 December 2026 · Exploratory secondary analysis and a mathematical test**

[Analysis plan](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/manuscripts/rate-scaling/PLAN.md) · [Shift comparisons](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/rate_collapse.csv) · [Mass bounds](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/scaling_bounds.csv) · [Robustness](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/scaling_stress.csv) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/tests/test_rate_scaling.py)

## Main finding

Differences in particle sizes and a common weighing error per powder cannot reproduce the twelve NMC811 block averages under a broad class of monotone discharge laws. At least one average must miss by **more than 4.36 mAh/g**, even with arbitrary positions inside the assumed size channels, rounded powder shares and a generous allowance for mass error. The same test excludes exact agreement for **all 25** ways to compare individual cells across the powders.

A separate multiplier on the effective discharge rate has a different signature. With a factor of **0.685** for powder B and no change in reported capacity, one common law fits **all twelve means exactly**. This construction needs flexible diameter locations and a response with sharp changes. Its twelve chosen steps cannot even be refitted to any of the 25 paired deletions. It demonstrates how much a fit can hide. It does not measure an intrinsic speed, a facet effect or a new material property.

## Data and prior observation

[Li et al., Nature Communications (2025)](https://doi.org/10.1038/s41467-025-65068-5) studied crystal facets, kinetics and transport. In the [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) we use Supplementary Fig. 17 for agglomerate size and volume and Supplementary Fig. 23 for half-cell capacities, with panel assignments from the [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM1_ESM.pdf), pp. 18 and 24. A denotes isotropic, B anisotropic core-shell. See [the source audit](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/manuscripts/facet-kinetics/README.md) for the conflicts in the separate Figure 4g and 4h export. Those two panels supply no primary outcome here. Confirmation of the mapping and current schedule is still needed.

Within each cell, average the ten consecutive discharges at each of 0.1, 0.5, 1, 3, 5 and 10 C, then give the five cells equal weight. The repeated 0.1 C block tests history. On the outbound sequence, the B minus A contrast grows from 1.28 to 62.60 mAh/g. [C57](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/manuscripts/facet-kinetics/README.md) found that opposite mass errors just over 0.50% per arm could admit a fit to the last rate by itself in a permissive model. That earlier test allowed an abrupt rate effect independent of diameter scaling. Here we require one law across rates. The data and prior contrasts were known at planning. The contrasts, placements and shift values below were selected after inspection.

Treat volume as active mass within each powder, a constant-density assumption. Set boundaries at geometric midpoints between reported diameters in micrometres and extrapolate the end half-channels using adjacent log spacing. Each group may distribute its mass differently inside the same channel. Nominal fits normalize each reported histogram separately. The rounding stress allows each entry, including reported zeros, to move by 0.005 percentage points subject to nonnegativity and a 100% total. It covers reporting precision only. The true interval convention, accessible mass and relative densities are unknown.

## C60 · An adjustable effective rate

First fix both mass scales. Put $h_A=1$, $h_B=h>0$. At nominal rate $r$, predict the mean as

$$
\widehat q_{ir}=E_i f(h_i r d^p),\qquad 0\le f\le 280,\quad f\ \text{nonincreasing}.
$$

For similar shapes at fixed material properties, $p=1$ represents a current per surface area scale and $p=2$ a diffusion time scale. Both simplify electrode transport. They assume additive delivered capacities and omit a common dynamic voltage cutoff. We minimize the largest absolute error among the twelve reported means, in mAh/g.

| Diameter information | Power | Equal rate factors | Best shifted fit |
|---|---:|---:|---:|
| Label values | 1 | 29.399963-29.399964 | 1.507304-1.507305 |
| Label values | 2 | 29.288813-29.288814 | 5.990019-5.990020 |
| Inside channels | 1 | At least 19.764280 | Exactly 0 |
| Inside channels | 2 | At least 17.864481 | 0.130578-0.131450 |

These bounds use nominal shares. The squared-diameter limitation already occurs for A alone. Moving B along the rate axis cannot repair that discrepancy. The 0.13 lower bound for uncertain positions is small compared with the effect of cycling history. The observations cannot choose between surface control and diffusion.

### Proof and construction

Any bounded nonincreasing response on a finite ordered set of loads is a sum of downward steps with nonnegative heights totalling at most the capacity ceiling. At a threshold, the vector $v$ of mass fractions passing the threshold has one component per observation. Equal loads enter together. For any vector $w$ and target $y$, a lower bound on the uniform error is

$$
\frac{w\cdot y-280\max(0,\sup_v w\cdot v)}{\sum_j |w_j|},\qquad w\ne 0 .
$$

This follows by applying the contrast to every step, then bounding the effect of the residuals. To cover arbitrary $h$, square the load so all channel edges and rate ratios can be handled with rational arithmetic. Over a closed interval of $h^2$ use the low end to maximize B's passing mass and the high end to minimize it. Unknown positions give upper and lower cumulative mass from channel starts and ends. At any threshold maximize the contrast over that box, taking the upper bound for positive weights. This may combine placements or shifts that cannot coexist, so it only gives an exclusion. The finite sweep includes all upward and downward events, with the state just before a tie represented by the preceding interval. A zero lower endpoint and an infinite upper endpoint give conservative limiting boxes. The [cover](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/rate_cover.csv) spans every positive ratio.

We use linear programming to propose contrasts and step heights. Exact fractions check the proposed lower bounds, all constructed errors and the ceiling. At fixed label diameters the step states are attainable. For uncertain diameters, [the stored trials](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/scripts/rate_staircases.json) instead encode model thresholds and relative allocation choices. For each channel, split $d^{2p}$ at every interior squared threshold divided by $(h_i r)^2$. Put mass at the midpoints of the resulting intervals, with the listed relative weights or all in the first interval by default. A particle keeps its position for all six rates. We located candidate thresholds by alternating searches over step heights and within-channel allocations. Only the final witnesses are needed for verification.

For $p=1$ the resulting twelve threshold vectors form a nonsingular square matrix. Solving for the heights with rational elimination gives all positive entries, smallest about 0.106, with sum 216.6513 mAh/g. Direct substitution gives zero residual. No sample lies on a jump, so each jump could also be smoothed over a sufficiently narrow unsampled interval. No slope bound was imposed. For $p=2$ eight steps suffice for the stated upper error. Shifting B while relocating its particles to keep the same threshold indicators preserves each fit over a [nonzero interval](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/rate_intervals.csv). For each occupied piece the preceding squared cut must remain below the upper channel limit and the next cut above the lower one. Intersecting these requirements yields, for example, $0.68496\le h\le0.68504$ for the exact construction. This is a sufficient range, with no claim of uniqueness.

We froze the first construction's positions and twelve step locations and solved again for all heights separately for each cell pairing and each deletion of one cell per group. None of the 25 pairings or 25 deletions permits this same basis to interpolate the new targets within the constraints. Other locations or more steps may still work. This is a sensitivity analysis on previously used data.

## C61 · A weighing error changes two quantities

If the same estimated active mass set the current and normalized the capacity, the ratio $g_i$ of estimated to true mass multiplies **both** reported quantities to obtain their corrected values. Let $k=g_B/g_A$, let $C$ be the physical capacity ceiling and take $H\ge C/g_A$. Use any common function $F$ in the box $[0,C]$, nonincreasing in each argument, with

$$
g_i q_{ir}= E_i F(g_i r d,\ g_i r d^2).
$$

This includes arbitrary monotone interactions and every single power $1\le p\le2$ by combining arguments as $x^{2-p}y^{p-1}$. It requires neither differentiability nor a known rate curve. It still imposes a common size scaling. An independent time scale, powder-dependent slopes, common electrode cutoff, spatial concentration gradients or rate history could violate this model.

### Two inequalities for all such functions

Write $A_r,B_r$ for reported block averages. Suppose the predictions in reported units differ by at most $e$ per average. For a diameter cut $d$, let $U_i(d)$ maximize the mass of channels whose left boundary is at most $d$, and let $L_i(d)$ minimize the mass of channels ending strictly below $d$. Use the rounded-share constraints for each extreme. Maxima of the following contrasts, including a possible value zero, are [bounded by](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/scaling_support.csv)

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

\newpage

## C62 · Replication and history sensitivity

For rounded shares and $H=640$, we obtained these conservative lower bounds on maximum error, in mAh/g. Each test allows its own gains, placements and law. For the two sets of 25 comparisons the table gives the **smallest** bound across the set.

| Low-rate comparator | Group means | All cross-group pairs | Delete one per arm |
|---|---:|---:|---:|
| Initial 0.1 C | 4.3637 | 1.1089 | 3.2749 |
| Returning 0.1 C | 4.1992 | 0.8318 | 3.0818 |

The 25 comparisons share cells. They are sensitivity checks, with no independent replication claim. If the initial and returning 0.1 C means must both be fitted, even a separate history-free law for A misses by at least 1.4716 mAh/g from half its observed change. This is a direct warning against extrapolating the exact six-rate construction.


\includegraphics[width=\linewidth]{scale.pdf}

**Figure 1.** Minimum guaranteed mismatch for at least one of the twelve means under three mass allowances, with uncertainty in shares and diameter locations. These are lower bounds on model error. The independent shift in C60 changes a different quantity.

## Relation to prior work and testable next step

Published work on [multi-particle intercalation](https://scispace.com/papers/insight-into-the-charge-discharge-behaviour-of-intercalation-2snjiniia1), [diffusion-limited rates](https://scispace.com/papers/diffusion-limited-c-rate-a-criterion-of-rate-performance-for-30ot5gfg), [characteristic times](https://scispace.com/papers/quantifying-the-factors-limiting-rate-performance-in-battery-51ibio1b8p), [electrode loading](https://scispace.com/papers/quantifying-the-trade-off-between-absolute-capacity-and-rate-1w94gwppiy) and [reaction-limited scaling](https://scispace.com/papers/scaling-and-analytical-approximation-of-porous-electrode-7ef8pdc026jo) already motivates these rate variables. We screened indexed abstracts. The proposed contribution is a distribution-based incompatibility test separating a shared weighing error from an independent shift of the rate axis. Priority remains open, especially for equivalent tests in shape-constrained regression and distributional moment bounds.

Repeat on new powder lots with verified active masses, independently logged currents, measured size fractions and matched electrode loading and porosity. Randomize the rate sequence across cells and revisit reference rates. Use the contrasts above unchanged and report each exclusion margin against independently estimated uncertainty. Test any inferred horizontal shift on held-out rates. Individual-particle measurements, including contact resistance and a separate diffusion measure, are needed before a mechanism can be assigned.

## Reproduction

Use Python 3.10+, NumPy, SciPy and openpyxl. The shared reader verifies SHA-256 of the source and checks the sheet layout. The [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12635391/) carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). The repository supplies original analysis, model witnesses and aggregate calculations. Obtain the workbook from the publisher. Add --write to either calculation to rebuild its three tables. The error intervals in the shift table round outward. Other tables round to nearest for display. Solver versions can change the proposed weights, partition or last digits.

~~~sh
python3 -B projects/charging/tests/test_rate_scaling.py
host=https://pmc-oa-opendata.s3.amazonaws.com
curl -fL $host/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx -o /tmp/li.xlsx
python3 -B projects/charging/scripts/scaling_bounds.py /tmp/li.xlsx
python3 -B projects/charging/scripts/rate_collapse.py /tmp/li.xlsx
export LI_FACET_WORKBOOK=/tmp/li.xlsx
python3 -B projects/charging/tests/test_rate_scaling.py
~~~


\clearpage

# Can one effective particle length explain both charge transfer and sodium transport?

**C63-64 · 28 December 2026 · Exploratory analysis of 16 individual Prussian blue particles**

[Plan and follow-ups](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/manuscripts/particle-kinetics/PLAN.md) · [Analysis](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/scripts/particle_kinetics.py) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/tests/test_particle_kinetics.py) · [Joint bounds](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/particle_kinetics_joint.csv)

## Finding

Even if each particle is given its own freely fitted length, **no common choice of the tested geometry and transport laws reproduces the 16 reported impedance fits within a factor of three on every component**. The minimum tolerance is approximately 3.15521 over the broad power-law family below. The strongest conflict is already present in the two fitted diffusion-element parameters. Allowing arbitrary particle-specific charge-transfer kinetics alone cannot resolve it.

The conclusion is sensitive to uncertain observations. After removing the most favorable two particles, a factor of 1.81463 suffices for the broad family. Only one of 120 such deletions allows a twofold fit. A conventional self-similar geometry with diffusion length proportional to particle length still needs a factor above three after **every** double deletion. These are discrepancies required of fitted circuit components. They are neither measurement precision estimates nor intrinsic kinetic rate ratios.

## Independent data and measurement scope

Brian Roehrich and Lior Sepunaru, [*Impedimetric Measurement of Exchange Currents and Ionic Diffusion Coefficients in Individual Pseudocapacitive Nanoparticles*](https://doi.org/10.1021/acsmeasuresciau.4c00017), *ACS Measurement Science Au* 4, 467-474 (2024). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11342456/) · [Supporting information](https://pmc-oa-opendata.s3.amazonaws.com/PMC11342456.1/tg4c00017_si_001.pdf), Figure S4 and Table S1, pp. 6-7. The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This analysis extracts fitted parameters, transforms units and computes new aggregate checks. The original authors did not endorse it.

The authors studied individual Prussian blue particles on glassy carbon with an aqueous NaCl electrolyte using scanning electrochemical cell microscopy and impedance spectroscopy. Their original result was substantial dispersion in estimated exchange current density and sodium diffusivity, with little association with particle size. They also report unstable contacts and exclusions, discuss possible series contact resistance and note two imprecise diffusivity points. We test how much discrepancy remains even if the true active length differs from the measured size. This independent system tests a geometric explanation motivated by [C56-57](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/manuscripts/facet-kinetics/README.md). It cannot resolve lithium nickel manganese cobalt oxide facet kinetics. See also [Günther et al. (2026)](https://doi.org/10.1149/1945-7111/ae6e9a) on secondary particle size and transport in NMC622.

We used all 16 Table S1 records. Only published parameter estimates are analyzed. There is no refit of the complex spectra, independent replicate batch, fit covariance matrix in the table or separate measurement of electrically active footprint. A summary of the original work and the table were known when the [plan](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/manuscripts/particle-kinetics/PLAN.md) was written. The continuum test and contact stresses are follow-ups.

Related evidence helps distinguish the relevant length scales. [Niu et al. (2022)](https://doi.org/10.1038/s41467-022-30058-4) studied optical impedance of Prussian blue particles and reported a surface charging depth of roughly two unit cells across sizes. A charging layer and the diffusion length in a circuit model need not coincide. [Min et al. (2023)](https://doi.org/10.1039/D3EE00953J) address size-independent times in polycrystalline particles and [Wei et al. (2020)](https://doi.org/10.1021/jacs.0c06171) examine heterogeneous electrical contacts. These comparisons motivate the alternative models. None supplies an error budget for the present table.

### Reading the fits

Let $u,v$ be the two SEM side estimates, $A=uv$, $R_{ct}$ charge-transfer resistance, $C_d$ intercalation capacitance and $R_d$ diffusion resistance. Both resistances use G$\Omega$ and capacitance uses pF. The paper uses

$$
j_0=\frac{RT/F}{A R_{ct}}, \qquad \tau=R_d C_d,\qquad D=\frac{\ell^2}{3\tau}.
$$

Use SI units in the equations. The study probes the Prussian white to Prussian blue transition with a 50 mV peak-to-peak multisine at 18 frequencies spanning 1 Hz to 1 kHz. The numerical product of the two diffusion-element columns gives milliseconds. The source uses $\ell=20$ nm throughout. Hence $D$ is derived, as is $j_0$. We do not count either as new evidence. Multiplying side lengths for area is distinct from the arithmetic mean side length used on the paper's figure axes.

[Extraction audit](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/particle_kinetics_audit.csv). We read the embedded table image by matching identical rasterized digits, checking all seven selected columns visually and pinning a checksum of the recognized text. Half a displayed unit in each resistance, capacitance and derived column permits all 16 diffusion estimates. With printed side lengths, the common thermal voltage compatible with the reported currents and rounded resistances spans 25.675-25.707 mV, consistent with 25.693 mV. That check cannot validate the physical contact area.

## C63 · What predicts a withheld fit?

Group particles by identical unordered pairs of measured side lengths, giving 14 groups. Withhold a whole group, estimate the median of $\log(Y/X)$ on every other particle, then add it to $\log X$ in the withheld group. Use each particle exactly once for scoring. No power is fitted. The typical factor is the exponential of the mean absolute natural-log error. The worst factor exponentiates the largest such error.

| Target | Multiplier $X$ | Typical factor | Worst factor |
|---|---|---:|---:|
| Conductance $1/R_{ct}$ | Constant | 1.718 | 8.630 |
| | Footprint $A$ | 1.693 | 6.858 |
| | $C_d^{2/3}$ | 1.539 | 3.688 |
| | $C_d$ | 1.931 | 5.398 |
| Diffusion time $\tau$ | Constant | 2.681 | 26.035 |
| | Footprint $A$ | 2.623 | 11.718 |
| | $C_d^{2/3}$ | 2.305 | 20.534 |

[Scores](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/particle_kinetics_heldout.csv) · [Deletion stresses](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/particle_kinetics_deletions.csv). If $C_d$ tracks accessible volume, $C_d^{2/3}$ could track area or squared length. It has the lowest mean absolute log error for both targets, although footprint has the lower worst error for time. Repeating the group holdout after each double deletion, the capacitance proxy beats footprint on average error in 106 of 120 comparisons for conductance and 118 for time. The deletion subsets overlap and provide no independent significance test.

This is a comparison conditional on other fitted quantities for the withheld particle. Capacitance and transfer resistance came from the same spectrum, and the time target explicitly multiplies by capacitance. The time comparison in particular can benefit from shared fit errors. It cannot support using a known electrode size to forecast transport performance. We therefore test the three underlying fitted components directly.

## C64 · A joint test allowing unknown effective sizes

Let $L_i>0$ be an arbitrary effective size. Each fitted column $X_{ij}$ has one common scale $a_j>0$ and one power $p_j$ in the model $a_j L_i^{p_j}$. Assume conductance proportional to area. If capacitance tracks volume and the diffusion path scales as length at common diffusivity, then $R_d=\tau/C_d$ scales inversely with length. We also test constant diffusion depth with volume capacitance, and a fixed-thickness active layer with area capacitance and constant diffusion time.

| Law | Powers for $R_{ct}, C_d, R_d$ | Free length | Best after one deletion | Best after two | Length fixed to $\sqrt{uv}$ |
|---|---|---:|---:|---:|---:|
| Self-similar | -2, 3, -1 | 7.198 | 4.807 | 3.030 | 18.032 |
| Fixed diffusion depth | -2, 3, -3 | 3.155 | 2.877 | 1.874 | 29.644 |
| Area only | -2, 2, -2 | 3.155 | 2.877 | 1.906 | 19.803 |

Values are the least factor $K\ge1$ allowing each model prediction to fall between the printed lower endpoint divided by $K$ and the upper endpoint times $K$. Before that expansion allow independent rounding of ±0.005 G$\Omega$ for $R_{ct}$, ±0.005 pF for $C_d$ and ±0.0005 G$\Omega$ for $R_d$. This is generous about possible error correlations but ignores fit uncertainty beyond the stated tolerance. The [joint table](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/particle_kinetics_joint.csv) also reports point estimates and a ±10% SEM length sensitivity. For the self-similar law, the [two-column tests](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/particle_kinetics_pairs.csv) require factors 1.874 for $R_{ct},C_d$, 5.156 for $R_{ct},R_d$ and 7.198 for $C_d,R_d$.

### Why the tolerance is sharp

Set $\delta=\log K$. Divide the logs of both endpoints of each observation by its power and sort the two results into $[l_{ij},h_{ij}]$. Write $w_j=1/|p_j|$, $r_i=\log L_i$, $z_j=\log(a_j)/p_j$. Feasibility requires

$$
l_{ij}-w_j\delta \le r_i+z_j \le h_{ij}+w_j\delta .
$$

A measured size constraint is one extra log column with weight zero. Its offset can be fixed to zero by shifting all row effects and offsetting all columns. For a row to admit a common value, every lower endpoint for $r_i$ must be at most every upper endpoint. Taking the strongest inequalities across particles gives

$$
z_j-z_k \ge E_{jk}-(w_j+w_k)\delta,\qquad E_{jk}=\max_i(l_{ij}-h_{ik}).
$$

Summing around any directed cycle eliminates the column effects. Thus the exact minimum $\delta$ is the larger of zero and

$$
\max_{\mathcal C}\frac{\sum_{(j,k)\in\mathcal C} E_{jk}}{2\sum_{j\in\mathcal C} w_j}.
$$

It suffices to enumerate simple cycles on the three or four columns. At this value there is no positive cycle in the lower constraints. The longest path distances from a zero source give feasible offsets, and every row then has a nonempty interval. The script constructs and verifies them. This uses the standard difference-constraints criterion. A cycle and a feasible fit give the lower and upper certificates independently. Pairwise tests alone could miss longer cycles.

### Can a different size exponent save the explanation?

Allow $C_d\propto L^q$ with $2\le q\le3$ and $R_d\propto C_d^{-\theta}$ with $0\le\theta\le1$. Hence $\tau\propto C_d^{1-\theta}$ can grow with accessible inventory or stay constant. This is a family of common power laws. It permits a wider range than the two fixed depth assumptions. A fixed exponent across particles still excludes independent variations in shape, wetting, depth and microscopic rate.

For either resistance $R\propto C_d^{-s}$, write $t=s/(1+s)$. For $R_{ct}$ this gives $s=2/q$ and $0.4\le t\le0.5$. For $R_d$ it gives $s=\theta$ and $0\le t\le0.5$. With minus and plus denoting printed rounding limits, a common prefactor requires for every pair $i,k$

$$
\delta\ge\frac12\left[
(1-t)\log\frac{R_i^-}{R_k^+}
+t\log\frac{C_{d,i}^-}{C_{d,k}^+}
\right].
$$

This follows by bounding the ratio of $RC_d^s$ by $K^{2(1+s)}$. Minimize the maximum of these affine functions and zero over each allowed interval. The upper envelope's endpoints and breakpoints suffice. The larger of the two separate minima is a lower bound for a simultaneous fit. It relaxes the requirement that both pairs use the same corrected capacitance.

[Continuum results](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/particle_kinetics_family.csv). For each deletion count the minimum lower bound across subsets matches an explicit joint fit to numerical tolerance. An attaining example uses $q\approx2.74596$, $\theta=1$. Other exponents may tie. This is a witness selected on the same data and has no interpretation as an estimated dimension.

| Removed | Subsets | Smallest joint factor | Subsets requiring over twofold |
|---|---:|---:|---:|
| None | 1 | 3.15521 | 1 |
| One | 16 | 2.87680 | 16 |
| Two | 120 | 1.81463 | 119 |

The exceptional double deletion removes data rows 2 and 3 of Table S1, counting from one below the header. They are the two highest tabulated diffusivity estimates. We make no claim about which fit errors are genuine. A selection of two rows because they weaken a result is a stress test only.

## Separating contact uncertainties from intrinsic kinetics

Let $h_i$ be the fraction of the estimated footprint actually in contact and $\rho_i$ the fraction of fitted transfer resistance attributable to a series contact. Under a common thermal voltage,

$$
P_i=R_{ct,i}A_i = \frac{RT/F}{j_i h_i (1-\rho_i)} .
$$

For positive interval observations $P_i\in[a_i,b_i]$ the least possible largest-to-smallest ratio is $S=\max(1,\max_i a_i/\min_i b_i)$. Clipping to the narrowest intersecting range attains it. If $h_i\ge h_*$ and $\rho_i\le\rho_*$, the intrinsic density ratio must be at least $\max(1,S h_*(1-\rho_*))$. The bound is sharp if nuisances vary independently, since the product of coverage and the noncontact resistance share fills the interval from $h_*(1-\rho_*)$ to one.

[Contact and path sensitivities](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/charging/results/particle_kinetics_contact.csv). At printed dimensions and with resistance rounding, $S=17.79$. With equal intrinsic density and full contact area, the series share must reach at least 94.38% somewhere. With no series term, at least one contact must use 5.62% or less of its footprint. If coverage is at least half and series resistance contributes at most half everywhere, the density ratio must reach 4.45. Combining ±10% length uncertainty and favorable removal of two particles leaves no required density variation under that same stress. None of these nuisance bounds was measured.

If instead diffusivity is common, the relative path length $\ell_i/\sqrt{A_i}$ must vary as $\sqrt{R_{d,i}C_{d,i}/A_i}$. Its minimum spread is 8.25-fold, or 4.17-fold allowing ±10% SEM length and the most favorable two removals. The deletion sets for different questions may differ. Neither contact nor path variation is identified from the circuit fit alone.


\includegraphics[width=0.79\linewidth]{impedance.pdf}

**Figure 2.** Removing two particles can bring the broader family below a factor of two. Each bar shows the best subset for that particular test. The two families need not select the same subset.

## Decision and replay

Keep the joint inconsistency as a quantitative challenge to single-length models. A direct test needs repeated spectra with parameter covariance, separately measured three-dimensional active volume, contact coverage and an independent charge or diffusion measurement on the same particles. Validate the capacitance proxy on a new batch before using it to compare materials. No cell-level performance, safety or charging-speed improvement follows.

Run from the repository root. Offline tests use the Python 3.10+ standard library. The calculation adds PyMuPDF (tested with 1.26.6) and verifies the [pinned supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC11342456.1/tg4c00017_si_001.pdf) with SHA-256 \newline\texttt{0a4910fd1f9f72b1bdf534a3224726541e8acec72b5b9e9290a543de92e02455}.\newline{} It checks all seven aggregate CSVs. Add `--write` to regenerate them. The optional last command independently solves nine full-data regressions and the favorable deletion witness with NumPy and SciPy linear programming. The tolerance proof is analytic. The numerical implementation uses floating point and checks primal agreement in log units to $10^{-11}$.

~~~sh
python3 -B projects/charging/tests/test_particle_kinetics.py
host=https://pmc-oa-opendata.s3.amazonaws.com
curl -fL $host/PMC11342456.1/tg4c00017_si_001.pdf -o /tmp/pbsi.pdf
python3 -B projects/charging/scripts/particle_kinetics.py --supplement /tmp/pbsi.pdf
export PB_TABLE_S1=/tmp/pbsi.pdf
python3 -B projects/charging/tests/test_particle_kinetics.py
~~~


\clearpage

# Can polarization explain the sodium inventory discrepancy?

**M13-14 · 28 December 2026 · Exploratory secondary analysis of matched full-cell curves**

[Plan and extensions](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/manuscripts/sodium-polarization/PLAN.md) · [Analysis](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/materials/scripts/sodium_polarization.py) · [Offline tests](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/materials/tests/test_sodium_polarization.py) · [Inventory model and derivation](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/manuscripts/sodium-inventory/README.md)

## Finding

In Qin and colleagues' two full-cell histories, the gap between charge and discharge voltage depends strongly on where it is measured. At 5 mAh/g back from the charged endpoint, the gap grew by at least **85.9 mV in control and 116.6 mV with oxalate** compared with the branch switch. That pattern contradicts a single resistance acting on a reversible curve at fixed current under the matching assumptions below.

Allowing a different constant discharge loss for each cell and cycle, with the losses differing by at most 250 mV within each pair, still leaves the M12 inventory conflict in **97 of 97** matched discharges. When we instead allow the equilibrium voltage to lie anywhere between the two measured branches, the number with a certified conflict falls to **45 of 97**, or **43** with additional capacity misalignment. These counts allow ±20 mV per voltage reading. The broader model leaves every late-cycle comparison unresolved. It does not establish a physical fit for those cycles.

The clearest new prediction concerns the size of any explanation based on polarization. With ±5 mV recording error and up to 250 mV difference in midrange loss, the inventory interpretation requires **more than 90 mV of within-discharge variation** in at least one arm of every pair. This is a conditional lower bound, with no independent measurement of the equilibrium voltage.

## Evidence and scope

Nan Qin, Yifan Li and colleagues, [*Integrating dry-processing and pre-sodiation enables high-energy sodium ion batteries*](https://doi.org/10.1038/s41467-025-66492-3), *Nature Communications* 16, 11474 (2025). We inspected the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12748663/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM1_ESM.pdf) and [Source Data](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx). The authors discuss changes in electrode porosity, polarization and cycling after adding sodium oxalate. We test how different accounts of the voltage losses affect the charge accounting.

Figure 7 and methods, PDF pp. 9-11, describe hard carbon (HC) paired with sodium vanadium phosphate (NVP), with or without sodium oxalate, and 0.2 C cycling after precycling. Each plotted history represents a single cell. [M09](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/manuscripts/sodium-profiles/README.md) found a numerical alignment between the cycling and profile worksheets. We retain `Figure 7e` cycles $n=7,\ldots,103$, indexed by $k=n-3$. In `Figure 7f` take pair number $n-5$ starting in A for control and $n-3$ starting in GT for treatment. Each pair contains capacity and voltage, with a blank row separating charge and discharge. We reverse the charge sequence about its final recorded capacity. All specific capacities are in mAh/g NVP. The primary levels, models and subsequent refinements are identified in the plan. All voltage and capacity allowances are sensitivity assumptions. The source does not establish them as accuracy limits. The earlier work inspected the same cycles.

Other electrochemical measurements provide context only. In `Figure 5h` the positive-electrode intermittent titration data give [median IR drops](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/materials/results/profiles_polarization_pulse.csv) of 12.40 and 18.45 mV for the increasing and decreasing state-of-charge sequences in control, and 12.10 and 13.60 mV with presodiation. Individual drops extend to 177.7 mV. We take positive numerical drops from columns C, F, J and M as grouped in that sheet. The Figure 5 measurements and symmetric-cell impedances have different test conditions from the full-cell cycling histories. We do not use them to set a full-cell resistance or a voltage tolerance.

## M13 · A within-cycle check on a constant resistance

Define the charge coordinate $q=C-Q_{\rm charge}$ in reverse order and discharge coordinate $q=Q_{\rm discharge}$, with both zero at the charged endpoint. If both branches retrace identical states at equal current magnitude and all voltage loss is a constant $IR$, their voltage difference must be $2IR$ at every shared coordinate.

Let $J$ denote last charge voltage minus first discharge voltage. At interior $q=1,5,10$, we compare the lowest charge voltage to the highest discharge voltage around the matched point. The charge coordinate has up to ±0.01 mAh/g uncertainty from two rounded records and discharge up to ±0.005. Include one additional 0.01 step on each side to capture any interpolating segment, retaining all repetitions. This lower bound requires that no hidden excursion leaves the range of adjacent samples. We compute differences from $J$ within each cycle before taking minima.

| Arm | $J$ minimum / median / maximum, mV | Minimum growth at 1 | At 5 | At 10 |
|---|---:|---:|---:|---:|
| Control | 69.5 / 90.2 / 122.5 | 85.2 | 85.9 | 61.9 |
| Oxalate | 66.1 / 76.9 / 85.9 | 83.3 | 116.6 | 92.3 |

[Voltage gaps and apparent resistance](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/materials/results/profiles_polarization_gaps.csv). An error of ±$e$ mV per reading could reduce each growth by at most $4e$ mV. At $e=20$ both arms retain positive growth at 1 and 5 in all cycles. At 10 the same check remains positive in 25 control and all 97 oxalate records.

Using 1 C = 100 mA/g and the cycle-test NVP masses of 59.49 and 61.43 mg from Supplementary Table 14 (p. 51) implies 1.1898 and 1.2286 mA. Dividing $J$ by twice those currents gives 29.21-51.48 $\Omega$ and 26.90-34.96 $\Omega$ respectively. These are **apparent switch values**. Each initial discharge voltage is repeated at the first positive capacity. The export has no simultaneous timestamps and current readback here. A dwell, incomplete current transition, residual charge polarization, interpolated first point, state drift or mismatch of capacities could invalidate the switch interpretation. Branch hysteresis and evolving transport losses are also candidates.

## M14 · What if the two cells have different losses?

### The conditional chemical test

From [M11-12](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/manuscripts/sodium-inventory/README.md) let $J_{\rm prior}$ be the treated-minus-control excess net external charge through the previous discharge, distinct from the switch voltage $J$. With direct charge and discharge endpoints from cycle 7 onward, allow ±0.005 mAh/g on each endpoint. For the first six cycles reconstruct charge from the discharge and coulombic efficiency, allowing ±0.005 mAh/g and ±0.1 percentage points. Use the lowest possible excess through each previous endpoint. Each tabulated mass may vary independently by ±0.005 mg.

Let $X(V)$ be the difference in capacity reached at equal corrected voltage and $R$ its range over the tested levels. If the common equilibrium voltage is continuous, decreases strictly with NVP sodium and increases strictly with HC sodium, the two sodium-state differences at equal voltage have the same sign. With nonnegative excess exchangeable inventory $\delta$, one-for-one transfer and fixed stocks during each discharge, the NVP state difference is between zero and $\delta+\eta$. The term $\eta$ allows the different HC/NVP ratios, giving the control access to all three native Na per NVP formula. Starting states add a constant to $X$, so $R\le\delta+\eta$.

If **all** the prior excess net charge has been irreversibly lost, and there is no additional relative source of accessible sodium, then $\delta\le P-J_{\rm prior}$. Combining these gives a test for a lower bound $R^-$ on the range,

$$
B=J_{\rm prior}^{\rm low}+R^- -P_{\max}-\eta_{\max}.
$$

We use 44.51284 mAh/g for the maximum two-Na oxalate allowance and 3.72811 for the ratio correction, with unrounded numbers in code. Positive $B$ excludes the **joint** assumptions. It cannot determine how much missing charge is still mobile without the rest of the model.

### A continuous check of constant voltage shifts

Write the true discharge signal as common-law voltage minus an arm-specific constant $\rho_j$. A cycle can have its own two constants. For the switch bound, assume opposite currents of equal magnitude, identical states at reversal and a charge overpotential at least as large as the discharge loss. Then $0\le\rho_j\le (J_j+2e)/2$. Passive losses alone at a common state give only $\rho_j\le J_j+2e$. The separate differential shift test below does not impose symmetry.

For a control target $u$ the common-law level is $u+\rho_0$. As discharge proceeds, the common-law voltage decreases because sodium shifts from HC into NVP. The corresponding treated target is $u+\rho_0-\rho_1$. We cover the **whole interval** of differential shifts, partitioned into pieces of width at most 0.5 mV. On each piece $[l,h]$ the possible recorded levels lie in $[u-e,u+e]$ and $[u+l-e,u+h+e]$. As a separate check, drop the switch constraint and cover differential shifts from -250 to +250 mV in 2 mV pieces. This wider range is a stress test.

For a target interval, bracket the first passage between the sample before the first voltage at or below the higher target and the first at or below the lower target. Expand by the coordinate allowance. For levels in 0.1 V steps from 3.6 through 2.2 V, keep only those bracketed for both arms throughout the piece. Subtract opposite capacity endpoints to obtain $[L_u,U_u]$ for each difference. Then

$$
R^-\ =\ \max(0,\max_u L_u-\min_u U_u).
$$

Take the smallest result over the pieces. This procedure includes shifts between grid points. It can underestimate the true minimum because it permits different choices within a piece for different voltages.

### A prediction for state-dependent polarization

The [wide-offset test](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/materials/results/profiles_polarization_variation.csv) also yields a lower bound on how strongly a discharge correction must change with state. Write the loss over one discharge as its midrange $c_j$ plus a residual of absolute value at most half the loss range. Suppose the two midranges differ by at most 250 mV and each arm's recording error is at most 5 mV. If both losses have range at most $S$ mV, use the same interval cover with total allowance $e=5+S/2$. Here midrange means half the sum of the minimum and maximum loss. No functional form for the residual is required. Monotone equilibrium voltage ensures the true crossing remains bracketed even if the reported voltage reverses locally.

| Tested upper limit $S$ on both loss ranges, mV | Pairs incompatible with that limit, out of 97 |
|---:|---:|
| 40, 50, 60, 70, 80 or 90 | 97 at each limit |
| 110 | 94 |
| 150 | 68 |
| 190 | 59 |
| 230 | 0 |

At $S=90$ mV the smallest positive margin is 0.880 mAh/g. To preserve the inventory interpretation, **at least one cell in each comparison needs a discharge correction varying by more than 90 mV**, given the stated midrange and recording assumptions. Different cells can be limiting on different cycles. The exploratory grid gives a necessary condition. Actual overpotentials and the sharp boundary remain unknown. For larger errors, loss of common voltage support can weaken the test further. A zero count cannot demonstrate feasibility.

### Allow arbitrary passive losses between the branches

Consider a less restrictive account of polarization that requires no switch-based resistance or fixed voltage offset. At a matched state let $V_d$ be discharge voltage and $V_c$ be charge voltage on the reversed axis. Assume the equilibrium voltage $U$ lies between them, allowing measurement error,

$$
V_d(q)-e\le U(q)\le V_c(q)+e .
$$

For each level $u$, a discharge sample above $u+e$ establishes that the equilibrium curve is still above $u$ there. A reversed charge sample at or below $u-e$ establishes that the equilibrium curve has fallen to or below $u$ by that point. Use the discharge sample just before the first possible crossing for the lower capacity and the first qualifying reversed charge sample for the upper. This avoids using a modeled polarization partition. The central requirement is that the two coordinates actually reference the same reversible states.

We also relax registration. For every reversed charge sample used as an upper bound, allow its corresponding discharge state to lie up to $|C-D|+0.010$ mAh/g later than the charge coordinate, where $C,D$ are the reported charge and discharge capacities. This extra allowance includes uncertainty in the two endpoints. The ordinary ±0.010 mAh/g uncertainty of the reversed coordinate is applied separately. The mismatch is a sensitivity scale. Irreversible currents need not shift the correspondence by less than that amount. Retain a level only if the expanded upper bound fits inside the smallest possible discharge capacity in both arms. Compute $R^-$ from the resulting intervals as above.

## Results and decision

[All models, grouped cycles and grid checks](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/materials/results/profiles_polarization_bounds.csv). Each entry below counts positive margins $B$ under the M12 adverse charge and mass allowances. The final column is the smallest signed margin in mAh/g at ±20 mV.

| Voltage model | ±0.05 mV | ±5 mV | ±20 mV | Minimum margin |
|---|---:|---:|---:|---:|
| No shift, M12 comparison | 97 | 97 | 97 | +7.83 |
| Constant losses bounded by the switch | 97 | 97 | 97 | +5.30 |
| Constant differential shift up to ±250 mV | 97 | 97 | 97 | +5.25 |
| Passive interval between branches | 53 | 51 | 45 | -10.31 |
| Passive with extra registration allowance | 50 | 48 | 43 | -14.71 |

Under ±20 mV the constant-loss check keeps all 15 levels. The broad shift check has at least 13 in every subinterval. The passive interval check keeps 10-12, or 8-11 with additional registration uncertainty. At this error level the result varies with cycling history.

| Working indices | Pairs | Switch-bounded constant | Passive | Passive with registration allowance |
|---|---:|---:|---:|---:|
| Early, 4-20 | 17 | 17 | 17 | 17 |
| Middle, 21-50 | 30 | 30 | 28 | 26 |
| Late, 51-100 | 50 | 50 | 0 | 0 |

The smallest early margin remains **+6.36 mAh/g** even in the last column. Repeating the passive checks with 1 mV level spacing instead of 100 mV gives the same exclusion counts at all three error allowances. All profiles also exclude a simple translation of the equilibrium curve under the passive bounds. Even with registration and ±20 mV, the lower bound on the range of capacity differences is at least 3.57 mAh/g. A translation would require zero range over the common levels.

\newpage

**Decision.** A constant resistance difference cannot resolve the discrepancy under the stated assumptions. Allowing losses to change with state weakens the conclusion substantially, especially late. The early comparisons still challenge counting the entire prior net imbalance as permanent sodium loss. Possible alternatives include sodium carried between endpoints, changing access to the original stock, current from other reactions, distinct electrode voltage laws, hysteresis, or a failure of branch registration. A full-cell gap alone cannot assign the voltage loss to the cathode, HC, electrolyte or contacts.

The most informative independent evidence would be current and voltage timestamps across reversals, relaxed electrode potentials at matched sodium contents and an independent measure of remaining mobile sodium. These would test whether the passive ordering and the required variation of discharge losses hold. The original records have no independent cell-level replication available for this test.


\includegraphics[width=\linewidth]{losses.pdf}

**Figure 3.** Each bar counts incompatible cycles among the same 97 discharges at a 20 mV allowance. A comparison left unresolved by a bound may still be physically impossible.

## Reproduction and credit

The article credits Qin et al. and carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). This repository provides original analysis and aggregates only. The underlying workbook and figures remain with the source. Consult the publisher's terms for reuse.

The offline tests cover synthetic curves with known constant or state-dependent losses, repeated capacity coordinates, nonmonotone measured voltage, continuous offset bounds and saved summaries. Python 3.10+ and the standard library suffice.

~~~sh
python3 -B projects/materials/tests/test_sodium_polarization.py
host=https://pmc-oa-opendata.s3.amazonaws.com
curl -fL $host/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx -o /tmp/qin.xlsx
python3 -B projects/materials/scripts/sodium_polarization.py --source /tmp/qin.xlsx
~~~

The [shared reader](https://github.com/JaredVogler2/Battery_Agent/blob/13cd6e3b699ff13885e11ffaaf8541134664f3e0/projects/materials/scripts/sodium_profiles.py) checks workbook SHA-256 \newline\texttt{c508eb4ecb3bfb0666223d036f25d073aceab8c18e5321cd4c232ee063a6324d}.\newline{} The default source replay compares four aggregate files byte for byte. Add `--write` to regenerate them. CSV precision supports arithmetic checks only.
