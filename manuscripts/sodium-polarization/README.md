# Can polarization explain the sodium inventory discrepancy?

**M13–14 · 28 December 2026 · Exploratory secondary analysis of matched full-cell curves**

[Plan and extensions](PLAN.md) · [Analysis](../../projects/materials/scripts/sodium_polarization.py) · [Offline tests](../../projects/materials/tests/test_sodium_polarization.py) · [Inventory model and derivation](../sodium-inventory/)

## Finding

In Qin and colleagues' two full-cell histories, the gap between charge and discharge voltage depends strongly on where it is measured. At 5 mAh/g back from the charged endpoint, the gap grew by at least **85.9 mV in control and 116.6 mV with oxalate** compared with the branch switch. That pattern contradicts a single resistance acting on a reversible curve at fixed current under the matching assumptions below.

Allowing a different constant discharge loss for each cell and cycle, with the losses differing by at most 250 mV within each pair, still leaves the M12 inventory conflict in **97 of 97** matched discharges. When we instead allow the equilibrium voltage to lie anywhere between the two measured branches, the number with a certified conflict falls to **45 of 97**, or **43** with additional capacity misalignment. These counts allow ±20 mV per voltage reading. The broader model leaves every late-cycle comparison unresolved. It does not establish a physical fit for those cycles.

The clearest new prediction concerns the size of any explanation based on polarization. With ±5 mV recording error and up to 250 mV difference in midrange loss, the inventory interpretation requires **more than 90 mV of within-discharge variation** in at least one arm of every pair. This is a conditional lower bound, with no independent measurement of the equilibrium voltage.

## Evidence and scope

