# A07 · Can one rested voltage estimate energy available after storage?

**Result · 2026-12-27.** On 22 commercial sodium-ion cells, a voltage lookup calibrated using other cells' first visits gave **0.060 Wh mean absolute error** at visit nine. The average beat all four comparators. It was too optimistic on 17 cells and a later test exceeded the overestimate limit. Advance to replication. Keep full measurements for decisions that depend on a minimum energy reserve.

[Protocol](VOLTAGE_PLAN.md) · [Calibration and test records](results/voltage_inputs.csv) · [Predictions](results/voltage_predictions.csv) · [Scores](results/voltage_summary.csv) · [Criteria](results/voltage_gate.csv) · [Code](scripts/voltage.py) · [Reproduce](REPRODUCE.md)

## What this measures

An idle battery may still accept a full charge yet supply little energy before recharging. [A05 and A06](../../manuscripts/calendar-checks/) illustrated that distinction. Here we estimate the integral of voltage times discharge current magnitude over the **next discharge**, including the voltage hold. Watt-hours depend on voltage throughout that discharge. Treating 70% nominal charge as 70% of usable energy would ignore the shape of the voltage curve.

A rested voltage can carry information about available energy because both vary with electrode charge state. Chemistry, temperature, hysteresis, ageing, current demand and the cutoff can change that mapping. Voltage by itself cannot uniquely specify remaining energy across these conditions. This is a check of a conventional calibration technique in one archive. [Prior work](../../research/prior-work.md) includes open-circuit-voltage models and measurements of commercial sodium-ion cells.

## Frozen comparison

We examined the final visits in A06 before writing the plan. First and ninth visits were then downloaded for this test. All 24 first visits in October 2023 and 22 ninth visits in February 2025 met the recording criteria. Cells 078 and 084 lack a ninth file. The records show four hours of logged rest, longer than the two hours described in the paper. We use the last voltage of that pause and the signed returned Wh in the opening discharge, steps 11 and 12. Later discharges enter only the integration quality check. The maximum discrepancy in these visits was under 0.072% of a full reference. Ninth-visit T1 at discharge start ranged from 23.30 to 25.62 °C. The storage temperature is a separate label.

For each of the 22 predictions, remove the target cell from the first visits. Sort the remaining 23 voltage and Wh pairs by voltage, average tied knots and interpolate linearly between neighbors. Outside the training range use the nearest endpoint. One prediction was clamped. Each regression, training median and charge-target mean uses the same 23 cells. Only the separate carry-forward comparator uses the held-out cell's first discharge. The lookup is refitted per held-out serial. No ninth-visit outcome is used to fit any predictor.

| Estimate | Mean absolute error, Wh | Mean signed error, Wh | Largest overestimate, Wh | Cells where lookup had smaller absolute error |
|---|---:|---:|---:|---:|
| Voltage lookup | 0.0599 | +0.0557 | 0.2341 | — |
| Straight-line voltage regression | 0.2063 | +0.0817 | 0.3231 | 22 / 22 |
| Mean by assigned charge target | 0.1415 | +0.0966 | 0.9965 | 11 / 22 |
| Same cell's first energy | 0.1613 | +0.1066 | 0.9208 | 14 / 22 |
| Training median | 0.6493 | +0.1180 | 1.0803 | 20 / 22 |

The planned criteria were error below 0.10 Wh, at least 20% less error than both straight-line regression and assignment mean, and no overestimate above 0.25 Wh. All passed at visit nine. The large errors in cells 044 and 047 explain much of the advantage over the assignment mean. Across the 15 cells stored at 25 °C, lookup error was 0.0752 Wh versus 0.2003 Wh by assignment. Across seven stored at 45 °C, assignment was better at 0.0155 Wh versus 0.0271 Wh. A four-hour rest is a substantial timing constraint.

![Signed watt-hour errors per cell for the lookup and charge-level mean](results/voltage.svg)

**Figure 1.** Each line joins estimates for the same cell after a four-hour rest. The horizontal location encodes error. [Figure code](scripts/voltage_figure.py)

## Where it failed and what to verify

- **Excess optimism.** For cell 044 at visit nine, the lookup predicted 1.853 Wh against 1.619 Wh delivered. On the previously inspected final visit, it predicted 1.812 Wh against 1.530 Wh, exceeding the 0.25 Wh limit even with a four-hour rest. Across the 35 final cells mean absolute error was 0.0741 Wh and among 33 with four-hour rests it was 0.0674 Wh. These are dependent sensitivity checks.
- **Measurement sensitivity.** Cell 009 had T1 of −59.40 °C at its first discharge, an implausible reading under the described test conditions. The primary fit uses no temperatures. The [A08 sensitivity](SEQUENCE_PLAN.md) restricted training and evaluation to 15–35 °C T1. It removed that first visit and yielded 0.0593 Wh error at visit nine. With the original training data, shifting all test voltages by −5 or +5 mV gave 0.0592 or 0.0666 Wh respectively. These hypothetical offsets do not measure calibration error. [Sensitivity table](results/sequence_ninth.csv)
- **Transfer.** All first visits used test-channel prefix 1001. Later visits used 921 or 1164. Reference instruments, ageing, the storage history and time change together. Voltage in this test was read before a specific lab discharge. A different load or shorter rest could change both the target and the estimate.

The [next comparison](SEQUENCE_PLAN.md) retains this calibration and tests intervening visits against the preceding measured energy. Independent replication should test another lot with known rest durations, independent voltage calibration and a predetermined maximum tolerable energy shortfall. The estimates here cannot set reserve guarantees or demonstrate a change in battery life.
