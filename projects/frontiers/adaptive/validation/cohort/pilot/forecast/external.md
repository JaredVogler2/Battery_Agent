# The three-reading rule failed on unfamiliar discharges

[Before reading the outside cycling rows](external-plan.md) · [Replays](outside.csv) · [Scores](scores.csv) · [Code](external.py) · [Signal support](protocol.csv)

**Do not rely on library timing for a five-specimen campaign.** With ±2 mV allowed and no extra perturbation added to the recorded centers, the three-reading rule declined all ten later pouch cycles and all 44 external coin-cell discharges. Giving the algorithm earlier cycles of the *same* coin cell still left it unable to predict any later one. Every refusal was an empty candidate set. The planned test counts refusals as failures. Observing no erroneous issued predictions in those blocks tells us nothing about reliability.

## Chronological comparison

Work in seconds after the recorded starting marker. Freeze the library on the first half, rounding the count down. For each subsequent discharge the three readings are at 0 and 4,470 s, then 4,650 s if the second reading is at least 2.055 V or 4,800 s otherwise. Retain every template within 2 mV of all observed voltages. A nonempty set with duration spread at most 120 s gives a midpoint forecast. Stop on an empty set. Earlier cycles supply durations to the library, with no later updating. The previous-cycle control gets the most recent completed duration, including preceding held-out outcomes once they finish.

| Cell or series | Library / later | Three-query outputs | Nearest within 60 s | Training midpoint within 60 s | Previous within 60 s |
|---|---:|---:|---:|---:|---:|
| Pouch, index clock | 10 / 10 | 0 | 0 | 0 | 8 |
| Coin, 10 µL/mg | 11 / 12 | 0 | 0 | 0 | 1 |
| Coin, 6 µL/mg | 10 / 11 | 0 | 0 | 0 | 2 |

For the nearest control, force a choice minimizing the greatest absolute discrepancy on the three would-be queries, breaking ties by lower cycle index. This gets a full voltage triplet even if the ordinary decoder would have already declined. The training midpoint uses the two duration extremes. The table uses 30 s interpolated coin observations. Neither coin cell's later block works on any of the alternative clocks below. Applying the original pouch library to **all** coin-cell cycles was a severe cross-protocol test. Most such failures could be apparent from just a different starting voltage. The within-cell failures have greater diagnostic value.

A second pouch comparison removed each query cycle in turn from the complete library, allowing later examples. It produced 2/20 forecasts, each off by 6.948 s. A forced match had 13/20 within a minute and missed one by 846.814 s. These leave-one-out results are descriptive. We saw all 20 cycles when choosing the query times and threshold.

### Why a better choice of neighbor cannot fix this split

Every convex combination of training durations lives between their extrema. For a later duration $D$, the distance to that interval is a lower bound on absolute error even for a rule with perfect knowledge of $D$ when choosing weights. [Results](drift.csv)

| Series | Shortest earlier, s | Longest later, s | Later durations >60 s outside earlier range |
|---|---:|---:|---:|
| Pouch | 15,577.254 | 15,996.240 | 9 / 10 |
| Coin, 10 µL/mg | 15,988.781 | 15,880.863 | 12 / 12 |
| Coin, 6 µL/mg | 17,100.283 | 17,011.387 | 11 / 11 |

Even the closest held-out coin duration falls below the training interval by 107.918 or 88.896 s, respectively. This restriction applies to **interpolation of durations**. A rule using a known ageing trend, physical state, recent completed cycles or a different target can escape it. We checked a few such history controls *after* seeing the results. Adding the median of the previous three duration changes to the preceding duration gives 11/12 within a minute at 10 µL/mg but just 1/11 at 6 µL/mg. There is no validated common trend.

## Source and measurement audit

