# F19 · Does stabilization deliver useful oxygen-redox energy?

**Research decision.** Prioritize one experiment on the **wash liquid** from a tungsten-treated Li-rich oxide, paired with a matched heat-only control. The high-value question is how much lithium leaves with tungsten, what keeps the remaining material active, and whether the *same mass of starting powder* now delivers more energy. A second treatment using thiourea gives a large first-discharge gain but provides a warning against using fitted surface oxygen percentages to rank treatments.

This is a reanalysis of published half-cell data. Both groups already made the materials and reported improvements. All energies below are Wh/kg of reported **active powder**, integrating positive potential vs Li unless stated. None measure packaged energy, a new material, transferable process superiority or patentability.

[Water, tungsten and lithium balance](wash.md) · [Thiourea, XPS and charge balance](mechanism.md) · [Earlier sulfate examples and claims](sulfate.md) · [Source audit](sources.md) · [Exploratory plan](PLAN.md)

![Two tests of first discharge energy. Washing improves the pretreated series and harms plain oxide. The preferred thiourea dose depends on the discharge cutoff.](energy.svg)

The bars show adverse measurement scenarios. Between-batch variation is unknown. Each panel has its own controls and voltage window.

## 1. Washing after tungsten treatment

[Ying et al.](https://doi.org/10.1126/sciadv.aei9538) already report that washing after coating and heating helps, whereas washing the original oxide harms capacity. Their explanation includes removal of Li₂WO₄, surface spinel formation, W incorporation and mitigation of Li⁺/H⁺ exchange. The new checks use the **size** of the energy interaction, the wash stoichiometry, and an extreme mass-only alternative to test what the controls establish.

| Initial discharge to 2.2 V, 25 °C | Change in mAh/g | Change in Wh/kg | Wide monotone energy bracket |
|---|---:|---:|---:|
| Wash after tungstate + heat, Fig. S16 | +23.2 | +85.9 | +0.3 to +171.4 |
| Wash plain oxide, Fig. S17 | −53.9 | −203.7 | −267.2 to −139.5 |
| Difference of the two wash responses | **+77.0** | **+289.6** | **+139.9 to +438.6** |

[Results](wash_effect.csv) with obscured orange segments omitted, ±5 horizontal and ±2.5 vertical pixels on the defined reading grid. The +0.3 lower edge for the treated arm alone is marginal. The large interaction is mostly the penalty on the plain oxide. It compares two process histories. The tungsten, extra thermal treatment and solution preparation are confounded.

- **Measured composition.** At fixed Mn, Table S2 implies 4.57 Li lost per W removed. Li₂WO₄ alone requires 2. The nominal excess is **0.915 mg Li per g** of unwashed powder on an illustrative oxygen basis. Independent shifts of only 0.49% in the Mn-normalized assays can erase this residual. A new measurement can decide the issue.
- **Site normalization.** Table S2 fixes Mn even though the atomistic model substitutes Mn. Correcting this shifts the [apparent Li loss per W](wash.md#is-the-measured-composition-a-two-li-vacancy-substitution) from 2.32 to 4.55 under that restricted model. The reported Ni increase is too large even for mixed replacement at the printed centers. About ±1.78% tolerance in the normalized ratios restores feasibility for washed powder. Vacancy counts remain unresolved.
- **Mass normalization.** Removing just inert material at unchanged total returned charge requires 12.6% powder mass loss at the trace centers, at least 7.1% under the wide endpoint reading. Removed W as Li₂WO₄ accounts for 1.35% at nominal oxygen and at most 2.10% even using cation mass alone, conditional on conserved Mn and the reported analyses. Moisture, other leachates, host loss or mass calibration can still change the inference.
- **Independent extraction.** Fig. 2A yields 558 and 683 Wh/kg for plain and washed W oxide. This agrees with the SI controls within 1 Wh/kg at the center estimates. The main figure appears to show the same endpoints. It supplies an independent readout check, with no increase in experimental sample size.

## 2. A capacity optimum can miss the delivered-energy optimum

[Jin et al.](https://doi.org/10.1038/s41467-026-75215-1) identify 2% as their preferred treatment. [Integrated first profiles](profiles.csv) distinguish whole-window output from high-voltage output. The SI labels are nominal percentages. The documented 2% is 0.04 g thiourea per 2 g starting oxide. Final retained mass and sulfur speciation are unknown.

| Nominal treatment | Charge, mAh/g | Discharge, mAh/g | Average V | Wh/kg to 2.5 V | Wh/kg above 3.5 V |
|---|---:|---:|---:|---:|---:|
| 0% | 187.35 | 141.37 | 3.665 | 518.1 | 390.1 |
| 1% | 260.86 | 216.67 | 3.642 | 789.1 | **524.0** |
| 2% | 259.34 | 220.19 | 3.621 | **797.4** | 505.9 |
| 3% | 246.81 | 208.15 | 3.625 | 754.5 | 482.9 |

**1% beats 2%** for stopping voltages between 3.262 and 4.126 V vs Li on the two reported first discharges. With an approximate 0.62 V subtraction for Li–In terminal energy, the corresponding cutoff interval is 2.632–3.503 V vs Li–In. At 3.65 V vs Li the positive energy difference is +23.5 Wh/kg, still +7.9 at the adverse ±5 mV and ±1% independent scale limits. At 2.5 V the nominal 2% advantage disappears within those errors. See [crossings](windows.csv) and [sensitivity](stress.csv).

**Do not switch a cycling program to 1% on this evidence.** At 0.2C, after two activation cycles, the [100th capacities](dose_rates.csv) are 168.56 and 192.99 mAh/g for 1% and 2%. Across the 100 measurements the 1% arm would need 9.64% higher capacity-weighted mean voltage to tie full-window energy. Matched aged voltage traces are missing. The 2% series wins capacity in every reported rate block. At 2C, moving from 7.13 to 15.28 mg/cm² *reduces* mean areal output from 0.743 to 0.620 mAh/cm², with no overlapping reported point values. Applied areal current also changes from 3.57 to 7.64 mA/cm². See [loading](loading.csv).

**Capacity and voltage move differently.** At 2% versus plain the first positive-energy gain of 279 Wh/kg partitions into +287 from capacity and −8 from mean voltage. In the separate operando cells the gain of 222 partitions into +213 and +9. The voltage effect changes sign. For the 2% 1C series between cycles 100 and 500, capacity retains **98.9%**, whole-window energy **94.3%**, and energy above 3.5 V **74.0%**. Mean potential falls 160.5 mV. Without the corresponding aged untreated profiles, these numbers cannot establish how much fade the treatment prevents. [Decomposition](energy_parts.csv) uses the exact identity ΔE = mean(V) ΔQ + mean(Q) ΔV.

## 3. What to test in the lab

1. **Run the missing process controls.** Split independent powder batches across plain, water-only, solvent/pH + heat without W, and W + matched heat. Split each again for the wash or an unwashed control. Include matched drying, matched W-free alkaline wash and a pH-controlled water arm. Measure dry mass yield, recovery of Mn, Ni, Co, W and Li, speciation in wash and retained powder, and H uptake. [Decision thresholds](wash.md) separate leaching from simple dilution. Treat heating and wash history as explicit factors.
2. **Measure real useful energy.** Within each system, match positive active area, *input* oxide mass, current per area, pressure, counterelectrode inventory, electrolyte and carbon. Report energy against both output powder and input mass. Include separate W-free reheat controls before inferring a W effect. Repeat the 1% vs 2% thiourea comparison at the intended discharge endpoints, at realistic loading and over life. A high-voltage stop shortens cycling and can change later traces. Run it prospectively.
3. **Demand oxygen-specific evidence.** Tag lattice oxygen and quantify gas, trapped oxygen and isotope transfer to the electrolyte alongside bulk redox and metal valence. Oxygen suppression and increased usable oxygen-redox charge are different outcomes. Obtain sample logs first. [The O 1s source blocks and the figure assign opposite treated states](mechanism.md). Even after following the figure, the extra fitted swing changes sign under a reasonable denominator change.
4. **Validate with a limited Li inventory.** The published Li–In counterelectrodes can supply Li. The [earlier sulfate series](sulfate.md) shows why increasing initial coulombic efficiency need not mean more usable lithium remains. Require paired full-cell traces with the same finite negative, charge budgets and elapsed time, no uncounted prelithiation, and interval estimates across independent batches before advancing a formulation.

No experiment, cell operation, upload of source documents, or legal analysis was performed here.

## Reproduce

Python 3.12 and NumPy 2 suffice for local checks. Full replay adds openpyxl, PyMuPDF and Pillow. Run from this directory.

```sh
python3 -B test_redox.py
python3 -B replay.py
python3 -B replay.py /external/empty-cache --fetch
F19_REDOX=/external/empty-cache python3 -B test_redox.py
```

The first command explicitly skips the optional source case when no cache is given. The second verifies derived calculations and the figure from checked-in summaries. The third verifies source hashes and regenerates comparisons in memory. The fourth includes the full source case. For deliberate regeneration use `python3 -B replay.py /external/cache --write`. [Provenance, credit, dependencies, precision and optional claim replay](sources.md).
