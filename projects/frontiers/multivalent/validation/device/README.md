# F18 device · What survives when a magnesium or calcium battery has to carry its own mass?

28 December 2026 · [Questions before opening the workbooks](PLAN.md) · [Subsequent questions](FOLLOWUP.md) · [Methods, derivations and source checks](METHODS.md)

**The most promising result is a conditional advantage in cumulative output for a magnesium negative electrode.** Over 50 cycles, a magnesium deposit on black phosphorus (Mg@BP) opposite nano-CuS delivered **1.84 times** the specific discharge capacity of the Mg foil control. That advantage can survive the copper support against thick foil. It may disappear against thin foil. The published control lacks the voltage and time histories needed to decide.

[Earlier F18 work](../) showed why charge alone can be ambiguous about the carrier. Here we ask whether reported full cells deliver enough *energy*, and whether the same mass could also support the claimed cycle life. We integrated two groups' published voltage records. This is a source-data reanalysis. Neither group claimed the material-specific numbers below as packaged-cell energy densities.

![Energy comparisons on their respective published mass bases and declining apparent energy return in the Mg pouch](device.svg)

## Two substantial changes before counting any extra mass

| Full-cell discharge | Capacity, mAh/g of positive active | Mean voltage | Calculated Wh/kg | Published Wh/kg | Denominator |
|---|---:|---:|---:|---:|---|
| [Zhao et al.](https://doi.org/10.1038/s41467-024-52949-4) Mg coin, activation at 14 mA/g | 522.20 | 1.006 | **257.2** | 339 | Both electrode coatings |
| Same chemistry, separate 560 mA/g test | 398.12 | 1.017 | 198.1 | — | Same assumed coating masses |
| [Ma et al.](https://doi.org/10.1038/s41467-026-77167-y) Ca pouch, 50 mA/g | 216.78 | 1.368 | **296.7** | 499 | Positive active organic framework (COF) |
| Ca pouch, 50 mA/g, cycle 20 profile | 155.69 | 1.116 | 173.8 | — | COF |
| Ca pouch, 500 mA/g | 111.34 | 1.375 | 153.0 | 222 | COF |

Multiplying a plateau voltage by capacity misses the low-voltage parts of a discharge. With the two adjacent voltages as bounds between samples, first discharge gives **256.1–258.3 Wh/kg** on the Mg coating basis and **296.62–296.68 Wh/kg** of COF. Mg also has a capacity discrepancy, 522.2 in both source panels versus 552 in the article. Digitizing the middle of the Ca trace independently gives a mean within 7 mV of the workbook. The Ca cycle-20 profile retains 71.8% of initial capacity and **58.6% of energy**. A separate cycling series gives an even smaller endpoint capacity. The long tests with activated-carbon counter electrodes do not establish Ca-metal pouch longevity.

## Where mass and lifetime collide

For a **100 Wh/kg** reference, each mWh can support 10 mg total. Both single-layer pouches initially give about **0.5 mWh/cm²** under the methods' geometries and our interpretation of the Mg capacity axis. These are different cells and tests, unsuitable for ranking chemistries.

* **Calcium.** The specified Ca foil alone weighs about 46.5 mg/cm² against a first-discharge budget of 5.04. Even granting a [separately demonstrated thin film](https://doi.org/10.3390/nano15060454), using dense 10 µm Ca with the original collectors and nominal electrolyte salt leaves a ceiling of **13.9 Wh/kg** at that loading before adding the positive coating, solvent or package. There is also a loading-independent problem. At 35% COF in the positive coating and just enough metal for the first discharge, the first trace supports at most **98.3 Wh/kg** before both collectors and all electrolyte. The active fraction is uncertain. Even at 70%, twice the initial Ca demand and the cycle-20 trace give at most **99.2 Wh/kg**.
* **Magnesium.** The first observed pouch discharge covers 3.136 mAh. The reported 372 mAh total coincides with the end of an axis spanning both directions. Under the directional interpretation in [Methods](METHODS.md), the apparent energy in discharges following charges 21–40 **rises** to 60.7–64.6 mWh from 54.4–58.3 in pairs 1–20. Yet energy returned per input **falls** from 39.6–42.8% to 32.9–35.2%. A signed current log could overturn this finding.
* **Mg lifetime stress test.** At the fast coin-cell rate, assume each recharge restores a constant fraction of its input as accessible Mg. To reproduce the 225-cycle charge history at the stated Mg mass requires reserve equivalent to at least **44.5–56.1 µL** of the nominal electrolyte, depending on the cycle alignment. Even varying initial Mg mass, the first high-rate discharge would support **at most 10.8 µL** at 100 Wh/kg, counting the salt alone with the coatings and negative collector. The cell method specifies 100 µL. This is a conditional transfer between separate traces. Independent shifts of only **0.176–0.223 percentage points** in the tabulated efficiencies can remove the need for additional reserve. The result tests a model, without identifying side reactions or proving Mg plating losses.

## Decision and discriminating control

**Keep the Mg@BP versus foil question open.** At a common 5.8 mg CuS/cm² and measured capacity ratio, the necessary break-even ratio of capacity-weighted mean discharge voltages (BP divided by foil) is at most **0.544** against 100 µm Mg and **0.771** against 50 µm Mg, for any equal additional mass. Against hypothetical 25 µm foil the dry threshold rises to **1.060**. With equal mean voltages and no common extras the apparent advantage reverses. These are conditional crossovers. The original 50-cycle test lacks verified matched loadings and took roughly **417 versus 227 active discharge hours** at 50 mA/g.

The most informative comparison would report signed charge, voltage, time, matched positive loading, actual cell weights and residual metallic Mg for the supported electrode and a thinner foil control. Compare integrated Wh per initial cell kg at both a common elapsed time and 50 complete cycles. Require a gain on both measures before advancing the case for the added support. For Ca, resolving actual COF mass and recovering useful voltage under load take precedence over attributing gains to thinner Ca alone. These criteria are for research review. No device modification, new chemistry, validated mechanism or priority claim follows.

## Reproduce

From this directory, with Python 3.12, the offline checks use only the standard library.

~~~sh
python3 -B test_device.py
python3 -B account.py
python3 -B figure.py
~~~

Optional raw replay uses openpyxl 3.1.5 and Pillow 13.0.0. Point to a cache outside the repository containing the nine [pinned sources](sources.csv), accepting either filename convention. The first command below requests downloads of missing files only. Omit `--download` to require a local cache.

~~~sh
python3 -B source.py /tmp/f18-device --download
F18_DEVICE_SOURCE=/tmp/f18-device python3 -B test_device.py
~~~

`source.py` verifies hashes and regenerates aggregate [observations](observations.json) in memory. `account.py` checks [profiles](profiles.csv), [mass budgets](budgets.csv), [Ca bounds](calcium.csv), [foil crossovers](controls.csv), [Mg inventory](stock.csv), [combined bounds](joint.csv), [Mg pouch](pouch.csv), [pouch mass](pouches.csv) and [additional checks](audit.csv). `figure.py` verifies the original summary figure. Append `--write` to each script in that order to regenerate. All three raw papers and supplementary files remain with the publishers.
