# How much of the NMC811 high-rate capacity gap can agglomerate size explain?

**C56–57 · 28 December 2026 · Exploratory secondary analysis**

[Plan and follow-up](PLAN.md) · [Calculation](../../projects/charging/scripts/facet_capacity.py) · [Offline tests](../../projects/charging/tests/test_facet_capacity.py) · [Capacity bounds](../../projects/charging/results/facet_capacity.csv)

## Result in brief

At nominal 10 C the anisotropic core–shell powder B exceeds the isotropic powder A by **62.60 mAh/g** on average over five half-cells apiece. Under an additive model in which smaller agglomerates deliver at least as much charge per gram, the measured size distributions can account for **less than 31.43 mAh/g** at the observed A capacity. This bound allows adversarial volume rounding and entirely different diameters within each ordered channel. Even the smallest cross-group cell difference exceeds its corresponding bound by 20.03 mAh/g. At 5 C the same generous model can explain the observed gap.

An important qualification is the effective current per gram. In an intentionally permissive rate model, a mass discrepancy changing both capacity and rate by just over **0.50%** in opposite directions can remove the 10 C exclusion if diameter locations within channels are unconstrained. That explanation requires an abrupt response. Even a 1% allowance requires a change of more than **31.35 mAh/g** somewhere over a rate ratio no greater than 1.02021. These are conditional tests of what other measurements would have to establish. They cannot identify a facet-specific exchange current.

## Evidence and provenance

