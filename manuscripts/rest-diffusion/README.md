# Does a diffusion curve explain the forecast?

C99–100 · Exploratory tests across three archives · 28 December 2026

## An observed numerical match

After an ideal rectangular flux of duration $D$, diffusion into a semi-infinite medium gives a residual surface concentration proportional to
$$
 f_D(t)=\sqrt{t+D}-\sqrt t ,
$$
by superposition of the start and end of the flux. Assume voltage is affine in this concentration. Its offset and gain cancel when predicting the future change from the previous change. At rest time $L$ with lag $s$ and forecast horizon $T$, multiply the previous change by
$$
 w=\frac{f_D(L)-f_D(L+T)}{f_D(L-s)-f_D(L)}.
$$

For $(L,T,s,D)=(4,1,0.9,10)$ seconds this gives **0.89482**. Training on pairs of A123 cells independently of the formula gave **0.89655 to 0.89796**. The [training result](../rest-forecast/) motivated this [follow-up plan](PLAN.md). The match was known before fixing the additional comparisons.

The square-root difference is established in relaxation analysis, including [Kang et al., Part II](https://scispace.com/papers/galvanostatic-intermittent-titration-technique-reinvented-grroetrvlp93). A voltage ratio over one short window can match many physical models. No diffusion coefficient is identified by the ratio.

## C99 · A test with other cells

We applied the 10 s curve to the nearest 0.9 s lag with actual recorded times up to the anchor. Alternatives continue the voltage trend linearly in time, log time, square root of time or inverse square root of time. The last two are the long- and short-pulse limits of the ratio. The first forecast uses voltage at 4 s to predict 5 s.

| Source and cell type | Pauses | Hold | Slope | Log time | 10 s curve |
|---|---:|---:|---:|---:|---:|
| A123 LFP | 4,324 | 3.894 | 0.919 | 0.182 | 0.164 |
| Mönikes HAKADI | 48 | 0.517 | 0.346 | 0.255 | 0.259 |
| Rehm CY | 259 | 0.429 | 0.129 | 0.091 | 0.090 |
| Rehm HAIDI | 339 | 1.355 | 0.267 | 0.142 | 0.132 |
| Rehm HAKADI | 341 | 0.515 | 0.179 | 0.129 | 0.130 |

Mean absolute errors in mV. The first two rows reuse the discovery records. Rehm contributes nine different cells. Its HAKADI records and the single Mönikes HAKADI cell are separate. The fitted 0.89743590 comparison in these tables uses all regular A123 pauses for training. For held-out A123 estimates use the [earlier splits](../../projects/charging/results/rest_forecast_transfer.csv).

## Where the comparison changes

Against log time the 10 s curve wins at all six temperatures on HAIDI, five on CY and four on Rehm HAKADI at the main timing. It loses on both sodium products at 10 °C. At that temperature on Rehm HAKADI it overpredicts the rise by 0.072 mV on average, while on HAIDI it underpredicts by 0.075 mV. Several differences in absolute error are below 0.003 mV. These rankings lack independent calibration.

At 2 s predicting 7 s on HAIDI, the curve beats log time 0.902 to 1.823 mV, but underpredicts by 0.882 mV on average. At the same timing on Rehm HAKADI, log time wins 0.762 to 0.851 mV. At 8 s predicting 13 s the Rehm archive has no eligible targets. The two other archives support this comparison.

## C100 · Change the pulse duration

For 422 shortened A123 discharges (1.032–9.894 s) and 50 longer Mönikes HAKADI discharges (184.522–540.228 s), compare a fixed duration of 10 s with the recorded duration. Keep the same lag and comparable timing corrections.

| Anchor to target | Short, fixed | Short, recorded | Long, fixed | Long, recorded |
|---|---:|---:|---:|---:|
| 2 to 7 s | 15.29 | 9.19 | 5.03 | 7.60 |
| 4 to 5 s | 0.579 | 0.368 | 0.357 | 0.465 |
| 4 to 9 s | 3.56 | 1.87 | 1.84 | 2.54 |
| 8 to 13 s | 0.436 | 0.592 | 0.892 | 1.119 |

Using recorded duration improves mean absolute error in three of four short-pulse comparisons and **none** of the long ones. On the short group at 2 s predicting 7 s, log time still does better at 6.32 mV. Including the A123 elapsed time before the first resting reading moves the 4 to 5 s error from 0.368 to 0.401 mV.

These data weigh against a general duration rule. Shortening may reflect voltage limits, and duration changes with cell state, pulse amplitude, instrument and preceding history. Changing duration within the same cells under controlled initial conditions would better distinguish explanations. Compare the entire curve of ratios with shape alternatives using independent cells and clocks.

## Sampling and sources

Use the [forecast study](../rest-forecast/) screens for continuing rest, timing and averaging. Read duration from final discharge step time on A123 and the active timestamp span on the other sources. Of 4,810 A123 candidates, 63 fail the expanded protocol before tabulation. Of 423 short candidates one fails timing. Long sodium rests follow mode 3 discharges. Time starts at the first rest sample.

In the Rehm files take discharges above 0.3 A lasting 9.9–10.1 s at 10, 20, 25, 30, 35 and 45 °C. Require current magnitude at most 0.03 A within 100 ms after discharge and through the target. At the first three schedules 19 of 958 candidates fail the current screen, all on CY. At the final schedule all 958 fail timing first. Missing scores are blank. The same pauses recur across schedules.

[External records](../../projects/charging/results/rest_forecast_diffusion_external.csv) · [Rehm](../../projects/charging/results/rest_forecast_diffusion_commercial.csv) · [Temperatures](../../projects/charging/results/rest_forecast_diffusion_temperatures.csv) · [Cells](../../projects/charging/results/rest_forecast_diffusion_cells.csv) · [Reproduction](../../projects/charging/REPRODUCE.md) · [Literature](../../research/prior-work.md)

Mathias Rehm, Marco Fischer, Manuel Rubio Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, [Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries](https://doi.org/10.1016/j.jpowsour.2025.236290), [TUM data](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected post-discharge rests and computed forecast errors. A123 adaptations use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and Mönikes data use CC0. See [full attribution and changes](../rest-forecast/#data-and-rights).
