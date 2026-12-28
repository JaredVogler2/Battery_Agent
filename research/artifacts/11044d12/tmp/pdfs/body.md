# How much of the NMC811 high-rate capacity gap can agglomerate size explain?

**C56-57 · 28 December 2026 · Exploratory secondary analysis**

[Plan and follow-up](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/facet-kinetics/PLAN.md) · [Calculation](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/scripts/facet_capacity.py) · [Offline tests](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/tests/test_facet_capacity.py) · [Capacity bounds](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/facet_capacity.csv)

## Result in brief

At nominal 10 C the anisotropic core-shell powder B exceeds the isotropic powder A by **62.60 mAh/g** on average over five half-cells apiece. Under an additive model in which smaller agglomerates deliver at least as much charge per gram, the measured size distributions can account for **less than 31.43 mAh/g** at the observed A capacity. This bound allows adversarial volume rounding and entirely different diameters within each ordered channel. Even the smallest cross-group cell difference exceeds its corresponding bound by 20.03 mAh/g. At 5 C the same generous model can explain the observed gap.

An important qualification is the effective current per gram. In an intentionally permissive rate model, a mass discrepancy changing both capacity and rate by just over **0.50%** in opposite directions can remove the 10 C exclusion if diameter locations within channels are unconstrained. That explanation requires an abrupt response. Even a 1% allowance requires a change of more than **31.35 mAh/g** somewhere over a rate ratio no greater than 1.02021. These are conditional tests of what other measurements would have to establish. They cannot identify a facet-specific exchange current.

## Evidence and provenance

[Li et al., *Quantifying the electrochemical kinetics of battery positive-electrode crystal facets*](https://doi.org/10.1038/s41467-025-65068-5), *Nature Communications* (2025), discuss both facet kinetics and diffusion pathways. They report the single-particle measurements and a high-rate electrode comparison. [C38](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/channel-order/README.md) and [C40](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/diffusivity-bins/README.md) used their particle sizes in an ideal diffusion model. Here we compare the measured capacities to a broader class of size responses. We knew the paper's headline result before analysis.

Use the [numerical workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) and [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM1_ESM.pdf). Supplementary Figure 17, p. 18, identifies A and B. Take diameter and volume channels from sheet Supplementary Fig. 17, A3:B102 and D3:E102. Normalize by the separate reported totals 100.00% and 100.01%. Interpret volume fractions as mass fractions, assuming a common effective density across sizes within each powder. Laser diffraction describes agglomerates. Their true diameter intervals and electrochemically accessible mass fractions are unknown.

Supplementary Figure 23, p. 24, labels the two panels and their rate sequence. Take all five cells per panel from sheet Supplementary Fig. 23, rows 3-72, paired columns A:J and L:U. Check cycle numbers 1-70 and distinct trajectories. Use consecutive ten-cycle blocks at nominal 0.1, 0.5, 1, 3, 5, 10 and returning 0.1 C. The paper gives 1 C as 180 mA/g. Take each cell's arithmetic mean in each block before comparing groups. For the smallest difference use the largest A and smallest B block means. Cells across arms have no assigned pairing. Cycles share history and rates occur in a fixed order. We give deterministic sample contrasts without treating 700 values as independent. We exclude the separate long-term cycling test, which the methods describe with different electrode thickness and loading.

### Workbook cross-check

The [audit](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/facet_audit.csv) found a discrepancy between the source columns for Figure 4g and the article's description of two representative cells. Column M matches Supplementary Fig. 23a cell 1 exactly at all 70 positions. Column J, labeled anisotropic, matches **the same isotropic series** to within 0.00492 mAh/g everywhere. Its best maximum discrepancy against any anisotropic column is 71.46628 mAh/g. In the Figure 4h columns, all 166 paired coordinates for B and all 94 for A coincide between the respective charge and discharge columns. We cannot resolve their origin from this export. We use neither panel as independent evidence and do not infer that the original experiments were duplicated. The comparison rests entirely on the supplemental cell labels and recorded capacities. Raw time, current, voltage and cycle metadata would resolve which branches and cells were plotted.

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

For a fixed pair of multipliers across all seven block means, impose both hull directions at every block and minimize the larger absolute deviation from one. This is a [two-variable linear program](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/facet_correction.csv). Clip the square $[0,2]^2$ by all half-planes, checking vertices and edge intersections with the two diagonals where the active deviation can switch. Check the center separately. Using separate within-channel orders for each direction gives a necessary bound. For nominal weights, a single placement with B smaller in channels 1-52 and A smaller thereafter attains the relaxed optimum. This witness was located after solving the relaxation. The hull of that fixed order contains every corrected block pair, with a separate response allowed per block. The common correction budget is **42.275%** with arbitrary bin distributions. Rounding gives a necessary 41.080% and the same sufficient 42.275% since the nominal normalized weights meet the rounding constraints. These figures test numerical denominators only.

A complementary [within-cell control](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/facet_retention.csv) divides 10 C capacity by the cell's own initial or returning low-rate capacity. Fixed multiplicative bias cancels. B's mean retained fraction exceeds A's by 29.390 or 29.085 percentage points respectively, and every cross-group difference exceeds 24 points. This does not correct for a difference in actual rate.

### When mass affects current per gram as well

Suppose the mass used to normalize current and capacity divided by true mass is $g$. Then actual current per gram and corrected specific capacity both scale by $g$. As an exploratory follow-up at 10 C, allow a common nonincreasing response to $g d^p$ with $p=1$ or $2$, corresponding to simple area or diffusion time scalings. This is a sensitivity model with unrestricted steepness. The workbook does not measure the correction factors or establish that the same estimated mass set the applied current. The bracket near 0.5006% below is per arm, corresponding to about 1.006% separation of the effective rates when the errors are opposite. The [single-turn and variation tests](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/size-response/README.md) examine the equal-rate case under much weaker shape restrictions.

For an allowance $s$, choosing $g_A=1+s$ and $g_B=1-s$ both reduces the corrected gap and reorders the effective diameters in the favorable direction. At any threshold it weakly decreases A mass and increases B mass. For diameter uncertainty, place A at upper and B at lower edges. Use geometric means of consecutive labels and extend the boundary log spacing once outside. Sort by $g^2d^{2p}$, combining ties before evaluating the upper hull. As long as corrected B is at least corrected A, the constant response fills the region down to equality. All feasibility brackets end before corrected equality. Exact rational bisection on the allowance is valid even at order jumps.

| Mean 10 C comparison | $p=1$ first allowance, % | $p=2$ first allowance, % |
|---|---:|---:|
| Label diameters, nominal weights | 6.32911-6.32912 | 12.50305-12.50306 |
| Geometric edges, nominal weights | 0.64038-0.64039 | 0.64038-0.64039 |
| Geometric edges, rounding | 0.50060-0.50061 | 0.50060-0.50061 |

[Brackets](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/facet_coupled.csv) give an infeasible lower and feasible upper value. The boundary is an infimum. The edge scenario uses the closed diameter intervals as limiting positions. A small shift can separate adjacent channels previously tied at a common edge. For the least favorable cell pair, the edge model already admits a fit by 0.00001%. This instability comes from allowing a discontinuous response and adversarial concentrations at edges. It limits the force of a size-only rejection in the presence of uncertain effective rates.

### How abrupt would that response need to be?

Suppose $f_A$ is nonincreasing, $0\le f_A,f_B\le C$ and $f_B(d)\le f_A(d)+D$ everywhere. Set $h=\min(f_A,C-D)$. Then $E_A h\le x$ and $f_B\le h+D$. It is enough to consider $D\le y-x$, since a pair of constant responses attains that allowance. Consequently $x\le C-D$ and $y\le D+U_{C-D}(x)$. Thus the least uniform allowance at $y\ge x$ is

$$
D_*=\max_{i:b_i<1}\frac{(y-m_i x-b_i C)_+}{1-b_i}.
$$

For positive $D_*$, choose $h$ attaining $U_{C-D_*}(x)$ and set $f_A=h,\ f_B=h+D_*$. This attains the bound. For zero, mix the upper envelope with the constant response. This sharp result applies to two separate response laws. It is only a necessary condition if the laws must come from shifting a single rate curve.

With rounding and arbitrary bin locations, the [least upward change](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/facet_sensitivity.csv) somewhere in the response is **33.797 mAh/g** at nominal masses or **31.356 mAh/g** after the most favorable ±1% correction. For a common rate curve, the latter would have to occur within a rate ratio of $1.01/0.99$ at some fixed diameter. That diameter need not be represented in both samples. The gap bound allows the two response laws to vary independently, so feasibility in this test alone cannot establish that a common rate curve fits. This identifies a useful falsification target without assuming differentiability.

## Decision and replay

Reject the specified common additive size response at equal effective 10 C for these samples. Keep the actual cause unresolved. Particle orientation, diffusivity, accessible area, electrode porosity, loading, voltage cutoff and current distribution can each change the relationship. A measured local rate response with a slope bound, independent mass and current records, cell-specific size distributions and source reconciliation would discriminate the surviving explanations. The samples cannot establish a transferable gain in charging efficiency or a specific facet mechanism.

The [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12635391/) carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Only original analysis code and aggregate model results are included. No source or modified tables or plots are redistributed. See the publisher's terms for reuse.

Run from repository root with Python 3.10+. The first command is offline and uses the standard library. It tests exhaustive threshold mixtures and rounding vertices, gain constraints, uncertain rate ties, a constructive local difference and saved arithmetic. Source replay uses openpyxl (tested with 3.1.5) and C38's SHA-256 check. Add `--write` to the calculation command to regenerate six aggregate CSVs. Arithmetic uses rational representations of exported decimals. Display precision describes calculations only. The optional last command checks the three nominal joint correction witnesses with direct response variables in SciPy’s linear program solver, independently of the hull implementation. It requires NumPy, SciPy and openpyxl.

~~~sh
python3 -B projects/charging/tests/test_facet_capacity.py
host=https://pmc-oa-opendata.s3.amazonaws.com
curl -fL $host/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx -o /tmp/li_source.xlsx
python3 -B projects/charging/scripts/facet_capacity.py --workbook /tmp/li_source.xlsx
export LI_FACET_WORKBOOK=/tmp/li_source.xlsx
python3 -B projects/charging/tests/test_facet_capacity.py
~~~


\clearpage

# How sharply must capacity change with particle size to explain a 10 C gap?

**C58-59 · Materials working paper · 28 December 2026**

[Plan](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/size-response/PLAN.md) · [Underlying rate study](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/facet-kinetics/README.md) · [Analysis](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/scripts/size_response.py) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/tests/test_size_response.py)