[Li et al., *Quantifying the electrochemical kinetics of battery positive-electrode crystal facets*](https://doi.org/10.1038/s41467-025-65068-5), *Nature Communications* (2025), discuss both facet kinetics and diffusion pathways. They report the single-particle measurements and a high-rate electrode comparison. [C38](../channel-order/) and [C40](../diffusivity-bins/) used their particle sizes in an ideal diffusion model. Here we compare the measured capacities to a broader class of size responses. We knew the paper's headline result before analysis.

Use the [numerical workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) and [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM1_ESM.pdf). Supplementary Figure 17, p. 18, identifies A and B. Take diameter and volume channels from sheet Supplementary Fig. 17, A3:B102 and D3:E102. Normalize by the separate reported totals 100.00% and 100.01%. Interpret volume fractions as mass fractions, assuming a common effective density across sizes within each powder. Laser diffraction describes agglomerates. Their true diameter intervals and electrochemically accessible mass fractions are unknown.

Supplementary Figure 23, p. 24, labels the two panels and their rate sequence. Take all five cells per panel from sheet Supplementary Fig. 23, rows 3–72, paired columns A:J and L:U. Check cycle numbers 1–70 and distinct trajectories. Use consecutive ten-cycle blocks at nominal 0.1, 0.5, 1, 3, 5, 10 and returning 0.1 C. The paper gives 1 C as 180 mA/g. Take each cell's arithmetic mean in each block before comparing groups. For the smallest difference use the largest A and smallest B block means. Cells across arms have no assigned pairing. Cycles share history and rates occur in a fixed order. We give deterministic sample contrasts without treating 700 values as independent. We exclude the separate long-term cycling test, which the methods describe with different electrode thickness and loading.

### Workbook cross-check

The [audit](../../projects/charging/results/facet_audit.csv) found a discrepancy between the source columns for Figure 4g and the article's description of two representative cells. Column M matches Supplementary Fig. 23a cell 1 exactly at all 70 positions. Column J, labeled anisotropic, matches **the same isotropic series** to within 0.00492 mAh/g everywhere. Its best maximum discrepancy against any anisotropic column is 71.46628 mAh/g. In the Figure 4h columns, all 166 paired coordinates for B and all 94 for A coincide between the respective charge and discharge columns. We cannot resolve their origin from this export. We use neither panel as independent evidence and do not infer that the original experiments were duplicated. The comparison rests entirely on the supplemental cell labels and recorded capacities. Raw time, current, voltage and cycle metadata would resolve which branches and cells were plotted.

## C56 · A test with no assumed diffusion coefficient

For each block let $x,y$ be capacity in mAh/g in A and B. The null is

$$
x=E_A f(d),\qquad y=E_B f(d),\qquad 0\le f\le C,\qquad f\ \text{nonincreasing}.
$$

A block can have its own function, including a distinct one on return to low rate. The average of ten such functions also qualifies. Set $C=280$ mAh/g as a rounded-up one-electron scale. For nominal lithium nickel manganese cobalt oxide with composition $\mathrm{LiNi_{0.8}Mn_{0.1}Co_{0.1}O_2}$, $F/(3.6M)$ with $F\approx96485$ C/mol and $M\approx97.28$ g/mol gives about 275.5 mAh/g. We also test 320 mAh/g to relax the ceiling. The ceiling applies locally per gram and is a modeling assumption about charge sources.

This null is stronger than equal intrinsic chemistry. It assumes the contribution of a given diameter can be added independently, at the same nominal setting, regardless of the surrounding size mixture. A common cell cutoff can alter available time, local current redistribution or polarization in ways this null omits.

### Sharp conditional envelope

A monotone response divided by $C$ is a mixture of threshold indicators for small diameter, including the always-off and always-on cases. Equivalently integrate the nested sets where $f/C$ exceeds each level from zero to one. Therefore the possible normalized capacity pairs form the convex hull of the cumulative mass pairs. Conversely a convex combination gives a feasible response. This is the same geometry as randomized thresholds in a receiver operating characteristic curve. Write $U_C(x)$ for the largest possible B given A. The upper hull is nondecreasing and concave. Its edge inequalities give

$$
U_C(x)=\min_i(m_i x+b_i C),\qquad m_i\ge0,\quad 0\le b_i\le 1.
$$

1. **Shared within-channel distributions.** Use cumulative pairs $(A_i,B_i)$ through channel $i$, including $(0,0)$. A threshold inside a channel traces the corresponding chord. Mixtures attain the hull from boundaries alone.
2. **Arbitrary within-channel distributions.** For the upper edge, add $(A_{i-1},B_i)$ for every bin. A threshold inside that bin has at least this much A and at most this much B. Putting B before A in every channel attains all those corners simultaneously. Any unused A allowance can be filled by mixing with the all-on response. Reverse the roles to bound A given B. Only order and room for two distinct sizes per occupied channel are needed.
3. **Rounding.** Allow every volume percentage, including zero, to vary by ±0.005 percentage points within nonnegative shares totaling 100%. As in C38, start at lower bounds and allocate remaining mass to the largest channels for A and smallest for B. This moves every threshold pair left and up simultaneously. The upper envelope is therefore sharp. Reverse the assignment for the other direction.
4. **Arbitrary common bin response.** Drop monotonicity while keeping a common response per channel. To maximize B at fixed A, fill bins in decreasing order of B mass divided by A mass, taking bins with zero A mass first. Exchanging equal A contributions between two bins proves this fractional knapsack rule. Without either monotonicity or a shared within-bin response the histograms alone impose little restriction.

The unconditional maximum gap is $C$ times the largest vertical distance above the diagonal among the threshold points. At 10 C, arbitrary locations and rounding permit 36.008 mAh/g unconditionally. Using the observed A value reduces this to 31.421 mAh/g. The latter comparison is a feasibility test, without a causal partition of the gain.

| Nominal rate | Mean B minus A | Maximum at A, shared bins | Maximum at A, arbitrary bins and rounding |
|---|---:|---:|---:|
| Initial 0.1 C | 1.282 | 5.529 | 28.639 |
| 0.5 C | 2.471 | 5.585 | 29.883 |
| 1 C | 4.701 | 5.657 | 31.497 |
| 3 C | 9.965 | 5.577 | 33.372 |
| 5 C | 16.256 | 5.278 | 35.432 |
| 10 C | 62.597 | 3.640 | 31.421 |
| Return 0.1 C | 3.548 | 5.554 | 29.211 |

All entries are in mAh/g. Shared bins use nominal weights. Allowing arbitrary common bin responses at nominal weights increases the 10 C bound from 3.640 to just 3.671. The 320 mAh/g ceiling with arbitrary bin distributions and rounding permits 33.876 at the mean A. The least favorable 10 C pair has a 52.381 gap against 35.170 allowed at that pair's A under the same stress. Signed residuals in the CSV subtract the conditional upper bound from the observed gap. A negative residual alone does not check the reverse inequality. These aggregate checks use the same powder histograms for all cells. There are no cell-specific size measurements here.

## C57 · Mass, rate and a required local difference

### Capacity corrections holding the response law fixed

At 10 C, allow the reported capacities to be multiplied independently by $1\pm s$ without changing the response law. The most favorable corrected contrast increases A to $(1+s)x$ and decreases B to $(1-s)y$ until it reaches the allowed region. For $y\ge x$ the smallest correction is

$$
s_*=\max_i\frac{(y-m_i x-b_i C)_+}{y+m_i x}.
$$

Replacing the denominator by $1+m_i$ gives the additive correction in mAh/g. With arbitrary bin distributions and rounding the mean contrast requires ±13.847% or ±14.686 mAh/g. Even the least favorable pair requires ±8.764% or ±9.480 mAh/g. These are allowances on each arm. A common shift applied equally to both is a different error model. The values also exceed any discrepancy from independently rounding the exported responses by half a 0.01 mAh/g tick. They do not bound experimental error.

For a fixed pair of multipliers across all seven block means, impose both hull directions at every block and minimize the larger absolute deviation from one. This is a [two-variable linear program](../../projects/charging/results/facet_correction.csv). Clip the square $[0,2]^2$ by all half-planes, checking vertices and edge intersections with the two diagonals where the active deviation can switch. Check the center separately. Using separate within-channel orders for each direction gives a necessary bound. For nominal weights, a single placement with B smaller in channels 1–52 and A smaller thereafter attains the relaxed optimum. This witness was located after solving the relaxation. The hull of that fixed order contains every corrected block pair, with a separate response allowed per block. The common correction budget is **42.275%** with arbitrary bin distributions. Rounding gives a necessary 41.080% and the same sufficient 42.275% since the nominal normalized weights meet the rounding constraints. These figures test numerical denominators only.

A complementary [within-cell control](../../projects/charging/results/facet_retention.csv) divides 10 C capacity by the cell's own initial or returning low-rate capacity. Fixed multiplicative bias cancels. B's mean retained fraction exceeds A's by 29.390 or 29.085 percentage points respectively, and every cross-group difference exceeds 24 points. This does not correct for a difference in actual rate.

### When mass affects current per gram as well

Suppose the mass used to normalize current and capacity divided by true mass is $g$. Then actual current per gram and corrected specific capacity both scale by $g$. As an exploratory follow-up at 10 C, allow a common nonincreasing response to $g d^p$ with $p=1$ or $2$, corresponding to simple area or diffusion time scalings. This is a sensitivity model with unrestricted steepness. The workbook does not measure the correction factors or establish that the same estimated mass set the applied current. The bracket near 0.5006% below is per arm, corresponding to about 1.006% separation of the effective rates when the errors are opposite. The [single-turn and variation tests](../size-response/) examine the equal-rate case under much weaker shape restrictions.

For an allowance $s$, choosing $g_A=1+s$ and $g_B=1-s$ both reduces the corrected gap and reorders the effective diameters in the favorable direction. At any threshold it weakly decreases A mass and increases B mass. For diameter uncertainty, place A at upper and B at lower edges. Use geometric means of consecutive labels and extend the boundary log spacing once outside. Sort by $g^2d^{2p}$, combining ties before evaluating the upper hull. As long as corrected B is at least corrected A, the constant response fills the region down to equality. All feasibility brackets end before corrected equality. Exact rational bisection on the allowance is valid even at order jumps.

| Mean 10 C comparison | $p=1$ first allowance, % | $p=2$ first allowance, % |
|---|---:|---:|
| Label diameters, nominal weights | 6.32911–6.32912 | 12.50305–12.50306 |
| Geometric edges, nominal weights | 0.64038–0.64039 | 0.64038–0.64039 |
| Geometric edges, rounding | 0.50060–0.50061 | 0.50060–0.50061 |

[Brackets](../../projects/charging/results/facet_coupled.csv) give an infeasible lower and feasible upper value. The boundary is an infimum. The edge scenario uses the closed diameter intervals as limiting positions. A small shift can separate adjacent channels previously tied at a common edge. For the least favorable cell pair, the edge model already admits a fit by 0.00001%. This instability comes from allowing a discontinuous response and adversarial concentrations at edges. It limits the force of a size-only rejection in the presence of uncertain effective rates.

### How abrupt would that response need to be?

Suppose $f_A$ is nonincreasing, $0\le f_A,f_B\le C$ and $f_B(d)\le f_A(d)+D$ everywhere. Set $h=\min(f_A,C-D)$. Then $E_A h\le x$ and $f_B\le h+D$. It is enough to consider $D\le y-x$, since a pair of constant responses attains that allowance. Consequently $x\le C-D$ and $y\le D+U_{C-D}(x)$. Thus the least uniform allowance at $y\ge x$ is

$$
D_*=\max_{i:b_i<1}\frac{(y-m_i x-b_i C)_+}{1-b_i}.
$$

For positive $D_*$, choose $h$ attaining $U_{C-D_*}(x)$ and set $f_A=h,\ f_B=h+D_*$. This attains the bound. For zero, mix the upper envelope with the constant response. This sharp result applies to two separate response laws. It is only a necessary condition if the laws must come from shifting a single rate curve.

With rounding and arbitrary bin locations, the [least upward change](../../projects/charging/results/facet_sensitivity.csv) somewhere in the response is **33.797 mAh/g** at nominal masses or **31.356 mAh/g** after the most favorable ±1% correction. For a common rate curve, the latter would have to occur within a rate ratio of $1.01/0.99$ at some fixed diameter. That diameter need not be represented in both samples. The gap bound allows the two response laws to vary independently, so feasibility in this test alone cannot establish that a common rate curve fits. This identifies a useful falsification target without assuming differentiability.

## Decision and replay

Reject the specified common additive size response at equal effective 10 C for these samples. Keep the actual cause unresolved. Particle orientation, diffusivity, accessible area, electrode porosity, loading, voltage cutoff and current distribution can each change the relationship. A measured local rate response with a slope bound, independent mass and current records, cell-specific size distributions and source reconciliation would discriminate the surviving explanations. The samples cannot establish a transferable gain in charging efficiency or a specific facet mechanism.

The [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12635391/) carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Only original analysis code and aggregate model results are included. No source or modified tables or plots are redistributed. See the publisher's terms for reuse.

Run from repository root with Python 3.10+. The first command is offline and uses the standard library. It tests exhaustive threshold mixtures and rounding vertices, gain constraints, uncertain rate ties, a constructive local difference and saved arithmetic. Source replay uses openpyxl (tested with 3.1.5) and C38's SHA-256 check. Add `--write` to the calculation command to regenerate six aggregate CSVs. Arithmetic uses rational representations of exported decimals. Display precision describes calculations only. The optional last command checks the three nominal joint correction witnesses with direct response variables in SciPy’s linear program solver, independently of the hull implementation. It requires NumPy, SciPy and openpyxl.

~~~sh
python3 -B projects/charging/tests/test_facet_capacity.py
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx -o /tmp/li_source.xlsx
python3 -B projects/charging/scripts/facet_capacity.py --workbook /tmp/li_source.xlsx
LI_FACET_WORKBOOK=/tmp/li_source.xlsx python3 -B projects/charging/tests/test_facet_capacity.py
~~~
