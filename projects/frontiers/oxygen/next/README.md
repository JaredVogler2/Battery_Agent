# Can changing the oxygen fraction alone explain the loss of voltage?

F09 · Reversible oxygen storage · 28 December 2026

**Finding.** For the two plotted lithium-rich cathode discharges below, changing the fraction of delivered charge associated with oxygen from 55% to 34% cannot explain the entire decline while both groups of charge keep their respective mean voltages. Even if oxygen can contribute anywhere on each curve, **at least one of the two means has to fall by 212 mV or more**. Incorporating the reported oxygen signal with full plotted error-bar allowances raises that minimum to **312 mV**. We cannot say which mean fell from those measurements alone.

**What this measures.** Assign each bit of externally delivered charge to oxygen or to the remainder. Average the measured terminal voltage over the charge assigned to each group. These bookkeeping means depend on *when* the charge is delivered. They are neither isolated electrode redox potentials nor equilibrium voltages. A change in polarization, losses at the counter electrode, or changing populations within either group can alter the assigned mean. The remainder can itself include multiple metal reactions. Neither a specific molecular mechanism nor an improvement in cell performance follows.

[Independent optimization and Fig. 1c check](crosscheck.md) find about 5–6 mV less decline using the other plotted profiles.

## What the plotted curves allow

