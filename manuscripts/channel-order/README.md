# Can a particle-size histogram distinguish two NMC811 powders?

**Exploratory working paper · C38 · 27 December 2026**

[Analysis](../../projects/charging/scripts/channel_order.py) · [Aggregate model results](../../projects/charging/results/channel_order.csv) · [Tests](../../projects/charging/tests/test_channel_order.py) · [Previous figure reconstruction](../powder-curve/)

## Finding

The reported volume histograms imply that the anisotropic sample has a smaller theoretical peak surface concentration rise than the isotropic sample under a common spherical model. The ordering holds for any positive diffusion length if both samples have the same size distribution within each channel. Under hypothetical geometric channel edges, different distributions within the channels can reverse it at **all eight tested lengths**. At a 1 µm diffusion length the smallest uniform allowance for this difference that permits a tie is 17.86% per channel. The samples' actual distributions within channels are unknown.

## 1. Scientific question and source

[Li et al., *Quantifying the electrochemical kinetics of battery positive-electrode crystal facets*](https://doi.org/10.1038/s41467-025-65068-5), *Nature Communications* (2025), describe similar laser-measured NMC811 agglomerate sizes when comparing crystal facet effects. We ask how well the published size data alone distinguish two idealized diffusion calculations. This does not test their facet measurements or attribute a performance difference to size.

[Supplementary Figure 17, p. 18](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM1_ESM.pdf) identifies A as isotropic and B as anisotropic core–shell. The [numerical source](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) gives 100 common diameter labels and volume percentages for each on sheet **Supplementary Fig. 17**, A3:B102 and D3:E102. Normalize the two columns separately by their sums of 100.00% and 100.01%. Use the diameter labels as points for the baseline. We found no stated edge convention. For a sensitivity analysis put boundaries at geometric means of adjacent labels, continuing the nearest log spacing at each end. These choices cannot settle the separate discrepancy in [Wolf et al.](../powder-curve/).

The article carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). No separate permission to distribute a modified workbook was identified. We provide our analysis code and new model statistics. Source files, digitized series and adapted source figures are excluded from this release.

## 2. What a shared channel convention implies

Use [C36](../area-moment/)'s ideal dense spheres, common surface concentration, uniform starting concentration, equal constant diffusivity and no current ceiling. Write $\ell=\sqrt{DT}$ and let

$$
u(d)=1-\frac{6}{\pi^2}\sum_{n=1}^{\infty}\frac{\exp[-(2n\pi\ell/d)^2]}{n^2}.
$$

For a volume distribution, $P=1/E[u(d)]$ is the infimum of peak surface rise divided by final mean rise. At every positive finite length, $u$ strictly decreases with diameter. A positive uptake difference $\Delta=E_B u-E_A u$ therefore means $P_B<P_A$.

Let $a_i,b_i$ be normalized volume fractions in increasing size order. At every channel boundary the cumulative difference $G_i=\sum_{j\le i}(b_j-a_j)$ is nonnegative, reaching 0.02023. This check uses exact rational arithmetic. If the conditional distribution of diameter is shared in each channel, let $v_i$ be its expected uptake. Summation by parts gives

$$
\Delta=\sum_{i=1}^{n-1} G_i(v_i-v_{i+1})\ge0.
$$

This is first-order stochastic dominance. Strictness follows here because consecutive positive gaps span disjoint size intervals over which uptake must decrease. Thus a common monotone relabeling preserves the ranking. The magnitude can approach zero as uptake saturates.

## 3. When the powders differ within a channel

For ordered channel limits $l_i,h_i$ write $L_i=u(h_i)$ and $H_i=u(l_i)$. The worst shared difference $S$ chooses a common endpoint for each channel. The unrestricted worst difference $I$ can choose opposite endpoints.

$$
S=\sum_i\min\{(b_i-a_i)L_i,(b_i-a_i)H_i\},\qquad
I=\sum_i (b_iL_i-a_iH_i).
$$

Require the two conditional distributions in each channel to share at least a fraction $1-\eta$ in common, equivalently total variation distance at most $\eta$. Each is a mixture of the same probability law of weight $1-\eta$ and a potentially different law of weight $\eta$. An empty channel imposes no restriction on the other sample. The exact minimum is $(1-\eta)S+\eta I$ because the common and independent parts can simultaneously attain their respective bounds. For open edges these are limiting values. If $S>0>I$, the first tie occurs at $\eta_*=S/(S-I)$. This is a bound on the **largest conditional mismatch across bins**, independent of how much total material changes.

| Length, µm | A point floor | B point floor | Shared minimum Δ | Independent minimum Δ | First tie, % |
|---:|---:|---:|---:|---:|---:|
| 0.5 | 2.85975 | 2.79177 | 0.007897 | −0.029709 | 21.00 |
| 1 | 1.67273 | 1.64582 | 0.009000 | −0.041397 | 17.86 |
| 2 | 1.16837 | 1.15773 | 0.007113 | −0.030038 | 19.15 |

At 1 µm the point estimate for B is about 1.61% lower. A reversal at a given length requires a possible allocation of particle sizes. There is no evidence that either sample realizes the worst allocation.

## 4. Rounding, measurement choice and decision

As a separate sensitivity, allow each positive entry to vary by ±0.005 percentage points with nonnegative shares summing to 100%. First keep recorded zeros fixed. Then allow each zero up to 0.005 percentage points as well. For each sample start at its lower bounds and distribute remaining mass to the smallest channels for A and largest for B up to their upper bounds. This minimizes the difference simultaneously for all admissible conditional laws since moving mass to a smaller size cannot lower uptake. Thus the same extremal weights work before taking either endpoint minimum.

With zeros fixed even these adverse weights preserve cumulative dominance. The tie threshold at 1 µm falls to 16.64%. Allowing hidden mass in zero channels reduces it to 15.36%, and at 5 and 10 µm the ranking can reverse even at the labels. These scenarios test rounding assumptions. The archive does not establish the detection limit.

For the point populations we repeated the [area versus additional percentile comparison](../area-moment/). The CSV gives the difference between the two feasible upper-to-lower peak ratios. A negative value favors the area moment. Both powders favor it at 0.5 and 1 µm and favor the extra percentile at 2 µm. The [NCM85 reconstruction](../powder-curve/) favored a percentile already at 1 µm. A single crossover length cannot be assumed for all powders.

**Decision.** Obtain replicate exports with actual bin edges, unrounded tails and higher resolution in occupied channels. Before inferring rate performance, test whether agglomerate diameter represents the active diffusion path. Porosity, primary particles, facet-specific kinetics, texture and unequal diffusivities are outside this calculation. No material or manufacturing change is recommended on the basis of the ranking.

## Reproduction

The [offline test](../../projects/charging/tests/test_channel_order.py) enumerates rounding vertices and endpoint choices on synthetic data, then checks the released arithmetic. For the source replay, download the linked workbook outside the repository. SHA-256 is `425f649f8aedf8b31b41b349989284c5884e36a7662838056ac4aa32be286f24`. We used openpyxl 3.1.5. The program cross-checks every point estimate against a separate direct 2,000-mode sphere series.

~~~sh
python3 projects/charging/tests/test_channel_order.py
python3 projects/charging/scripts/channel_order.py --workbook /path/to/41467_2025_65068_MOESM5_ESM.xlsx
~~~

Only the second command needs openpyxl. Add --write to regenerate the aggregate results.
