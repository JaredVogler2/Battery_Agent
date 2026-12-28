# What conventional converters would have to deliver

[Findings](README.md) · [Manufacturer extraction](evidence.py) · [Control models](controls.py) · [Source replay](replay_transition.py)

## Energy boundary

[Song et al.](https://doi.org/10.1038/s41467-026-76366-x), Supplementary Fig. 33, provide the voltage-versus-charge observations for cycles 5, 50, 150 and 400. Use the [same 4320 profiles and measurement assumptions](../extension/sources.md) as the earlier 16-cell model. The variable-power service window is 48–70 V. Hold 11.7 A or the 13.497 A sensitivity while keeping measured voltage versus charge unchanged. No additional cell experiment is implied. Time follows from dQ/I. The split comparison keeps the same number of cells and current per cell.

At each of the [transfer thresholds](dynamics.md) the next module is modeled as already serving a 1.2 A preload. Readiness begins 0.40 V earlier on the falling trace. Each incoming module consumes 6 W of output and draws 6/η(V,1.2 A) watts from the same source. This is the first measured **load** in the [RSD data sheet](../bench/hardware.md), with interpolation between tested input voltages. Withhold this source power from the available current before solving the transfer model for the old stage count. Counts latch through rebounds. Both incoming stages in the two-module case are charged for the entire readiness window. Reported minimum lead is the smallest such window per incoming unit after dividing by the number starting together.

[Readiness results](readiness.csv) use three-point Gauss quadrature on each piece of the charge trace split at relevant boundaries. Costs are Wh on a whole-discharge basis. For an interface loss L including the guard region, preload and conversion, the sign convention is

```text
step advantage = 0.98 (L_peer − L) − C − D
C = (0.50 + 0.002 I²) × total hours + 0.80 × active hours
D = 70 I (4 × 0.25 s + number of transfers × 0.003 s) / 3600
```

The first line includes 2% reserve on both useful throughputs. C is the [earlier scenario](../bench/) for aggregate excess electronics costs. D replaces the earlier 0.05 J per crossing by **debiting all source power** at 70 V for 0.25 s per startup and 3 ms per transfer. It can double count some settled loss. D is an explicit stress debit only if service stays uninterrupted, all events fit those windows, duty is respected and any external stored energy or auxiliary rails are separately reconciled. There is no credit for auxiliary energy left in a buffer. The nominal electrical comparison has no extra 0.24 V drop beyond C. That allowance is a separate voltage stress. An actual larger differential resistance or precharge cost must replace these illustrative terms.

The continuously preloaded alternative pays the same C with every unused module loaded at 6 W but receives a favorable zero event debit. The idle budget instead asks how much **additional net loss** per unused module-hour can be paid before an otherwise instantaneous stage, with no preloading or D, ties an ideal bypass and 95% tail converter. Neither is a measurement of true no-load draw. `tail_pct` covers only below-48 V settled output before common reserve and extra costs. `parity_pct` is the efficiency of an instantaneous-bypass tail converter that would tie the full stepped result. Thresholds, measurements and hypotheses should not be interchanged.

## One actual 53 V board with missing coverage

[Texas Instruments PMP23377, TIDT418, March 2025](https://www.ti.com/lit/pdf/TIDT418), pp. 2, 5–6. Table 1-1 specifies 36–56 V battery, 53 V output, 22.64 A maximum discharge and 200 kHz. Tables 2-1 through 2-3 give 42, 48 and 53 V input data. The [retained measurements](ti.csv) have 53.015–53.046 V output, ample nominal margin. The 58 V table exceeds the stated limit and is excluded from the model. Temperatures in the 48 V test bracket 11.7 A at 63.3 and 68.5 °C. The report lists 12 V auxiliary and fan supplies. What they consumed and how their losses were allocated remains unknown. There is no qualified continuous system voltage tolerance, startup or cooling result here.

**Rounding can look like a parasitic load.** At 48 V the retained rows appear to require 0.24–0.29 W of unreported input to reconcile the displayed readings with reported efficiency. The 42 V table prints output current to three decimals. Other tables print two. Reading the latter currents 0.005 A lower, consistent with the more precise setpoints, reproduces **all 40 reported efficiencies to 0.01 percentage point**, including the 23 rows outside the retained set. Raw multiplication matches only ten. This [post hoc consistency check](check_rounding.csv) cannot determine auxiliary losses. Use reported efficiency and measured input power to derive line losses. No hidden wattage correction is applied.

Interpolate losses in W at matched source current, then between nominal line voltages. The main conventional scenario activates at 49.06 V like the stepped path. For the favorable alternative bypass to exactly 48 V. For a shape sensitivity use any loss between the smallest and largest of the four bracketing current and voltage knots. This does not bound real hardware between measurements. Let T_low be energy below 42 V, L_high the conventional losses on the mapped part including any guard, and η_low a hypothetical **net** efficiency on the missing part.

```text
L_peer = L_high + (1−η_low) T_low
pivot = 1 − [L + (C+D)/0.98 − L_high] / T_low
```

The conventional implementation wins when η_low exceeds the pivot. [Results](comparison.csv) include the mean, guard-free and bracketing-knot cases. `vs_continued95_Wh` assumes exactly 95% on that missing part. `peer_extra_W` is the signed additional draw by that benchmark during active hours required to eliminate a deficit of the stepped design. A positive 0.166 W suffices on cycle 50 at 11.7 A. A negative value means the stepped estimate already leads. These tiny margins require separate measurement of bias and cooling.

**The stock board cannot implement this continuation.** Energy below 36 V is 9.97–13.28 Wh. Even granting perfect 36–42 V conversion, zero output below 36 V and ideal bypass above 48 V, the mapped losses give 93.73–95.53% of tail Wh across the eight cases. `TI_stock_fav_pct` substitutes the lowest corner losses throughout the mapped tail. Both projections fail the continuous service requirement. They assume unused energy can be discarded at the same current. The larger [SD-1000L-48](../bench/hardware.md) remains a candidate for a true full-window test. Its measured part-load map is missing.

## Full-range split comparison at 11.7 A

[TDK-Lambda i7C specifications, 4 March 2024, v9](https://product.tdk.com/system/files/dam/doc/product/power/switching-power/dc-dc-converter/specification/i7c_spec.pdf), pp. 2–4, 9–13 and 18–20. Use i7C4W012A050V, 10–53 V input per p. 9, 28 V output setting, 12.5 A and 300 W ceilings. Compare **two separate 8-cell sources and loads**, each requiring at least 24 V, with ideal bypass above that floor. Their combined energy is a scaled benchmark only. The modules have common input and output grounds. No output stacking or single-bus performance is assumed. The ±4% output tolerance leaves 26.88 V before ripple. The 24 V ripple tests do not certify 28 V, and the thermal diagrams do not qualify the whole 28 V duty.

At 28 V the [p. 10 current chart](ratings.csv) restricts output especially at low input. At nominal setpoint even lossless conversion at 11.7 A input leaves at least 0.109 A of chart margin on 16–24 V input per unit. At 26.88 V that universal margin becomes **−0.169 A**. With efficiency at most 97% it is only +0.040 A. These checks warn against treating the nominal result as production margin. At 13.497 A the chart cap at the 28 V setpoint integrated over time permits just 89.75–89.78% of the tail, even before any further conversion losses. The unsupported stress efficiency cells are blank.

The [numeric extraction](tdk.csv) uses 28 V plots on pp. 12 and 13, respectively typical efficiency and dissipation. These are manufacturer curves, possibly from the same measurements. The first two lines are at 10 and 24 V. Keep plotted knots at inferred input current ≥7 A. For each output current j recover input power as 28j/η or 28j plus dissipation. Linear interpolation of loss versus input power yields two functions L₁₀ and L₂₄. At input voltage v between lines, t = (v−10)/14 and p = v I. A naive same-current query at 10 V would exceed the last chart point near 11.65 A. Avoid extrapolating.

Choose p₁₀,p₂₄ inside the plots such that (1−t)p₁₀ + t p₂₄ = p. The principal pairing uses the same fraction of each line's last plotted input power. Combine losses with the same weights. The [sensitivity sweep](controls.py) enumerates every point where this constraint crosses a knot on either plot. The objective between knots is affine, so the extrema cover all admissible pairings in the retained intervals. This is an uncertainty about interpolation, separate from calibration and hardware variability.

## What the stress test can reject

[Uncertainty table](uncertainty.csv) varies relative electronics cost by ±0.20 W over the entire discharge. Add ±0.005 × 0.98 × tail Wh per modeled interface in the adverse direction. These are sensitivity amounts, with **no** empirical confidence level. Flat 95% and 98% anchors count only one modeled interface. For the two converter-based comparisons count two, and for TDK also include both plots and the pairing envelope. For TI this is a separate stress around the 95% continuation, rather than combining every possible low-end scenario. Even the sign of a small integration advantage has little meaning without measured full-duty transition and standby costs.
