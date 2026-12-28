# Five staggered specimens on a one-second clock

F20 · [Proof](proof.md) · [Commands](policy.csv) · [Offline decoder](observe.py) · [Unrestricted lower bound](../lower/) · [Comparison with 50 specimens](../../)

**265 min 7 s between the first and last recovery origins is enough under the model.** The earlier plan needed 266 min 20 s. The improvement comes from solving directly for the integer commands. Rounding a continuous solution would consume part of a narrow timing allowance.

| Clock | First pair of commands, seconds after own first cutoff | Next three origin gaps, seconds | Span |
|---|---|---|---|
| Continuous | 15,186.6467 and 16,174.8357 | 5,153.8769 / 5,373.5835 / 5,296.1725 | 263.727215… min |
| Whole seconds | 15,201 and 16,182 | 5,241 / 5,371 / 5,295 | 265 min 7 s |

The continuous row shows rounded values for orientation only. Each result is **optimal within the specified interval certificates** over all 16 ways to split the five specimens into ordered groups. The proof includes nonlinear and discontinuous monotone choices in that class. Other strategies may still improve it. For the broader scheduling problem [215.242551… min is necessary](../lower/). The goal is estimating recovery at age 330 minutes to a **100 mAh total interval**. The span measures when the first discharges finish. With the integer schedule, a decision can take another **332 min 55.2 s** after the last origin.

## What the controller sees

Each fresh specimen gets one later discharge. The first two specimens begin recovering together. Use the other three in sequence. As a lower upper limit on recovered charge comes in, the next command can move later. Check for missing reports again at that later time before closing the group. A still-running channel can already give a useful lower limit. A broken or disconnected channel cannot. Continue data collection after the decision.

The [table](policy.csv) covers all real observations. For incoming trimmed upper endpoint U, choose the row with lo < U ≤ hi. In sequential group i use age i if the matching lower endpoint meets min i. The first pair uses the fixed ages above. Age columns count seconds, and inventory columns use 7,200 units per Ah. The 2,592 intervals are the exact breakpoints of the last command. There is no sampling of possible measurement errors in the proof. [Lower costs](limits.csv) and [group comparisons](groups.csv) use rational arithmetic.

The [decoder replay](replay.csv) tests 276 constructed cases on each clock. On the integer clock 33 more packets became usable by extending the decision time. In 15 cases a specimen was still pending at the final decision. All reference values were in the returned intervals. All 3,040 tested timing corners passed. The inequality proof supplies the guarantee beyond these tests.

## Room for real instruments

With a known cutoff time for each specimen, require at least **5,251 / 5,381 / 5,305 seconds** between successive groups to allow ten seconds for processing and communication. For the first pair use the later actual cutoff to start the gap. The two initial commands are each relative to their own measured origin, and the earlier channel can be evaluated at its own target-relative deadline. That snapshot is already available by the later deadline. The calculation assumes reliable timestamps for both cutoffs, no unmodeled latency and timely rechecks of messages at the virtual deadlines.

If each planned first cutoff may independently miss by up to 60 s, add another 120 s to each gap. Planning **5,371 / 5,501 / 5,425 s** reserves 271 min 37 s total. Rounding up each gap gives **90 / 92 / 91 min** or 273 min. Each actual cutoff still needs to be measured exactly under this comparison. Physical probe-start error of ±60 s is separate and already included.

A [timing stress test](observed.csv) uses [20 observed durations](../../pilot/times.csv) from the [pilot](../../pilot/). Under the old 274-minute plan and equal predicted durations, 11 of 16 consecutive five-cycle windows meet the new gap test, up from 6 with the previous test. The new 273-minute plan has 8 of 16. Predicting each duration by the previous one gives 10 of 15 with any of these three choices. These windows overlap within one series. They are neither independent cells nor estimates of success probability. They challenge the practicality of assuming identical cutoff times.

## What could invalidate the result

Read the [six historical constraints](../../../variation/evidence.md) and [earlier measurement model](../README.md#what-is-experimental). Zhang et al. supplied the [historical figure](https://doi.org/10.1016/j.electacta.2016.10.032). Our assumed 0.5 Ah/h rate of recovery, ±32 mAh specimen agreement, hidden constant 680 ± 6.8 mA discharge, ±10 mAh reading error, ±30 s timestamp, 60 s lag and independence of recovery from the probe all require physical checks. The clock result is a methods candidate. It shows no increase in battery capacity. [Classical search and experimental design precedents](../../../review/sources.md)

Timing data adapted from © 2025 Dominika Capkova, [Zenodo 16527416](https://doi.org/10.5281/zenodo.16527416), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We compared consecutive durations and computed timing margins. The new calculations did not run a physical five-cell test.

Run from this directory with Python 3.10 or later and the standard library.

~~~sh
python3 -B continuous.py
python3 -B steps.py
python3 -B tables.py
python3 -B test_clock.py -v
~~~

The table check reads the six earlier figure reductions and the independent timing series. Use `tables.py --write` to regenerate the five CSVs.
