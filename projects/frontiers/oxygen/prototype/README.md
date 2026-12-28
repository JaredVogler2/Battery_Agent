# Can zirconium stabilize voltage without spending the lithium inventory?

F14 · Reversible oxygen storage · Prototype proposal and independent reanalysis

**Test a phosphate surface treatment on a lithium-rich, cobalt-free oxide with internal zirconate slabs.** The zirconate material already exists. In the published workbook it delivers 53% more capacity than its control at cycle 300, yet the implied cumulative difference between charge in and discharge out is **3.31 times** that of the control. The proposed treatment aims to keep the voltage benefit while reducing this imbalance. The combined cathode has not been built or demonstrated here.

The oxygen accounting gives a different answer from [F09](../next/). Across 30 profiles in this independent study, two fixed group means **can** match the observed voltage fade if the component shares move enough. Starting the higher-voltage share at an illustrative 55% requires a drop of at least **15.57 percentage points** by cycle 300. The authors did not report those discharge shares. This result gives a measurement target and a counterexample to generalizing F09 across materials.

[Voltage profiles reduced to capacity bins](bins.csv) · [Integrated means](means.csv) · [Share thresholds](bounds.csv) · [Constructive allocations](witness.csv) · [Cycle data](cycling.csv) · [Charge accounting](ledger.csv) · [Coating masses](doses.csv)

## What the independent experiment shows

