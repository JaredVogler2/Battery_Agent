# Does the fourth reading help on recorded batteries?

Supplement to C101 · Exploratory test after the proof · 28 December 2026

We returned to the [same four cells](README.md) after checking the mathematical example. The fourth reading helped on all three lithium iron phosphate cells. It made predictions worse on one sodium-ion cell. A two-reading rule learned on separate cells had smaller mean error than either theoretical schedule on every cell.

## Compare the same recorded targets

Predict the change from 4 to 5 seconds after a roughly ten-second discharge. The numbers below are mean absolute errors in millivolts. Each file gets equal weight within a cell. The two-reading rule learns both the lag and the multiplier on other LFP cells. The three- and four-reading rules use their fixed theoretical coefficients with the nearest available earlier timestamps.

| Test cell | Pauses | Learned pair | Three | Four, inside | Four, nearest |
|---|---:|---:|---:|---:|---:|
| SN0030 | 1,793 | 0.170 | 0.503 | 0.303 | 0.305 |
| SN0756 | 1,660 | 0.169 | 0.529 | 0.311 | 0.310 |
| SN1140 | 871 | 0.156 | 0.532 | 0.311 | 0.315 |
| HAKADI 2 | 48 | 0.261 | 0.538 | 0.626 | 0.626 |

**Inside** restricts readings to the preceding 2.3 seconds. **Nearest** allows a reading just before the boundary if it is closer. This happens on 1,994 of 4,324 LFP pauses and all 48 sodium pauses. The inside rule places its oldest reading about 2.25 s back on LFP and 2.223 s back on sodium. It beats three readings in 2,911 LFP pauses and 22 sodium pauses, counting strict wins without weighting. Both schedules include the present and may use up to 2.3 s of history for the inside comparison.

## What changed

Averaging equally over the three LFP cells gives 0.521 mV for three and 0.308 mV for four inside. The corresponding errors for the single sodium cell are 0.538 and 0.626 mV. We changed the other observation times and weights as well as the number of observations. This comparison does not isolate a causal effect of adding one sample.

These tests reuse the same archives, use rounded times and score a noisy target. They cannot validate the [exact-clock guarantee](four.md). New cells and a calibrated reference should test both schedules under matched initial conditions. [Script](rounded.py) · [Output](rounded.txt) · [Training splits](../../projects/charging/results/rest_forecast_transfer.csv) · [Data and attribution](README.md#data-and-rights). A123 results are adaptations under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
