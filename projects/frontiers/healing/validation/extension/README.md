# How much lithium can a thin silicon surface layer supply?

**F17 extension · 28 December 2026 · Full-cell controls, an inventory check and design limits**

[Study log](plan.md) · [Methods and proofs](methods.md) · [Sources and replay](sources.md) · [Original F17](../) · [Charge assay](../assay.md)

**Retain the surface treatment as a rate-performance candidate. Do not size a lithium reserve from its visible thickness.** In an independent published experiment a modified silicon electrode returned about 0.56 mAh in a half cell. Compact 1 µm particles with a 5 nm outer layer at the measured crystal density of Li₁₅Si₄ could account for at most **0.042 mAh**. In the corresponding full-cell comparison the modified electrode preserved more of its slow-rate capacity at 1C, even allowing the untreated control to age during the test.

The evidence supports two separate measurements for an electrode design. Measure how much charge a fresh specimen can release and how much new charge another can accept. A surface image does not establish the first quantity. The apparent efficiency of a complete cell does not establish the second. In a different high-loading cell, even granting perfect silicon utilization leaves too little mass for the earlier [300 Wh/kg example](../design.md) under the assumptions below.

![Two model limits of 0.042 and 0.159 mAh compared with 0.557 mAh outward in a half cell. The cumulative difference between control and treated full-cell net inputs decreases on the second and third charges.](inventory.svg)

## 1 · An independent challenge to the reserve model

