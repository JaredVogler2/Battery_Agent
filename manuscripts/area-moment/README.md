# What does a surface-area measurement add to powder percentiles?

**Exploratory working paper · C36 · 27 December 2026**

[Volume percentiles, C35](../particle-quantiles/) · [Sphere model, C28](../particle-populations/) · [168 scenarios](../../projects/charging/results/area_moment.csv) · [Summary](../../projects/charging/results/area_moment_summary.csv) · [Calculation](../../projects/charging/scripts/area_moment.py) · [Tests](../../projects/charging/tests/test_area_moment.py)

## Finding

A known area-to-volume ratio raises the smallest compatible theoretical peak for spherical particles. **Without a lower diameter cutoff, it leaves the largest compatible peak unchanged.** An arbitrarily small volume fraction of fine particles can account for the additional area. A measured area can nevertheless be more informative than one more percentile. Which measurement narrows the range more depends on the diffusion length and the observed area.

We use the same seven NMC111 powder measurements as C35, treating each laboratory's reported diameters as exact volume percentiles in a separate scenario. **Every area value here is hypothetical.** At a Sauter diameter of 10 µm and diffusion length of 1 µm the area constraint narrows the range more than C35's best extra percentile in all seven rows. At 2 µm it does so in none. These comparisons concern a model of particle diffusion. They provide no measurements of charging performance.

## 1. Model and sharp bounds

For dense spheres of diameter $d$ with total external area $A$ and active volume $V$, define

$$
X=1/d,\qquad \mu=E_V X=\frac{A}{6V}=\frac1{D_{32}},\qquad
D_{32}=\frac{E_N d^3}{E_N d^2}.
$$

Subscripts $V,N$ denote volume and number weighting. The last equality assumes the indicated number moments exist. A gas adsorption area that includes internal pores need not supply this moment. Optical diameters can differ from electrochemical diffusion diameters. The source table does not explicitly state weighting.

Assume common material, uniform initial concentration, constant diffusivity $D$ and elapsed time $T$. Write $\ell=\sqrt{DT}$ in the diameter units. By [C28](../particle-populations/), the infimum of the highest surface concentration rise, normalized by final mean rise, under common surface concentration and no current ceiling is $P_*=1/B$, where

$$
B=E_V g(X),\qquad
g(x)=1-\frac6{\pi^2}\sum_{n\ge1}\frac{\exp[-4n^2\pi^2\ell^2x^2]}{n^2}.
$$

For positive $\ell$, $g$ is strictly increasing and strictly concave with $g(0)=0$ and $g(\infty)=1$. The same $1/B$ is a necessary lower bound for a more general sharing law. An upper bound on $P_*$ cannot bound actual peaks in such a law.

Let $d_j$ be the left volume quantile at $0<p_j<1$ for $j=1,\ldots,k$, with strictly increasing levels and nondecreasing diameters. Write $p_0=0,p_{k+1}=1$, $d_0=0,d_{k+1}=\infty$. On probability interval $(p_i,p_{i+1})$ the reciprocal of the diameter quantile lies in $[l_i,h_i]=[1/d_{i+1},1/d_i]$. These are probability bins, so an atom may cross a boundary. Set

$$
m_i=p_{i+1}-p_i,\quad M_0=\sum_i m_i l_i,\quad L=\sum_i m_i g(l_i).
$$

**Lower uptake.** A finite $\mu$ is feasible exactly when $\mu>M_0$. The infimum of $B$ is $L$, unattained since the last bin must have positive $X$. To see sharpness for $k\ge1$, start with $X=l_i$ in each bin except the last, where $X=\varepsilon>0$ is small. Move probability $\delta<m_0$ in the first bin from $l_0$ to

$$
l_0+\frac{\mu-M_0-m_k\varepsilon}{\delta}.
$$

This preserves the exact left quantiles and gives the required mean. Send $\delta,\varepsilon$ to zero. With no reported quantiles, use the same two-point argument starting with all mass at $\varepsilon$.

**Upper uptake.** Set $z_i(c)=\min(h_i,\max(l_i,c))$. The sum $\sum_i m_i z_i(c)$ increases continuously from $M_0$ to infinity for $c\ge0$. Choose the unique $c$ giving mean $\mu$. Then

$$
H(\mu)=\sup B=\sum_i m_i g(z_i(c)),\qquad
1/H(\mu)\ \le\ P_*\ \le\ 1/L .
$$

Indeed $z_i(c)$ maximizes $g(x)-g'(c)x$ on its interval. Integration cancels the linear term. Strict concavity forces the bin values to be constant for equality. This refines the area-only Jensen bound $B\le g(\mu)$.

**Atoms and attainment.** The clipped population obeys $F(d_j^-)\le p_j\le F(d_j)$, for volume CDF $F$. The exact left quantile also requires $F(y)<p_j$ for every $y<d_j$. Equality in the upper uptake bound therefore holds exactly when every preceding bin has $z_{j-1}=1/d_j$, equivalently $c\le1/d_k$ for $k\ge1$. Otherwise mix the clipped population with arbitrarily little of the preceding exact-quantile construction at the same mean. This restores strict inequalities while approaching $H(\mu)$. These statements concern population extrema. The time-dependent infimum for each population is a separate limit.

## 2. Comparison with one additional percentile

