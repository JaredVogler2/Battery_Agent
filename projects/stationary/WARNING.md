# Can rising temperature warn of cold charge imbalance?

2026-12-27 · [Plan recorded before scoring](WARNING_PLAN.md) · [Methods and source credit](REPRODUCE.md) · [Earlier cold comparison](COLD.md)

**The warning missed three cases and failed the comparison with chamber temperature.** A separate charge accounting check found a persistent imbalance in all four cold HAKADI cells. Prioritize independent current measurement and a controlled cold charge study before developing a controller.

## How much charge went unaccounted for?

We analyzed 16 consecutive charge/discharge pairs per 1.5 Ah cell in a later portion of the [Rehm et al. records](https://doi.org/10.14459/2024mp1762675). These blocks alternate constant current and constant power with changing discharge loads. The four cells at each temperature have distinct serials. Temperature, cell selection and prior exposure may all matter.

| Chamber | Cumulative input minus output per cell | Energy returned per cell, total output Wh / total input Wh |
|---|---:|---:|
| 10 °C | 4.13–5.10 Ah | 64.5–69.7% |
| 20 °C | 0.42–0.90 Ah | 83.5–86.1% |
| 25 °C | 0.09–0.12 Ah | 88.0–88.6% |

[All 12 balances](results/balance.csv). Even allowing 1.8 Ah of change in stored charge and adjusting measured input down 1% and output up 1%, each cold record still has **1.90–2.87 Ah** unexplained. These are hypothetical allowances, not calibration specifications. The imbalance is cumulative, not a measurement of permanent capacity loss.

Three checks agreed within 0.006 Ah per cell across the block. We summed charge and discharge steps, differenced the instrument's cumulative counter, and integrated recorded signed current over elapsed hours including pauses. These checks share sensor data and cannot rule out a common error. A different starting charge alone cannot explain the cold observations under the stated allowances. The records cannot distinguish measurement bias, leakage, parasitic reactions or other mechanisms. This conclusion is specific to the later high-load blocks. The earlier cycle-boundary analysis concerned different settings.

## Did the warning help?

The [replay](results/warning_cycles.csv) flags a 5 °C rise from the running minimum before or at 0.9 Ah of input. The event is more than 0.225 Ah of input minus output in one pair. These research definitions have no established safety meaning.

| Test subset | Events / pairs | Detected | False alarms |
|---|---:|---:|---:|
| 10 °C later blocks | 64 / 64 | 61 | 0 |
| 20 °C sweep and later blocks | 0 / 144 | 0 | 0 |
| 25 °C later blocks | 0 / 64 | 0 | 0 |

The warning detected 95.3% of events, with a median 33.7 minutes left in charging when it fired on a true event. It missed two cases on cell 014 and one on 054, all at constant power. Its balanced accuracy was 97.7%. Flagging every 10 °C test pair scored 100%, so the [planned comparison](results/warning_summary.csv) failed. All 272 test pairs were scorable.

**The simple rule is also unsuitable for deployment.** All cold test pairs came from the later high-load protocol. In the original cold sweep, only 9 of 80 pairs met the event definition. Flagging the entire cold sweep gives 71 false alarms. The rise rule detected just 5 of 9 there. A follow-up needs both positive and negative cases within each temperature. Repeated cycles share cells, and the 10 and 25 °C later blocks reuse development cells.

## Next decision

Use independent calibrated current and temperature channels and matched reference capacity checks in a qualified facility. Randomize new cells within lots across temperatures and independently vary the charge and discharge loads within manufacturer limits. Stop on abnormal heat, unexplained imbalance or any safety limit. Replicate the accounting discrepancy before assigning a mechanism. Evaluate warnings on unseen lots against temperature plus load, counting both missed cases and unnecessary interruptions. No charge setting or automatic intervention is validated here.
