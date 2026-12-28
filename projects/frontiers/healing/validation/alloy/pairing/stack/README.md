# F17 · Does pressure relief rescue the usable energy of silicon cells?

28 December 2026 · [Plan before the new comparisons](plan.md) · [Sources, checks and prior work](sources.md) · [Mass model](screen.py) · [Tests](test_stack.py)

**The strongest rejection comes from a real 5 MPa silicon pouch.** Above 3.0 V on cycle 30 its measured discharge curve allows **32.55 mg/cm² total** at 300 Wh/kg. Just the two electrodes in the authors' energy calculation weigh **33.4 mg/cm²**. Sharing the end plates or increasing loading at constant composition and specific response cannot close that deficit.

The most promising comparison for a **250 Wh/kg** investigation is a different chemistry. A SiOx/graphite pouch with gel electrolyte cycled without applied pressure for 400 cycles and returned 4.54% more cumulative charge than a pressurized liquid control. We estimate 9.95 Wh above 3 V on its first discharge. The decisive missing measurements are **carried mass and later voltage**. No study below establishes sustained 300 Wh/kg on that usable window including pressure and other overhead.

## What counts

Use terminal energy $\int V\,dQ$ through the first downward crossing. The 3 V floor is an application assumption. Integrating to 3 V along an existing deep discharge does not predict how stopping there on every cycle would change aging. Reported cell histories, digitized curves and projected stacks are separate. There is no manufactured prototype or matched multi-lab trial. All extrapolations favor unchanged electrochemistry under changes in area or mechanics. Thermal equipment must fit the stated mass allowances. Heater power, thermal losses and energy efficiency are unmeasured, so these are gross output targets.

### 1. High loading with less pressure

