# Predicting voltage while a battery rests

C95–98 · Methods study and retrospective tests · 28 December 2026

After a device stops drawing power, battery voltage can continue to change. At four seconds into a rest, how much can the last two seconds of readings tell us about voltage at five seconds?

**Theoretical result.** For a specified family of exponential relaxations and bounded sample errors, three readings predict almost as well in the worst case as continuous measurement. In one certified example, the smallest possible worst error falls from 11.33 mV with the present and one past reading to 5.97 mV with the present and two past readings. Extra readings close to the present alone give no such gain. The [proof](bounds.md) locates the transition for a third reading. A [fourth reading](four.md) lowers worst error to 5.61 mV when 2.3 seconds of history are available.

**Battery result.** A [follow-up test](rounded.md) found that four readings beat three on the LFP cells and lost on the sodium cell. A different two-reading rule, trained on separate cells, had smaller average errors on measured records than either theoretical rule. Our forecasts concern a recorded voltage one second later. They do not establish equilibrium voltage, remaining charge or a gain in cell performance.

## C97 · Fixed comparisons

Mean absolute error in mV after roughly ten-second discharges. Smaller is better. The sodium column represents one cell.

| Prediction | A123 LFP | HAKADI sodium |
|---|---:|---:|
| Hold present voltage | 3.894 | 0.517 |
| Continue last slope | 0.632 | 0.589 |
| Linear in square root of time | 0.360 | 0.550 |
| Fit a line over the last second | 1.026 | 0.310 |
| Noiseless design at nominal 250 ms lag | 0.368 | 0.697 |
| Pair designed for bounded error | 0.330 | 0.509 |

The bounded-error pair beat holding and slope on average in each of the four cells at this timing. In sodium it beat holding in just 16 of 48 pauses and lost on average to the fitted line. For LFP it beat the slope in 2,739 of 4,324 pauses but beat the square-root and noiseless alternatives in only 2,009 and 1,586. These are strict unweighted wins. Large misses and different weights can change the ordering by average error.

## C98 · Testing a learned rule

We added two comparisons [after the main test](PLAN.md). Use the nearest past readings for the theoretical three-reading predictor, keeping its ideal coefficients. Separately, learn a lag and multiplier for the last voltage change from other cells. In every training split the best lag was **0.9 seconds**.

| Test cell | Pauses | Multiplier | Learned MAE | Three-reading MAE |
|---|---:|---:|---:|---:|
| SN0030 | 1,793 | 0.89706 | 0.170 | 0.503 |
| SN0756 | 1,660 | 0.89796 | 0.169 | 0.529 |
| SN1140 | 871 | 0.89655 | 0.156 | 0.532 |
| HAKADI 2 | 48 | 0.89744 | 0.261 | 0.538 |

All errors are in mV. Use both other LFP cells to predict each held-out LFP cell. Use all three to predict sodium. For each lag from 100 to 2,000 ms in steps of 100 ms, let $x$ denote the last change and $y$ the future change. Minimize weighted absolute error with a weighted median of $y/x$ for $x\ne0$, multiplying the observation weight by $|x|$ and clipping the coefficient below at zero. Select the least training error, breaking ties toward shorter lags.

The [held-out mean](../../projects/charging/results/rest_forecast_transfer.csv) was 0.165 mV across LFP cells. The three-reading design averaged 0.521 mV. A worst-case guarantee protects against unusual combinations of decay rates, signs and error. Such combinations may be rare. Rounded timings further change the problem. The strong learned result prompted a [test of a known diffusion formula](../rest-diffusion/) against alternative curves at the same lag.

## Sampling and limitations

Time starts at the first resting reading. Choose the nearest anchor to 4 s and next reading to one second after that anchor, each within 65 ms. Maximum delay deviations were 26 ms in LFP and 11 ms in sodium. Require strictly increasing timestamps with gaps at most 200 ms and absolute recorded current at most 0.03 A through the target. Eligibility depends on continued rest. The predictor uses readings through the anchor and a scheduled horizon. Average over pauses per file, files per cell, then cells per source equally.

Use $M=1000$ mV and $\epsilon=0.5$ mV as scenarios. Select the nearest available past sample to the ideal lag and recompute the pair multiplier with the actual anchor and lag. Mean lags were 319 and 303 ms. Use the same lag for slope and square-root extrapolation. The [design table](../../projects/charging/results/rest_forecast_design.csv) assumes exact times and a noise-free target. The recorded errors include future measurement error and possible departures from free decay. The assumed bounds are uncalibrated.

- **A123**. Of 118 exports, 114 have distinct data. Of 4,810 return pauses at steps 3, 13, 23 and 33, 486 fail the 9.95–10.05 s discharge protocol. All 4,324 retained pauses pass the primary screens. Restricting to 110 complete unflagged files gives 0.330 mV for the bounded-error pair on 4,174 pauses.
- **HAKADI**. Five room-temperature runs on cell 2 give 50 mode 2 discharge pauses and 50 charge pauses. Two discharge pauses fail the current screen at the main timing. Keeping all 50 gives 0.493 mV. Charge gives 0.449 mV versus 0.232 mV for the fitted line. Current and voltage channels differ in time by roughly 20 ms.
- **Other schedules**. At 100 ms ahead after 4 s on sodium, holding wins 0.147 to 0.175 mV. At 5 s ahead after 4 s the pair wins 1.036 to 2.038 mV. The ordering depends on horizon. Repeated pauses share histories. Independent cells, calibrated timestamps and predefined forecasts are needed for a performance claim.

[Timings](../../projects/charging/results/rest_forecast_times.csv) · [Cells and error budgets](../../projects/charging/results/rest_forecast_noise.csv) · [Loads](../../projects/charging/results/rest_forecast_pulses.csv) · [Files](../../projects/charging/results/rest_forecast_files.csv) · [Exclusions](../../projects/charging/results/rest_forecast_coverage.csv) · [Sensitivity](../../projects/charging/results/rest_forecast_sensitivity.csv) · [Reproduction](../../projects/charging/REPRODUCE.md)

## Data and rights

Pier Giuseppe Anselma, Phillip Kollmeyer, Jeremy Lempert and Ziyu Zhao, [Battery Aging Dataset for HEV Drive Cycles applied to 2.5Ah A123 LFP Cells](https://doi.org/10.5683/SP3/23MFNE), Borealis v1.1 (2023). The A123 adaptations here and in the diffusion study, including derived tables and plots, are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We deduplicated tables, selected pulses and computed predictions and errors. [Source notices](../../projects/ageing/A123_DATA.md). No endorsement implied.

Mönikes, [HAKADI sodium-ion measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/tree/a13c42d6191927a813bdb9e4ea525579c1c8a130/Measurement_Data/HPPC_Test), [CC0 1.0](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/blob/a13c42d6191927a813bdb9e4ea525579c1c8a130/LICENSE). We extracted rests and compared their voltage changes. Raw files remain with their sources.
