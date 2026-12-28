# Which sodium ageing conclusions change after checking the original measurements?

[Exploratory plan](IMPACT_PLAN.md) · [Station scan](README.md) · [Reproduction, provenance and limitations](IMPACT_REPLAY.md) · [Row-by-row crosswalk](impact_links.csv)

**The warning catches a large recording anomaly already absent from the published efficiency column.** It does not change which cell leads its test group. A separate problem matters more for reuse. In **18 consecutive check-ups** of one severely aged cell, both published efficiency fields match the *first* measured cycle, although the two measurements differ by **2.76–6.12 percentage points**. The first duplicated entry creates an apparent drop of 3.62 points where the actual second cycle is nearly flat.

We compared all 818 cycling check-up exports with the authors' 250-row table `all_good_cell_cyc_DMA`. We matched **all 250 rows** uniquely by cell serial and recorded discharge capacity, then checked duration and reconstructed efficiencies without using them to choose the match. The relevant source is [Bahrke, Rehm, Natterer, Wendlandt & Jossen, EES Batteries 2, 1157–1175 (2026)](https://doi.org/10.1039/D6EB00020G), especially §§2.4–2.5, 3.2–3.3, Table 4 and Figs. 9 and 11. [Data and reduction](https://doi.org/10.14459/2026mp1840745) · [PDF](https://mediatum.ub.tum.de/doc/1861435/1861435.pdf)

**[Follow-up in the cycling and calendar releases](REPEATS.md)** · The two cycles survive in individual files. The joint table changes the selected pass. No unique trigger is identifiable from the values alone.

## One charge record, two ways to count it

A check-up includes two capacity-check cycles. Equation 3 divides discharge Ah by charge Ah for the **same** cycle, including the constant-voltage holds. In file **8981** on cell MJBRe049 the first charge contains the repeated sample identifier, state 1→4 and 16.22 mAh counter rollback found in the [station scan](README.md). Taking final step counters gives **0.82346 Ah charged, 1.21204 Ah discharged and 147.19% apparent efficiency**. Integrating the sampled currents instead gives 0.83896 Ah, 1.21129 Ah and **144.38%**. The rollback alone is far too small to reconcile the quantities. Both reconstructions share the recording and its incomplete time information.

| MJBRe049 · 20–40% SOC, 1C | First CE from counters | Second CE from counters | Published first CE | Published second CE | Published capacity retention |
|---|---:|---:|---:|---:|---:|
| 8899 · row 133 | 99.886% | 99.906% | 99.886% | 99.906% | 99.630% |
| **8981 · row 134** | **147.188%** | 100.051% | **NaN** | 100.051% | 99.622% |
| 9050 · row 135 | 100.025% | 100.054% | 100.025% | 100.054% | 99.595% |

Row 134, at 2775.60 equivalent full cycles (EFC), is the **only missing value in the 500 first/second efficiency entries**. The archive retains the visit, its capacity and a degradation fit. This selective omission is consistent with a quality check. We cannot identify the authors' reason, or infer the processing behind every figure. In §2.5 the degradation fit uses slow **charge** data later in the protocol. The two suspect March events in files 9494 and 9496 occur respectively during slow discharge and arrival discharge. Neither serial appears in this nine-cell reduction.

### Which conclusions survive?

* **Selection.** Section 3.2 describes selecting the highest average efficiency within each test group. Including 8981 gives cell 049 a mean first-cycle CE of 101.504%. Withholding only its first cycle gives **99.981%**, versus **84.460% and 76.740%** for the other cells. Even assigning that observation *zero* leaves 96.756%, the lower bound for any nonnegative replacement with equal weights. Second-cycle, pooled, matched-count and integrated-current comparisons all retain 049. Withholding the whole visit leaves its final capacity unchanged at 99.256% of the initial constant-current discharge, consistent with Table 4's 99.3% at 4013 EFC.
* **Correlation.** Figure 11's 20–40% panel shows mean efficiencies near 100.04%, 84.56% and 76.91%. Matching the descending order, the first-cycle means excluding the event fit within 0.18 points. Withholding that cycle gives Pearson **−0.9891** against the digitized ageing-rate positions, consistent with the reported −0.989. Including it gives **−0.9855**. This is a consistency check on three points, with no replication or causal inference. [Figure check](impact_figure.py)
* **Low CE.** Across 1,636 check cycles, 221 exceed 100% but only one exceeds 110%. **174** fall below 80%. Removing all five visits with state 4 leaves **173** lows. Removing all eight visits with large timing discrepancies leaves **170**. The warning cannot explain widespread low CE. Sections 3.2 and Figs. 4 and 8 also report heating and post-mortem evidence of plating. The scan cannot determine a plating mechanism or assign it to an individual trace.
* **Other groups.** The winners by first, second and pooled means stay the same in every group under either screen. Straight pooling reproduces the archived choices in **seven of nine** groups. For 2C cycling the paper explicitly limits selection by survival. For 0–20% SOC, cell 025 leads archived cell 046 by just 0.064 points, over 22 versus 34 visits. Restriction to the first 22 visits preserves the difference at 0.105 points. Eligibility, weighting and the analysis cut date remain unresolved. [Rankings](impact_ranks.csv) · [Cell means](impact_cells.csv)
* **Repository voltage result.** On the [earlier 0.50 Ah comparison](../../../manuscripts/sodium-rates/README.md), either broad screen changes only cell 021's final supported file, to 9386. Mean gap growth goes from **53.22 to 55.04 mV** and the meter-stress lower bound from 29.68 to 31.51 mV. Fourteen clear increases persist and the lone clear decrease disappears. This replaces the endpoint with an earlier visit. It does not reconstruct 9494.

