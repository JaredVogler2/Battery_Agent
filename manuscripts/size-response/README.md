# How sharply must capacity change with particle size to explain a 10 C gap?

**C58–59 · Materials working paper · 28 December 2026**

[Plan](PLAN.md) · [Underlying rate study](../facet-kinetics/) · [Analysis](../../projects/charging/scripts/size_response.py) · [Tests](../../projects/charging/tests/test_size_response.py)

## Abstract

A shared capacity law depending only on agglomerate diameter might distinguish two powders even if their measured size histograms nearly coincide. A law favoring intermediate sizes need not be monotone. We bound all single-peak and single-valley laws, allowing the two powders to place material differently within every channel. On the reported ten-cell NMC811 comparison, neither class can reproduce the mean gap at nominal 10 C under a common effective rate and a 280 mAh/g capacity ceiling. The stronger of the two upper bounds misses by 6.24 mAh/g. Every deletion of one cell per powder retains a positive discrepancy. Four of 25 individual pairings escape the single-peak exclusion.

We then remove the shape restriction. For the nominal shares we find the **exact minimum total variation of the response is 554.47 mAh/g**. An explicit two-turn curve attains it. Rounding weakens the proven lower limit to 544.91 mAh/g. These are conditional constraints on an explanation, without identification of the cause of the measured gap.

## 1. Evidence and scientific question

[Li et al. (2025)](https://doi.org/10.1038/s41467-025-65068-5) studied crystal facet kinetics in NMC811. We use their [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) sheets Supplementary Fig. 17 and Supplementary Fig. 23. The [C56 source audit](../facet-kinetics/) gives coordinates, all ten series, labels and assumptions. The exported Figure 4g and 4h columns have unresolved correspondences with each other or with the supplementary records. We exclude those panels from the test. This analysis depends on the supplement's labeling.

Take five half-cells per powder, each weighted equally after averaging its ten discharges per block. Let $x$ denote isotropic A mean capacity and $y$ anisotropic core–shell B mean capacity in mAh/g. The 10 C block gives $x=76.422$, $y=139.0192$. We knew the difference when planning this extension. The six other blocks provide internal comparisons. Repeated measurements share history. No significance test assumes independent cycles.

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

All entries use mAh/g. At a 320 mAh/g ceiling the peak test no longer excludes the observed gap. The nominal 280 peak bound is 56.246. See the [full comparisons](../../projects/charging/results/size_turn.csv).

After seeing the mean result we considered all 25 cross-arm pairs and all 25 deletions of one cell per arm. At 280 with rounded shares the peak bound excludes 21 pairs and every deletion, with deletion margins from 3.32 to 8.60 mAh/g. The valley bound excludes all 25 pairs and deletions. Neither bound excludes any of these comparisons at any other block. These [overlapping subsets](../../projects/charging/results/size_exclusion.csv) test sensitivity to individual records.

Allowing opposite relative adjustments of size $e$ to capacities requires $y(1-e)\le mx(1+e)+Cb_m$. The peak bound requires at least 3.0159% per arm. This holds at equal effective rate. A mass calibration error can also change effective rate, as [C57](../facet-kinetics/) illustrates.

If effective mass per volume can vary by a factor $\kappa\ge1$ within each powder, replace $x,y$ on the two sides by the most favorable volume means. These are bounded above for A by $C\kappa x/(C+(\kappa-1)x)$ and below for B by $Cy/(C\kappa-(\kappa-1)y)$. To see this, bound the odds of the mean fraction $f/C$ by comparing weighted integrals of $f$ and $C-f$ separately. The inverse weights differ by at most $\kappa$. The peak exclusion requires $\kappa$ to reach at least 1.0534 to be removed, the valley at least 1.1797. Neither threshold guarantees a fit. The difference in effective density across sizes was not measured here.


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

**Evaluation.** Keep the best scores ending in zero and one, initialized at zero with either first state free. For each channel pay $t$ for a change from the preceding state, and $t$ for a change within the pair. Two zeros earn zero, two ones earn $b_i-ma_i$. A mixed pair earns $b_i$ if B is one and $-ma_i$ otherwise. When order is free, $b_i$ suffices for a mixed pair. This two-state recursion is exact by induction. For rounding we relax normalization by maximizing every $b_i$ and minimizing every $a_i$ independently. The [resulting floor](../../projects/charging/results/size_variation.csv) is 544.919 mAh/g at 280.

**Matching example for nominal shares.** Index the workbook channels from zero starting at the first numeric row. Write $\alpha=\sum_{i<53}a_i$, $\beta=\sum_{i\le53} b_i$, $\gamma=b_{54}+b_{55}$. Put

$$
u=x/\alpha,\qquad v=(y-\beta u)/\gamma .
$$

Place B before A in channels 53 and 55 and A before B in 54. Choose one point per arm in each channel interior. Keep height $u$ up to and including the first point in 53, then zero through the first point in 54, then $v$ through the first point in 55, then zero. Linear interpolation between successive points suffices. This gives means exactly $x,y$ and four plateaus at approximately 202.17, 0, 176.15 and 0 mAh/g. Its variation is $u+2v$.

**Optimality.** Split on order in channel 54. For AB take $t=\gamma/2$ and $m=(\beta-t)/\alpha$. For BA use $t=0.10424595$ and $m=1.02958965$. Numerical optimization suggested the branch and parameters. The [rational calculation](../../projects/charging/results/size_order.csv) verifies the following bounds independently of convergence.

| Order | $K$ | Lower bound on variation, mAh/g |
|---|---:|---:|
| AB | 0 | 554.46789684 |
| BA | 0.00898635 | 554.64716393 |

The AB value equals $u+2v$ exactly before display rounding. Thus the smallest variation is 554.46789684 mAh/g to the shown precision. A two-turn response suffices, and the single-turn bound proves that two turns are necessary under the nominal assumptions. The construction deliberately uses extreme separation of the two powders inside adjacent channels. It is a mathematical counterexample to rejecting every size-only explanation.

## 4. Decision and reproducibility

Prioritize a methods paper combining C56–59. The substantive result is a lower limit on how much size dependence is required under stated assumptions. Recovery of the same cell-level response law from physical experiments is an open question. To challenge the explanation, measure mass and true specific current independently, characterize the active-mass distribution inside channels and compare diameter-fractionated samples at equal rate with replicate cell identifiers. Mild density or rate effects deserve attention before interpreting the residual as a material effect.

Use the original [Li et al. workbook](../facet-kinetics/) under the terms described there. Only derived metrics are distributed. Set WORKBOOK to its path and run from the repository root with Python 3.10+ and openpyxl. Tests include exhaustive binary supports and transitions on independent small instances. The script checks four output files byte for byte. Add --write to regenerate them.

~~~sh
python3 projects/charging/tests/test_size_response.py
python3 projects/charging/scripts/size_response.py "$WORKBOOK"
~~~
