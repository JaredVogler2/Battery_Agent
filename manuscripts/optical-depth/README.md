# How much of a Prussian blue charging depth is identified by optical intensity?

**C67–68 · 28 December 2026 · Exploratory reanalysis.** [Analysis plan](PLAN.md)

An intensity-dependent shell model captures a trend across 29 published fractions. Under a cubic size calibration, withholding one particle at a time gives a mean absolute error of **0.83 percentage points** for a fitted common depth versus **1.60** for a constant fraction. Yet the same prediction errors can correspond to different depths. With no absolute calibration, even the most favorable ordering of sizes by recorded intensity requires **1.345 percentage points** of uniform fraction allowance to admit one common depth. If the fractions are exact, the largest apparent depth must instead be at least **1.505 times** the smallest in a six-face cube model. These are conditional consistency limits. The records do not identify a unique physical thickness.

## What was measured

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* **13**, 2316 (2022), [open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9051208/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes here comprise new geometric calculations, model comparisons and sensitivity bounds. Only aggregate results are included.

The study examined selected Prussian blue nanoparticles on indium tin oxide in 0.5 M potassium nitrate. The authors interpreted the decline in the fitted surface contribution with increasing size as consistent with about two unit cells. We take the reported fractions as inputs. We make no independent assessment of their underlying spectral fits. The sodium system and fitted circuit quantities in [C63–64](../particle-kinetics/) are distinct.

[Source audit](../../projects/charging/results/optical_depth_audit.csv)

* Figure3g and Figure3h, B2:C30, contain **29** distinct, exactly aligned scattering intensities $I$ despite the article and caption referring to 30 particles. The available values of $f=Q_s/Q_t$ are fractions spanning 4.85–14.36%. We analyze all available rows and cannot resolve the count discrepancy.
* Supplementary Figure20, B2:C13 and F2:G13, pairs 12 identical intensities across the two panels. Supplement §13 defines $r=\sqrt{S/\pi}$ nm from projected SEM area $S$. The equal-area square edge is $d=\sqrt{\pi}r$. The workbook supplies $r$ in panel g and a column labeled $r^3$ in nm³ in h. We follow the workbook and caption lettering for h, the lower right plot in Supplementary Figure 20. Taking cube roots agrees within $10^{-5}$ nm in eight rows. In Excel rows 5, 11, 12 and 13 it gives **6, 8, 7 and 4 nm more**, respectively, to the nearest nm. The largest cubic discrepancy is 22.91%. We keep both versions without choosing which entry is correct.
* Eleven calibration intensities match Figure 3 values within 0.05 intensity units (IU), with unique matches in both directions. This tolerance reflects apparent reporting precision. Matching brightness does not establish particle identity. With that tolerance 22 of 29 intensities lie inside the full calibration range.
* Optical $Q_t$ is also in IU. Its ratio to $I$ ranges from 0.0181 to 0.0640. Leave-one-out errors for predicting $Q_t$ average 15.28 IU by least squares through zero, 13.71 with intercept and 21.92 for the training mean. Scattering helps predict the total signal, but exact proportionality fails. The optical ratio shares the fitted denominator. These are neither independent charge measurements nor electrical capacities in coulombs.

## C67 · Scale and geometry

[Calibration, dispersion and prediction errors](../../projects/charging/results/optical_depth_parametric.csv)

Fit $I=k r^3+b$ by least squares, primarily with $b=0$, then invert. On 20g this gives inferred square edges of **78–238 nm**. This projected-area construction does not reproduce the paper's quoted 100–360 nm size span. Actual height and longest side need not equal $d$. Withholding each calibrator in turn, the mean and maximum absolute relative radius errors are 5.74% and 27.29% on g, 8.03% and 24.89% on h. An affine fit on h has intercept 111.41 IU and no positive inverse for the dimmest particle. We report the failure and omit that fit's downstream scores.

Assume homogeneous charge per volume, complete participation of a layer of thickness $t$, and a cube of edge $d$. Write $z=t/d$ and $x_+=\max(0,x)$. The six-face volume fraction is $F(z)=1-(1-2z)_+^3$. Compare the thin approximation $\min(1,6z)$ and a blocked substrate face giving $1-(1-2z)_+^2(1-z)_+$. One unit cell is 1.02 nm. For each held-out intensity, remove its possible calibration match too. Compare a fixed cell count with the median of depths inferred on the other 28 and with the median of their fractions. The data already informed the published two-cell hypothesis. This is internal prediction error, without independent validation.

| Origin fit and geometry | Median [range] in cells on all rows | MAE 1 cell | 2 cells | 3 cells | Median depth |
|---|---:|---:|---:|---:|---:|
| g, six | 2.370 [1.785–3.175] | 4.40 | 1.28 | 1.95 | 0.829 |
| h, six | 2.448 [1.844–3.279] | 4.50 | 1.44 | 1.69 | 0.829 |
| g, thin | 2.305 [1.756–3.055] | 4.36 | 1.20 | 2.27 | 0.868 |
| g, five | 2.841 [2.141–3.804] | 4.94 | 2.26 | 0.93 | 0.828 |

Errors are percentage points (pp). The primary fitted depths have interquartile range 2.180–2.609 cells, with 19 of 29 between 1.5 and 2.5 cells. Restricting scores to the 20 targets inside their own training calibration span gives MAE 0.821 pp for median depth, 1.531 for exactly two cells and 1.396 for constant fraction.

The origin fit rescales every $d$ and every inferred $t$ by the same $k^{-1/3}$, so the median-depth predictions agree **algebraically** across g and h. Blocking one face nearly preserves prediction error while changing which integer depth scores best. As another exact counterexample, set a common depth to the largest primary apparent depth and let only a fraction $p_i$ of that shell contribute to $Q_s$, retaining the same total inventory. Taking $p_i=f_i/F(t/d_i)$ fits all rows with $0.570$ to $1$ participation after rounding. This is an alternative explanation with one free parameter per particle.

Geometry matters even for the 215 by 215 by 200 nm example in Supplement §9. At 7.2%, its printed thin-layer area $4(215)^2+2(215)(200)$ gives 2.409 cells. The cuboid surface area $2(215)^2+4(215)(200)$ gives 2.468. Removing edge and corner overlap by solving $1-\prod_j(1-2t/d_j)=0.072$ gives 2.529. Roughness and access remain unmeasured.

## C68 · Sharp error budgets without a power law

[Monotone calibration results](../../projects/charging/results/optical_depth_nonparametric.csv)

Let $d(I)>0$ be any nondecreasing function. A common positive $t$ requires nonincreasing $f$. For independent errors of magnitude at most $e$ on fractions, the sharp order-only tolerance is

$$
e_0=\tfrac12\max_{I_i\le I_j}(f_j-f_i)_+.
$$

Both orders apply at ties. A largest reversal of 2.69 pp implies $e_0=1.345$ pp, still at least 1.2175 pp after the most favorable single deletion. A common fraction needs 4.755 pp. Without size anchors any feasible depth can be rescaled arbitrarily.

For calibration edges $[a_j,b_j]$ at intensities $X_j$, allow independent changes to $[(1-s)a_j,(1+s)b_j]$. Use point values from g or h or the entire interval between them. The calibration alone requires

$$
s\ge \max_{X_j\le X_k}\frac{(a_j-b_k)_+}{a_j+b_k}.
$$

This costs **3.421%** for g and **6.277%** for h. Define $L_i$ as the largest adjusted lower edge at or below $I_i$, default zero, and $U_i$ as the smallest adjusted upper edge at or above $I_i$, default infinity. Put $Z(f)=[1-(1-f)^{1/3}]/2$. For the tested budgets $f_i+e<1$. Given calibration feasibility and $e\ge e_0$, the exact depth interval in nm is

$$
A(e)=\max_i L_i Z((f_i-e)_+)\ \le t\le\
B(e)=\min_i U_i Z(f_i+e).
$$

**Proof.** Each fraction restricts its edge to $[t/Z(f_i+e),t/Z((f_i-e)_+)]$, with division by zero giving infinity. Every lower edge must be at most every later or tied upper edge. Calibration pairs give the radius test, fraction pairs give $e_0$ and mixed pairs give $A,B$. Conversely the largest lower bound up through each intensity constructs an ordered solution. The interval expands with $e$, so bisection finds the minimum error. For fixed $t$, take the largest of $e_0$, $f_i-F(t/L_i)$ and $F(t/U_i)-f_i$ over rows, with fraction one at zero edge.

| Calibration and radius allowance | Best common error, pp | Exactly 2, pp | Exactly 3, pp | Feasible cells at 2 pp |
|---|---:|---:|---:|---:|
| g ±5% | 1.722 | 3.911 | 3.054 | 2.473–2.653 |
| g ±10% | 1.345 | 3.460 | 2.531 | 2.343–2.779 |
| h ±10% | 1.505 | 4.030 | 2.524 | 2.510–2.812 |
| Interval ±10% | 1.345 | 3.460 | 2.524 | 2.343–2.812 |

Here we treat matched intensities as tied. Keeping the two workbook intensity columns separate changes the first minimum to 1.537 pp. Under g ±5%, even the most favorable single fraction deletion with anchors retained leaves 1.622 pp. These are stress tests. No statistical confidence is attached to either allowance. A lower worst-case error for exactly three cells here can coexist with a lower mean error for two in C67 because both the calibration class and the loss function change.

### Two additional sensitivity tests after scoring

Allow particle depths in $[t,Kt]$. Replace only the upper edge in each fraction box by $Kt/Z((f_i-e)_+)$. The same ordered comparisons give the sharp minimum

$$
K_{\min}=\max\left(1,\frac{A(e)}{B(e)},
\max_{I_i\le I_j}\frac{Z((f_j-e)_+)}{Z(f_i+e)}\right).
$$

Indeed $A(e)/K\le t\le B(e)$ suffices with the pair inequalities, and each selected edge admits a depth by continuity. With exact fractions this requires 1.505-fold spread from order alone or 1.595-fold under g ±5%. With 1 pp allowance the latter falls to 1.206. Such apparent variation could reflect geometry or participation.

[Intensity uncertainty](../../projects/charging/results/optical_depth_intensity.csv) can weaken even the order-only claim. Without anchors let intensities vary independently over $[l_i,u_i]=I_i[1-v,1+v]$. Retain only pairs $u_i\le l_j$ in the reversal formula, always including zero. This is sharp. A continuous nonincreasing fraction curve must reach at least $f_j-e$ at $l_j$ and at most $f_i+e$ at $u_i$. The pair inequalities suffice by taking suffix maxima of the lower constraints at all endpoints, clipping within the observed fraction range, then interpolating. Each rectangle intersects that curve. Inverting it via $Z$ gives ordered sizes. The threshold stays 1.345 pp through ±5% intensity error and drops to 0.645 pp at ±10%. To fit exact fractions the infimum intensity allowance is 30.987%, falling to 5.386% at 1 pp. A conflicting pair whose endpoints merely touch still imposes the order.

## Decision and replay

Retain the size trend as a useful empirical predictor. Resolving physical depth requires paired three-dimensional geometry, accessible face area, independent charge information and repeat uncertainty for the same particles. Reconcile the two size exports and particle IDs before assigning a narrow range to a material. These analyses establish no causal effect of shrinking particles or cell-level performance improvement.

Run from the repository root with Python 3.10+. The optional source replay uses xlrd 2.0.1. It checks four aggregate CSVs by default. Add the write flag only to regenerate them. Tests include direct size inversion, ordered box comparisons and a small exhaustive permutation check of intensity uncertainty. Bisections use 60 iterations in floating point. Printed decimals support replay, without implying experimental precision.

~~~sh
python3 -B projects/charging/tests/test_optical_depth.py
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls -o /tmp/niu.xls
python3 -B projects/charging/scripts/optical_depth.py --workbook /tmp/niu.xls
NIU_WORKBOOK=/tmp/niu.xls python3 -B projects/charging/tests/test_optical_depth.py
~~~

The script checks workbook SHA-256 **65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b**. Geometry and text were checked against the [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf) (SHA-256 3e7e2d6f43422fc21c422223a7dfa51451eeca46771835ef411a354e5db5a968) and [article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/PMC9051208.1.xml) (SHA-256 04581aaeb90abf4b0a7eec4ab1ab3eea7e0201dbeea755f511653b96e4c21c6b).
