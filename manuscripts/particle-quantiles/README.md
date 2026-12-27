# How much can three powder percentiles tell us about a battery particle’s surface concentration?

**Exploratory working paper · C35 · 27 December 2026**

[Table 7 extract](../../projects/charging/data/bam_s014_table7.csv) · [56 cases](../../projects/charging/results/quantiles.csv) · [Across-lab comparisons](../../projects/charging/results/quantiles_summary.csv) · [Calculation](../../projects/charging/scripts/quantiles.py) · [Tests](../../projects/charging/tests/test_quantiles.py)

## Abstract

Seven laboratories measured the same NMC111 cathode powder. Suppose their three reported percentiles describe **volume fractions** of equivalent spheres. At a diffusion length of 1 µm, replacing the powder by each lab’s median diameter gives a 4.15% spread across labs in the theoretical minimum peak surface rise. Yet **even within one laboratory’s numbers**, the largest compatible minimum is 57–59% above the smallest. An exact additional percentile near the 26th minimizes this remaining multiplicative uncertainty at 1 µm. The best percentile moves near the 95th at 5 µm. If the original percentiles instead count particles, the upper limit on the minimum peak disappears. These are conditional bounds in a solid diffusion model. No cycling or diffusivity data were fitted.

## 1. Evidence and assumptions

