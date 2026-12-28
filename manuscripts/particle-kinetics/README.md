# Can one effective particle length explain both charge transfer and sodium transport?

**C63–64 · 28 December 2026 · Exploratory analysis of 16 individual Prussian blue particles**

[Plan and follow-ups](PLAN.md) · [Analysis](../../projects/charging/scripts/particle_kinetics.py) · [Tests](../../projects/charging/tests/test_particle_kinetics.py) · [Joint bounds](../../projects/charging/results/particle_kinetics_joint.csv)

## Finding

Even if each particle is given its own freely fitted length, **no common choice of the tested geometry and transport laws reproduces the 16 reported impedance fits within a factor of three on every component**. The minimum tolerance is approximately 3.15521 over the broad power-law family below. The strongest conflict is already present in the two fitted diffusion-element parameters. Allowing arbitrary particle-specific charge-transfer kinetics alone cannot resolve it.

The conclusion is sensitive to uncertain observations. After removing the most favorable two particles, a factor of 1.81463 suffices for the broad family. Only one of 120 such deletions allows a twofold fit. A conventional self-similar geometry with diffusion length proportional to particle length still needs a factor above three after **every** double deletion. These are discrepancies required of fitted circuit components. They are neither measurement precision estimates nor intrinsic kinetic rate ratios.

## Independent data and measurement scope