[Kim et al.](https://doi.org/10.1002/adma.202502300) tested Si and NMC811 in 6 mm cells at 30 MPa. The [earlier F17 study](../../../) audited charge inventory and capacity. The [pressure calculation](../pressure/) separately found that even axial ties for a different 50 MPa system can exhaust the mass allowance. Here we recompute the voltage window, pressure and added Si together. A [5 MPa Si pouch](https://doi.org/10.1038/s41467-025-59363-4) motivates the alternative. Transfer of that pressure, electrolyte thickness and response to the Kim cells remains untested.

| Projection above 3 V | 25 °C, 0.05 mA/cm² | 50 °C, 0.2 mA/cm² |
|---|---:|---:|
| First profile, mWh/cm² | 29.15 | 31.74 |
| Original mass, no pressure fixture, Wh/kg | 302.7 | 309.6 |
| Original with only axial ties at 30 MPa, Wh/kg | 268.4 | 273.8 |
| Larger Si allowance, original electrolyte mass, shared 5 MPa system, Wh/kg | 274.9 | 281.5 |
| Larger Si allowance, 50 µm sheet, shared 5 MPa system, Wh/kg | **322.8** | **320.1** |
| Same, reading stress, Wh/kg | 300.1–343.1 | 285.6–340.4 |
| Same, raise floor to 3.2 V, Wh/kg | 274.8 | 272.5 |

The last architecture (`thin5`) requires retaining 92.94% and 93.72% of the original first usable energies to reach 300. The 25 °C discharge to 3 V would take about **166 h** at the plotted current. Faster operation reverses the answer. At 1 mA/cm², even assigning **4.3 V** to every coulomb of the **largest stressed capacity median** across Fig. 3b gives 166.3 Wh/kg. That is a bound on these plot summaries with this mass, with no claim about individual unresolved peaks or improved materials.

At 50 °C the cycle-20 return of 7.932 mAh/cm² requires **3.751 V effective** at 300, or **3.126 V** at 250. Effective voltage means usable energy divided by full delivered charge including the discarded tail. The first profile gives 3.131 V effective. Transferring this ratio yields **250.4 Wh/kg**, falling to 246.1 if assumed pressure-system travel rises from 1% to 5% of stack thickness. A weighed stack at 99.176 mg/cm² must deliver **29.753 mWh/cm²** at cycle 20 to pass 300, or **24.794** to pass 250. These deadlines are measurable without assuming a cause of fade.

**Give aging the most favorable lost charge.** Instead of fixed voltage shape, allow only the low-voltage tail to disappear. Assume that at each absolute delivered charge the later voltage is at most the first upper step plus an uplift, capped at 4.3 V. Integrate that upper curve to the earlier of the terminal crossing and the available charge. For any pointwise lower curve, the crossing cannot be later and energy cannot be higher. At 50 °C even 50 mV uplift gives only **291.3 Wh/kg** on central plot readings. With simultaneously favorable plot shifts and capacity 8.1875, the ceiling rises to **304.7**. At most **20.68 g/pouch** is then available for pressure. That caps travel at 4.55% in this particular linear mass model. Five percent gives 299.4 and sharing across 20 instead of 40 pouches gives 295.7 at 1% travel. These close calls are **conditional**. Voltage recovery beyond the stated uplift, changed geometry, mass or an unmodeled reaction would change them. [All cases](projections.csv) · [Truncated-curve limits](kim_limits.csv)

### 2. What the 5 MPa pouch actually sustained

[Dong Ju Lee et al.](https://doi.org/10.1038/s41467-025-59363-4) measured co-rolled and freestanding films with Si in small pouch cells. They report 310 Wh/kg at activation on a stack basis. Their much longer 2 MPa study used a different counterelectrode, lithium titanate. The silicon pouch used **5 MPa and 30 °C** and showed severe leakage on further cycling, attributed by the authors to PTFE reduction.

| Co-rolled pouch | CAM-specific Wh/kg above 3 V | At 25 mg active/cm², mWh/cm² | Shared 5 MPa projection, Wh/kg |
|---|---:|---:|---:|
| Activation, 10 mA/g | 615.0 | 15.375 | 256.2 |
| Cycle 1, 20 mA/g | 524.5 | 13.112 | 218.5 |
| Cycle 10 | 456.4 | 11.410 | 190.1 |
| Cycle 30 | 390.6 | 9.766 | 162.7 |

CAM denotes cathode active material. The cycle-30 usable energy is **63.5% of activation**, compared with 69.4% for all energy down to 2 V. The rate changes after activation. At fixed 20 mA/g, cycle 30 retains 74.5% of cycle 1 usable energy. The published cycle-30 full-window co-rolled/freestanding stack ratio is 3.660. Direct integration per gram of active material gives 1.534. Their ratio implies a **2.387-fold normalization factor**. The thinner electrolyte changes inactive mass substantially. The advantage per active gram remains 1.649 above 3 V.

The electrode-only ceiling at 25 mg active, 31.4 mg positive composite and 2 mg negative is $390.64·25/33.4=292.4$ Wh/kg. Even the upper quadrature step with +1% energy and −1% electrode mass gives **298.6**. Down to 2 V it instead reaches 342.6 centrally. The 3 V conclusion also survives normalizing entirely by active mass. Activation input inferred from return and efficiency is 242.33 mAh/g. A 5% margin on that input with 95% accessible Si requires 0.07492 g negative composite per g CAM. Even with **90 wt%** active in the positive, 10% overhead, zero separator, zero collectors and zero pressure mass the result is only **296.4**. This would require over 91.15 wt% active for 300 at unchanged response. Kim report difficulty already at 90% and high loading.

There is a useful lower target. At cycle 30 the 5 MPa model still gives ≥162.6 Wh/kg above 3 V using the lower step. This exceeds the 25 °C Kim fast-series best stressed median even with free pressure support and its original mass, 155.9. Another 5.1 g/pouch of pressure overhead erases the margin. At 3.2 V this ranking is unresolved. This compares roughly 20 vs 22 mA/g CAM at different temperatures, loadings, areas, currents and histories. It cannot establish a causal co-rolling benefit. [Source integrals](pouch.csv) · [Controls](controls.csv) · [Loading](loading.csv) · [Electrode limits](sizing.csv)

### 3. A pressure-free alternative and its strongest control

[Fangzheng Liu et al.](https://doi.org/10.1038/s41467-025-66757-x) report a SiOx/graphite–Ni90 pouch rated at 3.44 Ah, 6.73 mAh/cm² and 346.3 Wh/kg. The gel with multiple hydrogen bonds (Upy-QSE) cycled at 45 °C and 0.33 C **without external stack pressure during cycling**. Formation and rate tests generally used pressure. This changes the chemistry, electrolyte and safety case substantially from sulfide Si. Upy-QSE delivered 1,212.39 Ah over 400 cycles vs 1,159.69 for liquid electrolyte under 100 kPa. Its charge advantage began after cycle 47 on every remaining cycle and after cycle 100 cumulatively. The pressure-free ordinary gel delivered only 962.80 Ah.

**How much can unknown mean voltages change the ranking?** For paired positive discharge charges $x_i$ (Upy) and $y_i$ (control), let control mean voltages range independently in $[l,h]$ and Upy means be in that same interval and at least 98% of the corresponding control. Allow ±1% relative charge errors about readings. The sharp lower ratio of *full-window cumulative energy* under these assumptions is

$$
\frac{0.99·0.98}{1.01}\min_{l/0.98\le v_i\le h}
\frac{\sum x_i v_i}{\sum y_i v_i}.
$$

A smaller control voltage than $l/0.98$ can be raised there without increasing the minimal numerator. At a trial ratio $z$, minimize $\sum(x_i-z y_i)v_i$ by setting $v_i=h$ when $x_i/y_i<z$, otherwise the low endpoint. Sorting once and checking all prefixes therefore gives the exact minimum. This is a sensitivity calculation. The voltage and charge errors were chosen for the test. They are neither measured nor confidence limits.

| Negative rating, mAh/g | Cycles reported | Stressed lower ratio vs liquid under pressure | vs ordinary gel |
|---|---:|---:|---:|
| 450 | 1,000 | 1.0397 | 0.9991 |
| 600 | 600 | 0.9863 | 1.1467 |
| 900 | 400 | 0.9963 | 1.1837 |

At equal mass **none clears both controls** in this stress. Multiply by control mass / Upy mass to compare energy per carried mass. In the highest-loading case a total liquid-system mass penalty above **0.372%** suffices against the liquid control, about 0.137 g if both bare masses were 36.75 g. Pressure hardware could cause such a difference. Changed fill, enclosure and thermal support could reverse it. The 450 and 600 cases differ in protocol and chemistry. Missing paired values are omitted. [All six comparisons](gel.csv)

**Independent voltage challenge.** Supplementary Fig. 19a gives a first discharge curve for the 900 material. We estimate **11.44 Wh** to 2.5 V, **9.95 Wh** to 3 V (reading stress 9.54–10.41) and 8.61 Wh to 3.2 V. The total return of 3.296 Ah is within 0.2% of the first Fig. 5c point, which does not establish identical protocol or specimen. The usable 3 V energy permits **33.16 g** at 300, **39.79 g** at 250. Inferring a mass from the rating with a hypothetical nominal 3.7 V gives **36.75 g**. The paper supplies no verified all-in mass for this computation.

The 400th cycle gives **2.7445 Ah**. At 36.75 g this would need **4.018 V effective** for 300. Even letting the last discharge take the best part of the upper first-voltage curve with 50 mV uplift and +1% on measured charge gives at most 10.258 Wh or **279.1 Wh/kg**. The 400-cycle average ceiling above 3 V is **293.8 Wh/kg**. At 2.5 V the average ceiling rises to 302.8. The bound depends on the stated voltage envelope, which later measured traces could reject. [Window limits](gel_window.csv) · [Mass inferred at other nominal voltages](pressure_free.csv)

An independent component sum gives **36.87 g** assuming 210 mAh/g CAM, all injected electrolyte retained and the allocations in [sources](sources.md). First 3 V output then corresponds to **269.8 Wh/kg**. Even with 230 mAh/g CAM the upper first result reaches only 295.6 if all fill stays. The optimistic combination 230 mAh/g and only 75% fill retained reaches 303.1 centrally with just 0.34 g to spare. There is no evidence that reducing fill or changing CAM preserves these curves. [Mass scenarios](gel_inventory.csv)

## Decision

Prioritize a **weighed, instrumented comparison of the existing gel and liquid controls** over another claim based on the slow high-loading Si activation. The gel case has real 400-cycle charge evidence, and enough first-cycle energy to test 250. Require at least **9.22 Wh above 3 V on cycle 400** at 36.87 g, a measured cumulative Wh/kg advantage over both controls including fixture and thermal mass, and a separate accounting of temperature-control energy. At the observed late capacity, that threshold requires 3.36 V effective. Include cell-level dispersion, mass before and after formation, individual terminal curves, pressure histories, leakage and swelling. Reject the late target if directly integrated energy falls short. For a sulfide-only program, demand measured 50 °C cycle-20 voltage, actual travel and pressure conformity before further mass optimization. None of these comparisons validates safety, lifetime or operation of a changed cell.
