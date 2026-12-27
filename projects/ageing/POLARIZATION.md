# A04 · Can the first minute improve a 15-minute capacity test?

**Decision · 2026-12-27.** Keep full reference tests. The two-feature estimate improved the internal result and reduced error at 10 °C. It missed both planned relative improvements on calendar-aged cells, and the 45 °C penalty exceeded the limit.

[Protocol](POLARIZATION_PLAN.md) · [Extraction](scripts/transient_data.py) · [Models](scripts/transient.py) · [Inputs](results/transient_inputs.csv) · [Predictions](results/transient_predictions.csv) · [Full error table](results/transient_summary.csv) · [Decisions](results/transient_gate.csv) · [Reproduce and cite](REPRODUCE.md)

## Measurement hypothesis

For positive discharge current, a useful approximation to terminal voltage is open-circuit potential minus the ohmic drop and other polarization losses. Under constant current, subtracting voltages cancels a constant offset. The voltage change still mixes changes in state of charge, temperature, transport, resistance and interfacial response. Starting after a charge hold can produce a different response from starting after a rest. Measuring this change alone cannot identify a mechanism.

We used ridge regression with two variables, V at minute 15 and V at 10 seconds minus V at 60 seconds. The full-trace comparator uses 15 whole-minute voltages. The secant model uses only 0.625 A × (10/60 h) divided by the fall in voltage from minutes 5 to 15, in Ah/V. This averages over a finite segment. The voltage curve need not have a common slope at the same elapsed time in two cells. All denominators were positive. Fits used only training-cell statistics, the [A02 procedure](BENCHMARK.md) and its unit penalty. The target is returned charge through the voltage hold on the **first** full reference discharge at that visit. The source ageing paper uses the second discharge for its capacity metric.

## Mean absolute error in mAh

| Set | Cells | Full trace | Minute 15 | Two features | Secant | Training median | 1,250 mAh |
|---|---:|---:|---:|---:|---:|---:|---:|
| Development, grouped folds | 33 | 54.81 | 55.36 | 51.53 | 51.77 | 105.94 | 155.78 |
| Calendar, new serials | 34 | 25.67 | 26.54 | 25.78 | 31.97 | 32.03 | 84.94 |
| 10 °C | 4 | 57.18 | 69.74 | 49.31 | 86.21 | 21.09 | 65.41 |
| 20 °C | 4 | 34.40 | 52.18 | 28.82 | 113.87 | 50.95 | 35.55 |
| 25 °C | 4 | 29.27 | 48.93 | 27.38 | 126.09 | 57.57 | 28.93 |
| 30 °C | 4 | 32.55 | 53.58 | 34.09 | 141.72 | 73.02 | 14.32 |
| 35 °C | 4 | 36.25 | 57.73 | 40.00 | 149.46 | 84.48 | 11.94 |
| 45 °C | 4 | 42.35 | 64.61 | 48.90 | 162.96 | 97.81 | 14.19 |

Development uses 130 measurements from 33 serials. We fitted the external models once on all 130. Calendar and chamber sets share no training serials. Each chamber row uses two observations on each of the same four serials. The 10–25 °C references were used in A03. The three warmer settings extend the comparison. Weight cells equally after averaging their absolute errors.

- Calendar error increased by 0.11 mAh versus the full trace and fell 19.52% versus the training median. The required improvements were 10% and 20% respectively. The absolute criterion of less than 62.5 mAh passed. Worst individual error was 60.49 mAh. The two-feature errors for the groups stored at 25 and 45 °C were 26.06 and 25.10 mAh, respectively. For regular and absent intermediate checks they were 26.32 and 24.89 mAh.
- In the chamber series both the full-trace and two-feature models underestimated all 48 measurements. At 10 °C the simple training median still won. At 45 °C two features cost 6.55 mAh over the full trace, exceeding the 5 mAh allowance. Nameplate capacity performed well at the three warm settings. These four cells span a narrow range. Similar average error on weak cells is unverified.

## Limits and next test

For the calendar group, T1 at discharge start was 23.55–27.01 °C despite two different storage temperatures. The ageing records show a 30-minute pause immediately before the measured discharge. The comparison study switches from a charge step. Cell condition, study, order and temperature can change together. No temperature correction was trained on these outcomes.

[One calendar record](results/transient_exclusions.csv), MJBRe028, lacked a qualifying reading at 180 s. A full integrated discharge remains available for [A05](../../manuscripts/calendar-checks/). Retained samples were within 0.001 s of the requested time. The largest integrated-charge discrepancy was under 0.20%. These checks assess the extraction, leaving calibration uncertain.

Before redesigning the estimator, evaluate opposite preparation histories on the same cells under counterbalanced order, with common temperature, independent capacity measurements and deliberately varied health. Record errors around the actual acceptance threshold. The results here do not justify a sorting or battery management rule.
