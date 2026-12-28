# Can changes in stored energy explain a reversal between repeats?

**S10–11 · 28 December 2026 · Exploratory secondary analysis**

[Plan and follow-up](PLAN.md) · [Equal-output budgets](../../projects/stationary/results/inventory_budgets.csv) · [Raw checks](../../projects/stationary/results/inventory_boundaries.csv) · [Measured comparisons](../../projects/stationary/results/inventory_contrasts.csv) · [Calculation](../../projects/stationary/scripts/inventory.py)

At the [S09](../output-match/) example of 3.365 Wh delivered per CY cell at 25 °C, the first charge–discharge pair favored constant current (CC) and the second favored constant power (CP). Allowing **2.618 mWh per pair per cell** in either direction for stored energy is enough to lose that guaranteed reversal. This is about 0.078% of the delivered energy. A larger allowance of **5.355 mWh** can make the two pooled mode differences identical.

We also checked the measured sequence, where stored charge links consecutive pairs. A simple energy credit per net Ah can erase the average repeat change separately at each temperature. Constraining that credit using rest voltages can even reverse the estimated change. How accurately the readings track marginal stored energy, and how meter errors co-vary, matter enough to prevent a conclusion about an intrinsic mode advantage.

## Evidence and scope

Rehm, Fischer, Rubio-Gomez, Schütte, Sauer and Jossen published the [data](https://doi.org/10.14459/2024mp1762675) and [comparison](https://doi.org/10.1016/j.jpowsour.2025.236290). Derived data use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We filtered the [25 °C](../../projects/stationary/results/cycles.csv) and [10 °C](../../projects/stationary/results/cold_cycles.csv) extracts, checked raw counters, recovered rest boundaries and calculated alternative energy balances. The authors have not endorsed this analysis. Earlier work examined [CP charge trimming](../../projects/stationary/COLD.md) and [energy decomposition](../../projects/stationary/ENERGY.md). Here we allow signed changes in both modes and account for shared endpoints.

We use the same four high-power sodium-ion CY identifiers MJBRe012, MJBRe036, PJ001 and PJ003 at each chamber setting. CC and CP describe both halves of each pair. Rates of 0.1, 0.2, 1/3, 0.5 and 2/3 per hour scale nominal Ah for CC and nominal Wh for CP. Observations within cells are dependent. We knew the S09 pattern before S10. The rest-voltage constraints and cross-setting stress tests followed inspection of the first results.

## S10 · Equal delivered energy

At the selected 25 °C output, take the attainable input Wh interval per cell, repeat and mode from [S09's inverse bounds](../output-match/#inverting-the-shape-bounds). As discharge duration increases, input and output are nondecreasing, positive loss and mean discharge power are nonincreasing, output is concave and loss convex. Independent admissible curves may use different durations and settings.

Write $C_-,C_+$ and $P_-,P_+$ for the mean input extremes of CC and CP. Let each input have a residual multiplicative error within $1\pm s$ **after** the shape fit. Define adjusted input as that scaled value minus the signed change in stored energy from pair start to end. With no inventory correction, the CC minus CP input difference lies in

$$
[L,H]=[(1-s)C_--(1+s)P_+,\ (1+s)C_+-(1-s)P_-].
$$

Positive means CP needs less input. Independent stored energy changes bounded in magnitude by $B$ expand this interval by $2B$ at each end. Hence the first budget allowing a tie or loss of either strict sign, and the first allowing equal mode differences on repeats 1 and 2, are

$$
B_{\rm erase}=\tfrac12\max(0,\min(-H_1,L_2)),\quad
B_{\rm equal}=\tfrac14\max(0,L_2-H_1,L_1-H_2).
$$

Both are attainable because the input intervals and inventory corrections can be chosen independently. A differential correction identical on both repeats cannot change the swing.

| Input scale allowance | First, mWh | Second, mWh | Second minus first, mWh | Erase / equalize, mWh |
|---|---:|---:|---:|---:|
| 0 | [−34.645, −16.183] | [5.236, 25.262] | [21.418, 59.907] | 2.618 / 5.355 |
| ±0.1% | [−41.682, −9.146] | [−1.758, 32.258] | [7.387, 73.940] | 0 / 1.847 |

These are pooled means per cell. With no scale error the separate cells require 1.593–3.329 mWh to erase and 2.112–8.273 mWh to equalize. The budgets are break-even values. The interpolated pairs need not form one physically contiguous history.

## S11 · Can one stored-energy function fit the recorded sequence?

Now use actual nominal settings, allowing different delivered Wh and durations. This tests a related question and cannot correct S10 directly. [Raw replay](../../projects/stationary/scripts/inventory_extract.py) verifies eight source hashes and 160 full pairs against the extracts. Each block runs CC1, CC2, CP1, CP2 with no intervening pause. The first two rates use lines 34/35 and 38/39, the rest 53/54 and 57/58. We checked six two-hour zero-current pauses per record at block boundaries. End voltages increase across pauses in each record. They span 1.674–2.080 V overall. A pause does not ensure equilibrium.

Each block's cumulative counter changes agree with summed signed step counters to the displayed ten decimal places. Right-endpoint integration of logged current and power instead differs by up to 2.339 mAh and 4.638 mWh per block. These are parsing and quadrature checks, without an independent calibration reference.

For each repeat $j$, use pooled sums of input and output Wh. Define

$$
G_j=I_{CC,j}/O_{CC,j}-I_{CP,j}/O_{CP,j},\qquad \Delta=G_2-G_1.
$$

Positive $G$ favors CP. Report values multiplied by 1,000 in Wh per delivered kWh. Let $x$ accumulate signed input minus output Ah from an arbitrary origin, assuming no parasitic or idle charge loss. For each cell separately subtract $U(x_{end})-U(x_{start})$ from each input. An unknown initial energy constant cancels. Assume slopes between 1.5 and 3.8 Wh/Ah, a scenario motivated by the file's nominal voltage limits. Neither this range nor path independence is guaranteed by the measurements. Adjusted input remains above output throughout the inventory scenarios before additional energy-scale stresses.

The correction to $\Delta$ sums each cell's increments of $U$ with chronological weights

$$
w=(1/O_{CC,1},-1/O_{CC,2},-1/O_{CP,1},1/O_{CP,2}).
$$

For one setting optimize that contrast alone. The sweep uses one function per cell across all 20 pairs and concatenates the five weight vectors divided by five. A zero sweep means the average change can vanish. Individual changes may remain.

### Sharp bounds

* A common linear $U(x)=Vx$ cancels the change at $V=-\Delta/\sum w_i\Delta x_i$, summing over cells and pairs when the denominator is nonzero.
* Sort all visited charge levels and any rest anchors. Each segment contributes its slope times its length times the signed sum of weights traversing it, reversing the sign for backwards travel. With bounded slopes alone each segment can take either extreme independently.
* For convex $U$ the segment slopes are nondecreasing. Optionally require some subgradient at rest coordinate $z$ to lie within $V_z\pm b$ of its measured voltage. On segment $[l,r]$ impose lower bound $L=\max(1.5,\max_{z\le l}(V_z-b))$ and upper bound $H=\min(3.8,\min_{z\ge r}(V_z+b))$, ignoring empty sets. These are necessary by convexity and sufficient by piecewise linear interpolation. At each anchor the interval between left and right slopes intersects the allowed band. At outer endpoints extend with slopes 1.5 and 3.8.

For exact convex extrema, represent each slope as 1.5 plus the integral of its exceedance indicator over levels $y$ from 1.5 to 3.8. Above each level the selected segments form a suffix, skipping between $\#\{H\le y\}$ and $\#\{L\le y\}$ segments. Integrate the least or greatest eligible suffix coefficient sum over each strip between bounds. Both cut limits move right as $y$ increases, so the leftmost minimizers and rightmost maximizers move weakly right as well. The suffixes nest, attaining the bounds. Interpolating extremizers fills the interval. An independent dynamic program checks the ordered slope vertices.

### Measured contrasts and proxy sensitivity

| Chamber | First $G$ | Second $G$ | Change | Linear break-even V | Convex change | With ±50 mV anchors | Smallest band allowing zero |
|---|---:|---:|---:|---:|---:|---:|---:|
| 25 °C | −12.549 | −0.041 | 12.508 | 1.74789 | [−16.147, 1.901] | [−1.581, −0.368] | 100.703–100.704 mV |
| 10 °C | −16.054 | 0.216 | 16.270 | 1.91968 | [−18.198, 3.675] | [−1.433, 0.063] | 42.659–42.660 mV |

Across ten separate pooled setting comparisons, zero change is possible in eight with a common linear value per comparison, all ten with unrestricted bounded slopes and nine with convexity. Adding rest bands of 0, 25, 50 and 100 mV to convexity allows zero in 2, 2, 3 and 8 comparisons respectively. At 25 °C every setting has a negative corrected change under ±50 mV. These counts use step counters. The sweep thresholds use monotone feasibility bisection to 1 µV numerical resolution.

**Fragility checks.** Right-endpoint integration moves the 25 °C sweep threshold to 96.583–96.584 mV and changes the uncorrected second $G$ to +0.381. At ±100 mV even the exclusion of zero changes with integration convention. Scaling input and output Ah in opposite directions by ±0.01% with Wh fixed moves that threshold to about 101.70 or 99.54 mV.

At ±50 mV, independent input Wh scale changes of only ±0.008781% permit zero for the 25 °C sweep. A common input gain requires about 2.946%. Holding outputs, Ah and anchors fixed, divide the corrected interval's distance from zero by the mean across settings of the sum of the four raw $I/O$ ratios for independent errors, or by the absolute raw sweep change for a common error. This sensitivity describes error correlation under a hypothetical input-only perturbation.

The one unanchored convex exclusion at 10 °C and 0.1 per hour has upper endpoint −0.159 Wh/kWh. Allowing independent net charge discrepancies up to $d=0.1$ mAh per pair gives a conservative outer upper bound of +0.708. A common displacement of both endpoints by at most $id$ after $i$ preceding pairs changes an increment by at most $(3.8-1.5)id$, and its own net error adds at most $3.8d$. Sum these limits times absolute weights over pairs and cells. The outer bound alone leaves feasibility unresolved.

A further constructive check settles this particular case. Hold Wh fixed and add net Ah errors of $(+d,-d,-d,+d)$ in chronological order on each cell. The initial and final charge levels stay fixed. Recomputing the unanchored convex interval yields a negative lower endpoint and upper endpoint **+0.08899 Wh/kWh**. Thus zero is attainable under that stress. The [independent vertex check](../../projects/stationary/scripts/test_inventory.py) verifies the witness. It does not estimate the actual instrument errors.

## Decision and replay

Do not attribute the reversal to a control-mode benefit. Charge balance can account for much of the repeat change under simple assumptions. Hysteresis, varying temperature, relaxation, side reactions and systematic metering differences could violate those assumptions. The decisive independent evidence would be recoverable energy at pair boundaries, charge and energy calibration with correlated errors characterized, and comparisons with counterbalanced order, matched output and recorded duration. We cannot separate charge from discharge effects or extrapolate to packs or other cells.

From repository root, Python 3.11+ standard library only. The first two commands verify saved results and run seven tests offline. The optional third checks raw data under the [source directory layout](../../projects/stationary/REPRODUCE.md). Add `--write` to the corresponding calculation or extraction command to regenerate its tables. Bounds use exact fractions of exported decimals and outward rounding. Raw integration uses floating point. Display precision describes the computation only.

~~~sh
python3 -B projects/stationary/scripts/inventory.py
python3 -B projects/stationary/scripts/test_inventory.py
python3 -B projects/stationary/scripts/inventory_extract.py /tmp/bat
~~~
