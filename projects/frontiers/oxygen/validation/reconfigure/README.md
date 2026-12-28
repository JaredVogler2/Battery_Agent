# F19 · Can reconfiguring the pack beat a high-efficiency bypass?

28 December 2026 · [Investigation log](plan.md) · [Derivations and circuit model](methods.md) · [Sources and replay](sources.md) · [Prior work](art/) · [Previous converter comparison](../bridge/)

**The electrical model can beat a 98% tail converter. The advantage is small enough that matching cells matters more than choosing when to switch.** In a 240-cell comparison based on [Song et al.](https://doi.org/10.1038/s41467-026-76366-x), a lighter switching network gains **12.89 Wh out of approximately 37 kWh** on the early discharge. It loses **18.95 Wh** to 99%. If one cell exhausts 0.237 Ah early and the other conventional strings can continue, even zero-loss reconfiguration that must stop together loses to 98% in the early example.

These are conditional calculations. The experimental inputs are four cell curves, manufacturer data and package metadata. There is no tested reconfigurable pack, safe switching method, measured system mass or demonstrated continuous transfer here.

## Which cell counts actually work?

Assume 2–4.3 V loaded cell voltage, 11.7 A per cell in settled operation, every cell carrying current, and variable-power service at 48–70 V. Require 1 V nominal reserve at each rail before resistance and transient uncertainty. The smallest equal-string choice uses **120 cells**. The often tempting 15s8p → 20s6p → 24s5p gives exactly 48 V at 2 V, leaving zero headroom. Adding 30s4p rescues the voltage geometry.

| Constraint | Minimum cells | Series counts, high to low state of charge | Worst ideal reserve |
|---|---:|---|---:|
| No reserve | 120 | 15, 20, 24 | 0 V |
| 0.5 V reserve, at most 3 states | 140 | 14, 20, 28 | 0.59 V |
| 1 V reserve | **120** | 15, 20, 24, 30 | 2.57 V |
| 1 V, every string even | **240** | 16, 20, 24, 30 | 1.20 V |
| 1 V, at most 3 states | 300 | 15, 20, 25 | 2.00 V |
| 1 V, even and at most 3 states | 560 | 16, 20, 28 | 1.17 V |

[Exact enumeration](coverage.csv) uses divisibility and overlap of closed voltage intervals. Even strings allow every path to carry equal numbers from two equally represented populations. The 240 case also permits a **same-cell-count 16s15p comparator**, avoiding fractional scaling. The 120 case compares per-cell output against an equally powered share of a larger conventional system.

## Energy and mass have to pass together

A chain of permanent groups can be split into equal-length parallel strings by changing the contacts at the union of the desired string boundaries. There are 15 boundaries at 120 cells and 31 at 240. Equal resistance at all contacts gives **unequal** total path drops. We checked integer conductance weights that equalize every parallel path within each state exactly at nominal conditions. The lower-mass example uses 45 and 93 switch banks, respectively, with 240 and 490 semiconductor packages for two-sided blocking. [Model and limitations](methods.md)

For the row below labeled 98%, debit 2% of the energy outside the pass band. The 99% case debits 1%. Bypass is lossless. Also allow conventional buck or boost at the same efficiency and a different series count on each curve. This gives the conventional side 16 in series at cycles 5 and 50 and 17 at cycles 150 and 400. The 17 choice would require changing the pack size or using a scaled reference. We give it that benefit. Both sides carry a common 2% energy reserve.

| Cycle | 16s energy below 48 V, Wh/cell | Best fixed count, converted Wh/cell | 240-cell gain vs 98%, Wh | vs 99%, Wh |
|---:|---:|---:|---:|---:|
| 5 | 13.54 | 13.54 | +12.89 | −18.95 |
| 50 | 20.06 | 20.06 | +41.95 | −5.24 |
| 150 | 24.63 | 23.90 | +60.00 | +3.78 |
| 400 | 26.38 | 24.23 | +64.20 | +7.21 |

[Lower-mass comparison](alternatives.csv), `light` at 100 °C **junction scenario**, 2.2 mΩ per transistor and 1 mΩ equivalent interconnect per unit conductance. The cells were measured at 25 °C. A 1 W differential electronics charge over 3.79 h plus 0.06 Wh event allowance applies at 240 cells. On cycle 5 only **3.40 W more** can be lost against 98%. Opposing independent meter scale errors of **174 parts per million per arm** would erase even the calculated gain. At 120 cells the margin is 6.99 Wh, or 1.84 W.

- **Weigh the whole path.** A 774 mg manufacturer package value and 50 mm copper-equivalent length per bank give 474 g for the light 240-cell contacts and conductors. With 750 g of common mass per cell and a hypothetical 690 g conventional route, at most another **279 g** is available on cycle 5 to stay ahead of 98% on Wh/kg. This must cover every differential part including controls, extra rails, cooling, protection and transfer hardware. The reference mass is an illustration based on six 115 g converter modules. Their measured performance differs from this hypothetical 98–99% peer.
- **Doubling the heavier alternative** wins cycle 5 by 10.48 Wh against 99% at the same junction scenario. Its calculated semiconductor and conductor mass of 1,553 g exceeds the total 741 g routing allowance by 812 g. [Power and mass sweep](delivery.csv)
- **Changing handover instants alone cannot rescue the light network.** Even letting it choose any admissible assignment of every measured increment leaves a cycle-5 deficit of at least 16.24 Wh against 99%. A more general [lower bound](flexibility.csv) lets every bilateral bank change size freely at design time. For the same contact graph, equal path drops, assigned overhead, 1 V reserve and 50 mm copper model, 99% requires at least **627 g** in the 100 °C scenario to win both metrics. This leaves only 63 g for everything else. At 125 °C the relaxed minimum reaches **695 g**, above the 690 g comparator. At 60 °C the minimum is 534 g. The [proof](methods.md) covers arbitrary handover schedules and uses a charge redistribution identity to enforce the cost of equal path drops. Temperature and routing assumptions dominate the closest results.
- **One-way blocking** looks more promising on paper. At 240 cells and 100 °C its early 99% margin is 6.83 Wh, allowing only 65.8 µΩ extra in the common output. Even an idealized extra bidirectional isolator using the same technology needs 159 g at this limit. The simple one-way network leaves diode paths, and output isolation cannot establish internal fault protection. Keep this as a relaxation. [Isolation prices](isolation.csv)

## The stronger control is independent completion

Suppose all but one cell follow the same trace. The weak one can follow **any** loaded-voltage history within 2–4.3 V until it reaches cutoff. Give reconfiguration zero loss, perfect current balance and ideal use of every coulomb up to that first cutoff. Compare with 15 conventional 16-cell strings. Charge the entire affected string for conversion to the common bus from the start. The healthy 14 bypass above 48 V and convert below, continuing at the measured current after the affected string stops.

| Healthy curve | Sufficient capacity shortfall for a conventional energy win, 98% | At 99% | 99% with separate receiving ports |
|---:|---:|---:|---:|
| 5 | 0.2361 Ah | 0.1211 Ah | 0.0728 Ah |
| 50 | 0.2941 Ah | 0.1512 Ah | 0.1063 Ah |
| 150 | 0.3347 Ah | 0.1718 Ah | 0.1299 Ah |
| 400 | 0.3426 Ah | 0.1762 Ah | 0.1384 Ah |

Values rounded up to 0.0001 Ah. [Unrounded limits](mismatch.csv) · [Derivation](methods.md). The common-bus 99% figure at cycle 5 is a **0.27%** capacity deficit. Substituting one cycle-400 trace among 239 cycle-5 traces gives a 2.879 Ah shortfall and a conventional gain of **1.60 kWh at 99%** against lossless synchronized completion. This constructed stress is much larger than the threshold. The healthy strings must have a useful load for the extra time, and the affected converter must accept both buck and boost operation. This is an energy comparison with a stronger service option. At a fixed common stopping time that extra energy disappears. Independent handling of exhausted strings on both sides would need another topology and comparison.

**Voltage symmetry matters even before cutoff.** Half cycle-5 and half cycle-400 profiles can give exactly equal mean string voltages in the 240 case by repeating matched pairs. In the 120 case the 1 V reserve forces 15-cell strings over 22.02 Ah of this example. Each string must have a population imbalance. On the prescribed equal-charge states, voltage separation ranges from 7 to 169 mV for the closest unequal pair. Ordinary fixed contact resistances cannot compensate that varying offset at exactly equal current. A separate [local tolerance test](tolerance.csv) shows why production spread and unequal path resistance require direct current measurements.

## Decision and next falsification

**Retain a source-emulator comparison against 98% only if the application can accept the current and power changes.** For the 240-cell light case require less than 63.69 Wh of total differential energy loss after common reserve on the cycle-5 replay, an actual per-string balance check, equal initial and final buffer energy, and a mass comparison at the measured output. At modeled losses its total differential routing allowance is 753 g. One demanding instant is the 16→20 transition. With a 10 mF bus and idealized current limits, the old bus supports about **240 µs** of interruption while a zero-load rise needs at least **934 µs**. A simple resistor cannot simultaneously limit the step and keep settled loss low. [Transient tests](handoffs.csv)

Reject continuous-service claims until bus and cell waveforms, every transfer state, overshoot, isolation, contact faults and auxiliary power are qualified. If independent completion is available to the conventional strings, first verify the actual distribution of weakest-cell capacity. Chasing sub-milliohm gains without this comparison risks optimizing the smaller effect. This work establishes no hardware readiness, lifetime or patent conclusion.

~~~sh
python3 -B compare.py
python3 -B test_reconfigure.py -v
~~~

[Optional full replay](sources.md) uses the original Song workbook, Infineon device and package records and an Analog Devices driver data sheet.
