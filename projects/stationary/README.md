# Four-hour storage with sodium-ion or lithium iron phosphate

**What carries over between tests?** [Stored energy and repeat order](../../manuscripts/storage-inventory/) gives break-even budgets and checks the measured sequence against the raw charge counters.

**Matching delivered energy** · [Control mode and repeat order](../../manuscripts/output-match/) shows when the apparent winner changes between the first and second pairs.

**Duration matching** · [Constant power versus constant current](../../manuscripts/storage-control/) tests how accurately discharge duration must be matched for an apparent efficiency advantage to survive.

**Measurement design** · [Where one extra duration helps most](MEASUREMENT.md) compares the worst uncertainty left after an additional observation at each cell.

**Auxiliary energy** · [How standby power affects the comparison](AUXILIARY.md) includes two six-hour counterexamples and a measurement priority.

**Follow-up** · [Cold tests and cycle boundaries](COLD.md) show a substantial efficiency drop at higher power for one sodium model.

**Thermal warning** · [The early warning failed its comparison and a longer cold test showed persistent charge imbalance.](WARNING.md)

**Reference tests** · [Capacity and efficiency across six temperatures](REFERENCE.md)

2026-12-27 · [Methods, attribution and reproduction](REPRODUCE.md) · [Research log](../../README.md)

**Prioritize usable energy per cell and lifetime testing for high-power sodium-ion.** Its second-cycle efficiency approached LFP at four hours. Its lower output per cell would require about 76% more cells for the same energy. This comparison covers three specific 18650 models at 25 °C, four cells each. Other formats, temperatures and chemistries may differ.

[Charge and voltage contributions to high-load efficiency](ENERGY.md)

## What did the cells deliver?

We extracted [240 charge/discharge pairs](results/cycles.csv) from [Rehm et al.](https://doi.org/10.14459/2024mp1762675). Integrating voltage times current agreed with the recorded energy to within 0.043% for every step. The table estimates performance at equal discharge duration by interpolation between measured constant-power settings, using the second pair at each setting. Efficiencies are discharge Wh divided by charge Wh at the cell terminals.

| Model | 2 h | 4 h | 8 h | Output at 4 h | Cells per usable kWh at 4 h |
|---|---:|---:|---:|---:|---:|
| HAIDI LFP | 94.72% | 96.43% | 97.35% | 5.92 Wh | 169 |
| CY high-power sodium-ion | 94.95% | 96.43% | 97.24% | 3.37 Wh | 297 |
| HAKADI high-energy sodium-ion | 93.22% | 95.15% | 96.24% | 4.31 Wh | 232 |

The four-hour efficiency ranges overlap for LFP (96.27–96.55%) and high-power sodium-ion (96.20–96.54%). Matching rounded averages cannot prove equivalence. The high-energy sodium model saves about 65 cells per kWh compared with high-power sodium, at a cost of about 14 additional Wh of charging energy per kWh delivered. Fewer cells could reduce welds and inspection steps. No manufacturing costs were measured.

## A test for changing loads

[First-pair estimates](results/matched.csv) at four hours were 96.37% for LFP, 95.34% for high-power sodium and 94.17% for high-energy sodium. Both sodium models gained about one percentage point on repetition. At the measured 0.2 per hour constant-power setting, mean charge minus discharge was 18.46 then 0.73 mAh for high-power sodium, 22.23 then 1.21 mAh for high-energy sodium and 0.25 then −0.84 mAh for LFP. A changing stored charge can distort apparent efficiency. The first-pair gap cannot be counted as heat loss.

**Next test** — Counterbalance the order of constant-current and constant-power blocks on separate lots. Compare variable and steady dispatch at equal delivered energy. Account for starting and ending stored energy using a common reference test, measure idle and converter loads and track calendar and cycle fade. Investigate control changes only if the corrected efficiency penalty exceeds 0.5 percentage points across lots, a proposed engineering threshold. Stop if the gap disappears after energy accounting.

## What price would justify switching?

These are hypothetical cell costs. Assume LFP costs $100 per nominal kWh, input electricity costs $0.05/kWh and LFP delivers 3,000 effective cycles. One effective cycle here means throughput equal to the initial measured discharge energy. At that throughput the model gives 3,081 kWh delivered per nominal kWh of LFP, 2,695 for high-power sodium and 2,781 for high-energy sodium if effective cycle counts match.

| Sodium effective cycles | High-power break-even price per nominal kWh | High-energy break-even price per nominal kWh |
|---|---:|---:|
| 2,250 | $65.61 | $66.26 |
| 3,000 | $87.48 | $88.35 |
| 3,750 | $109.35 | $110.44 |

[216 scenarios](results/thresholds.csv) equate cell cost per delivered kWh plus charging cost. For nominal cost C, effective cycles N, initial output divided by nominal energy u, electricity price p and efficiency η, the total is C/(Nu) + p/η. Holding efficiency fixed is a simplification. Actual lifetime, replacement timing, financing, installation, yield, pack electronics and thermal management are unknown. Use the thresholds to prioritize measurements. They are neither market quotes nor a procurement recommendation.
