# How much surface can half a percent of phosphate protect?

[Full-cell energy below the device voltage limit](extension/) · [Working C meter](instrument/) · [Measured converter benchmarks](converter/) · [Four-step module comparison and branch meter](bench/) · [Transfer delay and conventional comparators](transition/)

F19 · Oxygen storage · Independent reanalysis of published experiments

**Reject a 10 nm dense coating on every submicrometre grain at the proposed dose. Keep a thinner treatment and an aggregate-only treatment as distinct experiments.** A 0.50 wt% AlPO₄ inventory on smooth 0.50 µm zirconate-bearing particles supplies just **0.69 nm**. A 10 nm shell on those spheres needs **7.49 wt%**. The same 0.50 wt% could coat the exterior of a smooth 9.6 µm aggregate to 13.3 nm.

A working alternative already exists. Replacing some LiPF₆ with two oxalate salts strongly outperformed a matched control in lithium-rich oxide cells with lithium metal. In a separate graphite pouch containing that formulation, charging excess grew late in cycling even while capacity looked nearly flat. The inferred excess over the last ten cycles exceeded what oxidizing the carbon in both salts once could supply by **at least eightfold** under the primary reading allowances.

These calculations use other teams' data. No experiment located here combines the precise [F14](../prototype/) internal zirconate structure and an assayed AlPO₄ layer. Neither the combination nor its proposed improvement has been demonstrated. The results below address different materials and different limits.

![Shell dose by particle diameter and net charge in successive ten-cycle blocks](overview.svg)

[Methods and replay](methods.md) · [Sources and prior art](sources.md) · [Shell limits](shells.csv) · [Matched cells](matched.csv) · [Charge windows](windows.csv) · [Carbon budget](salt_budget.csv)

## 1. What changes when the liquid reaches inside an aggregate?

