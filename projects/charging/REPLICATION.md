# Can we shorten screening to ten readings?

**2026-12-27 decision — keep both rules out of production sorting.** The change in discharge capacity did better on the first two datasets, but failed the [second transfer gate](transfer.md) set in commit 4cad507. No advantage was consistent across all three.

Within each identical current profile, the baseline predicts longer life for higher mean capacity at readings 6–10. The change rule predicts shorter life for a greater increase from that mean to readings 16–20. Entries give correctly ranked pairs, with half credit for ties in the predictor.

| Data | Matched cells | Baseline | Change |
|---|---:|---:|---:|
| Discovery | 45 | 46/90 (51%) | 64.5/90 (72%) |
| First transfer, test2 | 43 | 71/120 (59%) | 86/120 (72%) |
| Second transfer, train plus test1 | 41 | 26/31 (84%) | 19/31 (61%) |
| ↳ Same file | subset | 4/6 | 4/6 |
| ↳ Different files | subset | 22/25 | 15/25 |

Only 41 of the 83 additional records belonged to repeated profiles, covering 18 groups. The other 42 have no matched partner. The pooled change score gave one-sided p = 0.170 and lost to the baseline. Moving both windows one column later to account for leading missing values did not change either total. The earlier baseline comparisons are retrospective.

## Why the 84% result is uncertain

All seven extra correct rankings came from cross-file comparisons. The two files record different decimal precision and their labels do not establish common production lots. The baseline's exact one-sided p against chance changed from 0.00038 to 0.104 when permutations were restricted to the same profile **and file**. The change rule went from 0.170 to 0.250. Restricted permutations have little power because most groups have no interchangeable rows within a file. This sensitivity cannot establish why the scores differ.

We enumerate every ordering of scores within each group and combine the distributions by convolution, counting all outcomes at least as favorable as observed. This accounts for pairs that share cells under exchangeability. The tests assess each rule against random ordering, not the difference between rules. [Exact calculations for earlier data](results/baselines.csv) agree closely with the initial Monte Carlo tests. [Additional results](results/replication.csv) include both permutation assumptions.

## A study that could change the decision

First look for existing traces with lot and channel identifiers. Freeze disjoint pairs within lot and schedule before seeing outcomes. Randomize channel assignment, blind the assessor, record both scores on the same cells and follow both cells to confirmed end of life. Predefine how to handle failed channels, censored lives and ties. For the calculation below assume complete, untied outcomes and independent pairs with a common success probability.

If a single prespecified rule really ranks 65% correctly, **93 independent pairs (186 cells)** give 90.1% power against chance at one-sided 5% significance. At least 55 correct rankings reject chance. At 60% true accuracy the design needs 213 pairs. [Power table](results/design.csv).

This is a planning calculation for one test. It cannot demonstrate a 65% lower bound, consistency across lots or superiority over the shorter test. Before commissioning cells, use pilot disagreement rates to power a paired comparison, account for lot clustering and missing results, and define the cost of false rejection. Preserve the original lot and economics gates. No cells should be discarded based on these results.
