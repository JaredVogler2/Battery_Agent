# When three voltage readings suffice, and why they fail on the next cell

F20 · 28 December 2026 · [Proof](proof.md) · [Outside tests](external.md) · [Plans](../prefix-plan.md) for [sample count](sparse-plan.md) and [transfer](external-plan.md) · [Five-cell decision](../) · [Calibration errors and related claims](art/)

**Keep the scheduling result. Drop the voltage shortcut from a trial on unfamiliar cells.** A timing rule can be mathematically optimal when the true discharge curve is already in its library and give no forecast at all on a later discharge. Here both statements hold. Knowing the allowable family of curves is itself a strong assumption.

![Four disjoint groups of times are needed to distinguish four pairs on a 30-second grid. Duration then leaves the training band in three real series.](transfer.svg)

## Why it matters

For planning, ask whether the end of discharge can be forecast within one minute, with at least 91 minutes of warning. That warning is a benchmark inspired by the [recovery schedule](../../span/laboratory.md). It is a **different** requirement from being ready to start a later specimen's conditioning discharge. The latter also depends on its unknown duration. Neither condition is an assumption about recovery physics.

* **On 20 known pouch cycles**, three voltage readings selected during discharge attain **51.3414 s** worst error with pointwise ±2 mV and a known start signal. No estimator with the full voltage history does better in this model. On a 30 s grid, every fixed choice needs at least four samples even for a 60 s target. The last reading can depend on the second. [Exact discrete budgets](budgets.csv)
* **An ideal continuous clock narrows this advantage.** Three fixed samples can work at ±2 mV in the polygonal interpolation. The last must fall in a window just 1.005 s wide. At ±2.1 mV all fixed triplets fail while an adaptive triplet still works. These are properties of the printed data, not instrument tolerances demonstrated in a laboratory. [Sharp bounds](fixed.csv)
* **On actual later cycles**, the same three-query rule found no match in 10/10 later pouch discharges and 23/23 later coin discharges using each series' own first half. A forced nearest choice missed the one-minute target every time. An independent reason is that all 23 coin outcomes and 9 of 10 pouch outcomes fall more than a minute outside the interval of earlier durations. That defeats every method confined to that interval. [Timing drift](drift.csv)

## Even the best voltage-only observer has limits

All readings available at or before the earlier of two deadlines must distinguish any two histories more than two minutes apart. Otherwise a shared sequence of readings forces the same answer, and at least one error exceeds 60 s. The [converse](proof.md) gives an exact optimum for arbitrary estimators on the finite family. Here are the binding pairs on a 30 s clock using interpolated voltages.

| Pointwise error | Constant offset | Best worst error at 91 min, s | Cycles | Longest warning at 60 s error, s |
|---:|---:|---:|---|---:|
| ±1 mV | 0 | 3.474 | 18 and 19 | 12,596.802 |
| ±2 mV | 0 | 51.3414 | 10 and 11 | 10,994.0688 |
| ±2 mV | ±0.5 mV | 115.9884 | 2 and 4 | 2,305.86 |
| ±2 mV | ±3 mV | 115.9884 | 2 and 4 | 2,114.0688 |
| ±5 mV | 0 | 209.493 | 8 and 11 | 1,046.802 |

The pair for maximum warning can differ from the pair for worst error. [All warnings](boundary.csv) · [All radii](radii.csv) · [All 190 pairs at 91 min on each clock](pairs.csv) · [Offset tradeoff](critical.csv). On the index clock, an extra ±0.4 mV constant offset already defeats an otherwise ±2 mV reading. On a continuous interpolant with unreported query jitter, allowing 0.861 s of delay even on the first point also defeats the chosen triplet. [Sensitivity](jitter_stress.csv)

## Recommendation

Record actual recovery origins and use the [gap test](../README.md#scheduling-when-forecasts-miss) before making commitments. Reserve time from independently bounded conditioning durations. If timing, cell matching or reference tests fail, report the failure. Do not exclude difficult cells based on an unvalidated voltage screen. The timing bound here does not alter the earlier five-probe proof conditional on actual origins and its other assumptions.

## Reproduction and credit

[Capkova, 2025](https://doi.org/10.5281/zenodo.16527416) and [Chien et al., 2019](https://doi.org/10.5281/zenodo.3514967) supplied measurements, both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected discharges, converted units, re-zeroed clocks and added predictions, figures and derived bounds. [Source checks and limitations](external.md). Only the optional coin workbook extraction needs openpyxl. All other commands use Python 3.12 and the standard library.

~~~sh
python3 -B test_forecast.py -v
F20_EXTENSIVE=1 python3 -B test_forecast.py
python3 -B report.py
python3 -B budget.py
python3 -B geometry.py
python3 -B external.py
python3 -B figure.py
# Optional inputs, use the Capkova directory prepared by the parent study
python3 -B archive.py /cache/capkova
python3 -B coin.py /cache/data.zip --fetch
F20_PILOT_DATA=/cache/capkova F20_COIN=/cache/data.zip F20_EXTENSIVE=1 python3 -B test_forecast.py
~~~

Regeneration requires an explicit `--write` on the corresponding analysis. The [decoder](selector.py) uses exact readings in units of 0.1 mV and time ticks of 0.1 ms. Its intervals are illustrative requirements, without an operational accuracy or safety claim.
