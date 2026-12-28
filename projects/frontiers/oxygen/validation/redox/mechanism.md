# What does the thiourea treatment change?

[Overview](README.md) · [Data audit](sources.md) · [Chemistry](chemistry.py) · [Spectra](spectra.py) · [Electrochemistry](electro.py)

[Jin et al.](https://doi.org/10.1038/s41467-026-75215-1) already report a Mn-rich spinel layer, a roughly 0.7 nm S-containing region by electron microscopy and EELS, sulfate, sulfite and C–S–C signals by XPS, and improved performance with a halide catholyte. Their mechanism combines faster transport with suppression of interfacial oxidation and enhanced oxygen redox. The calculations here test narrower alternatives.

## 1. Is the newly added material itself sufficient?

The 2% treatment raises first charge from 187.35 to 259.34 mAh/g. Of this change, +77.53 occurs above 4.4 V and −5.54 below. The large plateau increment is consistent with greater activation. High potential also permits parasitic charge. The gain in returned capacity is 78.82 mAh/g.

The phase model uses the reported diffraction estimates f₀ = 0.023(5) and f₂ = 0.102 by weight as though absolute, with all spinel LiMn₂O₄. Consider passive replacement of the original oxide by spinel plus a finite sulfur store. Assume the residual host does no better per gram than the bare nonspinel fraction. Give the bare spinel zero capacity. Allow each new spinel formula up to one electron on initial Li extraction or two on return from fully delithiated Mn₂O₄ to Li₂Mn₂O₄. Give all precursor S an independent eight-electron swing, formally −II to +VI, **without charging its mass against the host**. This overstates the plausible sulfur swing, particularly for already oxidized species. For reported charge or discharge q, mass yield Y in g per original g, precursor feed p in g/g, and F = 26801.48 mAh/mol,

```text
q_ceiling = (1−f) q_bare/(1−f₀) + f n F/M_spinel + 8 F p/(Y M_thiourea).
```

- [Electron test](electron_test.csv). At 2%, Y = 1 and nominal phases the first-charge ceiling is 243.66 mAh/g, **15.68 short**. The discharge ceiling misses by just 3.68. Charge could close by yield alone only for Y ≤ 0.782. Discharge could close for Y ≤ 0.939.
- At 1%, the spinel fraction is unknown. Maximizing the affine expression over f from zero to one puts charge at f = 0 and discharge at f = 1. Even this leaves **40.93 mAh/g** missing on charge. Discharge is inconclusive. The 3% test is inconclusive in both directions.
- **Counterexample.** Ying et al.'s separate LIC/carbon blank reports 45.1 mAh/g LIC charge and 7.2 discharge. Allow the entire amount as a differential in favor of treated Jin material, multiplied by Jin's catholyte/active ratio 40/60. This removes the nominal 2% discrepancy in both directions. The 1% charge discrepancy remains ≥6.74 mAh/g over Y = 0.9, 1.0, 1.02 and f₀ = 0.018, 0.023, 0.028. LIC and LICF, carbon type and voltage history differ. This stress is **not an upper bound** for Jin.

Selective conversion of inactive areas, participation of carbon or nitrogen species, nonstoichiometric spinel, electrolyte turnover, water/heat activation or greater access to the host invalidate the restricted null. High-voltage access is a priority to test. The shortfall does not identify a new redox couple.

## 2. Where would the lithium go?

Treat the paper's reaction (3) as a schematic. To conserve Mn, converting two Li₂MnO₃ to one LiMn₂O₄ leaves **three Li** to account for. At 2%, per initial gram of oxide, let n = (Y f₂ − f₀)/M_spinel and s = 0.02/76.12 mol. Sinks Li₂SO₃ and Li₂SO₄ together can bind at most 2s Li. The model does not balance O, gas or electron flow and cannot predict which products form.

[Balance](lithium_balance.csv) at Y = 1 gives 0.437 mmol more spinel requiring 102 mg Li₂MnO₃. This exceeds the 40(8) mg separately resolved disordered impurity. The layered host itself contains Li-rich domains. If it supplies the balance, **1.311 mmol Li** leaves the converted regions, and **0.785 mmol** remains after the maximum sulfur sink. Even assigning every precursor C to Li₂CO₃ leaves 0.260 mmol. Retaining Li in the bulk, salt formation, changing phase stoichiometry or Li loss are distinct outcomes.

- A sole sulfur sink requires f₂ ≤ 5.47 wt% at Y = 1 or Y ≤ 0.536 at f₂ = 10.2 wt%. Alternatively, if a fraction x of the recruited Mn comes from a two-Li-per-Mn source and the rest from a one-Li-per-Mn source, the excess is n(1+2x). Closure requires x ≤ 0.101 at nominal values. This describes compositions, without assigning actual precursor phases.
- The apparent charge-minus-discharge gap shrinks by 6.83 mAh per input g at Y = 1. The residual Li after sulfur corresponds to 21.05 mAh/g. If 32.5% of that residual alone became additionally unavailable, it would consume the entire apparent inventory advantage under one Li per electron. At Y = 0.90 the threshold rises to 65.1%. Neither inactive Li nor irreversible loss is measured by this comparison.
- Test total dry yield, Li and S by bulk analysis, phase fractions using an internal standard, soluble salts and Li occupations. Include matched water-only and anneal-only blanks. The reported phase increase is a critical input, particularly if amorphous material changes the fraction of diffraction-visible mass.

## 3. Independent audit of the oxygen signal

Fig. S25 assigns panels a,b to bare charged/discharged material and c,d to treated charged/discharged material. The workbook group labels agree with that intended order. **The intensity traces themselves do not.** For each panel, compare the raw workbook count series with the plotted dark markers. Allow a separate intensity slope and offset per pair.

| Figure panel | Closest workbook block | RMS in pixels, same letter | RMS in pixels, best | Second-difference correlation, best |
|---|---|---:|---:|---:|
| a | a | 4.13 | 4.13 | 0.888 |
| b | b | 2.28 | 2.28 | 0.929 |
| c | d | 27.89 | 2.32 | 0.932 |
| d | c | 28.65 | 3.12 | 0.943 |

[All matches](assignment.csv) · [36 registration stresses](perturbations.csv). Each of the 24 assignments is scored under every stress. Both criteria always select abdc. The RMS runner-up is at least 15.6 pixels worse. This establishes a mapping conflict, without deciding which sample was charged. The authors' response Fig. R8 repeats the figure's state assignment. It supplies no independent sample log.

[Component areas](O1s.csv) use the supplied backgrounds and four fitted curves, numbered from the lowest binding energy. The second, p₁, corresponds visually to the oxidized oxygen assignment. Its fraction of total fitted area is 24.33%, 17.46%, 26.41%, 37.35% in workbook order. The paper gives 24.3%, 15.9%, 37.3%, 26.5% in panel order. Panel b's 15.9% is unreproduced by this integration. Peak constraints, line shape assignments and the exact normalization would need verification.

To isolate the effect of counting higher-binding-energy surface signals, use p₁/[p₀+p₁+λ(p₂+p₃)]. Compare charged minus discharged fractions and subtract the corresponding bare swing. [Results](swing.csv) in percentage points follow.

| Treated order | All components, λ = 1 | Two components, λ = 0 |
|---|---:|---:|
| Workbook labels c then d | −17.81 | −18.25 |
| Figure traces d then c | +4.07 | −0.76 |

The second row crosses zero near λ = 0.088. The published percentages themselves imply +2.4 points. The two-peak normalization is motivated by comparing the assigned species with lattice oxygen. Ying Fig. 2B uses a ratio r to lattice, equivalent to r/(1+r) as a two-component fraction. The separate W material shows larger [charged signals](depth.csv) at estimated 30 and 60 nm. Neither that contrast nor a retained surface signal at discharge establishes reversible electron count. Different attenuation, surface products, low coordination, sputter damage, state of charge and nonunique fits matter.

## 4. Is there still evidence for a protected interface?

The source spectra support a difference in aged interfacial chemistry, subject to the referencing issue below. Compare the **raw** Cl 2p and In 3d envelopes after 200 cycles at 0.2C with fresh LICF in S28. Fit an intensity multiplier per element and a common energy translation for both elements. Minimize the equally weighted sum of squared residuals normalized by each spectrum's squared norm. Then allow independent shifts as a diagnostic for a shared charging offset.

[Alignment](alignment.csv) gives a relative root error of 0.318 for the aged bare composite versus 0.062 for the aged treated one. Separate shifts reduce these to 0.156 and 0.050. The optimal In minus Cl shifts are −0.49 and +0.07 eV respectively, unchanged on the search grid under two backgrounds and two windows. The treated envelopes resemble the fresh salt more closely. Matrix effects, differential charging and compositional differences remain possible.

There is a second reference issue. The [Fig. 4k color peaks](graphic_axis.csv) read **1.95–2.01 eV higher** on the displayed axis than their corresponding workbook curves. Four labeled ticks and the cyan (upper, bare) and green (lower, treated) crests give the same discrepancy at all three color thresholds. Cyan is annotated In₂O₃ and matches the *lower*-binding-energy pair by position relative to green and by height. A common shift preserves within-figure differences, while comparison to fresh salt requires consistent referencing. The envelope test above explicitly uses the workbook axes. Confirm the original calibration and figure export.

The [fitted In doublet](doublets.csv) near 445.9 and 453.5 eV in aged bare composite is close to the reference LICF doublet at 445.87 and 453.37 eV, and treated at 445.9 and 453.4 eV. A second bare pair near 445.3 and 452.9 eV is shifted lower. The main text associates 446.0 and 453.5 eV with new In₂O₃. The same-study reference makes that identification by energy alone problematic. Obtain matched oxide/halide standards and raw alignment logs. Reported SIMS fragment changes are additional qualitative evidence, without lattice-origin isotope identification.

## 5. Transport and charge controls

During the [three visible GITT pulses](pulses.csv), bare minus treated loaded voltage rises from 29.4 to 42.8 mV. After each hour rest the differences are +0.6, −1.2 and −1.8 mV. This suggests a large dynamic component. For a simple transferable linear increment, predict ΔV(rate) = ΔV_rest + rate/0.05C × (ΔV_loaded − ΔV_rest). Conditional on pulse registration, at 125 mAh/g this gives 58.2 mV at 0.1C versus 2.48 observed, and 81.24 mV at the operando profile's implied 0.14C versus 123.19 observed. Across all ±one-pulse alternatives the 0.1C overprediction exceeds 39 mV. The cells differ, rests need not equilibrate and equal charge need not imply equal composition.

The two long-term treated series show early activation, discussed by the authors in the peer response following Fig. R19. Their explanation involves improved access in a manually mixed composite. [A CE reconstruction](ledger.csv) tests whether the change can be interpreted as a monotonically increasing lost-charge inventory. At reported discharge capacity q and CE in percent, sum q(100/CE−1). The apparent cumulative gap peaks by cycle 12 at 124.2 mAh/g for Fig. 2g and by cycle 21 at 146.0 for S31. From these respective peaks to cycle 500 it **falls** by 64.1 and 90.2. Independent ±0.005 mAh/g and ±0.005 percentage point rounding leaves declines of about 60.6 and 86.8 at the most favorable edge. Treating the entire column as charge instead gives declines of 64.8 and 91.0. The cumulative cycle 1–500 gaps remain positive. A persistent correction to CE of −0.090 and −0.134 percentage points over those late intervals erases the respective declines. This is sensitive to integration bias, transient Li storage, counterelectrode supply and side reactions. Verify absolute current calibration, cutoff synchronization and endpoint Li inventory before assigning delayed recovery.

## A falsifiable oxygen criterion

The [incremental scale](discriminator.csv) at Jin 2% is 2.941 mmol electrons/g, equivalent to a 0.464 change per nominal Mn if Mn alone paid it. For **over half** to be extra reversible oxygen charge requires over **1.470 mmol e⁻/g** beyond cationic change, sulfur and other reversible processes. The four-electron equivalent of that threshold is 0.368 mmol O₂/g. It is not a gas forecast. For the Ying wash contrast the analogous half threshold is 0.432 mmol e⁻/g at central capacities.

Use identical potentials and matched passed-charge checkpoints. Measure transition-metal valence change across discharge, calibrated bulk oxygen speciation and trapped oxygen, lattice-isotope gas and solid electrolyte products, sulfur states, and catholyte/carbon blanks. A residual interval below the half threshold, or a gain that vanishes with matched heat and current, rejects a majority oxygen attribution under the stated ledger. A large residual alone would remain unassigned until independent oxygen accounting closes.