## Abstract

A shared capacity law depending only on agglomerate diameter might distinguish two powders even if their measured size histograms nearly coincide. A law favoring intermediate sizes need not be monotone. We bound all single-peak and single-valley laws, allowing the two powders to place material differently within every channel. On the reported ten-cell NMC811 comparison, neither class can reproduce the mean gap at nominal 10 C under a common effective rate and a 280 mAh/g capacity ceiling. The stronger of the two upper bounds misses by 6.24 mAh/g. Every deletion of one cell per powder retains a positive discrepancy. Four of 25 individual pairings escape the single-peak exclusion.

We then remove the shape restriction. For the nominal shares we find the **exact minimum total variation of the response is 554.47 mAh/g**. An explicit two-turn curve attains it. Rounding weakens the proven lower limit to 544.91 mAh/g. These are conditional constraints on an explanation, without identification of the cause of the measured gap.

## 1. Evidence and scientific question

[Li et al. (2025)](https://doi.org/10.1038/s41467-025-65068-5) studied crystal facet kinetics in NMC811. We use their [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) sheets Supplementary Fig. 17 and Supplementary Fig. 23. The [C56 source audit](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/facet-kinetics/README.md) gives coordinates, all ten series, labels and assumptions. The exported Figure 4g and 4h columns have unresolved correspondences with each other or with the supplementary records. We exclude those panels from the test. This analysis depends on the supplement's labeling.

Take five half-cells per powder, each weighted equally after averaging its ten discharges per block. Let $x$ denote isotropic A mean capacity and $y$ anisotropic core-shell B mean capacity in mAh/g. The 10 C block gives $x=76.422$, $y=139.0192$. We knew the difference when planning this extension. The six other blocks provide internal comparisons. Repeated measurements share history. No significance test assumes independent cycles.

The working null is $x=E_A f(d)$, $y=E_B f(d)$ with diameter $d$ and a common response $0\le f\le C$. It presumes equal effective current per mass, additive contributions and volume weighting equivalent to mass weighting. It allows any distributions within ordered channels with nonempty interiors. We ignore interparticle coupling and population differences within arms. The ceiling $C=280$ mAh/g is generous for exchange of one Li per NMC811 formula unit, as discussed in C56. We repeat at 320. The equations treat displayed block means as targets.

Size is one possible factor among many. [Lu et al. (2021)](https://scispace.com/papers/multi-length-scale-microstructural-design-of-lithium-ion-1f91x3nqsc?utm_source=chatgpt&utm_medium=tool) consider discharge and multiscale electrode structure. [Günther et al. (2026)](https://scispace.com/papers/impact-of-particle-size-on-kinetics-and-transport-in-xwjvpxmxpqka?utm_source=chatgpt&utm_medium=tool) compare size effects in single particles and thin electrodes. [Dugas et al. (2026)](https://scispace.com/papers/the-equivalent-diffusion-length-in-the-active-material-of-gzp5xcmotwlt?utm_source=chatgpt&utm_medium=tool) address equivalent diffusion length. These indexed abstracts motivate testing the averaging assumption. A complete prior-work and priority assessment remains outstanding.

## 2. C58. Can a law with one turn work?

For a single peak, every upper level set of $f$ is an interval. A monotone law is included. For a single valley the **complement** of each upper level set is an interval. This avoids imposing a smooth response or locating a preferred diameter.

For an interval meeting channels $i$ through $j$, the entire interior set of channels $i<k<j$ is included. The two end channels may contribute arbitrarily little A and all of their B. Write $L_A(S)$ and $U_B(S)$ for minimum and maximum possible fractions of the indicated subsets. For each level, lower A and upper B coordinates for an interval and its complement are respectively

$$
\begin{aligned}
(a,b)_{\rm peak}&=(L_A((i,j)),U_B([i,j])),\\
(a,b)_{\rm valley}&=(1-U_A([i,j]),1-L_B((i,j))).
\end{aligned}
$$

Include empty and full sets. The nominal calculation normalizes by each reported total. For rounding let each percentage vary by 0.005 percentage points, including printed zeros, with nonnegative shares adding to one. For lower and upper share bounds $l_k,u_k$, take $L(S)=\max(\sum_S l_k,1-\sum_{S^c}u_k)$ and $U(S)=1-L(S^c)$.

For any $m\ge0$ put $b_m=\max(b-ma)$ over the listed pairs. Integrate the binary inequalities over all levels $0$ through $C$. This yields

$$
y\le m x+C b_m .
$$

Taking $m=1$ bounds the gap without knowing $x$. Taking all slopes of the upper concave hull gives a stronger conditional test. This relaxation allows different placements and shares at different levels. An exclusion is conclusive within the null. A non-exclusion alone cannot ensure a nested family of sets at fixed weights.

### Results and sensitivity

| Shape, rounded shares | Unconditional gap ceiling | Conditional gap ceiling | Excess | Ceiling needed at least |
|---|---:|---:|---:|---:|
| Peak | 60.928 | 56.356 | 6.241 | 306.95 |
| Valley | 59.780 | 38.991 | 23.606 | 778.02 |

All entries use mAh/g. At a 320 mAh/g ceiling the peak test no longer excludes the observed gap. The nominal 280 peak bound is 56.246. See the [full comparisons](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/size_turn.csv).

After seeing the mean result we considered all 25 cross-arm pairs and all 25 deletions of one cell per arm. At 280 with rounded shares the peak bound excludes 21 pairs and every deletion, with deletion margins from 3.32 to 8.60 mAh/g. The valley bound excludes all 25 pairs and deletions. Neither bound excludes any of these comparisons at any other block. These [overlapping subsets](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/size_exclusion.csv) test sensitivity to individual records.

Allowing opposite relative adjustments of size $e$ to capacities requires $y(1-e)\le mx(1+e)+Cb_m$. The peak bound requires at least 3.0159% per arm. This holds at equal effective rate. A mass calibration error can also change effective rate, as [C57](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/facet-kinetics/README.md) illustrates.

If effective mass per volume can vary by a factor $\kappa\ge1$ within each powder, replace $x,y$ on the two sides by the most favorable volume means. These are bounded above for A by $C\kappa x/(C+(\kappa-1)x)$ and below for B by $Cy/(C\kappa-(\kappa-1)y)$. To see this, bound the odds of the mean fraction $f/C$ by comparing weighted integrals of $f$ and $C-f$ separately. The inverse weights differ by at most $\kappa$. The peak exclusion requires $\kappa$ to reach at least 1.0534 to be removed, the valley at least 1.1797. Neither threshold guarantees a fit. The difference in effective density across sizes was not measured here.


\newpage

## 3. C59. Exact variation without assuming a shape

The total variation $V$ is the supremum of $\sum |f(d_{i+1})-f(d_i)|$ over increasing finite diameter lists. It adds every rise and fall. The endpoint heights are free. We now allow arbitrarily many turns.

**Reduction to binary sequences.** In every bin choose a diameter with response within $\epsilon$ of its infimum for A, and another within $\epsilon$ of its supremum for B. Make these choices once for all levels. Sorting them gives two slots per channel in order AB or BA. Tied locations have equal heights. Duplicate slots or zero-mass channels cannot invalidate the bound.

For any $m\ge0$, replacing the distributions by those points can reduce $y-mx$ by at most $(1+m)\epsilon$. For a level $v$ replace each height by its indicator of exceeding $v$. Let $N(v)$ count adjacent changes. The integral of $N$ is the sum of adjacent absolute height differences, at most $V$. For $t>0$ define

$$
K(m,t)=\max_{\text{orders and binary slots}}
\left\{\sum_i (b_i B_i-m a_i A_i)-tN\right\},
$$

where $a_i,b_i$ are A and B shares and $A_i,B_i$ their binary slots. Integrating over $v$, then letting $\epsilon$ tend to zero, gives

$$
V\ge(y-mx-C K(m,t))/t .
$$

It also suffices to prove the same lower limit separately for each possible order in a chosen channel, since the weaker limit covers both choices.

**Evaluation.** Keep the best scores ending in zero and one, initialized at zero with either first state free. For each channel pay $t$ for a change from the preceding state, and $t$ for a change within the pair. Two zeros earn zero, two ones earn $b_i-ma_i$. A mixed pair earns $b_i$ if B is one and $-ma_i$ otherwise. When order is free, $b_i$ suffices for a mixed pair. This two-state recursion is exact by induction. For rounding we relax normalization by maximizing every $b_i$ and minimizing every $a_i$ independently. The [resulting floor](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/size_variation.csv) is 544.919 mAh/g at 280.

**Matching example for nominal shares.** Index the workbook channels from zero starting at the first numeric row. Write $\alpha=\sum_{i<53}a_i$, $\beta=\sum_{i\le53} b_i$, $\gamma=b_{54}+b_{55}$. Put

$$
u=x/\alpha,\qquad v=(y-\beta u)/\gamma .
$$

Place B before A in channels 53 and 55 and A before B in 54. Choose one point per arm in each channel interior. Keep height $u$ up to and including the first point in 53, then zero through the first point in 54, then $v$ through the first point in 55, then zero. Linear interpolation between successive points suffices. This gives means exactly $x,y$ and four plateaus at approximately 202.17, 0, 176.15 and 0 mAh/g. Its variation is $u+2v$.

**Optimality.** Split on order in channel 54. For AB take $t=\gamma/2$ and $m=(\beta-t)/\alpha$. For BA use $t=0.10424595$ and $m=1.02958965$. Numerical optimization suggested the branch and parameters. The [rational calculation](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/size_order.csv) verifies the following bounds independently of convergence.

| Order | $K$ | Lower bound on variation, mAh/g |
|---|---:|---:|
| AB | 0 | 554.46789684 |
| BA | 0.00898635 | 554.64716393 |

The AB value equals $u+2v$ exactly before display rounding. Thus the smallest variation is 554.46789684 mAh/g to the shown precision. A two-turn response suffices, and the single-turn bound proves that two turns are necessary under the nominal assumptions. The construction deliberately uses extreme separation of the two powders inside adjacent channels. It is a mathematical counterexample to rejecting every size-only explanation.


### A response attaining the minimum

\includegraphics[width=\linewidth]{variation.pdf}

**Figure 1.** The four plateaus form a single hypothetical response. Within each shaded or unshaded channel, the letters mark the assigned locations for A and B. In channel 54 the A point lies on the lower plateau and the B point on the upper one. The two arms reverse their order in the adjacent channels. All locations are schematic. No such segregation was measured.

## 4. Decision and reproducibility

Prioritize a methods paper combining C56-59. The substantive result is a lower limit on how much size dependence is required under stated assumptions. Recovery of the same cell-level response law from physical experiments is an open question. To challenge the explanation, measure mass and true specific current independently, characterize the active-mass distribution inside channels and compare diameter-fractionated samples at equal rate with replicate cell identifiers. Mild density or rate effects deserve attention before interpreting the residual as a material effect.

Use the original [Li et al. workbook](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/facet-kinetics/README.md) under the terms described there. Only derived metrics are distributed. Set WORKBOOK to its path and run from the repository root with Python 3.10+ and openpyxl. Tests include exhaustive binary supports and transitions on independent small instances. The script checks four output files byte for byte. Add --write to regenerate them.

~~~sh
python3 projects/charging/tests/test_size_response.py
python3 projects/charging/scripts/size_response.py "$WORKBOOK"
~~~


\clearpage

# How much of a sodium cell's net charge can represent irreversible loss?

**M11-12 · 28 December 2026 · Exploratory full-cell accounting and profile test**

[Plan and subsequent extensions](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/sodium-inventory/PLAN.md) · [Calculation](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/materials/scripts/sodium_inventory.py) · [Offline tests](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/materials/tests/test_sodium_inventory.py) · [Earlier energy reconstruction](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/sodium-profiles/README.md)

## Finding

Sodium oxalate in Qin and colleagues' full cell could provide at most **44.48 mAh per gram of sodium vanadium phosphate (NVP)**. The largest extra discharge in the first 103 cycles was 38.87 mAh/g, within this allowance. The first extra charge was 69.17 mAh/g. Assigning all of that charge to the additional sodium would exceed the allowance by **24.70 mAh/g**.

Voltage profiles add a separate constraint. The extra capacity delivered before reaching a given voltage varies substantially with the voltage selected. Even allowing ±20 mV per sample, the range of those differences was at least **25.70 mAh/g in every one of 97 matched discharges**. A horizontal translation plus extra capacity at the ends cannot reproduce the profiles.

A model allowing sodium to redistribute between two electrodes is harder to reject. The profile ranges alone fit its necessary inventory bound. But if the previously accumulated extra net charge is also counted as permanently lost sodium, too little remains to satisfy that bound. In an exploratory test using direct charge endpoints, the smallest shortfall was approximately **7.83 mAh/g** across the matched cycles after the specified allowances. This result challenges the joint interpretation. It does not identify the chemical route responsible or measure sodium loss directly.

## Evidence and comparison

Nan Qin, Yifan Li and colleagues, [*Integrating dry-processing and pre-sodiation enables high-energy sodium ion batteries*](https://doi.org/10.1038/s41467-025-66492-3), *Nature Communications* 16, 11474 (2025). We inspected the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12748663/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM1_ESM.pdf) and [Source Data workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx). The authors report presodiation, changes in porosity, ion transport and cycling. We apply the [M05 external charge calculation](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/sodium-comparison/README.md) to this different study and derive a separate constraint from the discharge voltages.

Figure 7 and the methods on PDF pp. 9-11 describe cycling at 0.2 C after 0.1 C precycling and a single plotted cell history per arm. Index $n$ is the cycle number in worksheet `Figure 7e`. We read capacity and coulombic efficiency from B-C for control and E-F for the oxalate cell. Each specific charge or capacity is per gram of NVP unless marked otherwise. This interpretation follows the active-material convention and Supplementary Table 14 conversions. The two cells have different masses.

| Cycle-test masses from Supplementary Table 14, p. 51 | NVP, mg | Hard carbon (HC), mg | Sodium oxalate, mg |
|---|---:|---:|---:|
| Control | 59.49 | 31.94 | 0 |
| Oxalate | 61.43 | 32.30 | 6.83 |

We use the [M09 numerical alignment](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/sodium-profiles/README.md) of `Figure 7f` profiles, with control column-pair index $n-5$ and treated index $n-3$. The shared evaluation window is $n=7,\dots,103$, or working index $k=n-3=4,\dots,100$. All 194 discharge endpoints in this window match the corresponding 7e capacities at the exported precision. The earlier records contribute to the charge accounting. We keep the rate-test cells and the pouch simulation separate.

## M11 · A charge ceiling independent of the shape of the curves

Grant one electron for each of the two Na atoms in $\mathrm{Na_2C_2O_4}$. Complete conversion gives 400.03 mAh/g of salt. The resulting ceiling is

$$
P=\frac{6.83}{61.43}\frac{2F}{3.6\,M_{\rm salt}}=44.47666\ \mathrm{mAh/g}.
$$

Here $F=96485.33212$ C/mol, $M_{\rm salt}=133.99754$ g/mol and $M_{\rm NVP}=455.761596$ g/mol for $\mathrm{Na_3V_2(PO_4)_3}$. The denominator is the treated cell's NVP mass. We grant full access to the dose regardless of conversion efficiency.

Let $\Delta$ mean treated minus control after normalization. With discharge $D_i$, efficiency $e_i$ in percent and charge $C_i=100D_i/e_i$, define

$$
J_n=\sum_{i=1}^n\Delta(C_i-D_i),\qquad Z_n=J_{n-1}+\Delta C_n,\qquad J_0=0.
$$

$J_n$ is the difference in net external charge through discharge $n$. $Z_n$ evaluates the same difference at the preceding charge endpoint. Neither sums repeated discharge as fresh sodium. If each net electron represents one Na extracted from a fixed stock, the untreated stocks per gram are equal and treatment never increases access to native sodium, then $Z_n\le P$.

The first charges reconstructed from 7e are 110.32 and 179.50 mAh/g. Table 14 also lists 110.32 and 179.48, giving a 69.16 difference. The first discharge difference is 25.15. In 7e, $J_1=44.02$ and $J_2=27.92$. The treated second-cycle efficiency is 115.19%. Its inclusion lowers accumulated net charge. These data alone caution against treating all net charge as permanent loss.

### A second chemical check without control subtraction

A hypothetical NVP reaction taking both vanadium ions from +3 to +4 supplies two electrons per formula, or 117.61 mAh/g. Adding the full oxalate allowance leaves **17.41 mAh/g** of the treated first charge unexplained, equivalent to a total requirement of 2.296 electrons per NVP formula after subtracting the salt. Allowing all three Na per formula instead gives a 176.42 mAh/g host ceiling and removes the deficit. These are stoichiometric scenarios. The [charge calculation](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/materials/results/profiles_inventory_redox.csv) cannot determine actual vanadium valence, accessibility of a third sodium, or how much current went into side reactions.

### Cross-check with the charge branches

The first analysis uses efficiencies throughout. The follow-up keeps that reconstruction for $n=1,\dots,6$ and then uses the final capacity before the blank row separating the two branches in each 7f pair. The discharge branches restart at zero. We find [maximum absolute charge differences](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/materials/results/profiles_inventory_crosscheck.csv) from 7e reconstruction of 0.01246 mAh/g or less for control and 0.01036 or less for treatment. These are alternative exports from the same experiment. The second calculation limits accumulation of efficiency uncertainty.

| Charge source and allowances | $Z_n$ above maximum dose, cycles 1-103 | Smallest lower bound on $Z_n$ | Lower bound on $J_{103}$ |
|---|---:|---:|---:|
| Efficiencies, nominal | 103 | 54.00 | 30.34 |
| Efficiencies, display | 103 | 53.20 | 29.55 |
| Efficiencies, stress | 81 | 38.60 | 14.95 |
| Direct after cycle 6, nominal | 103 | 54.09 | 30.43 |
| Direct after cycle 6, stress | 103 | 50.80 | 27.13 |

[External balances](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/materials/results/profiles_inventory_charge.csv). Display and stress cases allow ±0.005 mg per mass and ±0.005 mAh/g per reported capacity, including each direct endpoint. The capacity origins stay fixed. The efficiency allowances are ±0.005 and ±0.1 percentage points respectively wherever efficiency is used. These are sensitivity choices without instrument certification. The favorable mass corner raises $P$ to 44.51284 mAh/g.

We keep the reported specific capacities on their NVP basis when varying the masses. A systematic error in that normalization would affect several quantities together and is outside these sensitivity cases. For each endpoint we minimize the treated value and maximize the control value. Both charge and net charge decrease as efficiency rises. At fixed efficiency the coefficient multiplying capacity is $100/e$ for charge and $100/e-1$ for net charge. The latter can be negative. For direct data the smallest net difference takes low treated charge, high treated discharge, high control charge and low control discharge. Endpoint lower bounds can use different corners.

## M12 · How much exchangeable inventory must still be present?

For every matched discharge take the first descending crossings of 15 thresholds from 3.6 to 2.2 V in 0.1 V steps. Write $X(V)=q_1(V)-q_0(V)$ for the difference in discharge capacity reached at voltage $V$, and $R=\max X-\min X$ across thresholds. If the profiles differ only by a horizontal shift on this shared voltage interval, $R=0$ even when the shift varies between cycles. Each threshold must lie on the common branch for that prediction.

The nominal crossing uses piecewise-linear interpolation, preserving repeated capacity coordinates. With voltage allowance $d$, use the capacity just before the first sample at or below $V+d$ as the lower bracket, and the first sample at or below $V-d$ for the upper. Expand by half a capacity tick on either side, including for $d=0$. This requires ordered capacities and no hidden between-sample crossing outside those brackets. Subtract opposite endpoints to form $[l_V,u_V]$ for each difference. A conservative lower bound is

$$
R^-= \max(0,\max_V l_V-\min_V u_V).
$$

| Working indices | Count | Nominal $R$ range | Smallest $R^-$ at ±5 mV | Smallest $R^-$ at ±20 mV |
|---|---:|---:|---:|---:|
| 4-20 | 17 | 36.91-41.14 | 36.23 | 34.44 |
| 21-50 | 30 | 31.44-36.72 | 30.81 | 29.26 |
| 51-100 | 50 | 27.78-31.25 | 27.20 | 25.70 |

[Profile results](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/materials/results/profiles_inventory_shape.csv). All 97 pairs exclude a pure shift under these allowances. The largest nominal range, 41.14 mAh/g, is below the initial oxalate allowance. A change of profile shape alone does not exclude redistribution of the added sodium.

### Allow different electrode balances and unknown starting states

Consider a common voltage law within each matched pair, strictly decreasing with positive-electrode sodium $p$ per gram of NVP and strictly increasing with negative-electrode sodium $a$ per gram of HC. It may vary from cycle to cycle. Assume one-for-one sodium transfer on discharge, fixed exchangeable inventory during that discharge and no different polarization between arms beyond the allowed voltage error. Write $r_j$ for HC mass divided by NVP mass. In arm $j$, the positive-electrode amount is $p_j^{\rm start}+q_j(V)$, and total exchangeable inventory is $S_j=p_j+r_j a_j$.

At equal voltage $\Delta p$ and $\Delta a$ must have the same sign, or both vanish. Suppose the treatment provides nonnegative excess inventory $\delta=S_1-S_0$. Because $r_1<r_0$,

$$
\Delta p+r_1\Delta a=\delta+(r_0-r_1)a_0\ge0 .
$$

Both differences must therefore be nonnegative. Allow all three native Na per NVP formula to be available to the control, with no other source of mobile sodium. Then $r_0a_0\le S_0\le S_* =176.42$ mAh/g. Hence

$$
0\le\Delta p\le\delta+\eta,\qquad
\eta=(1-r_1/r_0)S_*,\qquad R\le\delta+\eta .
$$

The last inequality follows because $X(V)$ and $\Delta p$ differ by a constant starting-state offset. This bound allows unknown initial partitioning. The ratio correction is 3.646 mAh/g nominally and at most 3.729 under the mass allowances. We maximize $P$ and $\eta$ separately, which favors compatibility. No pair violates this necessary condition with $\delta$ allowed to reach $P$.

### Can the same sodium already have been lost?

This joint test was added after examining the individual results. Let $L$ be excess irreversibly lost sodium through the prior discharge. If no new relative advantage arises before the current discharge, then $\delta\le P-L$. Combining this with the profile bound gives

$$
J_{n-1}-L\ \ge\ J_{n-1}+R^-_n-P-\eta .
$$

A positive lower bound excludes treating **all** the prior net difference as excess irreversible loss. It can reflect sodium still in the electrodes, charge unrelated to sodium transfer or failure of another assumption. The test does not require that every irreversible loss occurred at the first cycle.

| Charge source, ±20 mV throughout | Positive bounds out of 97 | Smallest bound | Largest bound |
|---|---:|---:|---:|
| Efficiencies, nominal | 97 | 11.10 | 20.50 |
| Efficiencies, display | 97 | 10.22 | 20.31 |
| Efficiencies, stress | 72 | -4.12 | 19.03 |
| Direct after cycle 6, stress | 97 | 7.83 | 19.03 |

[Joint results](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/materials/results/profiles_inventory_joint.csv). In the last row the minimum bounds in the early, middle and late groups are respectively 17.97, 12.95 and 7.83 mAh/g. For example, at $k=4$ the previous net excess is at least 28.621 mAh/g. A crossing range of at least 38.65 requires at least $38.65-3.7281=34.92$ mAh/g of additional exchangeable sodium. At most $44.5128-34.92\approx9.59$ mAh/g could have been lost under this model. That leaves a lower limit of approximately 19.03 mAh/g of the net excess to explain.

**Sensitivity to accumulated error.** In the direct calculation a further allowance $b$ per direct charge or discharge endpoint in the balance reduces the lower bound at $k$ by $4(k-4)b$. This holds the startup and profile tests fixed. There are two arms and two endpoints per preceding directly measured cycle. Dividing each positive bound by this coefficient and taking the minimum for $k>4$ gives **0.020605 mAh/g** at $k=99$ beyond the stress allowance. That much additional adverse error can remove the guarantee at one index. This concerns the calculated guarantee only. Shared calibration, a capacity-scale change and simultaneous shifts of the profile coordinates need separate modeling.

\newpage

## Decision and limits

Track the net charge carried between endpoints separately from any inferred sodium loss. Assigning the entire balance to irreversible loss conflicts with the discharge profiles under the assumptions above. A single shift of an otherwise fixed discharge curve is also inadequate. The less restrictive inventory explanation remains possible if part of the accumulated charge is still reversible or other assumptions change.

The positive bounds are conditional on the two-electrode voltage law and the initial stocks. Flat electrode potentials, rate-dependent hysteresis, a different charged state, loading or current normalization, and changes in conductivity, transport or accessible active material can all affect the comparisons. Qin et al. report changes in porosity and interfacial behavior. This analysis cannot distinguish those mechanisms from changes in sodium distribution. In particular, the stock argument can fail if more native sodium becomes exchangeable, a further sodium source is available, or the treated cell has less exchangeable sodium than the control. These are repeated observations on one pair of histories, without independent replicate statistics. The profile and charge channels can share integration errors.

The next discriminating evidence would be matched positive and negative electrode potentials, independent measurements of sodium remaining mobile at the discharge endpoint, and original charge integrals with calibration and mass records. Apply the fixed voltage grid and budget to an independent cell pair before generalizing. The current evidence supports a test of charge accounting, without a recommendation on additive dose or operating conditions.


### Sensitivity across the 97 discharges

\includegraphics[width=0.83\linewidth]{sodium.pdf}

**Figure 2.** Each segment spans the smallest and largest lower bounds over a group of cycles. The ranges describe the observed discharges. The calculation uses the direct charge endpoint scenario after cycle 6, the stressed efficiency reconstruction for earlier cycles and a 20 mV allowance in the profile matching. Every value remains above zero under the joint assumptions.

## Reproduction and source rights

Qin et al. retain credit for the primary measurements. The article carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). This repository provides our calculations and aggregate findings. It does not redistribute the source workbook, adapted source files or traces. Consult the publisher for source reuse conditions.

Python 3.10+ with the standard library. The offline tests include independent enumeration of measurement corners, a crossing with repeated capacity and voltage reversal, a synthetic electrode model and checks against the saved summaries.

~~~sh
python3 -B projects/materials/tests/test_sodium_inventory.py
host=https://pmc-oa-opendata.s3.amazonaws.com
curl -fL $host/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx -o /tmp/qin.xlsx
python3 -B projects/materials/scripts/sodium_inventory.py --source /tmp/qin.xlsx
~~~

The [shared reader](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/materials/scripts/sodium_profiles.py) verifies workbook SHA-256 \newline\texttt{c508eb4ecb3bfb0666223d036f25d073aceab8c18e5321cd4c232ee063a6324d}\newline{} before parsing. The default replay compares all five outputs byte for byte. Add `--write` to regenerate them. Extra digits enable verification of calculations, without implying that level of physical precision.


\clearpage

# Five readings under uncertain particle sizes and boundary histories

**C54-55 · Mathematical working paper · 28 December 2026**

[Plan](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/CHANNEL_PLAN.md) · [Proof checker](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/scripts/channel_design.py) · [Numerical bounds](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/channel_design.csv) · [Known ramp theory](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/uptake-ramp/README.md)

## Abstract

A particle-size histogram locates material within channels. A mathematical test designed at exact diameter labels can therefore overstate the accuracy attainable in a powder experiment. We construct finite sets of weighted sums of readings that separate a distribution of spherical diffusion times from any single time with free gain and offset. Each sum is certified over a range of rates. For two published NMC811 histograms with geometric channel boundaries, arbitrary within-channel distributions reduce guaranteed error tolerances by about a fifth relative to point labels. Yet five readings still outperform every fixed four-reading design. The comparison survives rounded shares and an extension to unknown monotone concentration histories and unknown blends. The response model, rate scale and hypothetical channel boundaries remain to be validated.

## 1. Question and baseline

[Li et al. (2025)](https://doi.org/10.1038/s41467-025-65068-5) report measured volume histograms for isotropic A and anisotropic core-shell B NMC811. Use the [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) sheet Supplementary Fig. 17 as documented in [C38](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/channel-order/README.md). The shape and reaction kinetics of real particles can differ. Only size data enter this calculation.

We ask whether cumulative uptake measurements could distinguish a range of diffusion times from one time under a common linear diffusion model. The sphere has uniform initial concentration and spatially constant diffusivity $D$. Time is in units of $(5\,\mu{\rm m})^2/D$. The measurement window is $[0,1]$. A diameter $d$ in micrometres has rate $r=(10/d)^2$. For unit surface step define the uptake

$$
F(z)=1-\frac{6}{\pi^2}\sum_{n=1}^\infty n^{-2} e^{-\pi^2 n^2z}.
$$

For an elapsed age $s$ at clock zero since completion of a linear surface ramp of width $w$, the value at $t$ is

$$
G(t+s;r)=\frac1w\int_0^w F(r(t+s+v))\,dv.
$$

This is a prescribed surface concentration. Electrode potential and current would need a separate mapping to this observable. See Crank, *The Mathematics of Diffusion*, 2nd ed., ch. 6 and [C50](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/uptake-ramp/README.md) for the step solution and averaging argument.

**Primary model.** Take $w=0.00001$ and age allowance $H=0.001$. The mixture $M$ averages $G(t+s;r)$ over material, $s\in[0,H]$. Within each channel allow any probability law on the closed diameter interval between geometric midpoints, extrapolating the adjacent log spacing at the two exterior edges. Both endpoints are allowed. The publisher's precise convention remains unknown. Weight by the reported volume shares normalized by their sums. In a second comparison allow each share to differ from the displayed value by 0.005 percentage points, including printed zeros, subject to nonnegativity and a total of one.

The competing explanation is $Y(t)=o+gG(t+b;r)$ with arbitrary real offset, $g,r>0$ and $b\in[0,H]$. Each explanation chooses one age for a whole trace. For a fixed set of times $E$ define

$$
\epsilon(E)=\frac12\inf_{M,Y}\max_{t\in E}|M(t)-Y(t)|.
$$

This is the threshold for uniform absolute error per reading under each explanation. Below it the possible observations are disjoint. Above it a midpoint trace can fit both. Let $\epsilon_k$ be the supremum over fixed designs of size $k$ and $\epsilon_*$ the whole-window value. The comparison concerns worst cases over the full sets. It makes no assertion about a gain separately at each fixed distribution.

**Exploratory extension after the primary calculation.** Replace the prescribed ramp by an unknown monotone unit rise. Each particle may see any nonnegative distribution of steps whose ages at clock zero lie in $[0,H+w]$. Thus the response averages $F(r(t+s))$, allowing arbitrary correlation of size and age. The rival may choose its own step distribution but has only one rate for all steps. Also allow arbitrary convex blends of A and B. We selected one rounded five-time schedule for this larger class.

### Prior work

[Song and Bazant (2013)](https://scispace.com/papers/effects-of-nanoparticle-geometry-and-size-distribution-on-cncphsiwiu?utm_source=chatgpt&utm_medium=tool) consider geometry and size distributions in impedance. [Dugas et al. (2026)](https://scispace.com/papers/the-equivalent-diffusion-length-in-the-active-material-of-gzp5xcmotwlt?utm_source=chatgpt&utm_medium=tool) address equivalent diffusion lengths. [Skanda and Lebiedz (2013)](https://scispace.com/papers/a-robust-optimization-approach-to-experimental-design-for-25wugb0ng6?utm_source=chatgpt&utm_medium=tool) study robust design for dynamical discrimination, while [Harman et al. (2020)](https://scispace.com/papers/a-design-criterion-for-symmetric-model-discrimination-based-4o46i0dxrt?utm_source=chatgpt&utm_medium=tool) discuss symmetric discrimination using nominal sets. Our comparison uses worst absolute error, explicit size channels and certificates over all positive rival rates. These indexed abstracts are a preliminary screen. Priority and practical value remain open.

## 2. What is guaranteed?

The first two columns of numbers below are lower bounds using five readings. The next columns bound every four-reading design and the whole window from above for either share convention. All values are fractions of the full concentration change.

| Input and sample | Fixed shares | Rounded shares | Upper $\epsilon_4$ | Upper $\epsilon_*$ |
|---|---:|---:|---:|---:|
| Linear A | .0068070801 | .0067883958 | .0067415962 | .0068085353 |
| Linear B | .0066107219 | .0065915408 | .0065414058 | .0066136517 |
| Unknown A | .0067999367 | .0067778039 | .0067415962 | .0068085353 |
| Unknown B | .0066007087 | .0065791324 | .0065414058 | .0066136517 |
| Unknown blend | .0066007087 | .0065791324 | .0065414058 | .0066136517 |

For the primary fixed-share setting, four readings attain at least .0067411923 on A and .0065409981 on B. The full-window tolerances for [point labels](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/uptake-ramp/README.md) were about .00848708 and .00829886. Thus within-channel uncertainty cuts the best guarantee by approximately 20% on both. Five times help by about 1% relative to four under the primary assumptions.

**A common example.** At times $0,.002,.044,.25,1$, a per-reading error of 0.656% permits discrimination even for an unknown blend with rounded shares and unknown monotone histories. No four fixed times can guarantee that result. The margin is small. The same statement does not automatically extend to an error in the assumed $D$, the clock scale, nonlinear diffusion or uncertain baseline drift.


## 3. Proof by weighted observations

For times $t_1<\cdots<t_k$ choose coefficients $\lambda_i$ with $\sum\lambda_i=0$ and $\sum|\lambda_i|=1$. Let $V(r,s)$ be the vector of values at these times for a unit-gain sphere, using either $G$ or $F$. For each interval of rival rates construct a possibly different vector with

$$
\sup_{r\ {\rm in\ interval},\,b}\lambda^\top V(r,b)\le0 .
$$

Then $\lambda^\top Y\le0$ for every rival in that interval. In channel $j$ compute a lower bound $q_j$ for $\lambda^\top V(r,s)$ over the entire channel and age interval. Every mixture with weights $p_j$ satisfies

$$
\|M-Y\|_\infty\ge\lambda^\top(M-Y)\ge\sum_j p_j q_j .
$$

The bound is valid for arbitrary distributions because it is linear in the response. In particular we can minimize over age separately for every size even when the primary model has one common age. For rounded shares fill channels in order of increasing $q_j$ from lower to upper share limits. A pairwise exchange proves minimality. Divide by two and take the minimum over the cover. For unknown step mixtures integrate the sign inequalities over step ages. For the blend use **the same** coefficients on both powders at each rival rate, taking the lesser of their two guarantees. The B coefficients pass on A as well. The [common trial file](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/scripts/channel_common.json) supplies both sets of coefficients. The extra B-coefficient calculation on A is marked unknown_B_weights in the contrast records.

This also supplies a decision rule. Under the homogeneous explanation at least one contrast cannot exceed the reading error. For the mixture all contrasts exceed that error when the certified separation exceeds twice the error. This rule assumes the stated bound on every reading.

**Unbounded tails.** The first and last coefficient vectors have three nonzero entries. At the low-rate boundary the signs are $-,+,-$, and at the high boundary $+,-,+$. For every fixed age the ratio of an earlier response increment to a later one increases with rate. Indeed [C47](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/uptake-onset/README.md) gives that the ratio of faster to slower step derivatives decreases in time at equal age. This follows also from strict increase of the scaled logarithmic slope magnitude in [C41](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/path-spread/README.md). For ramps the derivative ratio is a weighted moving average of the decreasing ratio, hence decreases by the endpoint formula in [C50](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/uptake-ramp/README.md). Integrate on the two consecutive time intervals to obtain the increment assertion. With zero coefficient sum the three-term sign test is exactly a bound on that ratio. Testing the two boundary rates at all ages covers the open tails down to zero and up to infinity.

### Bounding a continuous rectangle

For rate $r\in[a,b]$ and age $s\in[l,u]$, use concavity of each $V_i$ separately in either variable. A concave function lies above its chord. At fractional position $x$ its excess is at most $x(1-x)$ times interval length times the drop in its endpoint derivatives. This follows by taking the difference of the two secant slopes on either side of the test point. Only negative coefficients therefore require an error allowance for a lower bound.

Let $P$ be the sum of the component responses with negative coefficients weighted by their **absolute** coefficients. Define

$$
\begin{aligned}
R_j&=(b-a)[P_r(a,j)-P_r(b,j)],\quad j=l,u,\\
S&=(u-l)(b/a)^2[P_s(a,l)-P_s(a,u)],\\
L(A,B,c)&=\min_{0\le x\le1}[(1-x)A+xB-cx(1-x)] .
\end{aligned}
$$

For $c\le|A-B|$, $L$ is the smaller endpoint. Otherwise subtract $(c-|A-B|)^2/(4c)$ from that endpoint. With $Z=\lambda^\top V$, the full lower bound is

$$
L\big(L(Z(a,l),Z(b,l),R_l),\,L(Z(a,u),Z(b,u),R_u),\,S\big).
$$

To see that $S$ works for all rates, write each time derivative drop as the integral of $r^2(-F'')$ in the time coordinate. The series shows $-F''$ is positive and decreasing. Replace its argument by the one at $a$ and bound the prefactor by $b^2$. Averaging over equal ramp widths preserves this bound. At a singular step origin with a negative coefficient, cover its time interpolation error by its entire variation $|\lambda_1| F(bu)$. For the remaining terms the initial slope alone bounds the slope drop. The rate derivatives at identically zero time are zero.

Apply the lower bound to $-\lambda$ to verify the rival sign, bisecting as needed. For mixture channels refine near the smallest corner values. Every accepted rectangle has a rigorously bounded floor regardless of stopping precision. The [56 contrast records](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/results/channel_contrasts.csv) include the number of cover pieces. All comparisons use outward rational bounds on the series and derivatives as in [C51](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/uptake-ramp/README.md). Upper and lower limits in the summary are rounded outwards.

\newpage

## 4. Constructive upper bounds and replay

We searched for adverse distributions by alternating a numerical fit with a channel-by-channel search for the smallest signed contrast. For the proposed times we searched for coefficient vectors by a finite linear program with the sign and zero-sum restrictions, sampled rival constraints and one lower-value variable per channel. The [linear trial file](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/projects/charging/scripts/channel_trials.json) stores exact inputs to the checker. Numerical convergence and the sampled grids play no role in the proof.

For upper bounds use one admissible point per occupied channel and the normalized shares, which meet the rounding intervals. Use the upper rate endpoint for labels through 3.55 µm and above 9.86 µm. For intermediate labels below 9.86 use the lower rate endpoint. At 9.86 use the listed interior rate. This unusual distribution is a mathematical witness. Its placements have not been observed.

For $\epsilon_*$ cover the full time interval with one trial fit using the decreasing-slope bounds in [C51](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/uptake-ramp/README.md). For $\epsilon_4$ split the interval into five bins. Every fixed four-reading design misses one bin. A separate fit covers the complement of each omission with the cut edges included. The point distribution can differ between the four-reading and whole-window witnesses. Both use admissible linear histories with the mixture ramp ending $H$ before clock zero. All these witnesses remain available under unknown histories. A pure B sample is available in the blend class. This proves the reported upper bounds for the respective worst-case comparisons.

**Replay.** Set WORKBOOK to the original Li source file and install openpyxl. The C38 reader checks the file digest. Only aggregate model results are distributed. From the repository root run

~~~sh
python3 projects/charging/tests/test_channel_design.py
python3 projects/charging/scripts/channel_design.py "$WORKBOOK"
~~~

The offline tests verify the rival signs directly and exercise the rectangle proof on separate grids. Source replay regenerates and compares both tables. Use --write to update them.

**Decision.** Take the finite-contrast proof forward for independent review. Next quantify how much rate variation with diameter or sample-specific surface kinetics would invalidate the schedule. Direct measurements of the boundary and cumulative uptake are needed to translate the tolerance to an instrument. This study does not determine the measured high-rate capacity gap addressed in the [separate rate analysis](https://github.com/JaredVogler2/Battery_Agent/blob/11044d12cd1e198a28ed5b53c1c0ea86d1387cd5/manuscripts/facet-kinetics/README.md).