We reconstructed both continuous voltage profiles in Fig. 2a,d of [Marie et al.](https://doi.org/10.1038/s41563-024-01833-z). Each profile runs from full charge to full discharge, normalized separately by its delivered capacity. Integrating voltage over this coordinate gives 3.52176 V on cycle 2 and 3.14787 V on cycle 100, a decline of 373.89 mV. We treat the reported oxygen fractions as discharge shares. [F04](../README.md) explains how they were inferred and why a local conversion of the plotted signal to oxygen charge needs care.

| Allowed allocations, 55% and 34% shares | Largest oxygen advantage on cycle 2 | Largest on cycle 100 | Smallest possible larger decline |
|---|---:|---:|---:|
| No spectral constraint | 770 mV | 927 mV | 212 mV |
| One plotted span, capacity quarters | 553 mV | 292 mV | 313 mV |
| One span, plotted state positions | 566 mV | 300 mV | 311 mV |
| Two spans, capacity quarters | 695 mV | 433 mV | 283 mV |
| Two spans, plotted state positions | 691 mV | 440 mV | 281 mV |

Entries are rounded to the nearest millivolt. An advantage is the oxygen mean minus the remaining mean in the **same** discharge. If both means remained fixed, their common contrast would have to be 373.89 mV divided by 0.21, or **1.780 V**. Even the most favorable unconstrained allocation falls short.

There is a useful negative result. With one span and nominal quarters, the change from early to late can include an oxygen **rise** of 44 mV in one feasible allocation, or a remainder **rise** of 34 mV in another. These are separate alternatives. If further independent evidence establishes that the oxygen mean is at least as high as the remainder in **both** cycles, the minimum declines become about 181 mV for oxygen and 70 mV for the remainder. That ordering is additional information.

[All 45 scenario combinations](attribution.csv) · [Feasible signals and cumulative allocations](extremes.csv) · [Continuous share and voltage uncertainties](stress.csv) · [Signed reaction sensitivity](opposition.csv)

## Sharp test from the change in shares

Write $q\in[0,1]$ for fractional discharged capacity, $V_i(q)$ for the plotted voltage, $z_i(q)\in[0,1]$ for the oxygen contribution per unit delivered charge and $f_i=\int z_i\,dq$. Suppress the cycle index within a single discharge. The group means $R,S$ and their contrast $G$ satisfy
$$
 M=\int_0^1 V\,dq,\quad R=\frac{\int_0^1 Vz\,dq}{f},\quad
 S=\frac{M-fR}{1-f},\quad G=R-S,\qquad
 R=M+(1-f)G,\quad S=M-fG .
$$

The plotted voltages are nonincreasing. With only the total oxygen fraction constrained, assigning oxygen to the first $f$ of discharge maximizes $R$ and $G$. Assigning it to the last $f$ minimizes both. This follows by exchanging any later allocation with unused earlier capacity at higher voltage.

Let $D=M_2-M_{100}$, $a=f_2>b=f_{100}$, $X=R_2-R_{100}$ and $Y=S_2-S_{100}$. Two different weighted averages of the same two declines give
$$
 bX+(1-b)Y=D-(a-b)G_2,\qquad
 aX+(1-a)Y=D-(a-b)G_{100}.
$$
Both are bounded by $\max(X,Y)$. Let $U_i$ be the greatest attainable $G_i$. Then
$$
 \max(X,Y)\ \ge\ D-(a-b)\min(U_2,U_{100}).
$$
Equality holds if both contrasts can equal the smaller maximum. Every case in the table has a feasible contrast interval spanning zero. Interpolating between its extremes attains the required contrast in each cycle, giving $X=Y$. The same interpolation works with the linear spectral constraints below. This proves the sharpness of the population-level accounting bound for the reconstructed curves. The symmetric change-in-share term in the CSV uses the average of the two weighted identities. Its maximum is $(a-b)(U_2+U_{100})/2$. This particular symmetric convention is optional.

## Adding molecular oxygen measurements

For each cycle, let $C(q)=\int_0^q z(s)\,ds$ and take the five measured states $q_j$ in discharge order. Assume the reported molecular oxygen signal has one unknown positive gain $g$ and offset $h$ in each discharge. With true signal $I_j$ bounded by $L_j,H_j$, require $C_j=h-gI_j$. Therefore
$$
 h-gH_j\le C_j\le h-gL_j,\quad
 0\le C_j-C_{j-1}\le q_j-q_{j-1},\quad C_0=0,\qquad C_4=f .
$$
The intervals extend one or two plotted distances from each marker to its corresponding error cap on each side, truncating at zero intensity. No probability or independence model is applied. The source reports multiple sample positions, not a joint cell-to-cell uncertainty distribution. Spectral fractions and signal intensities are related measurements. Here the shares are target constraints, not independent observations. The one-span test allows full spans because [the marker centers alone fail a quarter-charge check](../README.md).

Three separate linear programs maximize the internal $C_j$. A fourth maximizes their sum. Equality of that optimum to the sum of the separate optima certifies a simultaneous maximum. Repeat with opposite signs to find a simultaneous minimum. We check these equalities for the actual scenarios. They are not assumed for new datasets. [The implementation](constraints.py) uses numerical active rows, solves the indicated primal and dual systems with rational arithmetic, checks feasibility and demands matching objectives. For the saved witness, choose the smallest compatible gain and a compatible intercept.

On $[q_j,q_{j+1}]$, the greatest feasible cumulative curve at given endpoints is $\min(C_{j+1},C_j+q-q_j)$. It increases with both endpoints. Use the simultaneous maximum nodes and allocate each interval's oxygen as early as possible. No feasible cumulative allocation can exceed that curve at any point. Integration by parts against a nonincreasing voltage proves maximal oxygen energy. The simultaneous minima with the latest possible allocation give the opposite bound. The argument makes no interpolation assumption about the oxygen signal between observations.

## Stress tests

**Voltage and fraction uncertainty.** The [stress table](stress.csv) removes all spectral constraints. For any early and late shares in disjoint intervals $[l_i,u_i]$, bound the oxygen mean from above using the first $l_i$ of each curve and the remainder mean from below using the last $1-u_i$. Use these outer contrast bounds and the largest fraction difference $u_2-l_{100}$ in the weighted inequality. If each voltage differs from the plotted profile by at most $e$ at every corresponding normalized capacity, then each group mean changes by at most $e$ for a fixed allocation. Subtract $2e$ from the minimum larger decline. For ±2 percentage points and ±25 mV the floor remains **123.62 mV**. At ±8 points and ±25 mV this sufficient test is inconclusive. The uncertainty scenarios are illustrative. They do not bound actual instrument errors or sampling variation.

**Opposing charge.** F04 raises the possibility of internally opposed reactions. Permit signed $z$ with $1-z$ assigned to the remainder. Define the opposing throughput as $\rho=\int[(-z)_++(z-1)_+]\,dq$, where $x_+=\max(x,0)$. Both reconstructed paths satisfy $|V-3.4|\le1.41$ V. Pointwise,
$$
 (V-3.4)z\ \le\ (V-3.4)_++1.41[(-z)_++(z-1)_+] .
$$
Keeping both group means fixed at the reported shares requires $R=4.32295$ V and $S=2.54252$ V. Plugging $f(R-3.4)$ into the integrated left side requires opposing throughput of at least **17.71% on cycle 2 and 12.72% on cycle 100** of their respective delivered charges. These necessary bounds are conservative. They do not show such compensation occurred. They describe net contributions along the plotted discharge coordinate and do not model reactions during zero-current holds.

## What would distinguish mechanisms?

Measure matched replicated discharge profiles together with oxygen and metal balances, separating trapped oxygen, evolved gas and remaining charge. Record state-specific uncertainty and verify the assignments independently. Test the higher-oxygen-voltage ordering instead of imposing it. Compare relaxed and loaded voltage on the same capacity coordinate to separate rate-dependent effects. A useful materials test would compare a change that preserves oxygen participation with a matched control and check how much it also preserves the voltage assigned to each reaction. The present bounds explain why screening on oxygen retention alone can miss a voltage problem.

[Assat et al.](https://scispace.com/papers/fundamental-interplay-between-anionic-cationic-redox-1d232jhjjs) discuss coupled anionic and cationic reaction kinetics and thermodynamics. [Huang et al.](https://scispace.com/papers/quantitative-decoupling-of-oxygen-redox-and-manganese-redox-2qkze51u) separate oxygen and manganese hysteresis experimentally in a different material. The claim for review here is a sharp allocation bound and its conditional application to two existing discharge curves. A group contains many local environments. Even with all individual reactions unchanged, changing their proportions within a group could shift its mean. The test does not refute the original authors' broader conclusion about oxygen activity and voltage loss. Priority is unverified.

## Source and replay

John-Joseph Marie, Robert A. House, Gregory J. Rees, Alex W. Robertson, Max Jenkins, Jun Chen, Stefano Agrestini, Mirian Garcia-Fernandez, Ke-Jin Zhou and Peter G. Bruce, [Trapped O₂ and the origin of voltage fade in layered Li-rich cathodes](https://doi.org/10.1038/s41563-024-01833-z), *Nature Materials* 23, 818–825 (2024), Fig. 2 and discussion of Fig. 3. The [original article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11150160/) and our figure-derived tables are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include curve digitization, normalization, integration and conditional allocation calculations. No endorsement implied.

[Path table](paths.csv) contains 576 line and cubic Bézier segments from zero-based drawing indices 23 and 53 on printed page 820, starting at the highest voltage and following decreasing capacity. Coordinates in PDF points are rounded to 0.001 point before analysis. Each horizontal coordinate is mapped between the actual path endpoints. Y coordinates use the 2 and 5 V ticks. Alternative interval widths come from normalized marker positions in [F04](../coordinates.csv). We verify monotonicity of both coordinates by control-point order. [Integration](voltage.py) uses polynomial primitives of voltage against capacity for each segment and rational bisection to enclose partial areas. The tables use outward area bounds before display rounding. Digits describe the reconstruction, not experimental precision. An independent binned optimization and Bernstein quadrature check the nominal cases.

From this directory use Python 3.11+, NumPy and SciPy. For optional original PDF replay install PyMuPDF 1.26.6.

~~~sh
python3 -B partition.py
python3 -B test_next.py -v
export MARIE_PDF=/tmp/PMC11150160.1.pdf
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC11150160.1/PMC11150160.1.pdf -o "$MARIE_PDF"
python3 -B ../extract.py "$MARIE_PDF"
python3 -B voltage.py "$MARIE_PDF"
python3 -B test_next.py -v
~~~

The extraction checks the pinned PDF hash from the parent study. To regenerate intentionally, append --write to the voltage and partition commands in that order.
