# Where the second efficiency disappears

[Question and checks](REPEATS_PLAN.md) · [Initial comparison](IMPACT.md) · [Source links and replay](REPEATS_REPLAY.md) · [Computed diagnostics](repeats.json)

**The two cycles survive export. The combined cycling table changes which discharge it represents.** On one serial this change also makes both efficiency fields equal to the first cycle's value. None of the **104 calendar rows** shows that equality. The field name alone does not establish a processing mistake. The public files give several competing explanations for the selection and cannot identify its cause.

## Independent evidence of a change of pass

We checked eight individual `Good_Cells` MATLAB files against the text exports, including both sides of the change and the final check-up. Their SHA3-512 digests also match the corresponding `All_Cells` MATLAB files. Across **208,559 rows** the nine numeric columns tested agree exactly after skipping the text file's initial `CalcOnce` row. Both cycles are present in each. [Comparison](repeats_good.csv)

Next we matched **250 cycling and 104 calendar rows** from the two official DMA tables by cell and discharge Ah. Each match also agrees in the discharge starting time inside the nested `data` structure, duration and both adjacent constant-current charges. All 354 check-ups contain a first and a second discharge with raw cycle counters 1 and 2. Their efficiencies differ in every case.

| Published `numCurve` | Cycling | Calendar | Selected discharge | Charge before it | Charge after it | Sources of the two efficiency fields |
|---|---:|---:|---|---|---|---|
| 1 | 18 | 0 | First check | First check | Second check | First and first |
| 2 | 168 | 75 | Second check | Second check | Preparation for GITT | First and second, one missing first |
| 3 | 64 | 29 | Second check | Second check | Preparation for GITT | First and second |

The evidence includes a change of the neighboring **charge**, independent of the duplicated values. For MJBRe001 the plan remains `NaIon_CU_aging_V5_2hPause.pln` across the switch. In row 17 (8723), `tFirstLine` in hours is 7.31596, matching discharge II. In row 18 (8750) it is **4.22139**, matching I. Discharge II still occurs at **7.31584**. The selected charge before and after row 18's discharge is 0.33572 and 0.32412 Ah. Around discharge II the corresponding pair would be 0.32412 and 0.31945 Ah. [Raw phase summaries](repeats_source.csv) · [Published scalar summaries](repeats_mat.csv)

**A reusable distinction.** On every row the plain `EffAh` equals the magnitude of the selected constant-current discharge divided by the *following* constant-current charge. The paper's Eq. 3 uses the same cycle's preceding charge and includes both voltage holds. The two metrics answer different questions. Across the 18 switched visits, plain `EffAh` averages **107.57%**, both `EffAhNew` fields average **93.72%**, and the separately measured second-cycle efficiency averages **98.06%**. A reader using a generic efficiency field could even reverse the sign of the apparent imbalance. The authors do not identify the plain field as Eq. 3.

## What can explain the number?

**The distinction between 2 and 3 is consistent with counting an initial discharge.** Check-ups begin with an arrival discharge before either capacity check. Among the 354 rows, every 3 starts that discharge at or above 3.1345 V, while every 1 or 2 starts at or below 3.0619 V. The midpoint between the cycling extremes alone is 3.0702 V. It also separates all 104 calendar rows. Using midpoint thresholds on arrival capacity, duration or sample count each misses calendar row 50. These comparisons are retrospective. The calendar observations share investigators and equipment and do not test the transition to 1.

**One fixed minimum for all discharges fails.** Count the arrival and two check discharges exceeding the same threshold. Exhaustive minimization gives at least 18 wrong numbers using initial voltage, 27 using constant-current duration, Ah or sample count, 26 using Ah with the hold, and 24 using duration with the hold. This excludes a simple counting rule under those choices. It leaves open exceptions, different gates by phase and other eligibility tests.

A matched counterexample also defeats a lower cutoff on the **second constant-current discharge** alone. Row 18 switches to I even though II contains **207 samples, 0.354001 Ah**. Row 78 (MJBRe029, file 8161) retains II at **207 samples, 0.352797 Ah**. Including the hold separates the groups, with a gap from 0.42330 to 0.43685 Ah in the second discharge. This association with low capacity admits several other explanations.

Two different rules fit every published number. Start with 3 if arrival voltage exceeds 3.10 V and 2 otherwise. Replace that number with 1 if either of the following conditions is used as the sole override.

* The first constant-current charge lasts less than 0.55 h.
* The first check discharge starts below 3.657 V.

The thresholds were chosen inside observed gaps. Neither has independent support as a software setting. The two rules **disagree on seven other check-ups** from serials 020 and 053. All seven have low voltage but long first charges. [Filenames and predictions](repeats.json) give a small discriminating set for an author-side replay. There are no public reduced labels for these seven visits. The unlinked 2C file 8186 cannot resolve this either.

## Do the published figures settle the question?

No. [Bahrke et al.](https://doi.org/10.1039/D6EB00020G) describe pairing by cycle, selecting the second cycle for capacity and restricting degradation fits. We found no operational specification for `numCurve` or its fallback in the article, [release metadata](https://mediatum.ub.tum.de/1840745) or inventory. The eight checked individual files predate the combined reductions by MATLAB creation headers. That sequence is consistent with a later processing decision. It does not establish the origin of the published plots.

A separate, post hoc check illustrates why the table should not be assumed to be the plotting input. On Fig. 9h, use the published EFC and CE of row 14, **before** the change to 1. Both sources agree on **38.09% and 66.93%** in file 8604. The orange trace is a candidate match to the first value and the next dip at 62.11%. In a 13 × 21 pixel neighborhood at the expected 38.09% point, **120 of 273 pixels** are orange. At the expected 66.93% point **all 273 are white** irrespective of series color. The same plot also lacks a mark at the row 35 position implied by Table 4's endpoint and the archived efficiency. The blue series has two visible levels at its right end, so distinguishable cycle values can appear in this panel. [Pixel checks and controls](repeats_figure.json)

This rules out direct unmodified plotting of all the released row pairs at their archived coordinates in that panel. It cannot establish a serial-to-color assignment, distinguish a different analysis snapshot from filtering, or demonstrate that the 18 duplicated fields reached a particular plot. Their impact on reuse is real. The case for a revision to the paper's degradation conclusions remains unproven.

**The decisive artifact would be the routine that assigns eligible discharges, its intermediate list of curves and the plot inputs for these exact files.** Until then keep the published fields, reconstructed same-cycle efficiencies and quality flags side by side. For a second-cycle metric, check the physical pass in the raw data. The calendar result is a useful negative control for a universal export defect.

Source data and figure by Julius Bahrke et al., Technical University of Munich, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Attribution and methods](REPEATS_REPLAY.md)