**Pouch.** © 2025 Dominika Capkova, [data](https://doi.org/10.5281/zenodo.16527416), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Extracted and re-zeroed 20 discharges from file 0001 using the [parent source checks](../README.md) and [row list](../times.csv). The [windows](windows.csv) use integer 0.1 ms and 0.1 mV units. Mark the start with the first sample strictly below 2.44 V at the selected transition and end with the first at or below 1.50 V. The raw sample clock steps backward earlier in the file, outside these windows. Allowing the time of the first sample as an exact marker is favorable. It is supplied even when voltage errors would make it hard to infer. For subsequent nonterminal samples [index timing errors](jitter.csv) relative to 30 s increments lie between −0.0228 and +0.1260 s. The final shortened interval determines duration and has no extra regular reading.

**Coin.** Yu-Chuan Chien, Ashok S. Menon, William R. Brant, Daniel Brandell and Matthew J. Lacey, [research data](https://doi.org/10.5281/zenodo.3514967), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We used the two standard coin-cell workbooks in [data.zip](https://zenodo.org/api/records/3514967/files/data.zip/content). The authors' labels 10 and 6 denote electrolyte volume per mass of sulfur in µL/mg. They identify different conditions. We did not pool the cells or use the separate operando instrument. The authors' plot code restricts cycles. Our question uses the full sequence of completed step-8 discharges after the first cycle.

[Extraction](coin.py) checks 47,327 and 49,680 data rows in Channel_1-027 and Channel_1-003. Cycle 1 has different steps, near one-fifth of the later discharge current and a cutoff near 1.90 V. Exclude it. The 23 and 21 remaining discharges start at the first recorded step-8 sample and end at the last such point before charge step 11, even where the later charge record is incomplete. All end within 1 mV of **1.80 V**, versus the pouch's 1.50 V. Keep intervening step-9 rests. The [39,794 derived points](coin.csv) use relative time rounded to µs, voltage rounded to µV, and a load flag. Times are strictly increasing after rounding. Those units preserve the calculations and do not state sensor accuracy.

Typical discharge currents are 0.850 and 0.908 mA in magnitude. Ten points on the latter differ by over 0.005 mA from the cycle median, all within 2 µs of step start. We retain these samples. Each interruption follows about 300 s of load and supplies roughly one second of rest readings. The longest gap to the next registered loaded point varies between 26.49 and 60.09 s on the 10 µL/mg cell, versus less than 0.10 s on the 6 µL/mg cell. Inferring a voltage across a rest-to-load transition can add artifacts. Elapsed wall time includes rests and is distinct from integrated charge.

### Four clocks give different answers in the optimistic test

1. **Grid** uses ideal piecewise-linear interpolation of all points at regular 30 s intervals. In recorded data a right neighbor may arrive later. This is a mathematical sensor model, not an online replay of that interpolation at zero delay.
2. **Past** carries the most recent logged voltage forward. Its timing is causal but the sampling times themselves can depend on the test conditions.
3. **Loaded** interpolates only between loaded points, spanning each interruption.
4. **Interrupt** observes the first point and each last voltage before interrupting current. Supply these observations at 300 + 301 × (event number − 1) + 3 seconds. All event offsets from the unguarded schedule are within 3 s. Withhold precise timestamps. For the sparse comparison use the 15th and either 16th or 17th interruptions after the first sample, a separate diagnostic selected after reading the recording pattern. No extra exposure of an event index to the wall-clock rules.

All 44 durations allow the last sparse observation well before the 91-minute warning deadline. When the **true cycle is included** in each coin library, the [pairwise calculation](oracle.csv) gives the following best guaranteed absolute error in seconds. This diagnostic uses all available observations before each earlier deadline, with pointwise errors and zero fixed bias.

| Coin cell | Error budget | Grid | Past | Loaded | Interrupt |
|---|---:|---:|---:|---:|---:|
| 10 µL/mg | ±2 mV | 0 | 0 | 78.93 | 87.29 |
| 10 µL/mg | ±5 mV | 172.91 | 156.10 | 203.90 | 203.90 |
| 6 µL/mg | ±2 mV | 0 | 0 | 0 | 44.45 |
| 6 µL/mg | ±5 mV | 23.73 | 0 | 252.71 | 252.71 |

Zero means every different duration can be distinguished inside that finite set. A point at an interruption can encode polarization or the recording pattern. It can give a method an apparent advantage over a load-only observer. As one check, cycles 14 and 15 at 10 µL/mg are **174.59 s** apart, yet their pre-interruption voltages and start can share a reading at every available event through the earlier deadline with ±2 mV. The evidence favors checking under-load and recovery signals separately.

The series have different electrolyte loading, current, chemistry implementation, instrument response, test program and cutoff. Several clock variants reuse the same discharges. The 284 replay rows are **not 284 experiments**. Neither the cutoffs nor these time-series comparisons establish how much charge a fresh cell will recover after its first cutoff. That requires the separate [reference comparison](../reference/HOLDOUT.md).