Brian Roehrich and Lior Sepunaru, [*Impedimetric Measurement of Exchange Currents and Ionic Diffusion Coefficients in Individual Pseudocapacitive Nanoparticles*](https://doi.org/10.1021/acsmeasuresciau.4c00017), *ACS Measurement Science Au* 4, 467–474 (2024). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11342456/) · [Supporting information](https://pmc-oa-opendata.s3.amazonaws.com/PMC11342456.1/tg4c00017_si_001.pdf), Figure S4 and Table S1, pp. 6–7. The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This analysis extracts fitted parameters, transforms units and computes new aggregate checks. The original authors did not endorse it.

The authors studied individual Prussian blue particles on glassy carbon with an aqueous NaCl electrolyte using scanning electrochemical cell microscopy and impedance spectroscopy. Their original result was substantial dispersion in estimated exchange current density and sodium diffusivity, with little association with particle size. They also report unstable contacts and exclusions, discuss possible series contact resistance and note two imprecise diffusivity points. We test how much discrepancy remains even if the true active length differs from the measured size. This independent system tests a geometric explanation motivated by [C56–57](../facet-kinetics/). It cannot resolve lithium nickel manganese cobalt oxide facet kinetics. See also [Günther et al. (2026)](https://doi.org/10.1149/1945-7111/ae6e9a) on secondary particle size and transport in NMC622.

We used all 16 Table S1 records. Only published parameter estimates are analyzed. There is no refit of the complex spectra, independent replicate batch, fit covariance matrix in the table or separate measurement of electrically active footprint. A summary of the original work and the table were known when the [plan](PLAN.md) was written. The continuum test and contact stresses are follow-ups.

Related evidence helps distinguish the relevant length scales. [Niu et al. (2022)](https://doi.org/10.1038/s41467-022-30058-4) studied optical impedance of Prussian blue particles and reported a surface charging depth of roughly two unit cells across sizes. A charging layer and the diffusion length in a circuit model need not coincide. [Min et al. (2023)](https://doi.org/10.1039/D3EE00953J) address size-independent times in polycrystalline particles and [Wei et al. (2020)](https://doi.org/10.1021/jacs.0c06171) examine heterogeneous electrical contacts. These comparisons motivate the alternative models. None supplies an error budget for the present table.

### Reading the fits

Let $u,v$ be the two SEM side estimates, $A=uv$, $R_{ct}$ charge-transfer resistance, $C_d$ intercalation capacitance and $R_d$ diffusion resistance. Both resistances use GΩ and capacitance uses pF. The paper uses

$$
j_0=\frac{RT/F}{A R_{ct}}, \qquad \tau=R_d C_d,\qquad D=\frac{\ell^2}{3\tau}.
$$

Use SI units in the equations. The study probes the Prussian white to Prussian blue transition with a 50 mV peak-to-peak multisine at 18 frequencies spanning 1 Hz to 1 kHz. The numerical product of the two diffusion-element columns gives milliseconds. The source uses $\ell=20$ nm throughout. Hence $D$ is derived, as is $j_0$. We do not count either as new evidence. Multiplying side lengths for area is distinct from the arithmetic mean side length used on the paper's figure axes.

[Extraction audit](../../projects/charging/results/particle_kinetics_audit.csv). We read the embedded table image by matching identical rasterized digits, checking all seven selected columns visually and pinning a checksum of the recognized text. Half a displayed unit in each resistance, capacitance and derived column permits all 16 diffusion estimates. With printed side lengths, the common thermal voltage compatible with the reported currents and rounded resistances spans 25.675–25.707 mV, consistent with 25.693 mV. That check cannot validate the physical contact area.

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

[Scores](../../projects/charging/results/particle_kinetics_heldout.csv) · [Deletion stresses](../../projects/charging/results/particle_kinetics_deletions.csv). If $C_d$ tracks accessible volume, $C_d^{2/3}$ could track area or squared length. It has the lowest mean absolute log error for both targets, although footprint has the lower worst error for time. Repeating the group holdout after each double deletion, the capacitance proxy beats footprint on average error in 106 of 120 comparisons for conductance and 118 for time. The deletion subsets overlap and provide no independent significance test.

This is a comparison conditional on other fitted quantities for the withheld particle. Capacitance and transfer resistance came from the same spectrum, and the time target explicitly multiplies by capacitance. The time comparison in particular can benefit from shared fit errors. It cannot support using a known electrode size to forecast transport performance. We therefore test the three underlying fitted components directly.

## C64 · A joint test allowing unknown effective sizes

Let $L_i>0$ be an arbitrary effective size. Each fitted column $X_{ij}$ has one common scale $a_j>0$ and one power $p_j$ in the model $a_j L_i^{p_j}$. Assume conductance proportional to area. If capacitance tracks volume and the diffusion path scales as length at common diffusivity, then $R_d=\tau/C_d$ scales inversely with length. We also test constant diffusion depth with volume capacitance, and a fixed-thickness active layer with area capacitance and constant diffusion time.

| Law | Powers for $R_{ct}, C_d, R_d$ | Free length | Best after one deletion | Best after two | Length fixed to $\sqrt{uv}$ |
|---|---|---:|---:|---:|---:|
| Self-similar | −2, 3, −1 | 7.198 | 4.807 | 3.030 | 18.032 |
| Fixed diffusion depth | −2, 3, −3 | 3.155 | 2.877 | 1.874 | 29.644 |
| Area only | −2, 2, −2 | 3.155 | 2.877 | 1.906 | 19.803 |

Values are the least factor $K\ge1$ allowing each model prediction to fall between the printed lower endpoint divided by $K$ and the upper endpoint times $K$. Before that expansion allow independent rounding of ±0.005 GΩ for $R_{ct}$, ±0.005 pF for $C_d$ and ±0.0005 GΩ for $R_d$. This is generous about possible error correlations but ignores fit uncertainty beyond the stated tolerance. The [joint table](../../projects/charging/results/particle_kinetics_joint.csv) also reports point estimates and a ±10% SEM length sensitivity. For the self-similar law, the [two-column tests](../../projects/charging/results/particle_kinetics_pairs.csv) require factors 1.874 for $R_{ct},C_d$, 5.156 for $R_{ct},R_d$ and 7.198 for $C_d,R_d$.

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

[Continuum results](../../projects/charging/results/particle_kinetics_family.csv). For each deletion count the minimum lower bound across subsets matches an explicit joint fit to numerical tolerance. An attaining example uses $q\approx2.74596$, $\theta=1$. Other exponents may tie. This is a witness selected on the same data and has no interpretation as an estimated dimension.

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

[Contact and path sensitivities](../../projects/charging/results/particle_kinetics_contact.csv). At printed dimensions and with resistance rounding, $S=17.79$. With equal intrinsic density and full contact area, the series share must reach at least 94.38% somewhere. With no series term, at least one contact must use 5.62% or less of its footprint. If coverage is at least half and series resistance contributes at most half everywhere, the density ratio must reach 4.45. Combining ±10% length uncertainty and favorable removal of two particles leaves no required density variation under that same stress. None of these nuisance bounds was measured.

If instead diffusivity is common, the relative path length $\ell_i/\sqrt{A_i}$ must vary as $\sqrt{R_{d,i}C_{d,i}/A_i}$. Its minimum spread is 8.25-fold, or 4.17-fold allowing ±10% SEM length and the most favorable two removals. The deletion sets for different questions may differ. Neither contact nor path variation is identified from the circuit fit alone.

## Decision and replay

Keep the joint inconsistency as a quantitative challenge to single-length models. A direct test needs repeated spectra with parameter covariance, separately measured three-dimensional active volume, contact coverage and an independent charge or diffusion measurement on the same particles. Validate the capacitance proxy on a new batch before using it to compare materials. No cell-level performance, safety or charging-speed improvement follows.

Run from the repository root. Offline tests use the Python 3.10+ standard library. The calculation adds PyMuPDF (tested with 1.26.6) and verifies the [pinned supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC11342456.1/tg4c00017_si_001.pdf) with SHA-256 `0a4910fd1f9f72b1bdf534a3224726541e8acec72b5b9e9290a543de92e02455`. It checks all seven aggregate CSVs. Add `--write` to regenerate them. The optional last command independently solves nine full-data regressions and the favorable deletion witness with NumPy and SciPy linear programming. The tolerance proof is analytic. The numerical implementation uses floating point and checks primal agreement in log units to $10^{-11}$.

~~~sh
python3 -B projects/charging/tests/test_particle_kinetics.py
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC11342456.1/tg4c00017_si_001.pdf -o /tmp/pbsi.pdf
python3 -B projects/charging/scripts/particle_kinetics.py --supplement /tmp/pbsi.pdf
PB_TABLE_S1=/tmp/pbsi.pdf python3 -B projects/charging/tests/test_particle_kinetics.py
~~~