[Wang et al., Advanced Science](https://doi.org/10.1002/advs.78198) report a roughly 5 nm interfacial layer, 1–5 µm starting Si particles, Li₁₅Si₄ diffraction peaks and an electrode with about 0.15 mg Li per 1.5 mg Si. Their Fig. 4a gives **0.557 mAh** by our axis reading and **0.57 mAh** in the text. We carry both values. With 3.75 Li per Si, the latter requires at least **10.62%** of all Si atoms to have supplied lithium if that alloy carried the entire return.

| Interpretation of a 5 nm layer on initial 1 µm spheres | Maximum Li-bearing Si fraction | Maximum return |
|---|---:|---:|
| No volume expansion, perfect release | 2.97% | 0.159 mAh |
| With [measured Li₁₅Si₄ crystal volume](https://doi.org/10.1021/cm402721n.s003), perfect release | 0.79% | 0.042 mAh |

At the crystal density even a powder composed entirely of 1 µm spheres would require about **64 nm** of final reacted depth to account for 0.57 mAh. Alternatively, a 5 nm layer would require at least **34.7 m² of participating surface per gram of initial Si** for convex particles. In a deliberately favorable stress case with 10 nm, no expansion, 10% extra Si and 4.4 Li/Si, the limit is 0.407 mAh. [Geometry](geometry.csv) · [Microscopy and charge readings](reserve_readings.csv)

The rejected hypothesis is that the visible exterior layer alone holds that reserve on intact, compact particles of the stated size. The paper describes grinding and a *graded* interface. Reactions deeper inside, small fragments, internal surfaces, a different Li phase, mass error or other charge sources could account for the difference. Neither the crystal density nor particle shape was measured on the complete half-cell specimen. A conductive surface could enable charge exchange over a much larger volume. This test cannot identify lithium metal.

## 2 · A finite one-way supply misses the full-cell record

Wang compared untreated and treated Si against NCM83. From the three activation profiles and efficiencies in Fig. S8, subtract treated net input from control net input, summing from the start. Positive values mean less charge retained or consumed in the treated system since the beginning.

| End of | After charge, mAh/cm² | After discharge, mAh/cm² |
|---|---:|---:|
| Cycle 1 | 0.100 | 0.139 |
| Cycle 2 | 0.083 | 0.237 |
| Cycle 3 | 0.070 | 0.308 |

About **72%** of the first net difference comes from lower charging input. Only 0.039 mAh/cm² is extra first discharge. The third charge then reduces the accumulated difference by 0.167 mAh/cm², at least **0.112** under the plot and rounding allowances. Even direct readings without the printed efficiencies preserve the decrease. [Six endpoints and bounds](trajectory.csv)

If all other contributions were identical at corresponding endpoints and a single initial lithium surplus only depleted, this difference would never decrease. Thus that explanation fails. A replenishable relative inventory could fit the central readings with 0.308 mAh/cm². Changes in utilization, cutoff, losses, positive state or specimen differences also remain possible. The trajectory does not prove a specific transfer of lithium. [Model checks](checks.csv)

The distinction matters in [F17's two-way mass budget](../design.md). The article lists 0.85 mg/cm² of anode. If it means Si alone and the half-cell mass ratio transfers, the total is 0.935 mg/cm². The half-cell plot scales to 0.315 mAh/cm², just above the central difference. If it means total powder, the same calculation gives 0.287. The third-cycle interval is **0.291–0.327** conditional on the printed efficiencies. Direct endpoint readings alone give a much wider range. Do not choose the mass convention based on which one fits.

### A pass/fail criterion for a matched assay

Use a separate outward target of 0.327 mAh/cm², the upper cumulative difference, and require 5% more inward room than the upper first input of 2.305 mAh/cm². Use the unrounded values in the [window table](windows.csv) for a strict comparison. These are design tests. They do not imply that the observed benefits require that much extra lithium. At 95% accessible net capacity, 3.75 Li/Si and 90% release of initial stock, the minimum binary mass is **0.908 mg/cm²** with freely varying composition, **1.035 mg/cm²** at the half cell's nominal 1:10 Li:Si mass ratio. Thus neither interpretation of the reported mass passes both stressed targets at that ratio. At 0.935 mg/cm² with 0.010 mg/cm² possible shortfall, even the widest permissible Li measurement and manufacturing error together is only ±2.11 µg per 8 mm disc, assuming exact other inputs. At 85% accessibility the interval disappears. [Mass windows](windows.csv) · [Metrology limits](recovery.csv)

Applying the **central reserve-to-input ratio** to [Kim's two high-loading cases](../) would raise the ideal binary mass requirements from 3.42 and 4.00 to **4.32 and 5.04 mg/cm²** under the 95% and 90% assumptions. With unchanged output the reported material energies would fall to about **374 and 392 Wh/kg**. This is a stress test across unlike architectures, without evidence that Kim needs this reserve. [Transfer](kim.csv)

## 3 · What the treatment did preserve

In Wang Fig. 5e, 1C discharge averaged about **96 versus 60 mAh/g positive active** over five readings. The untreated cell was already losing capacity during the slow blocks. To separate that effect, assume only that each electrode's hypothetical slow capacity at 1C testing lay between its last preceding and first subsequent 0.1C observations. With ±3 pixels per marker the average fraction preserved at 1C is at least 56.6% treated and at most 51.8% untreated. The advantage is **at least 4.89 percentage points**, falling to 2.56 at ±5 pixels. Allowing opposite excursions of 6.19 mAh/g beyond the stressed slow brackets erases the guarantee.

A second model allowing a nonincreasing slow baseline and a distinct time-independent factor at each rate gives a minimum advantage of 6.17 points. Neither model compels a relative advantage at 0.2C or 0.5C at ±3 pixels. Neither establishes a smaller **absolute** rate loss at 1C. [Rate bounds](rate_bounds.csv) · [Perturbations](rate_stress.csv) · [Rebound check](discrimination.csv)

The 1C profiles in Figs. 5f and S9 yield approximately 305 and 195 Wh/kg positive active. The corresponding gain remains above 45% on a two-electrode mass basis under plot stress and counting added Li. The control plot says room temperature, while the treatment plot says 30 °C. The representative profiles are separate from the rate-block means. The first-cycle energy difference of about 6% crosses zero under the same reading procedure. **Even the favorable 1C energy is below 212 Wh/kg of electrodes** under the 70% positive active fraction and the two stated loading interpretations. [Integrated profiles](profiles.csv) · [Control comparisons](comparisons.csv) · [Mass boundaries](energy.csv)

## 4 · An independent energy challenge at high loading

[Ji et al., Advanced Materials](https://doi.org/10.1002/adma.75015) used a preloaded Si–nitride–carbon electrode, LCO and a different test temperature. Fig. 6E/F permits a direct comparison of 40 and 115 mg/cm² positive composites. We use their 70% positive active fraction, 60% Si in the anode composite before Li addition, nominal 20% Si preload and the **lighter** end of the reported approximate 2–3 negative/positive ratio. Energy is per mass of both electrodes including preload, before any separator or collector.

| Positive composite | Current | Return | Energy per area | Electrode energy |
|---|---:|---:|---:|---:|
| 40 mg/cm² | 0.42 mA/cm² | 3.97 mAh/cm² | 14.37 mWh/cm² | 324 Wh/kg |
| 40 mg/cm² | 2.10 mA/cm² | 3.62 mAh/cm² | 12.71 mWh/cm² | 287 Wh/kg |
| 115 mg/cm² | 0.30 mA/cm² | 10.04 mAh/cm² | 35.85 mWh/cm² | 281 Wh/kg |
| 115 mg/cm² | 1.20 mA/cm² | 9.39 mAh/cm² | 32.17 mWh/cm² | 252 Wh/kg |

Both loadings miss 400 Wh/kg even before the separator. The larger cell misses 300 even at its most favorable plotted rate. **Could changing only the negative electrode save it?** Keep the measured output and positive, allow perfect Si, 4.4 Li/Si, and require only that Si supply the discharge. Even with the upper plot envelope the residual mass for everything outside the electrodes is at most **5.73 mg/cm²**. The earlier example's 5 mg of hardware per 10 mm disc alone costs 6.37 mg/cm². The margin is small. Another 19 mV across the favorable discharge, or 70.38% active instead of 70% at fixed positive mass and specific output, could remove this mathematical exclusion. At 3.75 the residual limit falls to 5.31 mg/cm². [Negative-electrode limits](redesign.csv) · [Sensitivity](margins.csv)

The 40 mg/cm² case offers a better test at slow rates. At the reported composition it allows only 3.57 mg/cm² extra at the center, with a range of 1.97–5.20. For a hypothetical 5 mg/cm² of common layers and the same active loading, at least 75.73% positive active would be required under the low reading at N/P 2. That figure reaches 80.43% at N/P 3. Preserving the response as composition or separator thickness changes is unproven. [Required active fraction](active_fraction.csv) · [Matched-current comparisons and later duty](methods.md#equal-current-and-late-cycle-checks)

## 5 · Measurement control and decision

[Sanders et al.](https://doi.org/10.1021/jacs.3c07339.s001) show operando lithium NMR during full-cell fast charging. In the displayed 1C and 3C tests, about **58% and 63%** of the decrease in fitted plated-Li signal from an early constant-voltage sample to a post-discharge sample had occurred **before discharge began**. The earlier interval includes ongoing charge and open circuit. The disordered-alloy and electrolyte signals also changed during open circuit. Arbitrary NMR units and phase assignments prevent a conversion to delivered mAh. This control reinforces the need for a measurement immediately before discharge and an elapsed-time control. [Timing audit](nmr.csv)

For the next independent study, retain the treated versus untreated comparison and add a uniform-alloy control matched for bulk Li and Si. Quantify final surface area, depth distribution, total stock, accessible inward capacity and returned energy on matched lots. Require rate benefit after bracketing ageing, and score energy on the intended duty with **all** repeating layers. Reject the reserve interpretation if the physical inventory or temporal controls fail. Reject a high-energy transfer if the measured mass or energy misses the budget. The records here cannot establish cell safety, an operating procedure, manufacturing reproducibility or patentability.

Run `python3 -B test_extension.py` in this directory. [Independent optimization and raw replay](sources.md). No cells were built or modified.