Jicheng Zhang et al. compared Li₁.₂₁Ni₀.₂₈Mn₀.₅₁O₂ (LR) with Li₁.₂₁Ni₀.₂₈Mn₀.₄₉Zr₀.₀₂O₂ (LSLR, labeled Zr here). They report Li₂ZrO₃ slabs in Li₂MnO₃ domains, a shift in local oxygen bonding and suppression of oxygen release and cation migration. The measured cell voltages include polarization. We analyzed the numerical source workbook for [Fig. 2c,e and Supplementary Table 1](https://doi.org/10.1038/s41467-021-23365-9) separately from those mechanistic interpretations.

| Fig. 2e, 250 mA/g, cycles 5–300 | LR | Zr |
|---|---:|---:|
| Reported capacity, cycle 5 → 300, mAh/g | 188.8 → 110.1 | 184.2 → 168.7 |
| Reported voltage, cycle 5 → 300, V | 3.614 → 3.196 | 3.589 → 3.456 |
| Mean of 296 reported coulombic efficiencies | 99.484% | 98.543% |
| Sum of discharge capacity, Ah/g, if capacity is discharge | 44.60 | 52.25 |
| Implied net charge imbalance, mAh/g | 233.1 | 770.9 |
| Imbalance if capacity instead means charge, mAh/g | 229.7 | 759.4 |

For reported discharge $Q_i$ and efficiency $e_i=Q_{dis}/Q_{ch}$ as a fraction, sum $Q_i(1/e_i-1)$. If capacity is charge, sum $Q_i(1-e_i)$. Keep values above 100% as recorded. Counting only positive differences gives 259.2 and 770.9 mAh/g respectively for the first convention. This is a charge ledger. Lithium loss, reversible shuttling, counterelectrode effects, calibration error, and data processing could give different relations between imbalance and usable lithium. The original paper discusses stability of efficiency. Our calculation addresses its **level and accumulated effect**. Raw unrounded paired charge/discharge records and replicate cells are needed for confirmation.

**Sensitivity to efficiency errors.** The [stress table](stress.csv) raises every Zr efficiency and lowers every LR efficiency by the same number of percentage points, with capacities held fixed. These directions minimize the difference if each efficiency can deviate independently by that amount, since charge inferred from discharge decreases with efficiency. A ±0.50 point allowance leaves 43.6 mAh/g greater net imbalance for Zr. The result reverses beyond ±0.5442 points. This is a calibration target for replication, with no measured error distribution implied.

**A full-cell stress test.** Suppose only 20% of cycle-5 discharge capacity is available as a total lithium-loss allowance for cycles 5–300. At unchanged throughput, the Zr case fits this allowance if at most 4.78% of the net difference costs cyclable lithium, ignoring all other losses. If every excess unit costs one lithium equivalent, a constant efficiency of **99.9295%** would be required. These assumed budgets are design stresses. They cannot predict full-cell life.

**Choice of voltage statistic matters.** In Fig. 2c we integrate each normalized branch of LSLR. The discharge mean decreases from 3.49275 V at cycle 10 to 3.37454 V at 300. The corresponding charge means are 4.00416 and 4.00112 V. The gap grows from 511 to 627 mV. Branches have separately normalized capacities, so this gap alone cannot give round-trip efficiency. At all 30 sampled cycles the Fig. 2e Zr voltage lies within 5.3 mV of the voltage at half discharged capacity in Fig. 2c, yet **76–105 mV above** the integrated mean. The exact definition and identity of the underlying cells need confirmation. Use integrated profiles for energy. We have no equivalent 30-profile LR series from this panel.

## A test across many discharges

Let $M_i$ denote average terminal voltage over normalized discharged capacity. Split each increment nonnegatively between two groups with common means $R>S$. Assign the oxygen label to the higher group as a hypothesis only. A share $a$ at cycle 10 and gap $g=R-S$ imply

$$
S=M_{10}-ag,\qquad R=M_{10}+(1-a)g,\qquad f_i=a+(M_i-M_{10})/g.
$$

Because each discharge is decreasing, the largest voltage integral assignable to share $f_i$ is $A_i(f_i)$, the integral over its first $f_i$ of capacity. The necessary and sufficient test is $0\le f_i\le1$ and $f_iR\le A_i(f_i)$ for every cycle. A uniform allocation gives the smaller integral $f_iM_i$. Interpolate between that allocation and the earliest possible assignment to reach the required value. Regression on an assumed redox peak is unnecessary.

For fixed $a$, increasing $g$ moves both endpoints outward. If a larger interval works then any nested interval still spanning the observed means works. To see this, mix the two existing group distributions in different proportions to obtain the two inner means. Give these mixtures the unique weights that recover $M_i$. Their combined proportions of the original groups must then equal the original proportions, preserving the full discharge curve. Thus bisection finds the greatest feasible $g$, which minimizes the required drop $(M_{10}-M_{300})/g$.

For a bin of width $1/200$ with mean $m$ and extrema $l,h$, the integral over its first fraction $t$, divided by bin width, lies between $tm$ and $\min(th,m-(1-t)l)$. The lower curve uses an attainable uniform split within the partial bin. The upper curve corresponds to an optimistic step from $h$ to $l$ preserving its average. Both preserve voltage ordering. Bisection with each bound brackets the optimum for the linearly interpolated source data. Saved digits reflect numerical precision. This does not account for experimental uncertainty.

| Assumed cycle-10 share | Required drop by 300, points | Cycle limiting the feasible gap |
|---:|---:|---:|
| 25% | 16.38 | 30 |
| 45% | 15.98 | 140 |
| 55% | 15.57 | 170 |
| 65% | 14.94 | 260 |
| 85% | 13.36 | 300 |

At 55% the minimum drop lies between 15.5706 and 15.5709 percentage points after outward rounding. A feasible split uses **3.83436 and 3.07522 V**, with the higher share reaching 39.43% at cycle 300. In [the witness](witness.csv), mix denotes the weight on earliest allocation, with a uniform split in the boundary bin. Cycle 170 requires assigning all its earliest 45.60% to the higher group up to bin resolution. This extreme assignment is a logical possibility, with no independent evidence for its physical realism.

**Direct transfer check.** Impose the same endpoint shares as F09 (55% → 34%) on Zhang's cycles 10 and 300. The [second allocation](matched.csv) fits all 30 discharges at fixed means of 3.74604 and 3.18316 V. That 21-point swing was insufficient for the two Marie profiles in F09. The chemistries, cycle numbers and operating conditions differ. Only the accounting test and hypothetical shares are matched.

**Falsifier.** A calibrated cycle-10 share of 55% and a drop to 45% would already contradict the fixed-means model. Even the largest cycle-10 gap (0.81245 V) times that change accounts for only 81.25 mV of the observed 118.20 mV decline. With $D=M_{10}-M_{300}$, the [F09 inequality](../next/) gives the larger group decline a lower bound of $D-0.10 G_{10}^{max}$. It requires at least one assigned mean to fall by 36.96 mV, or 16.96 mV with independent ±10 mV pointwise voltage errors and exact shares. The shares in this example are hypothetical. Measure oxygen and metal charge at cycles 10, 170 and 300, including around 46% discharge at cycle 170. Gas analysis and calibrated oxygen spectroscopy alongside metal valence changes should check for internal opposing reactions, which would violate the nonnegative decomposition. The shares can also vary nonmonotonically in this model.

## Build and challenge the candidate

**Hypothesis.** Internal Zr ordering could preserve discharge voltage while a small surface phosphate dose suppresses high-voltage electrolyte oxidation. Increased resistance, Li extraction during coating or disruption of the internal structure could erase the benefit. The measured imbalance may also originate elsewhere.

1. Reproduce the two Zhang cores by oxalate coprecipitation using the target Ni, Mn and Zr ratios, LiOH·H₂O with 5% Li excess and 900 °C for 12 h in air. Verify bulk ratios by ICP, layered structure by diffraction and internal Zr ordering by microscopy and local spectroscopy. Nominal Zr content alone cannot verify the slabs.
2. Split each batch into untreated, sham-processed, **0.16%** and **0.50%** AlPO₄-equivalent arms by mass of starting core. Start with the sequential aqueous aluminum nitrate and diammonium hydrogen phosphate deposition, 80 °C evaporation and 700 °C oxygen anneal for six hours reported by [Li et al.](https://doi.org/10.3389/fchem.2020.00597) on a different layered oxide. Match solvent and thermal history in the sham. Assay residual Li, Al and P, surface coverage, layer thickness, impedance and post-anneal Zr ordering before testing.
3. Use matched 80:10:10 treated powder, conductive carbon and PVDF on Al foil, 2–3 mg/cm² powder loading. Randomize at least three independently synthesized batches with at least three cells per arm per batch for a pilot. Block by batch. Replicate Zhang's nominal 2.0–4.8 V vs Li/Li⁺ at 250 mA/g after common documented formation, recording both branches, holds, temperature and gas evolution. Use qualified high-voltage facilities with pressure, temperature and gas safety limits. Compare graphite full cells with matched finite Li inventory and reference electrodes before extrapolating to applications.
4. Advance a dose only if it halves mass-normalized net imbalance against sham Zr, preserves at least 95% of cycle-300 integrated discharge energy per gram of **treated powder** versus sham Zr and retains the voltage benefit versus equivalently treated LR. Treat uncertainty spanning any gate as inconclusive. These are pilot criteria chosen here. Even halving the imbalance would miss the stringent full-lithium-loss budget. Require independently measured lithium loss within budget before scale-up. If oxidation products and imbalance fail to decrease together, investigate the counterelectrode and leakage before attributing change to passivation.

**Why two doses?** Li et al. describe approximately 1 g Al(NO₃)₃·9H₂O and 0.35 g (NH₄)₂HPO₄ per 200 g core alongside a roughly 0.5% surface result. At complete 1:1 conversion these approximate feeds supply at most **0.323 g AlPO₄ equivalent**, or 0.162% of starting core. A 0.50% stoichiometric feed would need about 3.076 g and 1.083 g respectively. Approximate recipe masses, assay conventions or reporting could explain the distinction. Confirm actual deposition instead of assigning a thickness from these numbers. [Wu et al.](https://doi.org/10.1021/am508579r) report AlPO₄ and Li₃PO₄ together on another lithium-rich, Fe-containing cathode at higher doses. Neither precedent validates the proposed pairing.

## Patent comparison and scope

[US 6,677,082, issued January 13, 2004](https://patents.justia.com/patent/6677082), *Lithium metal oxide electrodes for lithium cells and batteries*, was reviewed via the US grant text mirrored by Justia, claims 1, 10, 11 and 13. Claim 1 describes an initially discharged nonaqueous positive electrode with layered LiMO₂ and Li₂M′O₃, Ni-containing M averaging +3, Mn-containing M′ averaging +4 and Li to combined metal ratio between one and two. The proposed core has ratio 1.21/0.79 ≈ 1.53. A formal decomposition uses 0.37 LiMO₂ plus 0.42 Li₂M′O₃, with Ni₀.₂₈Mn₀.₀₉ in the first metal inventory and Mn₀.₄₀Zr₀.₀₂ in the second. Thus the normalized component fraction is 0.37/0.79. The assumed valences require average Ni near +2.68 if Mn and Zr are +4. Composition alone cannot establish site assignments, actual valence or layered ordering.

Claims 10 and 11 expressly include mixed Mn/Ni and Mn/Zr choices. Claim 13 addresses a cell. Those claims do not require the proposed phosphate dose or the charge-imbalance criterion. Adding a coating need not avoid a broader claim. Zhang already disclosed the core and other authors disclosed phosphate treatments. No priority, legal status, patentability, infringement or freedom-to-operate conclusion follows from this limited comparison.

## Data and replay

J. Zhang, Q. Zhang, D. Wong, N. Zhang, G. Ren, L. Gu, C. Schulz, L. He, Y. Yu and X. Liu, [Addressing voltage decay in Li-rich cathodes by broadening the gap between metallic and anionic bands](https://pmc.ncbi.nlm.nih.gov/articles/PMC8144552/), *Nature Communications* (2021). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) applies to the source-derived tables. Changes include extracting and renaming columns, binning and integrating curves, testing conditional allocations and accumulating charge. No endorsement implied.

The workbook's Figure 2c sheet has cycle labels on row 3 and 30 pairs of normalized capacity and voltage columns. Skip nonnumeric separators from row 5 onward. Split after peak voltage, mapping 0–1 to charge and 1–2 to discharge. Integrate piecewise linearly. Figure 2e uses rows 4–299, with paired LR and LSLR fields for capacity, efficiency and voltage. The saved data permit offline calculation using Python 3.11+. Tests use NumPy and SciPy. Optional source replay uses openpyxl and checks the file SHA-256 in [prototype.py](prototype.py).

~~~sh
python3 -B prototype.py
python3 -B test_prototype.py -v
export ZHANG_XLSX="$(mktemp -d)/zhang.xlsx"
curl -fsSL https://pmc-oa-opendata.s3.amazonaws.com/PMC8144552.1/41467_2021_23365_MOESM2_ESM.xlsx -o "$ZHANG_XLSX"
python3 -B test_prototype.py -v
~~~

To intentionally regenerate, use `python3 -B prototype.py --source "$ZHANG_XLSX" --write`. [Tests](test_prototype.py) include direct reconstruction of both group means on all cycles and independent linear programs at the limiting cycles.
