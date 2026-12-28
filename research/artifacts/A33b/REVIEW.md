# Restricted owner review · A33b · 27 December 2026

**Withhold from public distribution pending owner review.** Follow-up to A33 using previously unscored capacity checks on the same cells. [Public data processing at e5a8b80d](https://github.com/JaredVogler2/Battery_Agent/tree/e5a8b80dfa48e34bfeb7dd5661a5f8a06371feaa). The analysis here was kept outside the Git checkout. PLAN.md and its checksum were saved before scoring the test. This local record offers no independent timestamp or evidence of legal priority.

## Decision

The unchanged A33 subtraction **fails the joint criteria** on the new measurements. It improved mean error substantially. Both arms gained large underestimates and the straightforward position-wise drift control performed at least as well on aggregate. Keep the conventional baseline for comparisons. Do not advance an operational use or a claim of improved safety. Establish motivation for anything beyond standard trend extrapolation before considering an invention review.

## Method

From the A34 unflagged paired cohort, require two earlier complete pairs. For each A and B independently, compute delivered Ah and Wh by right-endpoint integration and interpolate the loaded voltage and remaining Wh at 0.125 Ah then every 0.25 Ah before the terminal cutoff. These landmarks replace half-hour pauses. Use the same arm of the immediately prior eligible visit. For a scheduled cycle count c and prior counts a < b, add the difference between prior first-landmark Wh at b and at a times (c−b)/(b−a) to the baseline. Baselines are the same ordinal position and the nearest loaded voltage with tied outcomes averaged. Positions past the earlier discharge predict zero before adjustment. No clipping. The local control extrapolates separately at each position with persistence when the older value is missing. This uses the same grid and prior records.

Average absolute errors within visit then within serial then equally among three serials. Combined results pool both arms within visit. The separated scores also give equal weight to the three serials. Require a 20% improvement and no increase in peak absolute error or in either count outside ±0.25 Wh on each arm. Actual driving cycle labels are assumed known in advance. Folder labels have a documented inconsistency at SN1140 cycle 3900. Test eligibility is retrospective.

## Results

There are 107 eligible visits, 214 discharges, 1,611 observations. The number of landmarks fell in 34 discharges and never rose. The 103 visits separated by 300 driving cycles dominate. Three gaps were 600 and one was 900.

| Method | MAE (Wh) | Above +0.25 | Below −0.25 | Peak absolute (Wh) |
|---|---:|---:|---:|---:|
| Same position | 0.13721 | 129 | 0 | 0.56100 |
| Position plus A33 | 0.02933 | 0 | 4 | 0.36196 |
| Position-wise drift | 0.02902 | 0 | 4 | 0.33811 |
| Nearest loaded voltage | 0.13237 | 119 | 7 | 0.58048 |
| Loaded voltage plus A33 | 0.04358 | 0 | 16 | 0.74162 |

Position plus A33 improved average error by 79.55% on A and 77.70% on B, 78.62% combined. Both arms incurred two large underestimates. All four occurred on one visit, SN1140_1230 at 8400 vehicle cycles. Both available landmarks on both discharges were affected. Six corrected position forecasts were negative, making unbounded extrapolation unsuitable for reserve estimation. These are repeated measurements of a few cells. They cannot support population reliability, and the new procedure does not isolate the effect of relaxing voltage. A genuinely independent cohort with prespecified missingness, calibration gaps and ageing endpoints is the next test. Retain the per-position slope as a mandatory scientific comparator.

## Reproduce and review

Set PYTHONPATH to projects/ageing/scripts inside the pinned repository. Retrieve the capacity directory with borealis_capacity.py. From this folder run `python3 -B challenge.py --raw /path/to/borealis-capacity` and `python3 -B test_challenge.py`. The first compares outputs with frozen tables. The second reaggregates the five methods, arm scores, dates and synthetic fallback cases. The record is a follow-up to the internal A33 notes. Standard [drift extrapolation](https://otexts.com/fpp3/simple-methods.html) is established prior work. A full literature and patent-family review remains open.

Input measurements are from Anselma, Kollmeyer, Lempert and Zhao, [Borealis v1.1](https://doi.org/10.5683/SP3/23MFNE), 2023. Selection, integration, interpolation, extrapolation and scoring produce adapted tables under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). No restrictions on the authors' public source data are implied. The analysis was generated with AI assistance under the owner's research objective. Human contributions to conception, legal rights, conflicts, agreements, filing decisions and the intended long-term confidential location remain unverified. No third-party submission.
