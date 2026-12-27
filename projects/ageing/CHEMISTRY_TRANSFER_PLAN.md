# Can two earlier discharge rates predict 1C energy on other cell models?

**A24 and A25 · 27 December 2026.** Internal plan before retrieving these 48 text exports. We know the [A20 results](../../manuscripts/rate-change/), the Rehm folder inventory, the general OCV procedure and the separate efficiency study. We have not scored these pulse sequences. The cells differ from the four CY serials. The laboratory and general procedure are shared. We do not assume independent batches or random temperature order.

Use all sorted Rehm OCV text exports at each of 10, 20, 25, 30, 35 and 45 °C for each group separately.

- A24 uses the four HAKADI sodium-ion cells with file prefix Sh_Zh_18650E-1500.
- A25 uses the four HAIDI lithium iron phosphate cells with file prefix HAIDI_LFP18650-1800.

Apply [A20](RATE_CHANGE_PLAN.md)'s two unmodified estimates to the [A19](INTERMITTENT_PLAN.md) rested 1C targets. Each file supplies its own earlier full C/2 discharge including the hold and continuous C/20 discharge. For ratio r of those two full energies, multiply the latter curve by either r or 1 + (1 − 0.05)(r − 1)/(0.5 − 0.05). Do not clip predictions or tune parameters. Compare against the unscaled C/20 curve and previous 0.1C pulse interpolation. Omit A07 because the CY voltage table is specific to a different cell model and capacity. Keep exact tie averaging and endpoint clamping.

Check earlier reference identity and timing, current levels against nominal capacity, pulse signs, end conditions, and A18 and A20 counter and integral checks. Document mismatched file patterns or procedures. If data fail checks, show the affected file and withhold a pass there. Do not silently remove difficult endpoints. Report descriptive sensitivity separately when a failed check has an assessable target.

For each method and group separately require all four cells at each primary temperature (20, 30, 35 °C), equal-cell MAE below 0.10 Wh, at least 20% lower MAE than **both** comparators and no individual overestimate above 0.25 Wh, as in A20. Report all other temperatures, per-cell errors and wins, largest absolute errors and the effect of excluding the first and last forecasts of each sequence. Report errors relative to each cell's full C/20 energy as secondary context because capacities differ. Record how often the earlier curves overestimate 1C outcomes. A successful comparison supports a challenge on different schedules and independent equipment. A failure limits the scope of A20.

[Rehm et al.](https://doi.org/10.1016/j.jpowsour.2025.236290) · [TUM dataset](https://doi.org/10.14459/2024mp1762675) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
