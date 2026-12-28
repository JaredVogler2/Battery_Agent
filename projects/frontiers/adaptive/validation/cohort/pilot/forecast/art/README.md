# When a voltage offset changes the value of adaptive sampling

F20 · 28 December 2026 · [Prior work and claim chart](precedents.md) · [Question before this analysis](../sparse-plan.md) · [Exact results](bias.csv)

**At ±2 mV reading error, the proposed three readings tolerate just under ±0.4 mV of additional constant offset on the recorded sample clock. No number of extra readings on that clock improves this limit.** But at ±1.25 mV reading error with a larger ±2.15 mV offset, exactly four readings are necessary, even for an adaptive strategy. Four fixed readings work without any bound on the offset. Calibration and pointwise accuracy have different effects on the number of measurements needed.

These are retrospective mathematical results for a dictionary of 20 known discharges. They assume the true profile and duration are among those 20. See the separate [transfer challenge](../external-plan.md). The figures provide no assurance about a new cycle or a population of cells.

## Question and observations

Forecast cutoff to within 60 s, at least 5,460 s before cutoff. The target is time from the first archived sample to the final sample. Subtracting the current known elapsed time yields the same error on remaining time. A refusal counts as failure for the guarantee. At each query the instrument returns template voltage plus a fixed shift in [−b,b] and a fresh error in [−e,e], in mV. The shift is constant throughout a run and may differ between competing explanations. There is no other side information.

We used [Capkova et al.](https://doi.org/10.1016/j.cej.2025.170341), [data](https://doi.org/10.5281/zenodo.16527416) © 2025 Dominika Capkova, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), reanalyzed from [extracted windows](../windows.csv). A slot at `30k` s means either row `k` starting at zero (index) or linear interpolation at exactly that elapsed time (grid). Native timestamp deviations are excluded as extra identifiers. We check that they do not move the decisive pair deadlines by a slot. [Method and cell details](../../README.md)

A candidate remains possible if all observed residuals admit a single shift. Intersect their ±e intervals with [−b,b]. The midpoint of the extreme surviving durations is optimal for absolute loss, with error half their span. Refuse on an empty set or span above 120 s. This requires an offset-aware consistency check, beyond the zero-offset implementation in [selector.py](../selector.py). Its membership test cannot detect all missing profiles.

## How much offset breaks the three-reading gate?

Read at 0 and 4,470 s. Choose 4,650 s if the second reading is ≥2,055 mV and 4,800 s otherwise. With e = 2 the exact worst error is 51.3414 s up to, but excluding, the first failing offset below. At equality, cycles 2 and 4 can already give the same early-branch answers. Their duration difference is 231.9768 s.

| Clock | First failing b with three readings (mV) | First failing b with every slot through the pair deadline (mV) |
|---|---:|---:|
| Index | 0.4 | 0.4 |
| Grid | 0.401452642… | 0.401452642… |

Here is the projection used in [offset.py](offset.py). For ideal values `x,y` on a chosen path, define `L = max(x−y)−2e` and `U = min(x−y)+2e`. The difference of shifts (second minus first) must belong to [L,U]. If L > U, confusion is impossible. Without a gate, the smallest b is `max(0,L/2,−U/2)`. For the early branch the two shifts also have lower bounds `a = 2055−x_gate−e` and `c = 2055−y_gate−e`. Nonempty shift intervals and intersection of their difference with [L,U] require precisely

```
b ≥ max(0, L/2, −U/2, a, c, L+a, c−U).
```

For the late branch negate both traces and the threshold before this calculation. The final four inequalities become strict. Enumerate both branches over all pairs, even at touching boundaries. For the limiting pair, applying the ungated condition to every slot through the earlier deadline gives exactly the same failure threshold. Any strategy can receive this common record and must decide in time for either member. This proves the impossibility even with adaptive queries.

## Exactly four readings with less pointwise error and larger uncertainty in zero

Fix any b ≥ 2.15 mV. The results hold for every e from 1.25 mV up to, but excluding, 1.275 mV on the index clock or 1.276240407… mV on the grid. Above **or at** the respective upper endpoint even every slot fails. We make no optimality claim on the lower endpoints of these parameter ranges.

**Sufficiency.** For an unrestricted shift the least e permitting pair confusion is the range of the sampled voltage differences divided by four. This follows directly from L ≤ U. At 0, 3,300, 4,470 and 4,830 s every pair more than 120 s apart has this threshold at least the upper endpoint. Cycles 7 and 10 attain it. Their entire prefix through the deadline has the same threshold, including when shifts are bounded by 2.15 mV. Their durations differ by 219.4884 s.

**Necessity.** It suffices to defeat every three-reading strategy at e = 1.25 and b = 2.15. The following adversary uses only responses that jointly fit each competing profile with a constant shift. Repeated queries cannot help because they may repeat the same answer.

1. Omitting slot zero leaves cycles 3 and 5 confusable even with all later slots before their first deadline. Thus start at zero.
2. Answer the first two queries with pointwise means of cycles 7 and 10. Let `d` be profile 7 minus profile 10. For any set of slots this mean record fits each whenever `range(d) ≤ 4e` and `max|d| ≤ 2(b+e)`. This follows by centering the residuals `±d/2` within their shift intervals. The second inequality holds on the whole prefix. No second slot separates the pair. Waiting beyond their first deadline already loses.
3. Give the same mean at the third slot if the range bound holds. Exactly six ordered choices (second, third) violate it on either clock. The table gives another pair for each such choice that reproduces the **same first two answers** and admits a common third response.

| Second time in s | Third time in s | Alternative cycles |
|---|---:|---|
| 60, 90 or 180 | 4,830 | 10 and 13 |
| 3,240, 3,300 or 3,360 | 4,830 | 2 and 4 |

For each alternative, intersect the first two residual intervals with [−b,b], then add this surviving shift interval and [−e,e] to the ideal third value. The two resulting intervals intersect. All six exceptions precede the earliest deadline across the dictionary. This check matters because a different second response could otherwise lead to a different third slot.

The proof covers chronological 30 s slots with no timing or current uncertainty. It does not settle arbitrary real-valued sampling times, quantify power savings or endorse a hardware deployment. The actual instrument's errors, trace reproducibility and independent dictionary coverage remain to be measured. The numerical regime and four slots were selected after exploring the archive.

## Replay

Run `python3 -B test_art.py` here. `python3 -B offset.py` reproduces [bias.csv](bias.csv) on standard Python. The parent [archive.py](../archive.py) verifies the extracted source with the external cache. [Prior work](precedents.md) includes an additional printed-data check and optional source verification.