## A different failure at late life

The crosswalk uncovered a separate issue **after** the planned check. On 231 rows, the archived capacity matches discharge II and both efficiencies match their respective cycles. Row 134 is the screened exception. On the remaining **18 rows, 18–35, all from MJBRe001** at 0–100% SOC and 1C, capacity matches discharge I, `numCurve` is 1 and `EffAhNewFirst` equals `EffAhNewSecond`. Both agree with measured efficiency I to within 0.000001 percentage points. All 18 have distinct second cycles. None carry the station warnings. Duplicate values or `numCurve` = 1 each identify exactly these 18 rows here. Neither rule is validated on another archive.

| Published row · file | Published second field | Reconstructed second CE | Integrated second CE |
|---|---:|---:|---:|
| 17 · 8723 | 98.756% | 98.756% | 98.760% |
| **18 · 8750** | **95.134%** | **98.778%** | **98.782%** |
| 35 · 9255 | 91.672% | 97.243% | 97.241% |

Over these 18 visits, the mean is **93.716% versus 98.060%**. Using the measured second cycles raises the full 35-visit second-cycle mean by **2.234 points**. All 18 differences retain their direction if each of the four individual charge and discharge totals can vary independently by ±0.70% on fixed recorded endpoints. The exact first possible tie is at ±0.714% for the counters and ±0.716% for current integration. This stress test assumes complete windows. It cannot fix missing data. [Derivation and scope](IMPACT_REPLAY.md)

**The capacity effect of switching passes is much smaller.** The largest change against always using discharge II is 0.192 points. At row 35 the archive gives 18.327% retention, matching Table 4's 18.3%. Always using the second constant-current discharge gives 18.160%. Including its voltage hold in both numerator and baseline gives 23.338%. The constant-current choice thus matters more than which repeat is used. All 18 rows occur below the 70% fitting cutoff and have missing `LLI`. There is no basis here to revise the paper's fitted inventory loss or claim the upstream cause of the field duplication.

### What counts as reaching 70%?

Section 2.4.1 specifies the second cycle for capacity. The archived `SOH` equals the ratio of **constant-current** step Ah to initial second constant-current step Ah in all 250 rows, using the identified pass. The full constant-current plus constant-voltage capacities used for efficiency give a different retention convention. Keeping the second pass fixed, the last visit above and first visit at or below 70% are as follows. Each entry is an interval in published EFC, without interpolation.

| Selected full-range cell | Constant current | Including hold |
|---|---:|---:|
| 001 · 1C | 1423–1568 | 1568–1699 |
| 029 · 2C | 303–439 | 439–569 |
| 092 · 0.5C | 1243–1381 | 1243–1381 |

The 2C cell crosses earliest either way. The paper's approximate 300 EFC statement in §3.3.3 merits this qualification. At 303.44 EFC the two retentions are 72.36% and 74.37%. At 438.72 they straddle 70%. The first under-threshold observations differ by one visit, without evidence of extra physical life. The archived 2C endpoint is file 8161, row 78, at 1449 EFC and 30.814%, matching Table 4. An additional curated visit **8186** lacks a matched reduction row and gives 12.135% by the second constant-current step. No EFC or validity is assigned to this later record. Using the last available file silently would substantially alter the endpoint. [Thresholds and totals](impact.json)

**Publication case.** Report the independently checkable mismatch between the archived fields and the two physical passes, with 8981 as an example where the public reduction already has a missing value. The generic warning about efficiency is established. [Gyenes et al.](https://scispace.com/papers/understanding-anomalous-behavior-in-coulombic-efficiency-2l6n4wy63z?utm_source=chatgpt&utm_medium=tool) document above-unity efficiency caused by electrode overhang in lithium-ion cells. [Gering et al.](https://scispace.com/papers/battery-data-integrity-and-usability-navigating-datasets-and-3fdlf3hd?utm_source=chatgpt&utm_medium=tool) discuss equipment, polarization and repeatability limits. [Rodrigues](https://scispace.com/papers/coulombic-efficiency-and-capacity-retention-are-not-3l52d6fa?utm_source=chatgpt&utm_medium=tool) shows why translating efficiency into a reaction rate can fail. These abstract-level comparisons do not establish priority. The next decisive evidence is the table-generation code and eligibility log for rows 17–18, 78 and 134, followed by independent replay on another release. Preserve both passes, the hold convention, exclusions and the exact endpoint used for each panel.

Source data by Julius Bahrke et al., Technical University of Munich, 2026. Derived tables and figure measurements are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Credit, transformations and tests](IMPACT_REPLAY.md)
