# F18 extension · A magnesium cathode can return to the right total in the wrong arrangement

**A single diffraction peak identified a useful time to stop a published MgCrMnO₄ discharge.** A simple replay chose 29.78 h from the start of the run. At 33 h the fitted total cation signal was essentially the same, yet the two main crystal sites had each changed by about 0.08 Mg equivalents per formula. We also found a failure mode for a peak-based cutoff and a way to test for it.

[Yin et al.](https://doi.org/10.1021/jacs.1c04098) already described reversible and overdischarged stages, and a further partial charge that failed to restore the original structure. Our work tests a retrospective control rule against their time series, compares two structural refinements, and specifies the precision required to detect a **false return** produced by a mixture of states. There is no new cell experiment here. The numerical ambiguity in [the earlier chloride study](../README.md) remains open.

![Independent readings of the 440 peak and site occupancies during the MgCrMnO4 discharge](sites.svg)

## Two times that the total cannot distinguish

The authors measured high-temperature operando X-ray diffraction at 95 °C with an activated-carbon counter and 0.1 M Mg(TPFA)₂ in triglyme. The current reversed at 25 h. The signal Mg* measures scattering on a site, reported in equivalent Mg atoms. One Mn atom can contribute roughly as much as two Mg atoms. The authors fixed site 16d in their principal model after examining a fit that allowed it to vary.

| Time from start | Change on 8a | Change on 16c | Change in sum, 16d fixed | Change in sum, 16d free |
|---|---:|---:|---:|---:|
| 25 h | −0.195 | +0.069 | −0.126 | −0.170 |
| 29.78 h | −0.002 | +0.001 | −0.001 | −0.053 |
| 33 h | −0.083 | +0.082 | −0.001 | −0.014 |
| 42.5 h | −0.127 | +0.155 | +0.028 | +0.008 |
| 46.6 h | −0.066 | +0.063 | −0.003 | −0.020 |

All changes are per formula relative to the first two hours within the respective fit. The first two columns are from the fixed model. [Full states](states.csv) · [Digitization stress](location_stress.csv).

**At 33 h the changes on 8a and 16c almost cancel.** Across both refinement choices, three color masks, three time windows and ±0.2 h timing perturbations, the larger site change stayed above 0.080 while the absolute total change stayed below 0.018. The two fitted totals at 29.78 h disagree materially. The exact match of the two times in the main plot is at the precision of the digitization. No claim of equal true Mg inventories follows. A charge counter or bulk metal assay misses internal redistribution.

## Can one peak flag the return?

Read the horizontal midpoint between the two wings of the 440 diffraction line from the stacked experimental patterns. Take the median of the first two hours as reference. After a positive excursion of at least five image pixels on charge, flag the first recorded point back at or below the reference on discharge. Only the 440 trace and current reversal enter this rule. We scored it against the separately digitized 8a and 16c signals, using the larger absolute departure from the initial values. These figures use the same specimen and diffraction data. This is a retrospective comparison with shared errors.

| Decision | Time | Nominal discharge passed | Largest site departure, main fit |
|---|---:|---:|---:|
| Replace two-electron equivalent of apparent Mg removed | 27.47 h | 34.6 mAh/g | 0.070 |
| Authors' approximate −0.4 V transition vs carbon | 29.55 h | 63.7 mAh/g | 0.002 |
| First return of 440 midpoint | 29.78 h | 66.9 mAh/g | 0.002 |
| Continue to original discharge end | 42.50 h | 245.0 mAh/g | 0.155 |

The peak and voltage checks perform similarly here. Use the simpler voltage check if its reference is stable. Changing the recorded carbon voltage by an illustrative ±0.4 V moves the decision to 28.35–31.20 h. Changing the peak reading by ±2 pixels and adding half an hour of latency can also produce a 0.041 site error. The [control comparison](controls.csv) and [timing stress](peak_stress.csv) show why neither signal should run unattended. We saw the authors' stage assignment before developing the rule. [Analysis sequence](PLAN.md).

**What did the extra time buy?** After the peak trigger, another **178.1 mAh/g** passed. Assigning the net Mg* increase to two-electron Mg gives only **8.1 mAh/g** with 16d fixed or **16.7 mAh/g** with it free. The entire discharge gives 42.3 or 48.8 against 245.0. Counting 8a alone gives the wrong sign late in discharge. None of the tested branch reconstructions agrees with electrical charge within 10%. This supports testing an earlier stop. The discrepancy cannot be assigned quantitatively to a specific parasitic reaction. The beam samples part of the electrode, invisible or disordered material may react, and the Mg* conversion is conditional. [Capacity comparisons](budgets.csv).

## Why a peak crossing can also be false

[Kwon et al.](https://doi.org/10.1021/acs.chemmater.0c01988) independently reported consecutive pristine, contracted and expanded states with lattice parameters 8.3714, 8.3482 and 8.3928 Å. At Yin's wavelength these imply 440 shifts of +0.02280° and −0.02092° relative to pristine. A **constructed unresolved mixture** with 47.85% of the intensity from the contracted state and 52.15% from the expanded state puts the centroid exactly at pristine even though **neither component is pristine**. For equal-width Gaussian profiles, other mixtures with 44.6–47.0% contracted intensity also put the **wing midpoint** exactly at pristine. We solved for the equal-intensity outer crossings at several heights. The original experiments did not report these mixtures. [Centroid cases](mixture.csv) · [Wing cases](wing_aliases.csv).

**Use the width to reject a false return.** Let shifts of unresolved domains from the initial peak be d, weighted by their integrated intensity. Assume each constituent has the same finite intrinsic variance v₀ as the reference, including instrumental effects. If the combined peak has centroid shift μ and variance v, then

~~~
mean(d²) = v − v₀ + μ²
fraction of intensity with |d| ≥ g ≤ (v − v₀ + μ²) / g²
~~~

This uses variance addition followed by the second-moment inequality. For two components straddling zero with zero combined shift, v − v₀ is the product of their absolute shifts. Use background-corrected moments in a calibrated window with missing tails bounded. Use a lower bound for intrinsic variance and upper bounds for measured variance and absolute centroid shift. If domains narrow or important intensity is missed, the guarantee fails. A peak width at half height alone does not supply a variance.

For an engineering target take g = 0.02092°, the smaller absolute Kwon shift. Aim for at most 10% of diffracted intensity beyond g. With a centroid bound of 0.002°, the allowable **increase in root variance** is about **4.2–5.0%** for Gaussian reference widths estimated from the published overlay. A 15% tolerance could miss a 25% mixture. A center error above 0.00662° prevents this guarantee even at unchanged width. In 92 scans the RMS difference between our edge displacement and the Bragg-law shift from the full lattice fit was **0.00676°**. This is a discrepancy between two estimators, not a calibrated error interval. The plot cannot certify 90% recovery. [Precision budget](width_budget.csv) · [Angle comparison](angle_check.csv).

## Which independent measurement resolves the ion?

**Mass alone fails in the earlier example.** Two host MgCl⁺ have the same charge, atom totals and mass as one host Mg²⁺ plus one retained MgCl₂ if all material couples to the sensor. A deliberately naive fit of divalent Mg and whole MgCl⁺ to [Schick et al.](https://doi.org/10.1002/anie.202413058) gives an apparent 15.4% MgCl⁺ contribution from 19.5 g/mol-electron in their **chloride-free** Mg(TFSI)₂ deposition experiment. Just 0.0815 DME molecules per electron would give the same excess mass in a simple rigid-film model. This is a counterexample to transferring a mass-only rule. The authors study negative-electrode films, discuss trapped liquid and nonuniform growth and use dissipation information. [Four measured mass slopes and the failed fit](mass_trap.csv).

**A second scattering contrast worked on the starting powder.** Yin supplementary Table S1 reports separately fitted inversion, the fraction of swapped sites. X-rays alone have very similar fit residuals for proposed Mg/Mn and Mg/Cr swaps. Independent neutron and X-ray inversion estimates differ by just 0.0043 for Mg/Mn (0.1876 vs 0.1833) but 0.7834 for Mg/Cr (0.981 vs 0.1976). The discrepancy identifies which of two structural models is credible. It does not resolve the moving ion throughout the cell's cycle.

For future paired states, assume Cr is fixed and calibrate site changes X ≈ Mg + 2 Mn and N ≈ Mg − 0.694 Mn on common units. The latter uses the opposite signs of neutron scattering lengths. If simultaneous errors on the differences are 0.03 for X and 0.01 for N, inversion gives Mg error ≤0.0152 per formula in this idealized model. Just **1.34 µg net Mn exchange** in the nominal 0.316 mg cell can mimic 0.03 Mg* in the X-ray sum. Internal Mn transfer cancels in the sum only with equal effective weights and conserved totals. Measure dissolved and redeposited Mn and Cr. Validate contrast and attenuation on standards before interpreting site changes. [Design bounds](contrast.csv).

## Prototype and rejection test

Use a reference-calibrated diffraction cell with a narrow detector window on 440, an instrumental reference such as CeO₂, an independent voltage reference and a hardware current interrupt. Treat the return of the peak as a **sampling trigger**. Pause and acquire a full scan to check the centroid, excess variance, additional phases and 8a/16c redistribution. A broad return is inconclusive. Keep the fixture in a protected state and inspect it. No fast field controller has been demonstrated.

1. Blind the detector to mixtures of contracted, pristine and expanded powders. Include the calculated false returns, near-boundary states and temperature and pressure shifts. Reject a purity certificate if the recovered interval ever excludes a known intensity fraction.
2. On fresh matched loads, compare voltage, two-electron replacement and the peak trigger. Randomize cutoff strategy. Measure relaxation, next-cycle recoverable energy and structural retention. Require full-pattern confirmation before assigning a site transition. If the calibrated voltage control performs as well across counter loadings, abandon the extra hardware for that application.
3. Quench and pool separately replicated stops for neutron and X-ray measurements with sufficient material. Quantify any relaxation or phase change in transfer. Compare to whole-electrode chemical assays including the counter and washes. Reject the inferred Mg swing if exchange of other species, host loss or uncertainty can explain it. The spinel calibration cannot be transferred directly to the expanded TiS₂ gallery.

[Detailed source locations, prior work, limits and replay instructions](sources.md). This supports a methods experiment. There is no demonstrated capacity gain, validated battery controller or established patent claim.
