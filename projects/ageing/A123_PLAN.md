# Timing transfer to another laboratory and ageing histories

**A31 and A32 · 27 December 2026.** A29 and A30 are known. We inspected the Borealis catalog, README, ZIP directories and the columns, timing and group structure of the three cycle-zero CSVs. Their targets and voltage comparisons have not been scored. No later measurement was used to select the times. [Anselma, Kollmeyer, Lempert and Zhao, Borealis v1.1](https://doi.org/10.5683/SP3/23MFNE) · [Study](https://doi.org/10.1016/j.apenergy.2021.116440).

## Data and outcome

Use all 118 HPPC CSV entries in the three A123 2.5 Ah LFP archives. Preserve source names, lengths, checksums, serials, test chronology and reasons for any exclusions. Check duplicates, repeated cycles and premature endings. Use the original CSV definition. A123 uses repeated discharge and return pulses, different preceding loads, approximately 30-minute pauses after approximately 0.75 A discharge and a different cell model. This challenges transfer of the **timing comparison**, not the magnitude of Rehm errors.

Use all approximately 1,800 s zero-current pauses in the main HPPC procedure following a discharge block. Check step and program clocks and record first voltage near 10 s and final voltage. Forecast net Wh delivered from the end of that pause through the end of that file's HPPC procedure, including any future return charge. Check signed counter differences against independent right-endpoint integration of power on the step clock. Check Ah similarly. Review any disagreement above 0.5% of nominal energy (8 Wh) or capacity (2.5 Ah) for any remaining suffix. Keep suspect records visible and assess integral sensitivity. A separate outcome counts only subsequent discharges in the main procedure, omitting return pulse sequences. Document procedure or label variations. Retain at least three valid rests for within-file comparisons. Flag incomplete protocols separately and show their effect when measurable.

## A31 · Cycle zero

Compare 10 seconds with end-of-rest under the A26 ambiguity test at ±1 mV. Repeat for exact voltage and ±5 mV. Report early, last and paired nearest-voltage estimates in the other two files with equal donor weighting as in A30, mean prediction and the known-position comparator. Require early MAE at least 20% lower than last, improved on at least two of three serials and no early overestimate above 0.25 Wh for a full positive decision. Preserve ties, temperatures and worst cases. Report the tests separately.

## A32 · Later checks

For each eligible later file use only the latest completed eligible earlier check on that serial. Use recorded dates for ordering. Keep records with different rest counts. Compare identical forecasts to A31. For ordinal matching use the same position from the start, predicting zero beyond the prior sequence. Keep the position baseline separate since the main problem hides history. Report equal weight per serial after averaging equally across its files and within file, plus worst individual errors. Stratify by changed versus unchanged number of pauses and report each serial. Repeat using the initial test only as a fixed reference. Compare early versus last with the same A31 criteria, requiring at least 30 held-out visits over all three serials. Use only elapsed records and no same-visit outcomes to generate forecasts. This is a retrospective evaluation of new files in three histories. A safety recommendation or population estimate cannot follow from this sample.

Use aggregate analyses and reproduction code with external source files. Catalog terms are CC BY-SA 4.0, and the instrument README states CC BY 4.0. Use the catalog terms for any data adaptations.
