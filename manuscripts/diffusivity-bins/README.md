# When size resolution changes the diffusivity required for a powder ranking

**Exploratory working paper · C40 · 27 December 2026**

[Analysis and certificates](../../projects/charging/scripts/diffusivity_bins.py) · [Results](../../projects/charging/results/diffusivity_bins.csv) · [Offline tests](../../projects/charging/tests/test_diffusivity_bins.py) · [Channel uncertainty](../channel-order/) · [Point diameters](../diffusivity-order/)

## Finding

At the published channel labels, sample B can have a diffusivity about 4.73% lower than A's and retain a theoretical uptake advantage at every duration. Once diameter within each channel is unknown, **any decrease can reverse the ranking**, even if both powders share exactly the same distribution within each channel. Equal diffusivity remains sufficient through a sharp 14.8163% allowance for differences within channels. With unrestricted differences, B needs about 22.98% higher diffusivity to guarantee the ranking at every duration.

These are sensitivity thresholds for one hypothetical bin convention. They quantify how much information the size comparison loses. They do not estimate material diffusivities or charging performance.

## 1. Comparison and uncertainty

We use the NMC811 measurements in [Li et al., *Quantifying the electrochemical kinetics of battery positive-electrode crystal facets*](https://doi.org/10.1038/s41467-025-65068-5), *Nature Communications* (2025). [Supplementary Figure 17, p. 18](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM1_ESM.pdf) identifies isotropic A and anisotropic core–shell B. As in [C38](../channel-order/), use the 100 volume channels from the [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx), sheet **Supplementary Fig. 17**, A3:B102 and D3:E102. Divide the reported weights by their respective totals of 100.00% and 100.01%. Treat these masses as fixed. The article carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). We found no separate permission for a modified workbook. This release provides code and aggregate model results only.

Assume a channel spans the geometric means with its neighbors. Continue the local log spacing at the outside edges. These limits are hypothetical. The conditional diameter distributions within each channel may differ in total variation by at most $\eta\in[0,1]$. In other words, at least $1-\eta$ of each conditional probability law must be shared. The remaining masses can move independently. This follows by taking the common part of two probability measures and retaining just the required mass. If a channel is empty in one powder, its other distribution is unrestricted. This allowance applies separately to each channel.

Use [C28](../particle-populations/)'s ideal dense spheres, uniform initial concentration, common surface concentration within each powder and no current ceiling. At the same duration $T$ and final mean concentration rise compare positive constant diffusivities using

$$
r=D_B/D_A,\qquad \ell=\sqrt{D_A T},\qquad s=(2\pi\ell)^2,\qquad
F(z)=\sum_{n\ge1} e^{-n^2 z}/n^2 .
$$

The B minus A uptake difference is

$$
\Delta=\frac6{\pi^2}\left[E_A F(s/d^2)-E_B F(rs/d^2)\right].
$$

Larger uptake means a lower infimum of peak surface rise. The goal is $\Delta\ge0$ for **every** positive duration and every allowed pair of distributions. This property is monotone in $r$ and becomes harder as $\eta$ increases. If only a range of diffusivities is available, test its smallest possible ratio. Closure of the diameter intervals preserves the weak inequality test by continuity. Any strictly negative example at shared edges can be perturbed into the interiors at a fixed finite time.

## 2. Why the upper tail can decide the ranking

The largest occupied channel of B lies immediately below the largest occupied channel of A. Write $a_i,b_i$ for the volume shares in increasing size order, $N$ for the last occupied channel in the union. The channels touch at diameter $d_*$.

* With identical conditional distributions, put the penultimate channel at its upper edge and the last channel at its lower edge. Both maximum diameters are now $d_*$. If $r<1$, B's slowest mode decays more slowly than A's. Taking $s$ large enough makes $\Delta<0$.
* At $r=1$, instead put the shared part of the penultimate channel at its lower edge. Put the independent part of A there too, and the independent part of B at $d_*$. Keep the final A channel at $d_*$. The leading coefficient of $e^{-s/d_*^2}$ in $\pi^2\Delta/6$ is $a_N-\eta b_{N-1}$. Consequently $\eta\le\eta_0=a_N/b_{N-1}=10001/67500$ is necessary.

**Sufficiency at equality.** Let $X=1/d$, $G_i=\sum_{j\le i}(b_j-a_j)$ and $G_0=0$ with occupied channels indexed from one. For $t$ inside the reciprocal interval of channel $i$, the smallest possible difference between B and A in $\Pr(X>t)$ is

$$
g_i=\min(G_{i-1},G_i)-\eta\min(a_i,b_i).
$$

The shared mass chooses the worse endpoint, while independent B mass takes the largest diameter and independent A mass the smallest. Thus all these bounds hold simultaneously. For the contiguous occupied channels here, integrate $g_i$ from the smallest reciprocal diameter upward, multiplying each by its interval width. At $\eta_0$ all cumulative integrals are nonnegative, including an exact zero in the penultimate interval, and the total is positive. The program checks signs with outward square-root bounds. Linearity between boundaries gives $E_B\min(X,t)\ge E_A\min(X,t)$ at every $t$. The uptake $1-6F(sX^2)/\pi^2$ is increasing and concave in $X$ by C28. Increasing concave piecewise linear functions are nonnegative combinations of these capped functions and a linear term, up to an additive constant. Uniform approximation on the bounded support gives the result. This proves the **exact equal-diffusivity threshold** for these masses and edges.

## 3. The shared part at unequal diffusivities

It suffices to treat $r\ge1$ by the first counterexample. Write $x_i=1/d_{\rm low}^2$ and $y_i=1/d_{\rm high}^2$ for each channel. Define $h_i(z)=a_i F(z)-b_i F(rz)$. The exact worst gap, multiplied by $\pi^2/6$, is

$$
\sum_i\left[(1-\eta)\min\{h_i(s x_i),h_i(s y_i)\}
+\eta\{a_i F(s x_i)-b_i F(rs y_i)\}\right].
$$

The independent part follows from monotonicity. For the shared part a difference of monotone responses can have an interior extremum. We show that an interior minimum cannot improve on the endpoints for $r\ge1$.

Let $H(z)=-F'(z)=\sum_{n\ge1} e^{-n^2z}$. We claim $\log H(z)$ is concave in $\log z$. This is the same kernel as $S$ in the [single-time fitting theorem](../path-spread/). For $z\ge1$ its second derivative in log coordinates equals $z^2\operatorname{Var}(n^2)-zE n^2$ with probabilities proportional to $e^{-n^2z}$. It is negative because

$$
z\operatorname{Var}(n^2)\le\sum_{n\ge2}(n^2-1)^2 e^{-(n^2-1)}<1\le E n^2 .
$$

Here we bound squared deviations about 1 and use $ze^{-mz}\le e^{-m}$ for $m\ge3$. The first term is below 0.5 and consecutive ratios are at most $(8/3)^2 e^{-5}<0.1$.

For $0<z\le1$ use Poisson summation with $u=\pi^2/z>9$. Then $H(z)=\sqrt{\pi}(1-\sqrt{z/\pi}+2H(u))/(2\sqrt z)$. The positive parenthesis has negative second derivative in log coordinates, bounded above by

$$
-\tfrac14\sqrt{\pi/u}+2u^2\sum_{n\ge1} n^4 e^{-n^2u}<0.
$$

Indeed the sum is at most $2e^{-u}$ by the geometric ratio $16e^{-3u}$, and $4u^{5/2}e^{-u}\le4\cdot9^{5/2}e^{-9}<\sqrt\pi/4$. Taking its logarithm preserves concavity and the remaining log prefactor is affine.

Hence $H(rz)/H(z)$ is nonincreasing for $r\ge1$. The derivative of $h_i$ has the sign of $b_i r H(rz)/H(z)-a_i$, proving the endpoint formula. For $r<1$ this argument reverses. With equal weights and $r=1/2$, the value at $z=1$ is below both values at 0.1 and 4. Endpoint minimization would fail in that case.

## 4. Certified ratios

Each interval below brackets the smallest ratio preserving the ordering for every positive duration. The lower endpoint has a strictly negative witness. The upper endpoint passes a continuous-time proof. The displayed lengths are rounded from the exact $s$ values in the [CSV](../../projects/charging/results/diffusivity_bins.csv).

| Maximum conditional TV | Lower ratio | Upper ratio | Witness $\ell$, µm | Worst gap at equal diffusivity and 1 µm |
|---:|---:|---:|---:|---:|
| 0 | 1 exact | 1 | — | +0.0090005 |
| $10001/67500$ | 1 exact | 1 | — | +0.0015335 |
| 0.15 | 1.0004611 | 1.0004612 | 19.726 | +0.0014409 |
| 0.20 | 1.0178684 | 1.0178685 | 14.548 | −0.0010790 |
| 0.25 | 1.0339605 | 1.0339606 | 13.550 | −0.0035988 |
| 0.50 | 1.0957899 | 1.0957900 | 11.109 | −0.0161981 |
| 0.75 | 1.1555085 | 1.1555086 | 1.114 | −0.0287974 |
| 1 | 1.2297891 | 1.2297892 | 1.080 | −0.0413968 |

A 15% mismatch passes at 1 µm under equal diffusivity but fails near 19.7 µm. The latter gap is about $-6.3\times10^{-16}$ there, far too small to interpret as a measurable effect. At full mismatch the equal-diffusivity gap near 1.08 µm is about −0.0416. An all-duration sign guarantee places great weight on tiny late differences. It should be accompanied by magnitudes over the time range of physical interest.

### How to verify the brackets

The exploratory search supplied candidate ratios and times only. We treat decimal labels and ratios as rationals. Squared geometric edges are rational too. The upper-ratio proof uses three regions.

1. **Early.** For $s\le1/32$, use $6x/\sqrt\pi-3x^2\le U(x)\le6x/\sqrt\pi$ for the C28 uptake $U(x)=1-6F(\pi^2 x^2)/\pi^2$. Let $C$ be the minimum of $\sqrt r E_B X-E_A X$ by the same endpoint rule for linear functions. Let $J=r\sum b_i x_i$. Then $\Delta\ge(12\ell/\sqrt\pi)(C-\sqrt\pi\ell J)$. Check $C>0$ and $12 C^2>s J^2$ using $\pi>3$.
2. **Late.** Set $k_0=1/d_*^2$. The final A channel alone contributes at least $a_N e^{-k_0s}$ to the A sum. For $s\ge S$ check $2\sum b_i e^{-(r y_i-k_0)S}<a_N$ using $\sum n^{-2}<2$. All occupied B rates exceed $k_0$. The program doubles $S$ until this test passes.
3. **Middle.** Multiply the comparison by $e^{k_0s}$ to preserve tiny values. For each endpoint rate $k$, every term $e^{-(kn^2-k_0)s}/n^2$ is convex. On an interval use the midpoint tangent of a finite A sum as a lower bound and the chord through upper B bounds as an upper bound. For every allowed endpoint choice their difference is affine. Taking the minimum over choices at both interval ends therefore suffices for the entire interval, even if the minimizing choices switch. Bisect unresolved intervals. Between 68 and 153 accepted intervals cover each comparison.

We reuse [C39](../diffusivity-order/)'s exponential enclosure and directed fixed-point arithmetic in units of $2^{-176}$. For shifted factors start with $e^{-(k-k_0)s}$ and multiply by successive odd powers of $e^{-ks}$. Stop when the upper factor is at most $2^{-84}$. The remaining series is at most that factor by comparison to $\sum_{n>N}1/n^2\le1/N$. Use both bounds on the derivative magnitude of the same finite sum for the two tangent endpoints. Lower-ratio witnesses reverse the comparison, taking upper A and lower B values. An independent direct floating-point series checks witness signs and agreement with C38 at 1 µm. Only the directed calculation certifies signs.

## Decision and reproduction

Keep the point-size result conditional on how diameter and diffusivity were measured. Real bin edges, unrounded tails, replicate distributions, diffusion paths and a meaningful uptake tolerance are needed before ranking practical materials. The exact threshold at equality depends on the terminal occupied channels. Hidden mass in reported zeros, as examined in C38, can change it. No comparison here tests facet-specific kinetics, porosity, electrolyte limitations or cell performance.

Download the linked workbook outside the repository. C38 checks SHA-256 **425f649f8aedf8b31b41b349989284c5884e36a7662838056ac4aa32be286f24**. Only the second command requires openpyxl, tested with 3.1.5. Add --write to regenerate the aggregate CSV.

~~~sh
python3 projects/charging/tests/test_diffusivity_bins.py
python3 projects/charging/scripts/diffusivity_bins.py --workbook /path/to/41467_2025_65068_MOESM5_ESM.xlsx
~~~
