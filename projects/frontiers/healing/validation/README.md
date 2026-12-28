# When “extra silicon” still leaves too little room on charge

F17 · Negative-electrode design and measurement · 28 December 2026

[Lithium inventory, matched controls and voltage profiles](alloy/) · [Full-cell challenge and evidence on the 5 nm surface layer](extension/) · [Bulk measurement and proof](assay.md) · [The proposed bilayer](design.md) · [100-cycle results](volume.md) · [Source audit](sources.md) · [Earlier work on silicon contact recovery](../prototype/)

**First measure charge, return and silicon mass on the same 6 mm discs. Then test whether adding silicon increases the amount that actually reacts.** In two published high-loading cells, a model allowing 3.75 Li per Si atom gives more room than first discharge requires and less than first charge requires. Some of that input could have gone into irreversible reactions. We cannot tell from charge alone whether meaningful *reversible* storage occurred outside the silicon.

A silicon electrode can hold two kinds of reserve that are easy to confuse. It can already contain lithium it can give back. It can also have room to take in new lithium. Increasing the first can reduce the second. This is especially relevant to the [earlier problem of apparent recovery](../next/). Regaining access to lithium and repairing an electrical contact would need separate measurements.

![First charges of published cells compared with calculated silicon limits and proposed measurement thresholds](inventory.svg)

## A check on real high-energy cells