[Li et al.](https://doi.org/10.3389/fchem.2020.00597) report a roughly 10 nm layer on Ni-rich NCM particles, with a surface assay around 0.5 wt%. The [F14 recipe audit](../prototype/) found a nominal feed ceiling closer to 0.16 wt% from the approximate reagent masses. Neither number establishes the layer thickness on another powder.

We compared scale bars and projected widths in Li Fig. 3b and [Zhang et al.](https://doi.org/10.1038/s41467-021-23365-9) Supplementary Fig. 5c,d. The two low-magnification objects have similar widths, roughly **8–10 µm**. In the higher-magnification view of the Zr-bearing powder, five selected features span **0.30–0.49 µm**. These [illustrative chords](chords.csv) establish the relevance of two size scales. They cannot determine a size distribution, exposed area or precursor penetration.

| Idealized Zr-bearing core | Complete shell at 0.16 wt% | At 0.50 wt% | Dose for 10 nm |
|---|---:|---:|---:|
| 0.30 µm grain | 0.13 nm | 0.42 nm | 12.82 wt% |
| 0.50 µm grain | 0.22 nm | 0.69 nm | 7.49 wt% |
| 1.00 µm grain | 0.44 nm | 1.39 nm | 3.67 wt% |
| 9.60 µm aggregate | 4.26 nm | 13.30 nm | 0.38 wt% |

The calculation uses an estimated crystal density of 4.36 g/cm³ for Zhang's oxide and 2.618 g/cm³ for crystalline AlPO₄. Even a favorable 5.0 and 1.6 g/cm³ pair supplies only 2.59 nm on a 1 µm sphere at 0.50 wt%. Dense coverage of an aggregate exterior becomes possible at 7.22 µm in the reference model. Roughness and open porosity consume that margin.

**A direct experimental rejection rule** follows from volume conservation. At 0.50 wt%, a dense 10 nm film can cover at most **0.191 m² per gram of core** under the nonoverlapping surface model. If the measured area reached by precursor is larger, the dose cannot coat it all to 10 nm. Local thick patches, a mixed reconstruction containing substrate material, a porous layer, or coating only an exterior remain possible.

## 2. What worked in published cells?

### Coated Ni-rich oxide with graphite

We read Li Fig. 9, comparing prismatic graphite cells at 1C from 2.75 to 4.35 V. The test cathode was AlPO₄-treated LiNi₀.₇Co₀.₁₅Mn₀.₁₅O₂. This host differs from F14.

| Temperature and cycle | Treated vs pristine, mAh/g | Gap after adverse plot readings, mAh/g |
|---|---:|---:|
| 25 °C, 300 | 164.3 vs 152.5 | +6.2 to +17.4 |
| 25 °C, 400 | 154.5 vs 138.7 | +11.0 to +20.6 |
| 55 °C, 300 | 157.9 vs 144.9 | +8.5 to +17.3 |

The early traces slightly favor pristine material, with overlapping reading ranges. The late ordering survives even adding a further 0.5% inactive mass to the treated denominator. Absolute capacity alone cannot establish a discharge energy gain. At 55 °C, cycle 300, a treated-to-pristine mean voltage ratio above 0.9452 would suffice over the chosen bands.

**Reporting check.** At 55 °C the [terminal-to-start ratios](retention.csv) read about 89.4% treated and 80.8% pristine. The article reports 81.1% and 70.1%. Both fall outside our plot bands. A different denominator, specimen or data reduction could explain this. Use the matched absolute comparison pending the original logs. At 25 °C both 400-cycle text values fit the bands. The abstract mentions 300 cycles where the body uses 400.

Li's separate half-cell impedance fits show an initial charge-transfer resistance penalty, 34.85 versus 20.23 Ω, followed by 191.0 versus 824.6 Ω on cycle 50. This supports testing impedance growth. The coating, aqueous exposure and thermal treatment were not individually isolated.

### Lithium-rich oxide with a dual-salt electrolyte

[Chen et al.](https://doi.org/10.1002/advs.202524384) used Li₁.₁₂Mn₀.₄₉Ni₀.₁₆Co₀.₁₆O₂ as reported. Their C-BP formulation replaces 0.2 M of the 1.2 M LiPF₆ control with 0.1 M lithium bis(oxalato)borate (LiBOB) and 0.1 M lithium difluorobis(oxalato)phosphate (LiDFOP). The solvent is EC/DMC/EMC, 1/1/1 by volume.

| Matched Li-metal experiment, 2.0–4.8 V | Cycle | C-BP vs control, mAh/g | Smallest gap in plot bands |
|---|---:|---:|---:|
| Fig. 2d, 1C after activation | 150 | 224.1 vs 136.6 | +70.0 |
| Same | 300 | 224.9 vs 43.1 | +163.9 |
| Same | 500 | 216.0 vs 14.1 | +186.1 |
| Fig. 3g, 15 mg/cm², 50 µm Li, 0.2C/0.5C | 40 | 238.4 vs 97.8 | +117.7 |

If the capacities denote discharge on the same mass basis, assigning every discharge increment of C-BP 2.0 V and every control increment 4.8 V still leaves a **180.8 Wh/kg of positive material** advantage at cycle 300. This cutoff bound gives no cell-level specific energy. At high loading on cycle 40 the same extreme test is inconclusive. A C-BP mean above 2.322 V would suffice even against control at 4.8 V.

Two physical measurements help distinguish explanations.

* In first-charge differential electrochemical mass spectrometry at 0.2C, [integrating the plotted CO₂ outlet signal](co2.csv) over hours 2.0–3.5 gives about **23 vs 376 nmol**. The arms remain separated under a broad baseline and missing-column stress. Matching 4.49–4.55 V gives 24 vs 306 nmol centrally, but the stressed ranges overlap. Gas delay, electrode mass and calibration remain unresolved. This comparison cannot establish preservation of lattice oxygen.
* In [floating-current tests](holds.csv), integrating interior 19-hour portions of three 24-hour holds at 4.8, 4.9 and 5.0 V gives **458 µAh less charge** for C-BP across the three windows, with 319–598 µAh under plot stress. These holds include relaxation and host currents. They are separate from the pouch experiment.

The authors also observed a thinner interphase and less transition metal on Li. However, Li plating and stripping changed in their symmetric-cell controls. The electrolyte can affect both electrodes. The lithium-metal comparisons cannot allocate causality to oxygen scavenging, or even to the positive electrode alone.

## 3. What the graphite pouch adds

Chen Fig. 3h shows one C-BP graphite pouch trajectory, 30 °C, 2.0–4.6 V, nominal 0.2C charge and 0.5C discharge. Its control in Fig. S20 swelled and shows a different initial protocol with rest and rate changes. There is no matched 50-cycle graphite control in those panels.

* **Capacity and efficiency diverge.** From cycles 31–40 to 41–50, mean indicated capacity moves from 3.183 to 3.148 Ah. Mean coulombic efficiency falls from 98.50% to 95.32%. With capacity read as discharge, inferred charge in minus charge out rises from 0.485 to **1.551 Ah** per ten cycles. The stressed upper estimate for the earlier block, 0.816 Ah, lies below the later lower estimate, 1.201 Ah.
* **Reference matters.** The cycle-50 value is about 83.4% of cycle 4 and 68.9% of cycle 1. The reported 83.3% is consistent with the former. The first plotted efficiency exceeds 100%, which warrants checking formation history, pairing and raw cycler files. We kept it.
* **Energy depends on rate and age.** Integrating the separate typical 0.1C Fig. S19 trace gives [3.571 V and 279.1 Wh/kg](energy.csv). Halfway voltage is 3.607 V, near the reported 3.61 V. Wide plot allowances include 3.61 V and 282.5 Wh/kg. The voltage statistic needs confirmation. At the plotted cycle 50, even assigning 4.6 V to all recovered charge yields **at most 254.6 Wh/kg** under the primary pixel and mass allowances. This comparison mixes rates and cannot isolate aging.

### A test of one possible origin of the extra charging

Assume conventional efficiency and the indicated 1.80 g/Ah fill per 4.5 Ah, at 1.268 g/mL. Together the two salts supply 1.278 mmol of formula units. Each has four oxalate carbons with formal oxidation state +3. Oxidizing all four to +4 once supplies **0.137 Ah** across the entire cell, even if none had been consumed previously.

Across two capacity conventions and one lagged pairing, the lowest primary adverse estimate for cycles 41–50 is **1.137 Ah**. Supplying this by single-pass carbon oxidation would require **67.3 g** of fresh formulation at its reported concentration, versus an entire pouch mass around 57.5 g. The 8.1 g fill inferred from reported E/C and nominal capacity sets the relevant budget. Even a deliberately generous 21-electron-per-salt average gives 0.719 Ah. That stronger rejection fails with sufficiently adverse marker or efficiency errors. The carbon-only rejection survives a full marker-radius stress.

This rules out **one direct charge source** under the stated assumptions. It leaves room for useful early passivation, redox shuttling, other electrolyte reactions, electrode inventory shifts, loss of lithium, parasitic leakage or metrology errors. The ledger cannot measure irreversible lithium loss. The original authors proposed interfacial protection, which does not require the additives to carry this late charge.

## 4. A specific experiment to advance or stop

Test **area-adjusted phosphate deposition** on the [F14 Li₁.₂₁Ni₀.₂₈Mn₀.₄₉Zr₀.₀₂O₂ core](../prototype/), alongside its Zr-free control. A 0.60 nm planar-equivalent target is an engineering choice within the high-dose budget on a 0.50 µm scenario. It specifies mass per area, with no assurance of continuity.

1. Determine the area reached under the actual wetting and mixing schedule. Pair gas adsorption with liquid uptake, tracer penetration, and cross-sectional Al/P maps. At 2.75 m²/g set a **measured deposit target of 0.432 wt%** or 35.4 µmol P/g core. At 0.50 wt% input this requires at least 86.4% retention. Above 3.184 m²/g even complete retention misses 0.60 nm. Use [the area schedule](area_plan.csv) and verify the dose by digestion and elemental assay. Quantify secondary phases, depth, residual lithium and the internal zirconate ordering after annealing.
2. Start with F14 sequential aqueous Al nitrate and diammonium phosphate deposition followed by its 700 °C oxygen anneal. Compare untreated, wet/thermal sham, fixed F14 doses, area-adjusted dose, and exterior-confined deposition at equal measured mass. Use powders with at least two different exposed areas. Block comparisons within each lot. Include Al-only and phosphate-only controls. A chemistry change with no coating-depth change warrants testing substrate reconstruction.
3. In a separate crossed electrolyte comparison, run 1.2 M LiPF₆, single 0.1 M replacements, and the C-BP double replacement. Hold total lithium salt molarity fixed. Include LiPF₆ dilution controls. At 0.250 Ah/g core and 1.80 g/Ah, LiDFOP supplies [35.5 µmol P/g](donors.csv), close to the coating target. This matches **added donor inventory** only. LiPF₆ also supplies P, and equal atoms need not form equal films.
4. Pair finite-lithium graphite cells with matched Li-metal, symmetric and three-electrode controls. Match formation, potentials, loading, electrolyte inventory and time at high voltage. Record both current integrals, full discharge energies, pressure, calibrated isotope-resolved gas and independent cyclable lithium inventory. Use qualified facilities with pressure and temperature stops. Randomize at least three independent batches with three cells per arm per batch for a pilot. Size any confirmatory trial from between-batch variation.

**Evidence for an unexpected benefit** would require a reproducible coating-by-core interaction beyond each treatment alone. Predefine the difference in coating-induced reductions of net imbalance on Zr and Zr-free cores. Require a positive batch-level lower confidence bound, at least halved positive imbalance versus Zr sham, at least 95% of its integrated cycle-300 discharge energy per gram of treated powder, and retained voltage advantage over equivalently treated Zr-free material. Check for hidden charge cancellation and independently verified lithium loss within budget. If the area-adjusted arm cannot beat a fixed-dose treatment across lots, drop the area-adjustment claim. If only Li-metal cells benefit, stop graphite transfer. A broad Zr/phosphate idea already faces [direct prior art](sources.md).

Run `python3 -B test_validation.py -v` offline. The [replay procedure](methods.md) also regenerates the evidence from four hash-checked public files.
