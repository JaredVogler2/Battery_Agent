# Does an early LFP voltage reading transfer to another laboratory?

**Working paper · A31–A32 · 27 December 2026**

[Plan at 053b4ef](https://github.com/JaredVogler2/Battery_Agent/blob/053b4ef9bfecdd70c55350bfba23e66d3575468c/projects/ageing/A123_PLAN.md) · [Source and licensing](../../projects/ageing/A123_DATA.md) · [Reproduce](../../projects/ageing/REPRODUCE.md#a123-checks) · [Predictions](../../projects/ageing/results/a123_predictions.csv) · [Summary](../../projects/ageing/results/a123_summary.csv)

The [HAIDI comparison](../rest-information/) found that an earlier voltage preserved distinctions that became hard to see at the end of a long rest. On three A123 cells we see the same mathematical distinction but **no reliable transfer gain**. On 36 initial observations the early reading slightly increased average error. Across 106 later visits on the same serials it reduced error by 2.64%. Both comparisons missed the predeclared 20% target and exceeded the overestimate threshold. The observed improvement in distinguishability within one recording cannot establish predictive accuracy in another.

## Study design

[Anselma et al.](https://doi.org/10.1016/j.apenergy.2021.116440) studied hybrid vehicle energy management and ageing. Their [Borealis archive](https://doi.org/10.5683/SP3/23MFNE) covers three 2.5 Ah lithium iron phosphate cells under different vehicle power profiles. The investigators interleaved hybrid pulse power characterization (HPPC) tests with driving and capacity tests. We used only the HPPC records. The timing plan was fixed after seeing the HAIDI result, the file structure and the initial columns and time grids, before scoring these comparisons. Each test still includes its full original pauses. Cell model, preceding pulses, equipment, ageing, future load and pause length all differ from the HAIDI study.

At every complete half-hour main-procedure pause after a discharge block, compare voltage near 10 s with the last voltage. The target is net Wh delivered from pause end through file end, **including future return charge**. For increasing charge-positive counters, subtract the final counter from its value at the pause. Negative values are possible. This target depends on the procedure. It cannot be interpreted as full usable capacity. We repeated the comparison with right-endpoint integration of negative voltage times current on each step clock, and with only subsequent main-procedure discharge work. [Extraction](../../projects/ageing/scripts/a123_extract.py) · [Observations](../../projects/ageing/results/a123_inputs.csv)

For each donor choose the closest reading, minimizing the larger absolute voltage difference for paired readings. Average tied outcomes and weight donors equally. Compare with the donor mean and an estimator that knows pause number from the start and uses zero beyond donor end. The latter has additional information. Record error as forecast minus measured outcome. Average absolute errors within each visit, visits within serial, and serials equally. Report overestimates separately. Exact agreement counts use a tolerance of 10⁻⁹ Wh. Neither 0.25 Wh nor the 20% improvement criterion is a safety limit.

## A31. Initial tests on different cells

Each of the three cycle-zero tests supplied 12 pauses. Temperature readings at 10 s ranged from 22.94 to 24.19 °C. Each test used the other two as donors. For the [within-file bound](../../projects/ageing/results/a123_bounds.csv), two readings within 2 mV can be confused under ±1 mV error. Half their energy difference must be incurred on at least one of those states by any fixed single-voltage rule in the worst case.

| Recorded cell | 10 s bound (Wh) | Final bound (Wh) | Pair forcing final bound |
|---|---:|---:|---|
| SN1140 | 0 | 0.37275 | 2 and 3 |
| SN0756 | 0 | 0.37215 | 2 and 3 |
| SN0030 | 0 | 0.37500 | 2 and 3 |

No exact within-file coincidence forced a positive bound. At ±5 mV even the early readings forced 0.37215 to 0.37500 Wh. At recorded voltage the early and final forecasts agreed on **35 of 36** observations. Early MAE was 0.09211 Wh versus 0.08810 Wh at the end, with zero serial wins. Paired MAE was 0.09211 Wh. Position gave 0.03865 Wh and the unconditional mean gave 1.93074 Wh. On SN0756 pause 12 all three voltage methods predicted 0.3944 Wh against 0.0532 Wh measured. Their 0.3412 Wh overestimate failed the reserve criterion.

The step-clock outcome gave 0.09487 versus 0.09087 Wh and main-only work gave 0.09409 versus 0.09002 Wh. Neither change rescued the early estimate.

## A32. Subsequent visits on the same cells

Order files by the recorded timestamps of their first and last measurement. For each eligible test use the latest completed eligible earlier test of that serial. A file must have at least three eligible pauses, a complete start and end, monotone program and step clocks, and no warning messages or flagged rows. The primary comparison retains energy discrepancies for separate sensitivity analysis. These rules presuppose completed tests and cannot identify interruptions in advance.

| Cell | Later visits | Pauses | MAE at 10 s (Wh) | Final MAE (Wh) | Early overestimates >0.25 Wh |
|---|---:|---:|---:|---:|---:|
| SN1140 | 26 | 197 | 0.17385 | 0.18137 | 30 |
| SN0756 | 39 | 375 | 0.08111 | 0.08161 | 17 |
| SN0030 | 41 | 420 | 0.04089 | 0.04089 | 0 |
| Equally weighted serials | 106 | 992 | **0.09862** | **0.10129** | **47** |

Early won on two serials. Both timing choices overestimated by as much as 0.5551 Wh. Their forecasts agreed on 987 of 992 observations. Early agreed with position on 984. Paired, position and mean MAE were 0.10008, 0.10484 and 1.51879 Wh respectively. Holding only the initial record as reference raised early and final MAE to 0.30593 and 0.47733 Wh.

**Where errors concentrate.** At 19 visits the number of recorded pauses changed from the prior visit. Those visits accounted for 35 overestimates above 0.25 Wh in 152 forecasts (23.0%). The other 87 visits had 12 in 840 (1.43%). The current test's eventual pause count is unavailable at prediction time. This is a retrospective grouping. Age, elapsed time, cell identity, terminal cutoff and omitted visits can all influence it.

| Sensitivity | Visits | 10 s MAE (Wh) | Final MAE (Wh) | Largest early overestimate (Wh) |
|---|---:|---:|---:|---:|
| Integration on step clock | 106 | 0.09933 | 0.10197 | 0.54998 |
| Main discharge work only | 106 | 0.11521 | 0.11881 | 0.60623 |
| Require meter agreement on both sides | 78 | 0.12546 | 0.12905 | 0.55510 |
| Include interrupted and incomplete histories | 110 | 0.13484 | 0.13741 | 2.48390 |

The last two comparisons rebuild donor histories. The inclusive case can use a partial prior file and counts only recorded eligible pauses. The 2.48390 Wh error occurred on SN0030_1240 after an interrupted recording was admitted. Its recorded outcome ends early. These contrasts quantify sensitivity to record selection and cannot isolate a causal ageing effect.

## Decision

Reject the proposed general timing improvement on this challenge. The archive contains three serials, one per driving profile. Repeated visits share earlier records and nearby ages. No independent population precision follows from 992 pauses. Retain complete histories and test scheduled versus unscheduled loads, held-out lots, and unknown initial states with independent energy measurements. Report interrupted tests separately from forecasts conditional on completion. Compare against both position and a calibrated current-history model. Avoid using any of these errors as operating margins.

[Algorithm](../../projects/ageing/scripts/a123.py) · [Audit](../../projects/ageing/results/a123_audit.csv) · [Tests](../../projects/ageing/scripts/test_memory.py) · [Data attribution and modifications](../../projects/ageing/A123_DATA.md)
