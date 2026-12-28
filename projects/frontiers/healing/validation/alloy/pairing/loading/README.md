# F17 · How much active oxide must survive a high-loading solid cathode?

28 December 2026 · Retrospective study · [Design being tested](../) · [Source audit and reproduction](evidence.md) · [Mass and energy calculations](loading.py)

**At a 3 V terminal limit the proposed Al-substituted cell has almost no room to lose energy.** In the [paired model](../materials.py), even an 80 wt% active cathode misses 300 Wh/kg. At 85.13 wt% it can lose only 2.87% of its projected 3 V energy. The closest Li-rich silicon pouch we verified delivers 4.55 mAh/cm² on its first discharge to 1.5 V. Reading the same discharge only down to 3 V leaves **2.88 mAh/cm² and 10.07 mWh/cm²**. Its two electrode films alone then limit specific energy to about **226 Wh/kg**.

This is a test of what the published evidence supports. The pouch has a different oxide, much more silicon, a different formation dose and a different stack. The proposed Al cell has yet to demonstrate either the required energy or the required active fraction at this loading.

## The closest working pouch

[Ying et al., *Science Advances*, 2026](https://doi.org/10.1126/sciadv.aei9538), Fig. 5D–F, show W-modified Li-rich oxide with a spinel surface against prelithiated Si. The dry positive film contains nominally **59.4 wt% active**, 36.63% Li₃InCl₆, 2.97% carbon fiber and 1% PTFE. Two electrolyte films separate the electrodes. The cell operates at 60 °C and about 1.5 MPa over 1.5–4.4 V terminal. The paper's **4.8 V vs Li** test is a different, lighter-loaded Li–In pellet. The pouch's 543 Wh/kg is on an active-material basis.

We integrated the pouch traces against their **total mAh** axes. The table uses 27.5 cm² positive area. The last column divides the full discharge by only the stated 924 mg positive and 300 mg negative films. Adding separators, tabs, collectors, packaging or compression lowers that value.

| Source trace | Rate | mAh/cm² to 1.5 V | mWh/cm² to 1.5 V | mWh/cm² to 3 V | Wh/kg to 1.5 V, films only |
|---|---:|---:|---:|---:|---:|
| Fig. 5E first | 0.1 C | 4.55 | 14.46 | 10.07 | 325 |
| Fig. 5F | 0.1 C | 4.48 | 13.98 | 8.90 | 314 |
| Fig. 5F | 0.2 C | 4.04 | 12.26 | 7.35 | 275 |
| Fig. 5F | 0.333 C | 3.63 | 10.69 | 6.09 | 240 |
| Fig. 5F | 0.5 C | 3.16 | 8.96 | 4.76 | 201 |

[All cutoffs and image sensitivity](pouch.csv) · [Cycle bounds](cycles.csv) · [Energy ratios](survival.csv)

* **At the most favorable first discharge**, the integral is 397.5 mWh with a 392.2–404.4 mWh image-reading envelope. At 300 Wh/kg only 101 mg remains for everything outside the electrodes, at most 124 mg under the upper reading. The two nominal 100 µm films occupy 0.66 cm³ before pressing. Even if nothing else had mass, that permits a mean pre-press density of just 0.153 g/cm³, up to 0.188 at the upper reading. Their actual masses were not reported. Reserving 10% of total mass for hardware already excludes 300 even with zero separator and collector mass in this calculation. The upper reading gives 297.4 Wh/kg, a close limit sensitive to the stated film weights.
* **At 0.2 C**, even the upper reading gives only 279.7 Wh/kg on the two films. At 0.1 C with a 3 V stop the corresponding first-cycle upper figure is 234.0 Wh/kg. These two exclusions require no separator density or packaging assumption. The 3 V result is a partial integral of the reported discharge. Cycling repeatedly over a narrower window might change subsequent behavior.
* **At 0.333 C**, Fig. S29 starts near 95 mAh and ends near 57 mAh at cycle 100. Even granting another 2 mAh of reading error and 4.4 V for every electron, the two films alone cap cycle 15 at 295.3 Wh/kg and cycle 100 at 211.8 Wh/kg. This uses the same pouch recipe for S29. The rate plot and long series have different starting capacities. We do not splice them or attribute fade to a specific electrode.

## What a positive electrode would have to deliver

Let $p$ be active oxide loading, $R$ all other stack mass outside the positive mixture, both in mg/cm², and $w$ the active fraction of that mixture. For delivered terminal energy $E$ in mWh/cm² and hardware share $h$ of total mass,

$$
S = \frac{1000(1-h)E}{p/w+R},\qquad
w_{\min}=\frac{p}{1000(1-h)E/S_{\rm target}-R}.
$$

A nonpositive denominator or a fraction above one excludes the target at that energy. For 300 Wh/kg and 10% hardware, stack mass in mg/cm² cannot exceed **three times** energy in mWh/cm². Every additional 1 mg/cm² therefore costs 0.333 mWh/cm². These are necessary mass conditions. Varying the fraction or sheet mass at fixed energy grants unchanged transport and chemistry.

For the Al–Wang case, [Sugiyama's Al-substituted O2 oxide](../../positive/sources.md) supplies a **liquid-electrolyte** voltage curve. [Wang's pretreated silicon](../art/) supplies a **solid** negative trace after 4 nominal external and 3.815 electrical mAh/cm². Use 22.345 mg oxide/cm² and stop at the earlier of terminal cutoff and 3.815 mAh/cm² returned. This avoids counting one-time extra Li on every discharge. The projected 2 V result hits the charge budget first. At 3 V the voltage limit stops return at 3.589 mAh/cm². We use 3.28 mg/cm² total electrolyte sheet on its own area, shared foils and a total $R=12.026$ mg/cm². Hardware is 10%, with no separate allowance for [pressure hardware](../pressure/).

| Terminal limit | Model mWh/cm² | Minimum active wt% | Wh/kg at 59.4% | At 75% | At 80% | At 85.13% |
|---|---:|---:|---:|---:|---:|---:|
| 2 V | 13.766 | 76.34 | 249.6 | 296.3 | 310.1 | 323.7 |
| 3 V | 13.135 | 81.61 | 238.1 | 282.7 | 295.9 | 308.9 |

[Design limits](design.csv) · [Full sensitivity including 7.9 mg/cm²](budgets.csv)

Three measurable hurdles follow.

1. **Ionic access at reduced electrolyte mass.** Keeping Ying's PTFE and carbon percentages in a hypothetical Al recipe leaves at most 14.42 wt% for Li₃InCl₆ at 3 V. This is **0.177 g electrolyte/g oxide**, a 71.4% cut from Ying's 37/60. At 2 V the allowable ratio is 0.258, a 58.2% cut. Any separate inactive coating consumes part of this allowance. A conformal ionic coating is worth testing because dispersed particles can lose contact as the electrolyte fraction falls. [Gong et al.](https://doi.org/10.1021/acsami.5c20983) already studied this approach with 27.5 wt% Li₃InCl₆. Contact engineering itself is established prior work.
2. **Energy above 3 V.** At the 85.13% dry ratio from [Matsuyama's separate solid-cell recipe](../../sources.md), the target needs 12.758 mWh/cm², or 92.68% of the modeled 2 V energy. The model keeps 95.42%. The measured Ying pouch keeps 70.45% of its own 2 V energy in Fig. 5E and 56.1–64.5% in Fig. 5F. All five upper ratios from the image envelopes are below 74%. This identifies the high-voltage part of the discharge as an important transfer risk. These numbers are not a correction factor for the Al oxide.
3. **Combined separator mass.** At 80% active the Al design at 3 V requires a sheet no heavier than 2.759 mg/cm² at the modeled energy. At 75% it requires 1.004. At 85.13% it permits 4.346. Replacing the assumed sheet with the [7.9 mg/cm² reference](../../sources.md) gives only 273.8 Wh/kg even with the dry ratio. If a halide buffer is required to protect the sulfide, weigh both layers.

A separate calculation keeps Ying's negative mass, footprint and measured energies, while assigning shared foils and a hypothetical 3.28 mg/cm² replacement for **both** separator films together. At 1.5 V the first 0.1 C trace would need 85.05% active, falling to 82.40% at the image upper estimate. The separate 0.1 C trace in Fig. 5F needs 90.5%. At 0.2 C even 100% fails. The first trace's apparent 300.2 Wh/kg at 85.13% therefore has little predictive value. Using 60% instead of 59.4% to calculate oxide mass increases the required fraction by a factor of 1/0.99.

## Independent high-fraction controls

[Hu et al., *Nature Communications*, 2026](https://doi.org/10.1038/s41467-025-68210-5) provide numerical source data for **75 wt%** cathodes against Li–In at 25 °C and 190 MPa. Their Fig. 6 cells deliver more than 4 mAh/cm² at 4.3 V vs Li. At the measured loadings both need more first charge than the pretreated Wang trace took. We therefore scale each to **3.815 mAh/cm² first charge**, preserving the positive's full specific capacity and voltage. This is a hypothetical rescaling with fixed per-gram utilization. The parent negative mass and sheet assumptions stay the same.

| Positive | Measured first input / return, mAh/cm² | Scaled mg/cm² | Scaled return, mAh/cm² | Wh/kg even at zero negative potential | Wh/kg with Wang, 2 V / 3 V |
|---|---:|---:|---:|---:|---:|
| LiCoO₂ | 4.339 / 4.224 | 24.77 | 3.714 | 287.8 | 257.2 / 252.0 |
| Single-crystal NCM92 | 5.117 / 4.353 | 19.20 | 3.245 | 285.2 | 253.7 / 220.1 |

The zero-potential ceiling credits the entire measured **positive** integral vs Li and grants a lossless negative with the same mass. A nonnegative negative-electrode potential and any earlier stop only reduce it. Even this ceiling misses 300. A different anode mass, higher first input, better positive utilization at lower loading or larger charge inventory changes the result. The experiment does demonstrate high areal capacity. It does not independently confirm the proposed Al cell's mass and energy combination. [Control calculations](control.csv)

## Build decision

Prioritize a **weighed, reference-electrode test of the Al composite** before designing a pressure fixture around the projected value. Compare the protected oxide with dispersed and surface-distributed catholyte at fixed total catholyte mass, using a high-electrolyte reference and a composition-matched undoped O2 control. Hold oxide loading, carbon, binder, first electrical charge, Li dose, current per area, temperature and operating pressure fixed. Include 80% and 85.13% active and a matched higher-electrolyte control. Confirm the O2 phase and separately measure each electrode's cutoff, contact loss and irreversible current. Report all replicates, actual active assay, weighed sheets and terminal integrals to both cutoffs. Check the same criteria at cycle 100. A test at 60 °C or high stack pressure cannot establish room-temperature, low-pressure feasibility.

**Reject the nominal 300 Wh/kg design at 3 V** if the cell cannot support the first input within electrode limits or the measured terminal integral falls below the mass-specific requirement. That threshold is 12.758 mWh/cm² at the nominal dry ratio and 13.319 at 80%. Recompute it from actual weights for every stack. Passing this first check still leaves pressure, temperature, life, safety and reproducibility to verify. No cell was built here. We make no priority or patentability claim.
