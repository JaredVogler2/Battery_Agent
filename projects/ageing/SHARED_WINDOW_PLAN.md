# Shared discharge windows and temperature drift

**A54–A56 · 28 December 2026.** Follow-up to [A51–53](../../manuscripts/rate-visits/thermal.md) using the same licensed Samsung histories and [three diagnostic rates](RATE_VISIT_PLAN.md). Earlier results and the original prefix tables are known. We have not yet scored the shared-window, grid or drift tests. Use the same primary, first-repeat and compact cohorts with accepted temperatures and fixed recorded paths. Check the original results before interpreting changes.

## A54 · Use the same measurements in overlapping windows

Test the A51 voltage relation with a common additive case-temperature coefficient per history, nonnegative resistance and intercept allowed to vary by charge and visit. Split delivered charge at 0, 0.75, 1.00 and 1.50 Ah. Derive valid mean voltage and case temperature bounds over each segment under independent current and voltage errors of 24 mA and 2 mV per sample. Permit fractional first and last intervals and assume piecewise constant readings. Do not assume voltage monotonicity. Compare independent prefix bounds to a model where every larger prefix includes exactly the corrected work of its shorter prefixes. Use the three segments and all contiguous unions. Compute the infimum independent temperature allowance for each of the two coefficient signs. Compare exclusions at zero and ±0.5 °C. Check arithmetic independently on synthetic cases.

## A55 · Local voltage and temperature

Test necessary inequalities at fixed charge positions from 0.05 through 1.50 Ah every 0.05 Ah. Include the full range of possible sampled indices given current error and allow either adjacent sample at a knot. Start with separate voltage and temperature bounds within that range. Compare to A53 and A54 and test sensitivity to a coarser 0.10 Ah grid and omitting the first 0.25 Ah. Inspect decisive positions. A violation at a supported position rejects the model there. Passing on a finite grid never proves it.

## A56 · Offset versus drift

Use ±0.5 °C as an illustrative absolute error allowance. Test one constant offset per trace, allowing it to differ across the three discharge rates and visits. Then allow an additional bounded deviation from that offset while maintaining the absolute limit. Minimize the deviation needed to escape rejection across each complete history, with both signs of a common coefficient and within-visit order and chord conditions. Distinguish impossible, limiting and finite cases. Compare to the completely shared offset that cancels between rates. Report sensitivity to repeat and visit selection. These are lower bounds for a relaxed model. No inference of thermometer accuracy, thermal causation or observed internal temperature follows.