Nan Qin, Yifan Li and colleagues, [*Integrating dry-processing and pre-sodiation enables high-energy sodium ion batteries*](https://doi.org/10.1038/s41467-025-66492-3), *Nature Communications* 16, 11474 (2025). We inspected the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12748663/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM1_ESM.pdf) and [Source Data](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx). The authors discuss changes in electrode porosity, polarization and cycling after adding sodium oxalate. We test how different accounts of the voltage losses affect the charge accounting.

Figure 7 and methods, PDF pp. 9–11, describe hard carbon (HC) paired with sodium vanadium phosphate (NVP), with or without sodium oxalate, and 0.2 C cycling after precycling. Each plotted history represents a single cell. [M09](../sodium-profiles/) found a numerical alignment between the cycling and profile worksheets. We retain `Figure 7e` cycles $n=7,\ldots,103$, indexed by $k=n-3$. In `Figure 7f` take pair number $n-5$ starting in A for control and $n-3$ starting in GT for treatment. Each pair contains capacity and voltage, with a blank row separating charge and discharge. We reverse the charge sequence about its final recorded capacity. All specific capacities are in mAh/g NVP. The primary levels, models and subsequent refinements are identified in the plan. All voltage and capacity allowances are sensitivity assumptions. The source does not establish them as accuracy limits. The earlier work inspected the same cycles.

Other electrochemical measurements provide context only. In `Figure 5h` the positive-electrode intermittent titration data give [median IR drops](../../projects/materials/results/profiles_polarization_pulse.csv) of 12.40 and 18.45 mV for the increasing and decreasing state-of-charge sequences in control, and 12.10 and 13.60 mV with presodiation. Individual drops extend to 177.7 mV. We take positive numerical drops from columns C, F, J and M as grouped in that sheet. The Figure 5 measurements and symmetric-cell impedances have different test conditions from the full-cell cycling histories. We do not use them to set a full-cell resistance or a voltage tolerance.

## M13 · A within-cycle check on a constant resistance

Define the charge coordinate $q=C-Q_{\rm charge}$ in reverse order and discharge coordinate $q=Q_{\rm discharge}$, with both zero at the charged endpoint. If both branches retrace identical states at equal current magnitude and all voltage loss is a constant $IR$, their voltage difference must be $2IR$ at every shared coordinate.

Let $J$ denote last charge voltage minus first discharge voltage. At interior $q=1,5,10$, we compare the lowest charge voltage to the highest discharge voltage around the matched point. The charge coordinate has up to ±0.01 mAh/g uncertainty from two rounded records and discharge up to ±0.005. Include one additional 0.01 step on each side to capture any interpolating segment, retaining all repetitions. This lower bound requires that no hidden excursion leaves the range of adjacent samples. We compute differences from $J$ within each cycle before taking minima.

| Arm | $J$ minimum / median / maximum, mV | Minimum growth at 1 | At 5 | At 10 |
|---|---:|---:|---:|---:|
| Control | 69.5 / 90.2 / 122.5 | 85.2 | 85.9 | 61.9 |
| Oxalate | 66.1 / 76.9 / 85.9 | 83.3 | 116.6 | 92.3 |

[Voltage gaps and apparent resistance](../../projects/materials/results/profiles_polarization_gaps.csv). An error of ±$e$ mV per reading could reduce each growth by at most $4e$ mV. At $e=20$ both arms retain positive growth at 1 and 5 in all cycles. At 10 the same check remains positive in 25 control and all 97 oxalate records.

Using 1 C = 100 mA/g and the cycle-test NVP masses of 59.49 and 61.43 mg from Supplementary Table 14 (p. 51) implies 1.1898 and 1.2286 mA. Dividing $J$ by twice those currents gives 29.21–51.48 Ω and 26.90–34.96 Ω respectively. These are **apparent switch values**. Each initial discharge voltage is repeated at the first positive capacity. The export has no simultaneous timestamps and current readback here. A dwell, incomplete current transition, residual charge polarization, interpolated first point, state drift or mismatch of capacities could invalidate the switch interpretation. Branch hysteresis and evolving transport losses are also candidates.

## M14 · What if the two cells have different losses?

### The conditional chemical test

From [M11–12](../sodium-inventory/) let $J_{\rm prior}$ be the treated-minus-control excess net external charge through the previous discharge, distinct from the switch voltage $J$. With direct charge and discharge endpoints from cycle 7 onward, allow ±0.005 mAh/g on each endpoint. For the first six cycles reconstruct charge from the discharge and coulombic efficiency, allowing ±0.005 mAh/g and ±0.1 percentage points. Use the lowest possible excess through each previous endpoint. Each tabulated mass may vary independently by ±0.005 mg.

Let $X(V)$ be the difference in capacity reached at equal corrected voltage and $R$ its range over the tested levels. If the common equilibrium voltage is continuous, decreases strictly with NVP sodium and increases strictly with HC sodium, the two sodium-state differences at equal voltage have the same sign. With nonnegative excess exchangeable inventory $\delta$, one-for-one transfer and fixed stocks during each discharge, the NVP state difference is between zero and $\delta+\eta$. The term $\eta$ allows the different HC/NVP ratios, giving the control access to all three native Na per NVP formula. Starting states add a constant to $X$, so $R\le\delta+\eta$.

If **all** the prior excess net charge has been irreversibly lost, and there is no additional relative source of accessible sodium, then $\delta\le P-J_{\rm prior}$. Combining these gives a test for a lower bound $R^-$ on the range,

$$
B=J_{\rm prior}^{\rm low}+R^- -P_{\max}-\eta_{\max}.
$$

We use 44.51284 mAh/g for the maximum two-Na oxalate allowance and 3.72811 for the ratio correction, with unrounded numbers in code. Positive $B$ excludes the **joint** assumptions. It cannot determine how much missing charge is still mobile without the rest of the model.

### A continuous check of constant voltage shifts

Write the true discharge signal as common-law voltage minus an arm-specific constant $\rho_j$. A cycle can have its own two constants. For the switch bound, assume opposite currents of equal magnitude, identical states at reversal and a charge overpotential at least as large as the discharge loss. Then $0\le\rho_j\le (J_j+2e)/2$. Passive losses alone at a common state give only $\rho_j\le J_j+2e$. The separate differential shift test below does not impose symmetry.

For a control target $u$ the common-law level is $u+\rho_0$. As discharge proceeds, the common-law voltage decreases because sodium shifts from HC into NVP. The corresponding treated target is $u+\rho_0-\rho_1$. We cover the **whole interval** of differential shifts, partitioned into pieces of width at most 0.5 mV. On each piece $[l,h]$ the possible recorded levels lie in $[u-e,u+e]$ and $[u+l-e,u+h+e]$. As a separate check, drop the switch constraint and cover differential shifts from −250 to +250 mV in 2 mV pieces. This wider range is a stress test.

For a target interval, bracket the first passage between the sample before the first voltage at or below the higher target and the first at or below the lower target. Expand by the coordinate allowance. For levels in 0.1 V steps from 3.6 through 2.2 V, keep only those bracketed for both arms throughout the piece. Subtract opposite capacity endpoints to obtain $[L_u,U_u]$ for each difference. Then

$$
R^-\ =\ \max(0,\max_u L_u-\min_u U_u).
$$

Take the smallest result over the pieces. This procedure includes shifts between grid points. It can underestimate the true minimum because it permits different choices within a piece for different voltages.

### A prediction for state-dependent polarization

The [wide-offset test](../../projects/materials/results/profiles_polarization_variation.csv) also yields a lower bound on how strongly a discharge correction must change with state. Write the loss over one discharge as its midrange $c_j$ plus a residual of absolute value at most half the loss range. Suppose the two midranges differ by at most 250 mV and each arm's recording error is at most 5 mV. If both losses have range at most $S$ mV, use the same interval cover with total allowance $e=5+S/2$. Here midrange means half the sum of the minimum and maximum loss. No functional form for the residual is required. Monotone equilibrium voltage ensures the true crossing remains bracketed even if the reported voltage reverses locally.

| Tested upper limit $S$ on both loss ranges, mV | Pairs incompatible with that limit, out of 97 |
|---:|---:|
| 40, 50, 60, 70, 80 or 90 | 97 at each limit |
| 110 | 94 |
| 150 | 68 |
| 190 | 59 |
| 230 | 0 |

At $S=90$ mV the smallest positive margin is 0.880 mAh/g. To preserve the inventory interpretation, **at least one cell in each comparison needs a discharge correction varying by more than 90 mV**, given the stated midrange and recording assumptions. Different cells can be limiting on different cycles. The exploratory grid gives a necessary condition. Actual overpotentials and the sharp boundary remain unknown. For larger errors, loss of common voltage support can weaken the test further. A zero count cannot demonstrate feasibility.

### Allow arbitrary passive losses between the branches

Consider a less restrictive account of polarization that requires no switch-based resistance or fixed voltage offset. At a matched state let $V_d$ be discharge voltage and $V_c$ be charge voltage on the reversed axis. Assume the equilibrium voltage $U$ lies between them, allowing measurement error,

$$
V_d(q)-e\le U(q)\le V_c(q)+e .
$$

For each level $u$, a discharge sample above $u+e$ establishes that the equilibrium curve is still above $u$ there. A reversed charge sample at or below $u-e$ establishes that the equilibrium curve has fallen to or below $u$ by that point. Use the discharge sample just before the first possible crossing for the lower capacity and the first qualifying reversed charge sample for the upper. This avoids using a modeled polarization partition. The central requirement is that the two coordinates actually reference the same reversible states.

We also relax registration. For every reversed charge sample used as an upper bound, allow its corresponding discharge state to lie up to $|C-D|+0.010$ mAh/g later than the charge coordinate, where $C,D$ are the reported charge and discharge capacities. This extra allowance includes uncertainty in the two endpoints. The ordinary ±0.010 mAh/g uncertainty of the reversed coordinate is applied separately. The mismatch is a sensitivity scale. Irreversible currents need not shift the correspondence by less than that amount. Retain a level only if the expanded upper bound fits inside the smallest possible discharge capacity in both arms. Compute $R^-$ from the resulting intervals as above.

## Results and decision

[All models, grouped cycles and grid checks](../../projects/materials/results/profiles_polarization_bounds.csv). Each entry below counts positive margins $B$ under the M12 adverse charge and mass allowances. The final column is the smallest signed margin in mAh/g at ±20 mV.

| Voltage model | ±0.05 mV | ±5 mV | ±20 mV | Minimum margin |
|---|---:|---:|---:|---:|
| No shift, M12 comparison | 97 | 97 | 97 | +7.83 |
| Constant losses bounded by the switch | 97 | 97 | 97 | +5.30 |
| Constant differential shift up to ±250 mV | 97 | 97 | 97 | +5.25 |
| Passive interval between branches | 53 | 51 | 45 | −10.31 |
| Passive with extra registration allowance | 50 | 48 | 43 | −14.71 |

Under ±20 mV the constant-loss check keeps all 15 levels. The broad shift check has at least 13 in every subinterval. The passive interval check keeps 10–12, or 8–11 with additional registration uncertainty. At this error level the result varies with cycling history.

| Working indices | Pairs | Switch-bounded constant | Passive | Passive with registration allowance |
|---|---:|---:|---:|---:|
| Early, 4–20 | 17 | 17 | 17 | 17 |
| Middle, 21–50 | 30 | 30 | 28 | 26 |
| Late, 51–100 | 50 | 50 | 0 | 0 |

The smallest early margin remains **+6.36 mAh/g** even in the last column. Repeating the passive checks with 1 mV level spacing instead of 100 mV gives the same exclusion counts at all three error allowances. All profiles also exclude a simple translation of the equilibrium curve under the passive bounds. Even with registration and ±20 mV, the lower bound on the range of capacity differences is at least 3.57 mAh/g. A translation would require zero range over the common levels.

**Decision.** A constant resistance difference cannot resolve the discrepancy under the stated assumptions. Allowing losses to change with state weakens the conclusion substantially, especially late. The early comparisons still challenge counting the entire prior net imbalance as permanent sodium loss. Possible alternatives include sodium carried between endpoints, changing access to the original stock, current from other reactions, distinct electrode voltage laws, hysteresis, or a failure of branch registration. A full-cell gap alone cannot assign the voltage loss to the cathode, HC, electrolyte or contacts.

The most informative independent evidence would be current and voltage timestamps across reversals, relaxed electrode potentials at matched sodium contents and an independent measure of remaining mobile sodium. These would test whether the passive ordering and the required variation of discharge losses hold. The original records have no independent cell-level replication available for this test.

## Reproduction and credit

The article credits Qin et al. and carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). This repository provides original analysis and aggregates only. The underlying workbook and figures remain with the source. Consult the publisher's terms for reuse.

The offline tests cover synthetic curves with known constant or state-dependent losses, repeated capacity coordinates, nonmonotone measured voltage, continuous offset bounds and saved summaries. Python 3.10+ and the standard library suffice.

~~~sh
python3 -B projects/materials/tests/test_sodium_polarization.py
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx -o /tmp/qin.xlsx
python3 -B projects/materials/scripts/sodium_polarization.py --source /tmp/qin.xlsx
~~~

The [shared reader](../../projects/materials/scripts/sodium_profiles.py) checks workbook SHA-256 `c508eb4ecb3bfb0666223d036f25d073aceab8c18e5321cd4c232ee063a6324d`. The default source replay compares four aggregate files byte for byte. Add `--write` to regenerate them. CSV precision supports arithmetic checks only.
