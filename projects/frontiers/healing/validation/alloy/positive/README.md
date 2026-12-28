# How much extra lithium can the O2 oxide take?

[Parent silicon study](../) · [Source audit](sources.md) · [Discharge profile](profile.csv) · [Calculations](positive.py) · [Tests](test_positive.py)

Retrospective study, 28 December 2026.

**The closest measured positive supports considerable extra intake, but leaves the high-alloy cell unexplained.** In [Sugiyama’s separate Toyota patent](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12015153), Comparative Example 1 has the same nominal Li₀.₇Mn₀.₅Ni₀.₂Co₀.₃O₂ formula as [Matsuyama’s solid cell](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12308382). Sugiyama assigns it to single-phase O2 by XRD. A Li-metal **liquid half-cell** takes about 152 mAh/g on first charge and returns 216.8 mAh/g on discharge. The extra 64.9 mAh/g corresponds to a final 0.927 Li per formula unit if all current is oxide exchange. Matsuyama’s 74% alloy row would need **1.118** if every gram of feed Li stayed in the mixture, the dry masses apply, silicon stops at 3.75 Li/Si and nothing else stores charge. Neither endpoint is a chemical assay.

**Most extra output arrives below 3 V vs Li.** The undoped positive reaches 3 V vs Li after 155.45 mAh/g. That leaves only 3.58 mAh/g beyond the first charge if discharge stops there. Below 3 V it adds another 61.35 mAh/g, about 94% of the net excess at a 2 V cutoff. A silicon negative and resistance reduce cell voltage further. The decision to add more lithium therefore depends on the load cutoff, the negative potential and the energy in the last part of discharge.

![First discharge against net first-cycle capacity for three oxides](net.svg)

## What transfers to a solid cell?

[Fig. 7 and Table 1](sources.md) give the first cycle at 0.1 C between 4.8 and 2.0 V vs Li. The half-cell can draw extra Li from its counterelectrode. Matsuyama measures a Nb-coated positive in a solid cell, charged and discharged at 0.105 mA with constant-voltage stages. Section 3 gives 4.8 and 2.0 V without an individual electrode trace. Treat these as cell limits. The nominal dry positive makes that 6.85 mA/g. A defined 0.1 C capacity basis for the half-cell and the duration or termination current of the solid cell's holds are unavailable. Both disclosures come from Toyota. They have different inventors, priorities, powder preparation and cells. The data cannot establish independent replication of the solid cell.

| First cycle, mAh/g positive | Charge | Discharge | Extra | Apparent terminal Li | Charge beyond Si room |
|---|---:|---:|---:|---:|---:|
| Sugiyama, liquid, measured curve | 151.87 | 216.8 | 64.93 | 0.927 | Li foil |
| Solid, only Si room | 117.61 | 237 | 119.39 | 1.118 | 0 |
| Solid, fill exactly to one Li | 151.23 | 237 | 85.77 | 1.000 | 33.62 |
| Solid, borrow half-cell charge | 151.87 | 237 | 85.13 | 0.998 | 34.26 |
| Solid, borrow half-cell **net** | 172.07 | 237 | 64.93 | 0.927 | 54.46 |

Only the first row has a measured charge trace. All solid cases fix Matsuyama’s discharge and change the assumed charge. The half-cell charge overlaps the 151.23 threshold under a 150–154 figure-reading stress. The match cannot distinguish the two explanations. In particular, borrowing the **same charge** across the complete alloy ladder fails the simple one-Li model at 62.5% alloy. Even at 154 in and 245 out, the apparent terminal value is 1.018. No assumption that the 88.2% zero-output device charged successfully is warranted. [Scenarios](scenarios.csv) · [Full counterfactual ladder](transfer.csv)

The half-cell's charging branch sits near 4.43 V when it has accepted 117.61 mAh/g. If this branch transferred unchanged, reaching 4.8 V terminal at that point would require at least 0.365 V additional drop with a nonnegative Si potential. That is about 3.48 kΩ at 0.105 mA for a purely ohmic explanation. This compares two different cells. Neither a resistance nor a voltage at that state was measured in the solid cell. A constant-voltage hold at falling current also changes this comparison.

## Inventory test

The [balance](balance.csv) uses the parent’s dry convention. Capacities are per gram of nominal positive active material. With F = 96485.33212/3.6 mAh/mol, the negative to positive active mass ratio and initial Li mass fraction in the negative blend are

```text
r = (5.4/1.816)/(18 × 1.5/1.762) = 0.194053
w = 0.740 × 0.440/(0.440 + 0.375)
room = r F [3.75 (1 − w)/28.085 − w/6.94] = 117.61 mAh/g
U = F / mass(Li₀.₇Mn₀.₅Ni₀.₂Co₀.₃O₂) = 285.90 mAh/g per Li
```

With first charge C and return D, apparent final Li is 0.7 + (D − C)/U. One octahedral hole per close-packed oxygen gives two per formula. With one transition metal retained and all cations using those sites, at most one remains for Li. The starting vacancies then admit 0.3 U = 85.77 mAh/g beyond what was extracted. This is a structural hypothesis. Reaching 1.118 requires another site population, displacement, conversion or changed composition. Charge neutrality alone does not forbid that value. At O²⁻ stoichiometry the required average metal valence is +2.882.