The ratio of largest to smallest compatible $P_*$ is $H(\mu)/L$ using limiting endpoints. It increases strictly from one to the original C35 ratio as $\mu$ grows. Let $R_*$ be the best worst-case ratio from one additional exact percentile in C35. Its optimal split gives that same ratio for every reported value. There is a unique crossover $D_*$ satisfying

$$
H(1/D_*)=L R_* .
$$

An exact $D_{32}>D_*$ gives a narrower range if feasible. Smaller diameters give a wider range. **Before observing area**, if arbitrarily high area is possible, measuring it has the same worst-case factor as the original three percentiles. C35's additional percentile improves that worst case.

| Diffusion length (µm) | Crossover across rows (µm) | Factor at assumed 10 µm | Rows narrower than extra percentile |
|---:|---:|---:|---:|
| 0.1 | 5.685–6.033 | 1.314–1.405 | 7/7 |
| 0.5 | 7.819–8.201 | 1.305–1.389 | 7/7 |
| 1 | 8.885–9.385 | 1.292–1.365 | 7/7 |
| 2 | 10.152–10.699 | 1.254–1.299 | 0/7 |
| 5 | 12.795–13.626 | 1.1226–1.1292 | 0/7 |

For row 4 at $\ell=1$ µm, $D_{32}$ must be below 13.9182 µm. The crossover is 9.2864 µm. At an assumed 10 µm, $L=0.405913$ and $H=0.548937$ versus the Jensen estimate 0.557028. The compatible peak infima range from 1.82170 to 2.46358, both open. The factor 1.35235 improves on 1.42656 from the extra percentile. At 9 µm the factor rises to 1.45684.

## 3. Measurement uncertainty and physical size limits

**Independent intervals.** Allow the $j$th diameter quantile to lie in $[a_j,b_j]$. Replace $l_i$ by $\max_{j>i}1/b_j$ and $h_i$ by $\min_{j\le i}1/a_j$, with empty extrema zero and infinity respectively. Require $l_{j-1}\le h_j$. The intervals can overlap. Clipping still gives an ordered population because both endpoint sequences are nonincreasing. The same proof applies. The clipped law has $F(b_j)\ge p_j$ and $F(y)\le p_j$ for $y<a_j$. Mixing with the lower construction using the effective right endpoints makes the latter strict. For $D_{32}\in[D_-,D_+]$ use $H(1/D_-)$ and the unchanged formula for $L$, provided $1/D_->M_0$.

For row 4 at 1 µm, widening the area measurement to $D_{32}\in[9.5,10.5]$ µm gives factor 1.40412. Allowing each printed percentile another ±0.005 µm gives 1.40467. These are deterministic sensitivity cases. Shared measurement error or inference from one histogram can make the independent intervals conservative.

**Known support with exact percentiles.** Replace $d_0,d_{k+1}$ by the known minimum and maximum allowed diameters. The upper formula is unchanged. The feasible mean lies between $M_0$ and $\sum m_i h_i$. The lower endpoint requires a finite upper diameter. A finite upper mean endpoint requires all reported percentiles to equal the minimum diameter for attainment. Interior means are feasible by mixing low and high endpoint populations with small masses retained at the measured right endpoints.

With a positive minimum diameter, the lower uptake can now increase. Start at $L$ and allocate excess mean $\mu-M_0$ to successive bins from smallest to largest diameter, each taking up to $m_i(h_i-l_i)$. Add each allocation times $[g(h_i)-g(l_i)]/(h_i-l_i)$, skipping zero-width bins. The chord lies below $g$ and these slopes are ordered from smallest to largest by concavity. Thus no other allocation can reduce the result. Splitting each bin between endpoints realizes its chord. When an exact left quantile fails, mixing as above recovers sharpness. If the maximum diameter is unbounded, replace any zero inverse diameter by a small positive value and offset its mean increase using a bin with positive allocation before mixing. With no positive diameter minimum the vanishing-mass construction still works.

## 4. Verification and decision

From the repository root, using Python 3.11+ and the standard library, run

~~~sh
python3 -B projects/charging/scripts/area_moment.py
python3 -B projects/charging/tests/test_area_moment.py
~~~

Append **--write** to the first command to regenerate both CSV files. The grid combines seven rows, eight diffusion lengths and assumed Sauter diameters of 8, 10 and 12 µm. The code reuses C35's uptake series and source hash. Tests enumerate eight equal volume portions on a finite reciprocal-diameter grid at three moments where both relaxed extrema are on the grid. They use a separate direct diffusion series and check limiting atoms, repeated percentiles, interval uncertainty, incompatible inputs and crossover residuals. Numbers use floating point without directed rounding. Small differences can disappear at reported precision.

**Decision.** Seek a volume histogram, explicit lower detection limit and an area measurement traceable to the same external particle geometry. The conditional comparison assumes exact measurements with comparable acquisition cost. Neither this powder dataset nor these calculations establish an effective diffusion length for a working cell.

**Source.** The [C35 extract](../../projects/charging/data/bam_s014_table7.csv) adapts Table 7 in Sebastian Recknagel, Silke Richter, Marion Hoppe, Angela Meckelburg, Carsten Prinz, Janina Roik and Carlos Abad, [Powering precision](https://doi.org/10.1007/s00216-025-05766-7), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). C35 renamed headings and omitted summary rows. This study adds hypothetical area and diffusion-length scenarios. The powder sizes were reported for information, outside the certified composition values.
