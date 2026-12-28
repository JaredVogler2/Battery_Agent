# Two channel pairs have a rare transition and conflicting clocks

[Exploratory plan](PLAN.md) · [Six-file result](../ageing.md) · [Counts and timing](summary.json) · [Methods, credit and replay](REPLAY.md)

**The two March records warrant a joint investigation. A second pair in September points to the same type of recording concern. The evidence cannot establish that either pair failed simultaneously.** We verified SHA3-512 against the pinned [Bahrke et al. TUM archive](https://doi.org/10.14459/2026mp1840745) inventory for **818 cycling check-up text exports**, 33 serials and 32,085,640 rows. We examined all steps, including those outside the earlier energy analyses. The March coincidences and a preliminary review of header durations motivated this scan. This is a retrospective check on the same archive.

**[What changes when the published table is checked against both cycles?](IMPACT.md)** All 250 rows match unique discharges. Trace-specific anomalies, an omitted efficiency value and 18 entries with the same value for both passes have different consequences.

## Primary question and negative controls

Only **three** of 32,084,822 adjacent pairs repeated the DataSet number. The same three were the **only** backward Ah-Step moves exceeding 1 mAh among 20,953,772 within-step charge and discharge transitions. All three changed from state 1 to 4 and met the [primary event definition](PLAN.md). There were **four** 1→4 transitions in total. All four files carried tester prefix 1282 and a header duration exceeding the last elapsed reading by 52–99 minutes, rounded. State meanings remain unverified.

| File · channel | Step | ID change | Rollback | Header minus elapsed | Start plus elapsed | End minus remaining |
|---|---|---|---:|---:|---:|---:|
| 9494 · 05 | 56 discharge | 33674 repeated | 1.83 mAh | 3702 s | 11:17:11.53 | 12:18:53.44 |
| 9496 · 24 | 11 discharge | 918 repeated | 8.33 mAh | 3099 s | 11:17:06.61 | 12:08:45.36 |
| 8981 · 11 | 14 charge | 1360 repeated | 16.22 mAh | 5869 s | 13:03:47.23 | 14:41:36.50 |
| 8946 · 25 | 56 discharge | 35888 to 35892 | No | 5928 s | 13:02:51.62 | 14:41:39.58 |

Rows one and two fall on 7 March 2025. Rows three and four fall on 13 September 2024. The last row enters only in the broader state comparison. All eight downward ID jumps in the entire scan occur just after this event in 8946. The [original rate audit](../../../projects/ageing/results/sodium_rate_audit.csv) already excluded that slow trace for reversed current. The fifth occurrence of state 4 follows state 2 during an initial pause in file 8760. It has neither a repeated ID nor a large counter reversal.

* No elapsed times decreased or repeated. Within unchanged program lines and commands, no step time decreased or disagreed with the elapsed increment by more than 1 s. Smooth elapsed time alone misses the exceptions.
* Of 19 absolute header discrepancies over 120 s, 11 disappear on correcting for possible daylight-saving transitions in Europe/Berlin. Of the remaining eight, five contain state 4. The three others, including 9400 and 9401 with discrepancies of 8.1 and 24.7 hours, show how little a large gap by itself proves.
* Each file skips an ID between Pause on line 19 and CalcOnce on line 21. Excluding those 818 transitions leaves 110 forward skips, 107 within unchanged steps. This routine transition also gives **one** start-anchored match within 10 s among 3,195 overlapping distinct-channel pairs on the same identified tester. For within-step skips there are **16** such matches among 408 event pairs. Timing coincidences can occur elsewhere. Event pairs share files and schedules. These counts are descriptive controls, without a statistical null model.

## Which clock gives a coincidence?

For each of the two state-transition pairs, **no other canonical cycling check-up** overlaps the range of reconstructed event times, even searching all tester labels. This leaves no unaffected concurrent channel. Header coverage extends only to the cycling subset. We have no log of other users, channels, local storage or tester occupancy.

| Pair | Separation from start | Separation from end | Linear stretching to both endpoints |
|---|---:|---:|---:|
| March · primary | 4.93 s | 608.08 s | 2561.44 s |
| September · broader screen | 55.61 s | 3.08 s | 4722.91 s |

**No single common correction brings both pairs within ten seconds.** For an additional stress test assign fraction $f$ of each file's unaccounted duration before its transition. March's signed separation is $4.926+603.151 f$ seconds and September's is $55.609-58.693 f$. March needs $f\le 0.00842$ and September needs $f\ge 0.77707$. Over $0\le f\le1$ the smallest possible maximum absolute gap is **51.11 s**, at their intersection. [Code](station.py) evaluates all line intersections and endpoints. This deliberately restrictive common-fraction test demonstrates the risk of picking a different clock for each pair. Different interruption and restart times remain possible.

## Does the voltage trace support a discontinuity?

A further post hoc check avoids using terminal capacity to choose the displacement in the [earlier six-file analysis](../ageing.md). Compare 9494 with the preceding slow discharge 9386. Fit a horizontal shift of that earlier voltage curve separately over 20–89 mAh and 120–249 mAh, bracketing the 96.7 mAh incident. The two fits select **+0.2 and +53.1 mAh**. On a separate stretch of the same trace, 500–999 mAh, mean absolute mismatches are **105.27 and 2.28 mV**, respectively. The second fitted shift is within 0.81 mAh of the 53.91 mAh difference in total integrated charges. Comparing 9386 with 9339 gives +0.2 and +0.5 mAh, with both later errors below 1.5 mV. [Fit table](shape.csv) · [Calculation](shape.py)

This pattern supports a change in the recorded charge coordinate. It cannot assign a quantity of missing charge or prove continued discharge. Keep the measured observations and sensitivity exclusions separate. The decisive records would be native event and restart logs, clock definitions, documented state codes and independent current measurements around **both** dates. No raw traces are redistributed.

Data by Julius Bahrke et al., Technical University of Munich, 2026, [article](https://doi.org/10.1039/D6EB00020G). Derived summaries and calculations retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Transformations and attribution](REPLAY.md)
