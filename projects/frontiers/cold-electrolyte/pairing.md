# When the temperatures cannot be linked to a vial

[Summary](README.md) · [Data and selection](analysis.md) · [Algorithm](pairing.py) · [All pairing bounds](results/pairings.csv) · [Resampling calculations](results/resampling.csv)

The source table gives one conductivity per row without a vial ID. The 1,085 consecutive temperature blocks are a natural interpretation of file order. We do not know whether each block follows one vial. A conclusion based solely on readings at **one temperature within one composition** survives arbitrary rearrangement of the other temperatures. This includes the 21/36 and 1/26 counts, gap rankings, summaries and stored curve comparisons.

## Does the low group persist from −20 to −10 °C?

Call a reading low below 1.25 mS/cm at −20 °C and below 2.2 mS/cm at −10 °C. Both thresholds were chosen retrospectively. In each original formulation the two low counts coincide. Without any linkage, the number low at both temperatures within a recipe lies between `max(0, n₁ + n₂ − n)` and `min(n₁, n₂)`. Across the five originals this allows **8 to 21 of 36**.

There is a stronger conditional result. In each recipe the **lowest high** reading at −20 exceeds the **highest low** at −10. A trace that does not decrease across this interval cannot move from high to low. Equal counts then force **every** low reading at −20 to pair with a low reading at −10. This forces 21 out of 36 under the assumption. The narrowest such gap is 1.795 against 1.662 in the 10 mol% LiFSI case. The [inversion margin](results/persistence.csv) concerns that ordering with fixed memberships. Nondecreasing conductivity is a sensitivity assumption, not a physical law.

## A tempting shortcut fails

For the same 0.8–1.2 mol/kg range, flag a possible low reading if `κ(0 °C)/κ(20 °C) < 0.52`. Using the stored blocks gives 22 true detections and no errors among 497. The endpoint `κ(−20 °C) < 1.25` shares no input measurement with this ratio. The threshold was selected after seeing the data. The result is descriptive. The file cannot tell us whether a sample had already been chilled.

| Pairing allowed within each formulation | Detected among 22 low | False alarms among 475 others | Total errors possible |
|---|---:|---:|---:|
| Stored blocks | 22 | 0 | 0 |
| Any bijections at each temperature | 7–22 | 0–16 | 0–31 |
| Nondecreasing from −20 through 20 °C, including intermediate readings | 13–22 | 0–10 | 0–19 |

These are finite extrema. For each recipe label the indices of 0 °C readings that could descend from the low group. Under arbitrary pairing every subset of its size is possible. With nondecreasing paths, propagate feasible subsets from −20 through −10 to 0 °C. A given transition is possible exactly when sorted corresponding entries in the subset and its complement separately satisfy the ordering. Necessity follows by counting how many observations can fit under each successor. Sufficiency follows by pairing in sorted order.

For a proposed flagged subset of 0 °C readings, assign it the largest available 20 °C denominators, and assign the rest the smallest. Any feasible matching can be converted to that allocation by exchanging an inverted pair of denominators. The exchange can only help both inequalities. Sort within each group and check each inequality. In every recipe with a possible flag the maximum 10 °C value is below the minimum 20 °C value. The code checks this and the feasibility of bridging 0 to 10 °C. Consequently any qualifying denominator assignment is attainable. Intersections of attainable low and flagged subsets yield the reported extrema. Different formulations have disjoint rows, so the extrema add. The algorithm rejects a binding bridge where this simplification would fail.

**External challenge.** [Rahmanian et al.](https://doi.org/10.1038/s41597-023-01936-3) give 60 in-range traces across 21 mass recipes. There are **no** values below the −20 °C cutoff and 12 flags across 11 recipes. Restricting to all available temperatures strictly increasing still leaves three false alarms among 41 traces. Sensitivity cannot be estimated here. Applying the shortcut to the original archive at lower salt misses 30 of 46 low values. [Full results](results/transfer.csv)

## What independent sampling changes

The [archived fit procedure](SOURCES.md) samples a value separately at each temperature, 200 times. We evaluate the population of all possible equal-probability combinations for the regular ten temperatures, without drawing a Monte Carlo sample. For each step count the nondecreasing histories ending at that reading by summing the previous counts at or below it. Subtract the final count from the product of the numbers of available readings.

Of the five original recipes, four have no decreasing step in any stored block. Y052 has one, from −30 to −20 °C. Under independent recombination, the fraction of combinations with at least one decreasing step is **42.6–69.1%** across these five. For the 7% substitutions the fraction is zero in four recipes and 27.8% in Y060. A decreasing step could occur physically. This counts synthetic input sequences, without attributing any of them to a specific measured sample.

Let `Y` be log10 conductivity in mS/cm on this grid. A single quadratic least-squares fit in inverse temperature evaluated at −20 has value `wᵀY`, with `w` a row of the projection onto the constant, linear and quadratic columns. The published salt normalization is constant within a formulation. **Both sampling laws have the same expected fitted log conductivity**, since the marginals agree and the fit is linear there. Independent drawing cannot explain the center of the fit falling between groups. That is a limitation of reducing a broad distribution to one curve.

The variance for matched blocks is `wᵀCov(Y)w`. Independently drawing every temperature keeps only the diagonal terms. For the five originals the population standard deviation of one fitted log value at −20 is **1.45–1.64 times larger** under stored blocks. This ratio concerns the input resampling law. It gives neither the uncertainty of a 200-fit average nor an estimate of batch variance. Preserving dependence in resampling is well established, for example in [Field and Welsh (2007)](https://doi.org/10.1111/j.1467-9868.2007.00593.x). The contribution here is the quantified consequence for these battery measurements.
