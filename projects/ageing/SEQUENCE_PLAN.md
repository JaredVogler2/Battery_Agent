# A08 · Does the voltage comparison persist between the first and ninth visits?

2026-12-27, after A07. The 22 ninth visits passed the lookup thresholds. Visit 10 included a larger overestimate. MJBRe009 had an anomalous −59.4 °C T1 reading on visit 1 and unusually low available energy. Neither this cell nor the inspected visits can be treated as independent validation.

Before fetching the remaining visits, fix these checks.

- Apply the A07 estimators trained on visit 1 to calendar check-ups 2 through 8. Require the same eligibility, date order and cell exclusion. Preserve all available cells including those with truncated follow-up. List exclusions. The tested time points are new to this analysis. They share cells and channels with previous tests.
- Average absolute errors first by serial across accepted visits and then equally over serials. Require at least 20 serials and at least 120 accepted measurements across all seven visits. Reuse the A07 error criteria for the combined data, including the single worst overestimate. Show individual visits, both storage temperatures, clipping, signed error, and the number of cells that benefited versus assignment mean. Compare carry-forward from visit 1 and, separately, carry-forward from the immediately preceding visit of the same serial where available. This last comparator needs a full prior measurement.
- Run an additional sensitivity omitting T1 outside 15–35 °C at the beginning of discharge in both training and scoring. This broad plausibility filter is prompted by the anomaly. It does not establish correct sensor calibration. Also rerun the ninth visit with the filter. Keep the original A07 outcomes. Compare the lookup estimate with a uniform ±5 mV test-reading offset while keeping the calibration voltages unchanged. This is a hypothetical perturbation.
- If a large overestimate or a comparator failure occurs, investigate dependence on starting state and test schedule and retain full checks. Even consistent results within this archive would warrant independent replication before any use. Do not treat a device-specific interpolation as a discovery of a general voltage law.

## Execution record · 2026-12-27

The [visit-nine sensitivity](results/sequence_ninth.csv) ran from the verified first and ninth visits. Filtering one unusual training temperature changed lookup error from 0.05987 to 0.05932 Wh. Signed test voltage offsets of −5 and +5 mV gave 0.05919 and 0.06664 Wh with the original calibration. The first visit of each test cell remains excluded from its own fit.

The published manifest lists 164 text files across visits 2–8. The source server timed out on retrieval. The [analysis code](scripts/sequence.py) is ready for those files. Its repeated-visit calculations have only been exercised on synthetic histories. No estimates for visits 2–8 have been reported. Resume with the [reproduction commands](REPRODUCE.md) and compare against all criteria above.

## Completed comparison · 27 December 2026

All 164 records were subsequently retrieved and passed extraction. Six overestimates above 0.25 Wh failed the maximum-error test. This supersedes the earlier access limitation. [Results and limits](../../manuscripts/energy-transfer/) · [Reproduce](REPRODUCE.md#transfer-and-follow-up)
