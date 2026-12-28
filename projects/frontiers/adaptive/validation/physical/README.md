# Can one recovery clock explain real battery readouts?

F20 · [Parent model](../first-stop.md) · [Pulse proof](pulse.md) · [Constant-current proof](clock.md) · [Sources and reproduction](sources.md)

**One pair of published lithium–sulfur tests challenges a clock based only on elapsed time, even with the discharge current held fixed.** The cell delivered more charge with short, frequent pauses than with long, infrequent pauses. Crucially, it had already delivered everything the other test would ever deliver **190 minutes earlier**, and kept going. A battery whose accessible charge only grows with age cannot do that under the first-stop rule.

That finding depends on a common reference and starting state. The paper supplies normalized capacities and a common conditioning protocol. It does not supply the paired raw controls needed to bound drift. The result identifies a specific experiment worth repeating before building a recovery estimator. It gives no safety or restart rule.

![Published pulse endpoints and an independent constant-current holdout, with reconstructed clocks](clocks.svg)

## 1. What an estimator needs to remember

[Knap et al.](https://doi.org/10.1149/07401.0095ecst) measured cumulative discharge to the first 1.5 V cutoff after conditioning and a common four-hour rest. The clock here starts at the **first pulse**. Both schedules drew nominal 0.2 C at 25 °C. Reconstructing the demand from the programmed pulse sizes and intervals gives these estimates with a 2.05 Ah uninterrupted reference from Fig. 3.

| Fig. 4 schedule | Charge vs continuous | Pauses before cutoff | Discharged | Elapsed |
|---|---:|---:|---:|---:|
| A · 0.20 Ah on, 60 min off | 116.05% | 11 | 2.379 Ah | 14.50 h |
| B · 0.05 Ah on, 10 min off | 119.23% | 48 | 2.444 Ah | 11.59 h |

When B first delivered A’s final charge, it had taken **47** pauses, amounting to 470 minutes. A needed 660 minutes of pauses for the same charge. The active discharge times cancel. If the same nondecreasing inventory supplied both schedules, there would have to be charge left at A’s later cutoff too. Counting only rest time fails the same test. A correction based only on the common on-current leaves the inconsistency intact.

* **Error required to fit.** Across 14 selected pulse readouts and the continuous control, the smallest uniform adjustment per pulse reading is **1.5909 percentage points** on the digitized centers. The result holds for every shared reference from 2.00 to 2.10 Ah. The calculation tests the entire demand history, including every partial final pulse. [Proof and counterexamples](pulse.md) · [All seven conflicts at 2.05 Ah](pulse_pairs.csv)
* **Alternative explanation.** Allow separate monotone inventories by pulse size. A maximum separation of **65.2 mAh** at equal elapsed time is necessary and sufficient at the central reference. This is a minimum difference between fitted curves, conditional on exact readings. It does not establish an intrinsic material property. [Replay](pulse_ranges.csv)
* **Fragility.** Even with ±1 point at each plotted marker, ±1% step and current errors, and ±1 minute per pause, B still leads by at least 105 minutes if the reference is common. But ±1 point combined with ±1% independent baseline shifts removes the guaranteed charge ordering. Actual repeatability is unknown. [Adversarial cases](pulse_stress.csv)

This challenges an **extension** to interrupted discharge. The parent theory addresses uninterrupted readouts. The original authors already report that pulse duration affects recovery. The added contribution is a check that can rule out an entire class of clocks and put a number on their required error.

## 2. A constant-current study keeps two explanations alive

[Teng Zhang et al.](https://doi.org/10.1016/j.electacta.2016.10.032) measured the **second discharge itself**, after first discharging a nominal 3.4 Ah pouch cell at 1 C to 1.5 V at 30 °C. This clock starts at that cutoff. Five 1 C second discharges followed rests of 10–120 minutes. A separate 0.2 C readout followed a 300-minute rest. These are two protocol arms, with no matched pair at the same rest duration. Treating the states left by the first discharges as identical is a testable assumption.

| Later observation | Earlier readings used | Maximum if one inventory rises at a nonincreasing speed | Observed |
|---|---|---:|---:|
| 1 C after 30 min | 10, 20 min | 0.325 Ah | 0.313 Ah |
| 1 C after 60 min | Through 30 min | 0.469 Ah | 0.357 Ah |
| 1 C after 120 min | Through 60 min | 0.444 Ah | 0.363 Ah |
| 0.2 C after 300 min | Through 120 min | **0.384 Ah** | **0.859 Ah** |

This retrospective check fits each ceiling using earlier rest durations. The full [first-stop model](../first-stop.md) allows recovery to accelerate. It **passes all six** central readings, provided the average supply rate increases from about 6 to 119 mAh/h over the last two stop intervals, a factor of **19.7**. The averages use actual discharge time as well as rest. The authors’ own transport simulation also fails the extra concavity condition.

If the 1 C trajectory stays concave, a rate-sensitive model instead requires at least **0.471 Ah** more accessible charge at 0.2 C than at 1 C at the slow stop. Both explanations have explicit first-stop witnesses. Independent reading errors of about **50.23 mAh** apiece can already rescue a single concave curve. A different first-discharge state could also explain the gap. [Exact bounds](clock.md) · [Forecasts](predictions.csv) · [Alternative histories](paths.csv) · [Sensitivity](sensitivity.csv)

**One additional readout separates the two idealized predictions.** Reproduce the first discharge on fresh matched replicates. With nominal rates and exact clocks, start a new 1 C readout **360.62 minutes** after first cutoff. A common monotone clock predicts at least 0.859 Ah, while a concave 1 C branch predicts at most 0.387 Ah. With an illustrative ±20 mAh per reading, ±1 minute per start and ±1% shared calibration at each rate, target **362.103 minutes** instead. The lower and upper limits on the two predicted reports are about 0.819 Ah and 0.597 Ah respectively. A value in between challenges both assumptions. At ±40 mAh the guaranteed separation disappears. These numbers depend on reproducing the historical series. Recalculate them with the new baseline before testing. [Scheduling calculation](clock.md#how-to-schedule-the-missing-readout)

## 3. A reference can hide or manufacture recovery

[Maurer et al.](https://doi.org/10.3390/wevj9020034) report the change in **total** discharge relative to a reference cycle. That change includes what happened before the pause. An unknown but constant offset within one current and interruption depth cancels from comparisons. Using this assumption, the 0.8 C series interrupted at full depth of discharge is monotone, yet **7 of 13** series conflict with monotone recovery even allowing ±0.30 percentage point per marker. At 20% depth and 0.2 C the gain decreases by **6.20 points** between 15 and 120 minutes. A shift of at least 5.60 points in the missing reference offset could rescue that pair after the marker stress. The paper proposes cooling. No temperature trace here establishes a cause. [All groups](groups.csv) · [Offset calculation](clock.md#the-reference-cycle-control)

These three studies use different cells or protocols. Knap and Zhang share one author. None tests the temperature-responsive material studied in [F15](../../prototype/). No cross-study capacity pooling, performance gain, novelty or patentability follows.

## What to build and test

Add pulse count, actual charge per step, elapsed time, cumulative rest, temperature, raw voltage and the uninterrupted reference to the data logger. Keep preconditioning and inactive periods separate. A single stored “time since interruption” cannot represent the published pulse comparison under the assumptions above.

Repeat A and B first with randomized order, balanced cells and bracketing uninterrupted controls. Preselect the capacity and timing inequalities on **absolute** readings. Then compare **nine** blocks delivering 0.20 Ah each, with either one 60-minute pause or four equal 0.05 Ah pulses each followed by 15 minutes. Both arms then reach 1.80 Ah with nine hours of rest and identical active time. Append the same short conditioning pulse and pause in both arms, then the same uninterrupted readout. Record early cutoffs as failures. If both arms reach the shared segment, any common clock predicts equal remaining charge. A reproducible residual would justify testing history-dependent models on held-out schedules. It could reflect thermal, transport, polarization or other effects. Full voltage traces, duty requirements and system losses would be needed to test usable energy.

## Reproduce

Run from this directory with Python 3.12. The published numerical estimates are included. Full source verification is optional and documented in [sources.md](sources.md).

```sh
python3 -B physical.py
python3 -B pulse.py
python3 -B figure.py
python3 -B test_physical.py -v
```
