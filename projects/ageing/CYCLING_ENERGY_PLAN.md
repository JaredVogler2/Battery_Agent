# A09–A10 · Does rested voltage transfer from storage to cycling?

2026-12-27 · Analysis plan before scoring the opening discharges of the cycling cohort. We know the [A02 reference capacities](BENCHMARK.md), [A07 predictions](VOLTAGE.md) and [calendar error sensitivity](VOLTAGE_LIMITS.md). We inspected filenames, serial overlap, step order, dates, test plans and the first voltage in two cycle files. The A11 analysis uses only calendar data. The workspace disconnected before the cycle measurements could be assessed. This record is an internal protocol for a retrospective comparison.

## A09 · Transfer to other serials

Train on the 24 first calendar checks that calibrated A07. Evaluate the A02 sample of 132 checksum-selected exports, four per cycle-ageing serial. These 33 serials are disjoint from calendar calibration. The target is signed energy available on arrival in steps 11 and 12 before recharge. No minimum duration on a later discharge applies. Verify serials and checksums, require existing A06 step checks within 0.5% of that visit's second full reference and at least 1.9 h pause with negligible current. Retain the reason and metadata for each exclusion. Primary evaluation uses tests starting after the last calibration record. Also report all eligible tests irrespective of date. Keep temperatures outside 15–35 °C at discharge start in primary and remove them from both training and evaluation as sensitivity.

Use the unmodified A07 piecewise linear lookup, endpoint clamping and disjoint serials. Compare with a straight-line voltage regression and calibration median. Storage target groups are undefined for cycling. Include a retrospective baseline using mean arrival Wh of other serials in the same cycling protocol, averaging within each serial first. This last comparison may use later dates and is for context only. Compare readings inside and outside the voltage calibration range and report coverage. Show errors by protocol and nonpositive readings. Preserve individual worst cases.

Average errors within each cell first, then across cells. Report signed error (estimate minus observation), mean absolute error, maximum overestimate and individual exceedances of 0.25 Wh. Require at least 20 cells and 75 measurements, less than 0.10 Wh mean absolute error, at least 20% improvement versus both the straight line and training median and no overestimate above 0.25 Wh. Report these engineering thresholds as a screening decision only.

## A10 · Prior reference energy as a scale factor

Test a conventional normalization for ageing. For each calibration cell divide its available Wh by the same visit's **second full reference Wh**. These calibration records are complete before primary testing. Interpolate this fraction against the same voltage knots and multiply by the target cell's most recent earlier eligible second reference Wh among the sampled records. No future or same-visit reference can enter a test prediction. Score only rows with an earlier eligible test of the same cell ending before this visit. Preserve the interval and source timestamp. An earlier eligible visit can predate the calendar calibration. The latest sampled check may be much earlier than the immediately preceding check in the laboratory.

Compare on identical rows against A09 lookup and carrying forward the preceding arrival Wh. Require at least 20 cells and 45 observations, 20% lower mean absolute error than both, error below 0.10 Wh and no overestimate above 0.25 Wh. Repeat with the temperature filter. Report cell win counts and error by elapsed time between visit starts (≤90 and >90 days). As a secondary, already inspected challenge, test the same normalization from calendar visit 9 to 10 for 22 regular-check cells. Exclude the target serial from calibration in this challenge. No tuning to target outcomes. Retain full checks if either comparison fails.

## Source and boundaries

[Bahrke et al. data](https://doi.org/10.14459/2026mp1840745) · [Methods paper](https://doi.org/10.1039/D6EB00020G) · [A02 sampling](REPRODUCE.md). Storage and cycling are different histories in the same study. Channel, rest, temperature and charge direction can differ. This comparison can assess transfer within one cell model. Instrument calibration, causal mechanisms and operational safety require other evidence.

## Completed comparison · 27 December 2026

All 132 cycling exports were retrieved. Both A09 and A10 failed the individual overestimate criterion. [Results and limits](../../manuscripts/energy-transfer/) · [Reproduce](REPRODUCE.md#transfer-and-follow-up)