[Kim et al., Advanced Materials (2025)](https://doi.org/10.1002/adma.202502300) report a negative-to-positive capacity ratio (N/P) of 1.1. Their study already discusses excess lithiation and local metal. We use their high-loading curves in Figs. 3a and 4a, masses in Table 1 and 99.9 wt% Si in the negative composite. The active loadings, currents and temperatures differ. These are separate cases.

| Per cm² unless specified | 25 °C | 50 °C |
|---|---:|---:|
| Positive active material, mg | 45 | 50 |
| Negative composite, mg | 2.8 | 3.2 |
| First charge from plot, mAh | 10.90 | 12.43 |
| First discharge from plot, mAh | 9.02 | 10.14 |
| Host limit at 3.75 Li/Si, mAh | 10.01 | 11.44 |
| Limit / first discharge | 1.110 | 1.128 |
| Limit / first input | 0.918 | 0.920 |
| First energy by curve integration, Wh/kg | 388.4 | 402.6 |
| Plot stress range, Wh/kg | 372.0–405.6 | 385.8–420.4 |
| Authors' material energy, Wh/kg | 381.1 | 400.7 |

The [integrals](benchmark.csv) support the reported energies to the resolution tested. A [second reading](kim_dense.csv) fitting axis ticks and using more than 300 discharge columns per plot gives **387.5 and 401.3 Wh/kg**. Both readings use the same figures. The mass includes both electrode composites and solid electrolyte. Foils, housing, pressure hardware and pack structure would reduce specific energy. At 50 °C, Table 1's 63.3 mg/cm² positive composite at 80% active implies 50.64 mg/cm² instead of the nominal 50. Taking 50 and 80% as exact would raise the central integral to 406.4 Wh/kg. Retain Table 1's mass pending clarification.

### An unresolved first-cycle discrepancy

The charge and discharge endpoints share a horizontal axis. The common scale cancels from their ratio. The earlier check moved the two calibrations independently, which made the efficiency range too wide. Under the [shared-axis calculation](consistency.csv), with ±3 pixels on each endpoint and ±1 on the common origin, the inferred initial coulombic efficiencies are

| Temperature | Plot center | Allowed plot range | Authors' value |
|---|---:|---:|---:|
| 25 °C | 82.76% | 81.37–84.16% | 82.8% |
| 50 °C | 81.55% | 80.19–82.93% | 79.7% |

**At 50 °C even 79.75% falls below the plot range.** We cannot identify which quantity to revise from these data. For the sensitivity calculations, reduce the stated efficiency by 0.05 percentage point to allow for rounding. For sizing, take the larger of the upper plotted input and the upper discharge divided by this lower efficiency. For the assay, take the smaller of the lower plotted discharge and the lower charge times this lower efficiency. The latter reduces the 50 °C return floor from 9.974 to 9.763 mAh/cm² and raises the proposed stressed fraction threshold from 30.47% to **32.11%**. These are separate sensitivity cases.

### How much surplus survives measurement error?

Under opposing plot and mass-rounding allowances, the estimated minimum fractions of input beyond the 3.75 host limits are **5.17% and 5.21%** using the plotted charges. Reconstructing charge from discharge and the stated efficiency gives **4.86% and 7.10%**. Thus the positive surplus survives both readings, while a universal five-percent margin fails. At 4.2 Li/Si both central plotted inputs fit. Endpoints above 3.75 are sensitivity cases. The surplus alone cannot determine a metal fraction.

Kim used 6 mm electrodes. After the mass-rounding allowance, just **1.41 and 2.04 µg** of additional negative composite per disc would erase the direct readings' margin above 5%. With mass held fixed, drops of just **5.30 and 7.66 µAh** in integrated input have the same effect. Both errors spend the same margin. The [disc calculation](discs.csv) and [measurement protocol](assay.md#weigh-and-integrate-on-the-same-disc) distinguish detecting any surplus from resolving a 5% margin.

## What to compare in a lab

For 95% accessible silicon and a **chosen design reserve** of 5% over the upper input, the minimum negative composite masses are **3.43 and 4.00 mg/cm²**. Under unchanged output, the cost versus nominal 2.8 and 3.2 is just **0.77% and 0.92% of material-specific energy**. These targets are minimum *realized* masses under the model. Include manufacturing tolerances in set points. With 85% access the minima rise to 3.83 and 4.47. See the [full sizing grid](reserve.csv). Extra silicon could stay isolated, expand, consume more lithium or raise impedance. A larger negative electrode can leave the same local problem.

1. Verify the first-cycle balance using raw paired coulometry and individually assayed discs. On an instrumented research platform, compare original loading, increased loading and a matched inert mass/thickness control. Include the lower-access dose as a separate arm. Use identical positive lots, charge program, current distribution, electrolyte, pressure and temperature within each experiment. Block by powder lot and fixture. Randomize and blind sample analysis.
2. Quantify the charged-state fraction of underused Si and actual Li in it independently. Measure bulk metal with calibrated operando lithium NMR or a validated independent assay. Include zero-metal, recovery and spatial-sampling controls. Separate charge irreversibility, cathode loss, side reactions and signal loss from changes in bulk inventory. [The measurement note](assay.md) gives thresholds and a failed control.
3. The proposed mechanism requires lower nonhost reversible charge or lower independently measured metal **at equal delivered energy**. Reject a sizing benefit if extra Si stays unreacted, the effect is below assay resolution, or it disappears with the inert control. Require cumulative terminal Wh per total mass to exceed the baseline at the intended duty after all hardware penalties before claiming an engineering improvement. Estimate between-cell variance in a pilot and fix the replicate count and analysis before a confirmatory run.

No change to a real cell, real charge protocol or safety limit is prescribed here. Testing would require a qualified solid-state battery laboratory.

## First-cycle energy and useful duty diverge

The 25 °C high-loading first profile used 0.05 mA/cm². At 1 mA/cm² in Fig. 3b the mean capacity estimated across the 500-cycle plot is about 3.13 mAh/cm². **Even 4.3 V for every delivered coulomb gives about 168 Wh/kg** on the same materials basis, or 173.4 under our upper plot stress. This is a ceiling on the digitized mean at that current. The paper's 94.3% retention belongs to the faster cycling series. One cannot apply it to the slow first profile. At 50 °C the Fig. 4b cycle-20 point is about 7.93 mAh/cm². Its stressed voltage-ceiling result straddles 400 Wh/kg, so this test alone is inconclusive there. [Operating results](operating.csv)

A second design question is whether to divide the positive material between two thinner faces. At 1 mA/cm² per face, estimated first-500-cycle means for 13.4 and 45 mg/cm² are 1.13 and 3.13 mAh/cm². If both electrode masses scale with loading, equal cumulative charge per mass occurs with 5.93 mg/cm² of common layers per face (3.45–8.82 under plot stress). More common mass favors the thick cell. The reported high-loading electrolyte alone is 21.2 mg/cm². The thin cell's exact common mass is unknown.

With **two** thinner faces carrying half the same total current each, and 21.2 mg/cm² common mass per face, the thinner design needs more than 1.51 mAh/cm² per face to win on charge per mass. Its short 0.6 mA/cm² sequence in Fig. 2b reaches about 1.74, or 130 mAh/g by the left axis (text reports ~143). This is only a feasibility check. A five-cycle block at a different rate cannot establish 500-cycle output at 0.5. Measure current sharing, voltage, thermal behavior, additional collector mass, energy and time to complete equal work. [Crossover table](tradeoff.csv)

## How far this gets us

The [new bilayer proposal](design.md) does **not** clear the independent 400 Wh/kg transfer test. Even its reduced 300 Wh/kg example depends on an unusually high active fraction, which performed poorly in a related study. The [thinner published anode](volume.md) also misses the intended volume target. Prioritize resolving the charge balance and host occupancy before using the sizing model to choose a new loading. A positive input surplus alone cannot establish reversible storage or contact recovery.

Broad concepts are crowded. [US 8,557,413 B2, claim 1](https://patents.google.com/patent/US8557413B2/en) already relates a silicon electrode's operating range to X-ray diffraction and the capacity ratio from two corresponding half cells. Graf already combined crystalline fraction and discharge, and Kim discussed oversaturation. Comparing a conservative **lower bound on reversible return outside a specified host** against an independent bulk assay while changing loading is the narrower study. Neither novelty nor a reduction to practice is established. [Search record](../../../../research/patents/)

Run the [offline tests and original-source check](sources.md). The scripts reproduce numerical comparisons from published data. No new cells were built.
