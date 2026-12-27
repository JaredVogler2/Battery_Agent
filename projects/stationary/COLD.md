# Cold storage and changing loads

2026-12-27 · [Test plan](COLD_PLAN.md) · [Reproduction and data credit](REPRODUCE.md) · [Source measurements](https://doi.org/10.14459/2024mp1762675)

**Investigate temperature-dependent power limits for the high-energy sodium model before pursuing a repeat-cycle efficiency optimization.** The high-power model deserves a separate evaluation. It retained more of its room-temperature output and showed much smaller changes between discharge measurements.

## Cold performance at equal discharge duration

Each entry averages four cells in the [Rehm et al. study](https://doi.org/10.1016/j.jpowsour.2025.236290). We interpolated between second constant-power cycles at adjacent settings for each cell. These are cell-terminal estimates. The 10 °C files add 240 measured charge/discharge pairs. Only the CY serials match across temperatures, so the other comparisons include differences between samples. Repeated rates share cells and the test order was fixed.

| Cell | Two-hour efficiency at 25 → 10 °C | Four-hour efficiency at 25 → 10 °C | Extra cells for the same four-hour energy at 10 °C |
|---|---:|---:|---:|
| HAIDI LFP | 94.7 → 91.8% | 96.4 → 94.0% | 8.9% |
| CY high-power sodium | 94.9 → 91.4% | 96.4 → 94.1% | 5.5% |
| HAKADI high-energy sodium | 93.2 → 80.3% | 95.2 → 91.6% | 6.7% |

[Calculation details](results/climate.csv). Extra cell count is the ratio of mean warm to cold Wh per cell minus one, before pack margins. For the high-energy sodium model the estimated additional charging energy at 10 °C was 173 Wh per kWh delivered for two-hour service versus 41 Wh for four-hour service. Thermal control, standby demand and lifetime are outside this calculation.

## What changed between cycles?

At 25 °C, the second constant-power cycle consumed less input and delivered less output in **all 40 sodium comparisons**. A conventional cycle starts with charging. Starting instead at the first discharge and including the subsequent recharge gives a different comparison. Both discharge measurements then share the same recharge denominator. This isolates output changes by construction. It cannot measure how much energy remained inside the cell.

| Model | Mean gain at 25 °C, percentage points | Mean gain at 10 °C | Cold shared-input gap | Cold test |
|---|---:|---:|---:|---|
| High-power sodium | +1.12 | +1.38 | −0.06 | Pass |
| High-energy sodium | +0.98 | −0.52 | −0.57 | Fail |
| LFP | +0.09 | +1.42 | +0.01 | Comparator |

The [predefined test](COLD_PLAN.md) required a gain above 0.5 points and at least a halving of the mean absolute gap. The [summary](results/boundary_summary.csv) covers five rates per cell. The high-power model's absolute gap fell to 4.5% of its original magnitude at 10 °C. A separate sensitivity removed measured input energy corresponding to the excess net charge in the first cycle. The high-power mean absolute gap was then 0.14 points at 10 °C and 0.15 at 25 °C. This assumes the excess was stored at the start of charging. Side reactions, changing voltage and instrumentation can also affect the balance. No recovered heat or energy savings have been demonstrated.

## Why the high-energy model failed

At 10 °C and 2.325 W, cell 001 went from 81.5% to 54.3% efficiency. Its charge input rose from 4.52 to 6.32 Wh while discharge fell from 3.68 to 3.43 Wh. Peak sensor temperature rose from 16.4 to 24.1 °C. The second cycle took in 0.64 Ah more than it returned. This was the only negative first-minus-second charge imbalance among the 20 cold comparisons for that model, so the prefix adjustment omits it. Do not interpret that adjusted average as a successful transfer.

- [Leaving out one cell at a time](results/influence.csv) moves the two-hour cold estimate between 78.7% and 83.9%. Removing 001 alone reverses the sign of the mean repeat gain to +0.85 points. The primary result includes it.
- [Direct measurements](results/cold_audit.csv) show the wider issue. All four cells returned 88.1–89.8% on their second cycle at 1.55 W and only 54.3–81.9% at 2.325 W. The three other cells ranged from 78.3% to 81.9% at 2.325 W. The two settings change both charge and discharge power. Sequence effects and sensor faults remain possible.

## Decision and next experiment

First audit channel calibration, independent temperature measurements and energy balance for 001. In a qualified facility, compare lower charge power alone, lower discharge power alone and both together within approved cold operating limits. Counterbalance order across lots and use independent state-of-charge reference checks before and after each block. Stop on abnormal heating, unexplained charge imbalance or any manufacturer limit. Avoid treating the historical settings as safe operating recommendations.

Advance a temperature-aware controller only if it improves state-matched delivered Wh per input Wh by at least two percentage points across new lots while meeting required dispatch time, thermal limits and life targets. This is a proposed engineering threshold. The current data cannot identify a safe power ceiling or a specific failure mechanism.
