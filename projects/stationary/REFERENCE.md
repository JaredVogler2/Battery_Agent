# How much charge did the cells return after testing?

2026-12-27 · [Analysis plan](REFERENCE_PLAN.md) · [Methods and attribution](REPRODUCE.md#reference-discharges) · [Source study](https://doi.org/10.1016/j.jpowsour.2025.236290)

## Two different measurements

We analyzed 48 test files across three commercial 18650 models. The initial and final reference cycles bracket the **whole sequence** of conditioning, rate sweeps and load changes. Both reference discharges used the same nominal current and included the charge delivered during the final voltage hold. Negative values indicate less delivered charge at the final check.

The efficiency column covers only the later 16 high-load pairs per record. It measures total discharge Wh divided by total charge Wh for each cell, averaged across four cells. It is a different duty cycle from the [four-hour estimates](README.md).

| Model at 10 °C | Mean reference Ah change | Mean reference Wh change | High-load efficiency | Cells above charge allowance |
|---|---:|---:|---:|---:|
| HAKADI high-energy sodium | −16.08% | −16.17% | 67.05% | 4/4 |
| CY high-power sodium | −0.49% | −0.72% | 85.00% | 0/4 |
| HAIDI LFP | −0.76% | +0.71% | 86.37% | 0/4 |

The cold HAKADI reductions ranged from 12.14% to 23.95%. Using the first reference repeat instead of the planned second gave a mean reduction of 15.56%. Cell 001 had the largest reduction, from 1.481 to 1.126 Ah. Cell 014 had the greatest cumulative imbalance yet the smallest relative reduction. **A cumulative Ah gap is a poor substitute for a capacity test in these four cells.**

The [earlier allowance](WARNING.md) permits a change of 120% of rated capacity plus opposing 1% adjustments to input and output readings. The test separates these cold records, but its threshold was informed by the HAKADI data. Small negative net inputs for some comparison cells are possible if ending stored charge is below starting charge.

## Where the warmer-temperature prediction failed

The [recorded prediction](REFERENCE_PLAN.md) required both higher high-load efficiency and a smaller absolute mean Ah change at every warmer step from 25 °C. The [final comparison failed](results/warm_test.csv). At 45 °C, efficiency increased by only 0.57 percentage points over 35 °C while the reference reduction more than doubled. All four reductions at 45 °C exceeded the largest at 35 °C. Four cells per group do not establish an optimum.

| HAKADI chamber | High-load efficiency | Mean reference Ah change | Range of individual Ah changes |
|---|---:|---:|---:|
| 10 °C | 67.05% | −16.08% | −23.95 to −12.14% |
| 20 °C | 84.88% | −7.76% | −9.52 to −7.10% |
| 25 °C | 88.33% | −3.68% | −4.50 to −3.34% |
| 30 °C | 89.73% | −3.19% | −3.39 to −2.84% |
| 35 °C | 90.58% | −3.09% | −4.43 to −1.81% |
| 45 °C | 91.16% | −7.09% | −7.81 to −6.41% |

[Cell records](results/reference_cells.csv) · [Summary for all 12 groups](results/reference_summary.csv)

Two sensitivity checks support investigating the reversal. The first reference repeats gave −2.76% at 35 °C and −6.67% at 45 °C. Omitting the discharge voltage hold gave −2.61% and −6.95% on the second repeats. Mean surface readings at the start of those discharges changed by less than 0.1 °C between initial and final checks at each of these chamber settings. Internal temperature and equilibration remain unknown.

## Engineering decision

Use the 25–35 °C HAKADI groups as comparison cases for a controlled follow-up. Avoid choosing a thermal target solely from round-trip efficiency. The 45 °C result warrants checking whether time spent near the upper voltage limit changes the result. The second initial reference charge held voltage for about 60 minutes on average at 45 °C versus 34 minutes at 35 °C. This is an association only.

The HAKADI groups used different cells at different temperatures, with channels 08–11 throughout. LFP used 00–03 and CY used 24–27. CY serials repeat across temperatures. These comparisons cannot separate cell design, lot, channel and exposure history. The reference readings were made at the test temperatures. No common-temperature recovery measurement is available here. **The reductions do not establish permanent capacity loss, a cycle-life forecast or damage caused specifically by the high-load block.**

For the next test, randomize cells within manufacturing lots across calibrated channels and compare matched cumulative energy throughput against controls with equal elapsed time. Use independent current monitoring and reference discharges at a common temperature before exposure, after equilibration and again after a fixed recovery period. Include heater and cooling energy in system efficiency. A persistent difference after recovery would justify longer aging trials. A disappearing difference would shift priority toward reversible capacity limits. Use qualified facilities and manufacturer limits for all physical work.
