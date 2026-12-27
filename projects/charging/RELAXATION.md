# Forecasting voltage after a one-hour rest

**C06 · Experimental data note · 27 December 2026** · [Plan before scoring](https://github.com/JaredVogler2/Battery_Agent/blob/f902d93544b12e087c1c222e258a4b9748c524b7/projects/charging/RELAXATION_PLAN.md) · [Reproduce](REPRODUCE.md#rest-voltage) · [Model background](../../manuscripts/charge-transport/)

## Main finding

A ten-minute fit using an ideal diffusion response underestimated the one-hour voltage on **all 69 eligible rests**. On average it did worse than keeping the ten-minute reading. The error was greatest near nominal 60% charge, where it averaged over 6 mV on both channels. This rejects the proposed voltage extrapolation for these records. It does not rule out a diffusion contribution to the voltage.

![Mean absolute errors and the voltage changes on paired test channels](results/relaxation_comparison.svg)

**Figure 1.** Panel A uses all eligible rests. The exponential and both state-based comparisons use complete measurements from the opposite channel for calibration. Panel B uses the 34 conditions present in both files. Each mark compares the two observed changes in voltage for the same nominal state and pulse rate. The dashed line denotes equality. Square markers are the first pulse in each block. Each of these also used the lowest rate.

## Question and source

Could a short portion of the rest predict a later voltage? This matters for the time spent characterizing cells. [Earlier analysis](TRANSPORT.md) showed that predicted peak surface concentration was a poor standalone lifetime score. Here the observable is closer to the applied pulse. It still combines the responses of both electrodes, electrolyte and temperature.

The [Attia archive](https://github.com/petermattia/battery-parameter-spaces/tree/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/Validation/Overpotential%20analysis) includes two January 2019 galvanostatic intermittent titration records (CH15 and CH16). The authors' analysis in gitt.py computes a voltage drop over the rest and fits current dependence. We ask whether the early part of the rest predicts a fixed later time. The original pulse schedule, data and interpretation of nominal state come from that archive. See [source notes](SOURCES.md). These are repeated records on two channels. The 69 rests share cells and conditions.

### Timing and charge audit

- Cycles 0–3 and rest steps 4, 8, …, 36 give four nominal end states and nine pulse rates per file. All 72 pulses delivered 0.219945–0.220119 Ah by right-endpoint current integration. Two CH15 pulses departed from nominal by more than 0.1C for a combined 0.2561 s. Rest current readings were zero. Temperature and channel calibration remain potential confounders.
- Each eligible record needs samples within 0.1 s of 120, 240, 360, 480, 600 and 3600 s. The nearest reading wins, with the earlier row breaking ties. No missing values were interpolated. Both 60% / 5.6C rests have a recording gap spanning ten minutes and an hour. CH15 at 80% / 8C has an offset sampling sequence. We excluded these three rests. The first usual sample is 120 s after stopping current, too late to measure the instantaneous resistive drop.
- In each 40% / 8C rest one negative timestamp interrupts the sequence between 720 and 840 s. Neither invalid row enters a fit or target. As an additional [sensitivity check](results/relaxation_time_check.csv), removing both complete rests and recalibrating left diffusion mean errors at 2.943 and 2.978 mV in absolute value. The state medians gave 0.608 and 0.632 mV. See the full [timing and charge audit](results/relaxation_audit.csv).

## Forecast and comparators

For pulse duration $p$ and time $t$ since it ended, the semi-infinite constant-flux solution is proportional to $\sqrt{t+p}-\sqrt t$. Fit voltage $V(t)=b_0+b_1(\sqrt{t+p}-\sqrt t)$ by least squares on the first five specified times, using actual sample times. Evaluate at 3600 s. This assumes linear conversion from surface concentration to voltage over the range and ignores pre-pulse gradients. The measured one-hour voltage need not be at equilibrium.

Controls use the last early voltage, or the same linear fit with regressor $1/\sqrt t$, $\log t$ or $\exp(-t/\tau)$. Select one $\tau$ per window using only the other channel's mean absolute error over 60–3600 s in 30 s steps. The two other controls add the opposite channel's median signed change from the early endpoint to one hour at the same nominal state. The second excludes that pulse rate from the reference. They require earlier calibration records in a prospective application. Here the two experiments share timing and some calibration observations occur later than their prediction targets.

### Primary results

Every value below uses ten minutes of data on the target rest. Error means prediction minus observation. Mean absolute error (MAE) and maximum absolute error use mV. Counts include equality at 1 mV.

| Model | CH15 MAE | Max | Within 1 mV | CH16 MAE | Max | Within 1 mV |
|---|---:|---:|---:|---:|---:|---:|
| Diffusion | 2.935 | 7.340 | 1/34 | 2.977 | 7.362 | 1/35 |
| Last reading | 2.232 | 6.072 | 0/34 | 2.331 | 6.311 | 0/35 |
| Inverse square root | 1.714 | 5.707 | 14/34 | 1.729 | 5.700 | 12/35 |
| Log time | 6.609 | 14.898 | 0/34 | 6.787 | 15.034 | 0/35 |
| Exponential, 300 s | 0.872 | 3.002 | 22/34 | 0.904 | 2.992 | 22/35 |
| State median | 0.608 | 4.000 | 29/34 | 0.625 | 4.305 | 28/35 |
| State median, other rates | 0.652 | 4.079 | 28/34 | 0.661 | 4.334 | 28/35 |

The diffusion model missed all three [criteria](results/relaxation_decision.csv) in each channel. We required MAE at most 1 mV, maximum error at most 3 mV and MAE at least 20% lower than the strongest comparator. The median had better typical error but worse extremes than the exponential. Even the CH15 exponential maximum slightly exceeded 3 mV. The limits are exploratory, with no certification or safety implication.

- Restricting scoring to the 34 matched conditions gave CH16 diffusion MAE of 3.008 mV and state median MAE of 0.634 mV. CH15 was unchanged. Removing each rate from scoring in turn gave diffusion MAE ranges of 2.783–3.034 and 2.850–3.075 mV. The state median retained the lowest MAE in each comparison. Calibration stayed fixed for these omissions.
- With six minutes, diffusion MAE was 4.556 and 4.593 mV. At twenty minutes it was 1.397 and 1.445 mV, still above the last reading at 1.174 and 1.211 mV. The state median at twenty minutes gave 0.350 and 0.364 mV with maxima of 1.550 and 1.597 mV. The exponential time scale selected in both directions changed from 210 to 300 to 420 s with window length. It should not be read as an intrinsic material constant.

[Signed errors](results/relaxation_errors.csv) · [All windows](results/relaxation_overall.csv) · [By state](results/relaxation_byState.csv) · [Single-rate omissions](results/relaxation_omitted.csv)

## Exploratory finding after scoring

The first pulse in every block used 3.6C. The state median missed by more than 1 mV on all eight first pulses, versus four of the remaining 61. The largest errors occurred after the first pulse at 60%. There is a concrete history difference. In the 40%, 60% and 80% blocks, the previous recorded step ended at about +1.1 A for the first pulse. All later pulses followed a step ending near −1 A. The initial 20% block began after a different discharge sequence. Rate, pulse duration, order and previous current are confounded. The original script already excluded the first rate at higher states in some fits. Our primary analysis retained it.

We compared the two channels' observed ten-minute to one-hour drops, counting each condition once. Their mean absolute difference was **0.123 mV** across 34 shared conditions with a maximum of 0.353 mV. Giving each condition equal weight and comparing with all *different* rates at the same nominal state gave 0.991 mV on average. Excluding the first pulse in each block left 30 pairs and corresponding differences of 0.113 and 0.561 mV.

Within nominal states 20%, 40%, 60% and 80%, respectively, only 72/362880, 2/362880, 4/40320 and 16/40320 rate assignments matched or improved on the observed sum of absolute differences. These counts describe how closely the two sequences match. Fixed order and common equipment or timing preclude interpreting them as randomized treatment tests. A shared systematic error could survive a comparison between channels. The paired result measures agreement, with no independent accuracy reference.

[First and later pulses](results/relaxation_position.csv) · [Paired changes](results/relaxation_agreements.csv) · [All rate assignments](results/relaxation_allocations.csv)

## Follow-up

The [charge audit](../../manuscripts/pulse-accounting/) found a small charge offset after the first return in both fast files and an offset of about 220 mAh in three later slow files. The [finite-particle transfer test](PARTICLES.md) retains the C06 nominal labels alongside charge-based comparisons.

## Decision

Retire the single-pulse diffusion fit as the primary extrapolator for this setting. Keep the paired agreement as a replication question. Separate rate from history by comparing different orders with the same preceding conditions, randomized across independent cells and channels. Test transfer to another instrument and lot with reference records collected before testing. Preserve the whole hour for validation. Shortening a real rest would change the next pulse's initial conditions. These data establish no time saving, plating threshold, life extension or safe charging instruction.

This retrospective, AI-assisted analysis requires human review and independent reproduction before submission. The post-analysis comparisons were selected after inspecting residuals and have no confirmatory status.