Let p be positive-side oxidation during charge, d positive-side reduction during discharge, both outside the oxide. Then oxide uptake is D − C + p − d. Positive oxidation **increases** the minimum charge needed to fill the host and deliver D. On the solid side at least 33.62 + p − d must go outside the assumed silicon headroom if that number is positive. On the half-cell side p − d = 20.84 would bring apparent 0.927 to actual 1.000, and 54.46 would bring it to 1.118. Coulometry cannot identify these channels alone.

* **Composition escape.** Let T be the total transition metals, y the initial Li, z retained Na, o the oxygen count and a the active oxide fraction. The site model gives extra = a F (o − T − z − y)/M, using the changed initial molar mass M and the same metal proportions. At a = 1, z = 0, o = 2 the no-sink explanation requires y ≤ 0.586 at T = 1, or T ≤ 0.906 at y = 0.7. These are separate thresholds. Retained Na, less oxide or a smaller site count tighten them. In the scenario o = 1.98 the number of octahedral sites is also taken as 1.98. An oxygen vacancy need not remove a whole crystallographic site. [Sensitivity table](chemistry.csv)
* **Initial composition is consequential.** Matsuyama’s precursor masses predict 0.699 Na/TM assuming pure stoichiometric carbonates. No quantified Li assay after exchange is given in the example. In a different [Saito and Fujimoto study](sources.md), preparative 0.7 Na/TM gave measured 0.94 or 0.86 Li/TM in two Co-rich O2 materials. That deviation runs in the wrong direction for this escape, yet shows why precursor counts alone cannot establish the initial inventory.
* **Reduction of the negative electrolyte.** The dry recipe supplies 0.10824 g formal Li₃PS₄ equivalent on the negative side per gram positive. Absorbing 33.62 requires 311 mAh/g of that equivalent, or 2.09 electrons per formula. [Siller et al.](sources.md) measure 218 mAh/g on a different Li₃PS₄–carbon electrode swept down to 0 V **after oxidation**. Transferring the whole gross discharge would cover 23.60 and leave 10.02 mAh/g. Their full conversion stoichiometry at Li₃P permits eight electrons. The required 26% of that chemical scale is plausible by atom count alone. Neither the actual conversion fraction nor the extent of irreversible trapping follows from the scan. Attributing all of a positive-side 86 or 149 mAh/g electrolyte oxidation to extra current would raise the negative requirement to 402 or 468 mAh/g equivalent. [Sensitivity](sinks.csv) · [Positive-side control](../audit/)

## Voltage discrepancy and limits

For the undoped oxide the digitized Fig. 7 gives **3.620 V**, while Table 1 reports **3.56 V**. The respective values are 784.79 and 771.81 Wh/kg of positive material. Both substituted curves reproduce their printed means within 5 mV. A monotone profile allowed ±2 mAh/g horizontally and ±25 mV vertically still averages at least 3.570 V on the calibrated domain. A wider ±3 mAh/g, ±40 mV stress admits the printed value. A different averaging convention or trace remains possible. [Checks and uncertainty](sources.md) · [Bands](bands.csv)

Use [profile.csv](profile.csv) for the plotted branch and rerun any design with the printed mean. A uniform −59.86 mV shift is one sensitivity, with a changed endpoint voltage. It does not reconstruct a missing experimental trace. The 0.2 mAh/g output grid interpolates digitized pixels. At equal charge and discharge the steep fall around 3.2 V makes precise alignment unreliable. Changing first input from 150 to 154 moves the inferred crossing from about 3.37 to 3.05 V. The last 64.93 mAh/g beyond nominal charge contributes about 177.55 Wh/kg positive. All figures exclude negative voltage and inactive mass.

## Decisive measurements

1. Assay the exchanged powder before coating, after coating and after discharge on sacrificial matched cells. Resolve Li, Na, metal ratios, oxygen, coating fraction and surface salts. Distinguish bulk occupancy from surface products using complementary diffraction and local probes. The two patents' basal line shapes differ. Their common formula cannot guarantee the same structure or vacancy population.
2. Compare one powder lot in Li-metal half-cells and referenced solid cells. Record both electrode potentials, actual oxide and negative masses, first input and return including holds, and integrated energy to the intended terminal cutoff. Include carbon–electrolyte blanks with the same mass ratios on both sides. Assay retained feed Li, chemical consumption before cycling and reduction products at the top of charge.
3. If the dry 74% preparation really has room near 117.61 and the intact positive takes at most 85.77 extra, then 237 out needs another 33.62 mAh/g path. That is about 0.515 mAh on the nominal disc. If joint upper bounds on other storage and net non-oxide positive reduction fall short, reject at least one mass, assay, endpoint or host assumption. If the actual positive can accept ≥119.39 extra at the measured cutoff, this particular shortfall can vanish. Demonstrate the net uptake chemically and electrically before attributing it to new sites.

## Reproduce

Run from this folder with Python 3.10+ and the existing [parent data](../table1.csv).

```sh
python3 -B positive.py
python3 -B plot.py
python3 -B test_positive.py
```

The regular suite uses the standard library and committed digitizations. [Optional primary replay](sources.md) checks five file digests and re-extracts all image-derived inputs. No downloaded papers or patent scans are included.
