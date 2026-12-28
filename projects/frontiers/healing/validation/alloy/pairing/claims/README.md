# F17 · Which parts of the aluminum cathode proposal are already public?

28 December 2026 · [Voltage pairing](../) · [Patent comparisons](patents.md) · [Data and replay](verification.md)

**Keep Li₀.₇Mn₀.₄Ni₀.₂Co₀.₃Al₀.₁O₂ as a benchmark. Deprioritize a discovery claim for the powder, its general pairing with Si and sulfide, or summing voltage curves.** Toyota already published the exact oxide and a lithium-metal coin cell. Its [2026 continuation grant](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12525610) describes a battery with both O2 and O3 in a single particle, without either of the two voltage minima in the 2024 grant. Other groups already model blended electrodes and integrate positive minus negative potential. This is an engineering review of public records. It cannot establish patentability, legal scope, validity or freedom to operate.

The open question is experimentally narrow. Can a protected, high-loading mixed-phase positive retain its voltage against preloaded silicon with very little mass available for ion transport? The [three nearest solid positive recipes](patents.md#solid-positive-controls) place this question on either side of the mass limit. None supplies a matched full-cell demonstration with these two electrodes.

## A small cost could erase the entire margin

In the [parent calculation](../methods.md), the positive carries 22.345 mg active/cm². The pretreated silicon accepted 3.815 mAh/cm² electrically after a separate nominal 4 mAh/cm² preload. With no credit beyond that electrical input and a 3 V stop, transferred traces give 3.589 mAh/cm² and 13.135 mWh/cm². Vary **only the dry positive active fraction**. Keep overhang, shared foils, the 3.28 mg/cm² separator and the 10% hardware allocation. The source formulations refer to other materials and loadings. This deliberately favorable transfer gives the following [mass test](headroom.csv).

| Formulation used for mass | Active wt% | Modeled Wh/kg | Extra dry mass allowed at 300 Wh/kg, mg/cm² |
|---|---:|---:|---:|
| Parent assumption | 85.131 | 308.87 | 1.131 |
| US20240347720A1, §0039 | 82.018 | 301.03 | 0.135 |
| US20250174628A1, §0157 | 81.100 | 298.69 | −0.173 |
| US20260103394A1, §0206 | 81.000 | 298.43 | −0.207 |

The 82.018% formulation leaves room for only **0.604% of the oxide's mass** in additional dry layers, or **12.54 mV mean loss** if discharge quantity stays fixed. Those are alternative ways to spend the same margin. With total mass M in mg/cm², net energy E in mWh/cm², q in mAh/cm² and hardware share h, the margin is E − 0.3 M. Multiply by (1 − h)/0.3 for dry mg/cm², or divide by q for volts. Negative entries indicate deficits. A real voltage penalty can trigger the cutoff earlier. A protection layer already included in the dry weighing must be counted exactly once. No such layer was weighed in the transferred calculation. The text of §0039 gives 82.1, 14.9, 2.5, 0.6 parts summing to 100.1. Normalizing gives 82.018%, with unknown rounding error.

One specific engineering risk comes from [US20260103394A1, Tables 1–2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/20260103394). Keeping total sulfide at 16 wt% and using the same weaker coating process, a sulfide layer on **plates** moved five-second resistance at 80% state of charge from 47 to 36 Ω. With **spheres** it moved from 33 to 40 Ω. The difference of these changes is **−18 Ω**, with −10 Ω at 50% state of charge. [Calculation](coating.csv) · [Conditions and confounding](patents.md#solid-positive-controls). The applicant already identified the reversal. Coverage, starting particles and production route differ. An impedance gain cannot be assigned to the proposed Al oxide on that evidence.

## What would it take for a blend to win?

The [parent bound](../proof.md) grants any split of returned charge among three fixed positive profiles and a common negative. The 3 V refinement additionally needs a shared nonincreasing positive potential. With all mass terms fixed as in the model, a mixture cannot beat Al alone. The practical ways to challenge that conclusion are to change achievable solids content or change the profiles themselves.

Take **75% Al-substituted, 12.5% Mo-substituted, 12.5% undoped** by active mass. This is an example ratio borrowed from an unrelated blend study. The undoped curve here is the more favorable unshifted digitization. At 3 V the maximum blend energy from the model is 13.201 mWh/cm² with 23.205 mg oxide/cm². This is an upper bound, which can be loose. [All 96 comparisons](breakpoints.csv)

| Common active wt% | Pure Al Wh/kg | Blend upper Wh/kg | Minimum extra blend energy to tie Al, mWh/cm² | Required blend wt% to tie Al by mass alone |
|---|---:|---:|---:|---:|
| 85.131 | 308.87 | 302.44 | 0.2804 | 87.76 |
| 82.018 | 301.03 | 294.68 | 0.2844 | 84.56 |
| 81.100 | 298.69 | 292.36 | 0.2856 | 83.62 |
| 81.000 | 298.43 | 292.11 | 0.2858 | 83.51 |

For the last column only, leave pure Al at the stated fraction and change the blend. At 82.018% for Al, a blend that tolerates **85.13%** without losing transport reopens the comparison. The bound no longer excludes an advantage. It gives no assurance of one. The 3 V blend threshold for **300 Wh/kg** by itself is 84.14%. At 2 V it is 79.05%. An advantage against an underperforming physical control could also result from pure Al losing more than the mixture.

To reproduce, take each [vertex](../certificate.csv) with oxide loading pᵢ, complete mass Mᵢ and net upper energy Uᵢ. The electrical input weights for active mass parts fᵢ are (fᵢ/pᵢ)/Σ(fⱼ/pⱼ), since the pure vertices all start from the same total electrical input. Use those weights to average pᵢ, Mᵢ and Uᵢ. Changing active fraction from φ₀ to φ adds p(1/φ − 1/φ₀)/(1 − h) to M. At target S Wh/kg, extra energy required is at least SM/1000 − U. To tie by mass alone at the upper energy requires

~~~
φ_required = 1 / [1/φ + (1000 U/S − M)(1 − h)/p].
~~~

Nonadditive profiles could invalidate the bound. At 85.13 wt% a net departure of at least 12.08 Wh/kg of oxide from this optimistic blend bound would be needed to tie the modeled pure Al at 3 V. This is a **net full-cell** difference per kg of oxide. The corresponding value at 2 V is 14.46 Wh/kg of oxide.

## Published test of profile additivity

[Jobst et al., ChemSusChem (2020)](https://doi.org/10.1002/cssc.202000251) studied NMC, LMFP and LMO, including a 75/12.5/12.5 blend. Their Figs. 2 and 3 sum parent capacities by mass after interpolation in 10 mV steps. Fig. 4 integrates estimated profiles and includes collector mass. They used 93 wt% active, about 2.5 mAh/cm², liquid electrolyte, lithium metal, 3.0–4.3 V. Their Fig. 2 discussion reports 157.7 estimated and about 165.6 measured mAh/g at C/10 for the NMC-rich blend, then 117.9 and 131.1 at 3C.

Two checks matter for interpreting that result.

* **Endpoint only.** The [Table 1 mass sum](table.csv) gives 159.69 from 170.14, 151.27 and 105.41 mAh/g. Compared with 165.57 measured, the residual is **+5.88**. Even shifting all reported ± values once in adverse directions leaves +5.21. This sensitivity has no confidence level. Table 1 lacks an explicit rate in its caption. Its endpoint sum differs from the authors' C/10 profile calculation by 1.99. Averaging, interpolation, endpoints or cohorts could differ. Keep both results separate.
* **Same delivered charge interval.** A fresh [Fig. 2a,e reading](interval.csv) over 10–110 mAh/g excludes the extra tail on both traces. At C/10, red measured minus blue predicted averages roughly **+14 mV**. Opposing two-pixel shifts on each curve allow −20 to +48 mV. At 3C it averages **+65 mV** or 6.46 Wh/kg active over that interval, with a +31 to +99 mV pixel stress. The high-rate separation survives this reading test. The test addresses graph resolution only. The color bands summarize cycles, with no paired cell-level uncertainty here.

This challenges literal fixed-profile addition across materials and rates. It supplies no numerical correction for Al/Mo/undoped in sulfide. The result uses another chemistry, a partial positive-only interval and a different benchmark. The [prior methods and evidence](verification.md) also show why simple profile addition and energy integration are established techniques.

## A decisive comparison

Record first input, delivered energy and positive potential versus a reference at the same areal current, pressure history, temperature and terminal limits. Compare individually prepared pure positives with their physical mixture. Separate powder blending from intraparticle O2/O3 coexistence using diffraction plus particle-resolved imaging. Hold coating chemistry and total electrolyte mass fixed while checking the distribution of surface coverage and distinguishing plates from spheres. Keep a preloaded Si batch and protocol common across arms, and verify actual transferred lithium and dry mass. Repeat at the highest active fraction each electrode can sustain. For a blend advantage require measured full-cell Wh/kg above the contemporaneous Al control with mass, power, cycle retention and uncertainty reported. A voltage uplift at one state of charge or lower pulse resistance alone does not meet that test.