[Recknagel et al. (2025), Table 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC12003504/#Tab7) report laser diffraction measurements on BAM-S014 lithium nickel manganese cobalt oxide, NMC111. Seven laboratories dispersed 0.4–1 g aliquots with ultrasound and used ISO 13320 laser diffraction with the Fraunhofer approximation. This is a powder measurement with no image boundary filter. The authors report particle sizes for information only because homogeneity data for these parameters were unavailable. Certification concerns elemental composition.

We preserve each reported line and treat the printed percentiles as exact in a separate scenario. The seven lines refer to one material. Pooling them as seven particle observations would change the scientific question. The published mean diameters in µm are 6.18, 11.24 and 19.06. Recalculation from printed rows gives 6.182857, **11.245714** and 19.055714. The middle value rounds to 11.25. Independent rounding could explain the difference. All sample standard deviations recover 0.24, 0.21 and 0.56 µm to the displayed precision.

The table does not explicitly specify weighting. Sections 2–3 condition on volume weighting and section 4 on number weighting. We interpret sizes as diameters, assume dense spheres of the same material with uniform initial concentration and constant diffusivity $D$, and hold total active volume, delivered charge and duration $T$ fixed. Area may vary. No minimum diameter, maximum diameter, unimodality, lognormal shape or finite particle count is imposed. The diameter of an optical scatterer need not equal twice the electrochemical diffusion radius, especially in cracked or porous secondary particles.

[Kirk et al.](https://doi.org/10.1137/20M1344305) examine representative radii and corrections for narrow distributions. [Castro and Ocon](https://doi.org/10.1149/1945-7111/ad9d80) assess averaging for capacity and energy density. Here the target is the largest local surface concentration rise over particles and time, normalized by final volume-average rise. We use the [C28 sphere result](../particle-populations/) under a common surface concentration. In the [PyBaMM many-particle model](https://github.com/pybamm-team/PyBaMM/blob/60648aa888a9129f1931e1450850f5212f5aefc7/docs/source/examples/notebooks/models/MPM.ipynb) common electrode potential permits size-dependent currents and surface concentrations. In that setting our equilibrium floor still bounds the peak from below. Its upper endpoint does **not** cap actual peaks.

## 2. Sharp bounds with volume percentiles

Let $\ell=\sqrt{DT}$, measured in µm, and define the mean uptake after a unit surface step by

$$
f(d)=U(2\ell/d),\qquad
U(x)=1-\frac6{\pi^2}\sum_{n=1}^{\infty}\frac{\exp(-n^2\pi^2x^2)}{n^2}.
$$

For $d>0$ this is strictly decreasing from $f(0)=1$ to $f(\infty)=0$, using limits. The normalized peak infimum under common surface concentration is $P_*=1/B$ with $B=E_V f(d)$. The positive sphere kernel gives this inequality for any sharing rule. Short surface ramps approaching the step show sharpness for finite populations in the common-concentration model without a fixed rate or loss budget.

Write $d_i=(0,d_{10},d_{50},d_{90},\infty)_i$ for $i=0,\dots,4$, and $m=(0.1,0.4,0.4,0.1)$. Integrate $f$ of the generalized inverse CDF over each probability interval. Its endpoint values immediately give

$$
L=\sum_{i=0}^3 m_i f(d_{i+1})\le B\le
H=\sum_{i=0}^3 m_i f(d_i),\qquad
1/H\le P_*\le 1/L.
$$

This argument permits atoms at the measured cutoffs. For the lower uptake place each mass at its right endpoint, replacing infinity by a large diameter. For the upper uptake move each mass to its left endpoint, replacing zero by a small positive diameter and retaining an arbitrarily small positive part at each measured right endpoint to preserve the exact left quantiles. The last mass can lie at $d_{90}$. These limiting constructions establish sharpness in a continuum population model. Arbitrarily large diameters are idealizations, especially for a finite electrode.

The uptake width simplifies to $H-L=0.1+0.3[f(d_{10})-f(d_{90})]$. It tends to 0.1 at both extremes of diffusion length. This is a worst-case limit over allowed distributions. For any fixed powder of finite positive diameters the uptake tends to one as $\ell$ grows.

### A sign test for median bias

Let $P_{50}=1/f(d_{50})$. Write $\delta_i=1-f(d_i)$ using percentile subscripts. Then

$$
f(d_{50})-H=0.4\delta_{10}-0.6\delta_{50}+0.1\delta_{90}.
$$

Termwise comparison gives $\delta_{90}/\delta_{50}\ge\exp[4\pi^2\ell^2(d_{50}^{-2}-d_{90}^{-2})]$. Thus $P_{50}<1/H$ whenever

$$
\ell\ge \frac{1}{2\pi}\sqrt{\frac{\log 6}{d_{50}^{-2}-d_{90}^{-2}}}.
$$

The largest sufficient threshold among the seven lines is 3.015858 µm. Above 3.016 µm the median shortcut therefore **underestimates every compatible equilibrium floor** for each line. At exactly 3 µm six lines give this sign and line 7 still allows both signs. This small difference is sensitive to rounding.

## 3. Which extra percentile most reduces uncertainty?

Use the ratio of largest to smallest compatible floor, $H/L$. In bin $i$ write $w=m_i[f(d_i)-f(d_{i+1})]$. Query the percentile a fraction $s$ of the way across that bin in probability. If the returned uptake is a fraction $t$ from the lower to the upper uptake endpoint, the new ratio is

$$
R(t)=\frac{H-(1-s)(1-t)w}{L+stw}.
$$

This fractional linear function takes its worst value at one endpoint. At $t=0$ it increases with $s$ and at $t=1$ it decreases. Equating the endpoints makes the ratio independent of the measured diameter. For $w>0$ the minimum worst-case ratio and split are

$$
R_*=\frac{H-L-w+\sqrt{(H-L-w)^2+4LH}}{2L},
\qquad s_*=\frac{1}{1+R_*}.
$$

Choose the bin with **largest** $w$ because $R_*$ decreases with $w$. This rule assumes one exact percentile with equal acquisition cost everywhere. Releasing existing size histograms could resolve more uncertainty. A poorly resolved tail or measurement error can change the preferred measurement.

| $\ell$ (µm) | Factor across seven median proxies | Floor factor within a line | Best extra percentile | Remaining factor |
|---:|---:|---:|---:|---:|
| 0.1 | 1.0505 | 3.428–3.552 | 3.09–3.11 | 2.219–2.240 |
| 0.5 | 1.0468 | 1.830–1.849 | 25.14–25.32 | 1.610–1.642 |
| 1 | 1.0415 | 1.570–1.585 | 26.47–26.60 | 1.410–1.429 |
| 2 | 1.0273 | 1.322–1.347 | 67.68–67.82 | 1.245–1.262 |
| 5 | 1.0002 | 1.123–1.129 | 94.82–94.84 | 1.066–1.073 |

Ranges show the smallest and largest line-specific results. The first factor uses $\max P_{50}/\min P_{50}$ across labs. The others compare distributions within each line. For example, at 1 µm line 4 gives $P_{50}=1.987$ and compatible floors from 1.556 to 2.464. The physical length grid spans illustrative regimes and is independent of any assumed charging time.

## 4. If the percentiles count particles

For number weighting and finite third moment, $B=E_N[d^3f(d)]/E_N[d^3]$. Letting the top 10% grow arbitrarily large drives $B$ toward zero, so **no finite upper bound on the floor survives**. The lower floor remains informative.

For trial $0<b<1$, maximize $h_b(d)=d^3(f(d)-b)$ separately on each diameter interval. Its derivative is $3d^2[J(2\ell/d)-b]$ where $J(x)=U(x)-xU'(x)/3$. By [strict concavity of $U$](../particle-populations/), $J'=(2U'-xU'')/3>0$ and $J$ increases from zero to one. All bins therefore use a single preferred diameter $c$ satisfying $J(2\ell/c)=b$, clipped to their respective endpoints. These choices preserve ordering, with arbitrarily small right-endpoint masses if needed to retain the quantiles.

The mass-weighted sum of the four maxima is strictly decreasing in $b$ since the top bin always contributes positive volume. Its unique zero gives the supremum of $B$ by clearing the positive denominator. We bisect in $c$ between zero and $d_{90}$. The sum is negative near zero and positive at $d_{90}$ because every selected diameter there has $f(d)\ge f(d_{90})>J(2\ell/d_{90})$. For line 4 at 1 µm the number-weighted floor infimum is 2.257.

A separate check applies at every length. For $z=d_{90}/d_{50}$,

$$
E_N[d^2(d-d_{50})]/d_{50}^3\ge0.1z^2(z-1)-0.5(4/27)>0
$$

in every row, since the minimum of $y^2(y-1)$ is $-4/27$ on $y\ge0$. Thus $E_N d^3/E_N d^2>d_{50}$. Jensen’s inequality for $U$ gives $B\le U(2\ell E_N d^2/E_N d^3)<f(d_{50})$ under number weighting.

## 5. Reproduction, checks and decision

Run from the repository root with Python 3.11+ and the standard library.

~~~sh
python -B projects/charging/scripts/quantiles.py
python -B projects/charging/tests/test_quantiles.py
~~~

For source verification download the [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12003504/fullTextXML) outside the checkout and append `--xml /path/to/12003504.xml` to the first command. Add `--write` to regenerate results, and also the extract when XML is supplied. The reviewed XML SHA-256 was `765666529f35f5dfb3fa25afdf1af446e6dcbf567ac79f08bbc27e0f1eec868f`. The script checks the extracted CSV hash to permit XML formatting changes.

For $x<0.15$ the code integrates the [Poisson form](../sphere-limits/) using $U=6x/\sqrt\pi-3x^2$ up to a remainder bounded by $12x\exp(-1/x^2)/[\sqrt\pi(1-\exp(-3/x^2))]$. Otherwise 16 modes suffice, with saturation rounded to one for $x>3$. Tests compare a 4,000-mode series, endpoint populations, the number optimum against independent grids, and competing percentile splits. CSV figures use 12 significant digits. Values printed as one can include unresolved exponential tails. The numerical values are approximations to analytic bounds, without directed rounding.

**Decision.** Retain these bounds for screening the information in powder measurements. Seek a volume histogram, explicit weighting, upper-size cutoff and independent evidence for effective diffusion length before applying them to a cell. No battery performance or safety claim follows.

**Attribution.** The linked CSV adapts Table 7 from Sebastian Recknagel, Silke Richter, Marion Hoppe, Angela Meckelburg, Carsten Prinz, Janina Roik and Carlos Abad, [Powering precision](https://doi.org/10.1007/s00216-025-05766-7), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We renamed headers, preserved µm values and original line order, and omitted the two summary rows.
