# Rate correction across four sodium-ion histories

A20 · 27 December 2026. A18 and A19 results at 10, 25 and 45 °C are known. A slow continuous curve predicts 0.1C pulse energy much more closely than 1C pulse energy. The faster sequence is often overestimated. We have inspected instrument step layout and currents but have not used delivered energy on the earlier half-rate reference in these calculations.

Before downloading the other OCV files, freeze the following comparison. Use the same four Rehm CY cells at 20, 30 and 35 °C as the primary test, separately per temperature. The three previously studied temperatures are secondary. All measurements are from one archive and reuse cells. Compare on exactly the A19 1C targets and retain the high initial state and all positive discharge pulses including unusual final tapers. Report secondary results excluding first and last pulses.

Use the second C/2 conditioning discharge (lines 16 and 17) in the same file including voltage hold. Verify signed Wh and Ah against right-endpoint integrals within 0.5%. Use the line-25 continuous C/20 discharge as in [A19](INTERMITTENT_PLAN.md). Define r as the ratio of the C/2 energy to C/20 energy. Test two simple empirical scalings of the C/20 remaining Wh versus voltage table at every rested decision.

1. Multiply by r. This is an unadjusted transfer of a full-discharge energy ratio.
2. Multiply by 1 + (1 − 0.05)(r − 1)/(0.5 − 0.05). This extrapolates full-discharge energy linearly with nominal current. Equal delivered Ah and a fixed ohmic voltage loss per ampere would motivate linearity. Cutoff, taper, pulse relaxation and temperature can invalidate it.

No fitted factors or truncation. Compare both methods independently to the A07 calendar lookup, unscaled A19 slow curve and prior 0.1C staircase. Require all four cells, cell-balanced MAE <0.10 Wh and at least 20% smaller than **each** comparator, with no overestimate above 0.25 Wh. Require all three primary temperatures to pass for the same method. Report per-cell errors and wins, largest absolute error, signed bias and secondary temperature failures. Treat positive results as motivation for replication at different rates and on independent lots. No hardware, safety or life claims.

[Rehm et al. measurements](https://doi.org/10.14459/2024mp1762675) · [Study](https://doi.org/10.1016/j.jpowsour.2025.236290) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
