# How much slower can diffusion be before a powder ranking changes?

**Exploratory working paper · C39 · 27 December 2026**

[Analysis and certificate](../../projects/charging/scripts/diffusivity_order.py) · [Aggregate results](../../projects/charging/results/diffusivity_ratio.csv) · [Tests](../../projects/charging/tests/test_diffusivity_order.py) · [Channel uncertainty in C38](../channel-order/)

## Finding

Under the point-diameter model in C38, the anisotropic NMC811 sample B has a lower theoretical peak surface concentration rise than sample A at every positive duration if the two diffusivities are equal. Decreasing B's assumed diffusivity by **5%** changes the ordering twice across just three test lengths. The largest decrease that preserves weak ordering at every duration is about **4.7344%**. This calculation measures sensitivity to an assumption. Neither diffusivity was inferred from these size data.

## Comparison and sources

[Li et al., *Quantifying the electrochemical kinetics of battery positive-electrode crystal facets*](https://doi.org/10.1038/s41467-025-65068-5), *Nature Communications* (2025), identify A as isotropic and B as anisotropic core–shell in [Supplementary Figure 17, p. 18](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM1_ESM.pdf). We reuse the [C38 reader](../../projects/charging/scripts/channel_order.py) for the [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx), sheet **Supplementary Fig. 17**, ranges A3:B102 and D3:E102. Put all volume in each of the 100 channels at its diameter label and normalize the columns separately by 100.00% and 100.01%. The article carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). We found no separate permission to distribute a modified workbook. This release contains analysis code and aggregate model results only.

Use [C28](../particle-populations/)'s dense spheres, uniform initial concentration, common surface concentration within each powder and no current ceiling. Each powder has a single positive scalar diffusivity. At the same duration $T$ and final mean rise, write $r=D_B/D_A$, $\ell=\sqrt{D_A T}$ and

$$
U(x)=1-\frac6{\pi^2}\sum_{n\ge1}\frac{e^{-n^2\pi^2x^2}}{n^2},
\qquad \Delta(\ell,r)=E_B U(2\ell\sqrt r/d)-E_A U(2\ell/d).
$$

Expectations use volume fractions. The reciprocal of each uptake is the infimum of peak surface rise in units of final mean rise. Positive $\Delta$ favors B. For fixed positive finite $\ell$, B uptake continuously increases from zero to one as $r$ increases, so exactly one ratio $r_*(\ell)$ gives a tie.

| $\ell$, µm | Gap at equal diffusivity | Gap at $r=0.95$ | Tie ratio |
|---:|---:|---:|---:|
| 0.5 | 0.00851428 | 0.00086383 | 0.944463 |
| 1 | 0.00977601 | −0.00049808 | 0.952369 |
| 2 | 0.00786492 | 0.00022327 | 0.948597 |

Continuity gives at least two reversals at $r=0.95$. Bisection locates them near 0.73750 and 1.79560 µm. On a grid from 0.1 to 10 µm in steps of 0.005 µm, the largest equal-diffusivity gap is 0.00977979 at 1.035 µm. The highest tie ratio occurs elsewhere, at 1.155 µm. The CSV includes both grid maxima and all eight C38 lengths.

## Tests for ordering at every duration

Let $m_{j,p}=E_j d^{-p}$. The short-time expansion from Poisson summation gives

$$
\Delta=\frac{12\ell}{\sqrt\pi}(\sqrt r\,m_{B,1}-m_{A,1})
+12\ell^2(m_{A,2}-r m_{B,2})+o(\ell^2).
$$

Thus $r\ge(m_{A,1}/m_{B,1})^2\approx0.92510446$ is necessary. At equality the quadratic coefficient is negative here, about −0.01391 µm⁻². At late times the slowest exponential in each uptake deficit comes from the largest occupied diameter and mode one. This requires $r\ge(d_{B,\max}/d_{A,\max})^2\approx0.77362939$. At equality the volume mass on B's largest diameter cannot exceed A's on its largest. Equal leading masses would require checking further terms. The two thresholds are also the respective limits of $r_*(\ell)$ because any fixed ratio strictly to either side gives the corresponding eventual sign. Passing both necessary tests fails to guarantee the intermediate ordering, as $r=0.95$ shows.

For a sufficient test compare volume quantiles of $d/\sqrt{D}$. If B's are at most A's almost everywhere, monotonicity gives the ordering for every duration. Here that test requires $r\ge1$. A sharper sufficient test uses increasing quantiles $Q_j$ of $1/d$ and $L_j(p)=\int_0^p Q_j(v)\,dv$. Require

$$
r\ge \max_{0<p\le1} [L_A(p)/L_B(p)]^2\approx0.96462954 .
$$

Indeed $E\min(X,t)=\min_p [L_X(p)+(1-p)t]$ by splitting at the quantile for $t$. Thus $\sqrt r/d_B$ wins every capped-linear comparison. The increasing concave function $U(2\ell X)$ has a piecewise linear interpolant on the pooled finite support with nonnegative weights on these capped functions and a linear term, by taking successive drops in slope. This proves sufficiency. The ratio of integrated quantiles is monotone or constant between adjacent cumulative masses. The code checks their union using rational arithmetic.

## A certificate covering the full continuum

The actual critical value $r_c=\sup_{\ell>0}r_*(\ell)$ satisfies

$$
0.95265564319 < r_c < 0.95265564320.
$$

The precision concerns arithmetic on the stipulated point labels only. Use µm throughout. Set $s=(2\pi\ell)^2$, $k_A=1/d^2$, $k_B=r/d^2$ and $F_j(s)=E_j\sum_{n\ge1} e^{-kn^2s}/n^2$. Then $\Delta=(6/\pi^2)(F_A-F_B)$. At the lower ratio the upper bound for $F_A$ lies below the lower bound for $F_B$ at $s=52.684$. At the upper ratio we prove strict positivity in three regions.

1. For $s\le1/16$, the Poisson derivative and concavity in C28 give $6x/\sqrt\pi-3x^2\le U(x)\le6x/\sqrt\pi$. Use $\sqrt\pi\ell<1/12$ and check $r m_{B,1}^2>(m_{A,1}+r m_{B,2}/12)^2$ exactly.
2. For $s\ge16384$, let $k_0$ be the smallest A rate with mass $w_0$. Every B rate exceeds $k_0$. Since $\sum n^{-2}<2$, we verify $e^{k_0s}F_B(s)\le2E_B e^{-(k_B-k_0)16384}< w_0\le e^{k_0s} F_A(s)$.
3. On the middle interval use convexity. The midpoint tangent of any finite truncation of $F_A$ is a lower bound throughout. Compare it at both ends to upper bounds for $F_B$. Strict separation there implies separation throughout because the chord bounds $F_B$ from above. Bisect unresolved intervals. The program verifies 260 resulting intervals. The endpoint limits above and continuity of $r_*$ then imply the strict upper bound for the supremum.

The certificate treats decimal labels read by C38 and normalized weights as rationals. To enclose $e^{-z}$ start with $\max(0,1-u)\le e^{-u}\le1/(1+u)$ for $u=z/2^{76}$, then square 76 times. Round fixed-point bounds outward in units of $2^{-176}$. Build successive mode factors by multiplying by $e^{-(2n+1)ks}$ with outward rounding. Stop at the first $N$ with upper mode factor at most $2^{-84}$. The remaining sum is at most $e^{-kN^2s}/N$, conservatively bounded by the last factor. For the finite tangent use derivative magnitude $k\sum_{n\le N} e^{-kn^2s}$ per class, taking its lower estimate at the left endpoint and upper estimate at the right.

## Checks and decision

The separate floating-point sweep bisects each reported tie ratio. A 2,000-mode direct series checks opposite signs at offsets of ±$10^{-9}$ in each ratio and matches the two reported gaps within $2\times10^{-14}$ before CSV rounding. Offline tests include single sizes, replicated volume masses, independent decimal exponentials and comparisons with C38. To replay, download the workbook outside the repository. Its SHA-256 is **425f649f8aedf8b31b41b349989284c5884e36a7662838056ac4aa32be286f24**. The second command uses openpyxl 3.1.5. Append --write to regenerate the CSV.

~~~sh
python3 projects/charging/tests/test_diffusivity_order.py
python3 projects/charging/scripts/diffusivity_order.py --workbook /path/to/41467_2025_65068_MOESM5_ESM.xlsx
~~~

**Decision.** Keep the equal-diffusivity ranking conditional. Before interpreting a size advantage, obtain independent constraints on effective diffusion paths and the diffusivity ratio over the relevant state range. C38's bin uncertainty remains. Porosity, texture, anisotropy within particles, interfacial kinetics and cell constraints can each break this comparison. These small model differences do not establish a difference in measured charging performance.
