# Five-cell pilot · When can a tester make the decision?

F20 · 28 December 2026 · [Mathematical result](horizon.md) · [Five-cell schedule](../span/) · [Before opening the data](plan.md) · [Timing plan](time-plan.md)

**Leave room for different cutoff times. Verify channel health before treating a missing message as evidence.** On a published 20-cycle record, the previous discharge duration missed the next cutoff by more than a minute in 8 of 19 attempts. The scheduling guarantee survives bounded variation if we move the recovery origins farther apart. Actual repeatability of recovered charge remains open.

The new result with the clearest proof concerns **decision time**. With 50 cells starting recovery together and one-second commands, the [model](horizon.md) permits a 100 mAh decision 173.2901 s after the 330-minute target. Even one millisecond before the exact boundary, 51 disjoint timing requirements defeat 50 tests. The five-specimen controller with staggered origins can decide 175.2 s after its last target. Neither requires every reading by decision time.

## What the measurements can establish

[Capkova et al.](https://doi.org/10.1016/j.cej.2025.170341) used 3.4 Ah OXIS Energy lithium–sulfur pouch cells, two per condition. See the [article](https://vbn.aau.dk/ws/files/807371804/Open_Access_article.pdf) §2, Figs. 1 and 3 and Table 2. The reference tests ran at 30 °C. The authors conducted the experiments. We use [Capkova's numerical data](https://doi.org/10.5281/zenodo.16527416), © 2025 Dominika Capkova, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), extracting windows, comparing groups and adding calculations. This is a different study from [Zhang et al.](../../variation/evidence.md).

**The capacity file cannot verify the ±32 mAh assumption.** Of ten named series in file 0003, 30 °C and 0.1 C / 0.2 C coincide at every reported capacity and efficiency entry. Their separate file 0005 peak records also match. Count them once. All nine remaining groups have initial total means of 1 and error entries of zero under normalization. They do not give absolute capacities.

The first plateau share ranges from 0.6977 to 0.7674. Across 84 rows the shares sum to one to within 1 part in 10¹⁵ and the signed error entries cancel within 2 parts in 10¹⁶. The file labels the larger baseline share high, whereas the paper describes roughly 30% high, 70% low. Preserve the column order and avoid assigning mechanisms or interpreting negative error entries as standard deviations. [Checks](plateaus.csv)

Assigning the same hypothetical 3.4 Ah total to every group would imply 237.1 mAh range in one component and at most seven group means inside a 64 mAh interval. These are [scale illustrations](shares.csv), including 2.5 and 3 Ah alternatives. A plateau contribution differs from accessible post-cutoff charge. We cannot select five comparable specimens using these figures.

## Forecasting when recovery begins

File 0001 contains an 80,173-row main voltage record and a 29,656-row zoom matching its prefix. Across the zoom boundary the main time column steps backward by 319.3128 s. We use the interior block shown in Fig. 1(a), selecting falling 2.44 V edges in hours 85–370 and measuring through the first recorded sample at or below 1.50 V. There are 20 strictly increasing windows. The largest sampling gap is 30.1176 s. Reversed and repeated timestamps elsewhere lie outside the windows. [Rows and times](times.csv)

Durations range from 15,095.72 to 16,157.84 s. Even the best constant prediction fitted to every outcome has worst error of **531.06 s**, half the range. No direct current channel accompanies the record. Applied for that duration difference, a nominal 0.68 A would correspond to 200.62 mAh. This is a hypothetical conversion on one repeated trace.

For each cycle after the first, carry forward the preceding duration or the preceding duration remaining at a falling voltage threshold, adding time already elapsed to the current crossing. Use the first sample at or below the threshold after starting above, except for the strict 2.44 V start. [Scores](predictions.csv) · [Errors](errors.csv)

| Predictor | Mean absolute error, s | Worst, s | Within 60 s with ≥91 min warning |
|---|---:|---:|---:|
| Previous duration | 101.27 | 644.66 | 11/19 |
| 2.30 V | 100.21 | 554.68 | 9/19 |
| 2.20 V | 97.04 | 524.62 | 10/19 |
| 2.10 V | 93.89 | 524.66 | 10/19 |
| 2.00 V | 503.27 | 8,839.91 | 0/19 |
| 1.95 V | 14.85 | 45.30 | 0/19 |
| 1.90 V | 9.42 | 18.84 | 0/19 |
| 1.80 V | 13.43 | 44.70 | 0/19 |

Cycle 12 is the worst full-duration miss even with small changes to start and terminal thresholds. The 2.00 V failure occurs between cycles 1 and 2. Cycle 1 has two descending crossings, one near the dip between plateaus and one near depletion. Lowering that threshold by only 0.5 mV brings the worst miss down to 135.37 s. Even 1.90 V gives only 11.8–12.6 minutes of warning. Errors smaller than the sampling interval refer to recorded timestamps. They cannot establish physical timing accuracy.

**Exploration after scoring.** [8,501 thresholds](threshold.py) from 1.55 to 2.40 V in 0.1 mV steps yield [no single threshold](thresholds.csv) giving 91 minutes warning on every prediction and worst error under 60 s. The best such warning still missed by 434.66 s. At ±5 mV independent error and fixed recorded terminal times, the worst adjacent error at 1.90 V can reach 74.62 s. The earliest trigger uses threshold plus tolerance, latest uses threshold minus tolerance. Each pair of opposite extremes can occur separately. Counts of possible misses need not be simultaneous. Tuning maximum warning under one-minute error on the first ten cycles failed that requirement on the later block even at zero additional sensor error. [Follow-up question](prefix-plan.md)

## Scheduling when forecasts miss

The [previous certificate](../span/laboratory.md) planned first-discharge cutoffs at 0, 0, 91, 183 and 274 minutes and assumed each landed within 60 s. A more direct acceptance test is available. Require the third actual cutoff at least 5,323 s after the later of the first two, the fourth at least 5,381 s after the third, the fifth at least 5,306 s after the fourth.

These gaps include 10 s for each decision and command delivery. Timestamp reports relative to each actual origin. Assign the two first-group leads in a predetermined order. Process each channel at its own relative age. By the [moving-deadline argument](../span/schedule.md) the last required snapshot is available at least 10 s before the next commitment. Recheck extensions using the same convention. A known lag bound remains essential.

The online [selection rule](timing.py) takes the earliest two cutoffs and each first eligible subsequent cutoff. It succeeds whenever any subsequence passes these gap tests since replacing a chosen cutoff by an earlier eligible one cannot make the next gap harder. With exactly five specimens a miss may invalidate the attempt. Report any extra specimens and check whether selection based on timing biases the scientific population.

**Virtual stress using actual durations.** Align every consecutive group of five cycles to the plan, first with fixed offsets and then by subtracting the preceding duration as a forecast. These are overlapping retrospective timing patterns on a single trace. [All failures](cohorts.csv) · [Stress results](stress.csv)

- On the 274-minute plan the gap test passes 6/16 windows with common planned durations, also 6/15 on the matched subset. Using a preceding-cycle forecast it passes 10/15. Only four forecast windows meet the stricter ±60 s absolute requirement.
- Over those sequences the shortest re-fitted whole-minute plans require 301 and 306 minutes respectively. The forecast gives more passes at 274 minutes yet incurs a worse extreme miss.
- A [chronological split](chronology.csv), chosen after reading the records, sets each gap from the first ten cycles' range only. On the last ten, only one duration and nine changes remain inside their fitted ranges. Five of six and six of six successive windows respectively pass.

For independent deviations in a fixed interval of width R seconds, add R + 10 s to **each** of the virtual gaps 5313, 5371 and 5296 s and round up to the desired tick. Adjacent cutoffs can move closer by at most R. The five can span up to the planned duration plus R. [Accounting](reserve.py) checks all 32 corners.

| Assumed future envelope | Gaps, min | Planned span | First actual cutoff through decision, rounded up |
|---|---|---:|---:|
| ±60 s | 91, 92, 91 | 274 min | 10 h 10 min |
| Range of all 20 durations | 107, 108, 107 | 322 min | 11 h 13 min |
| Range of 19 forecast errors | 104, 105, 104 | 313 min | 11 h 1 min |

The last column includes maximum actual span, a 332.92 minute final decision age and 10 s processing. [Time bounds in seconds](costs.csv) include an upper age for all delayed packets. Initial discharge before the earliest cutoff adds to wall time. There is no evidence that the measured range bounds future errors or that these cycles predict 1 C conditioning runs.

## Reproduce

Use Python 3.12 and the standard library. [records.py](records.py) lists URLs and checksums. The article copy read has SHA-256 a0a0254b66f95e239560314f0beab783ca1d90596dc45c3d336d52755b30c0a0.

~~~sh
python3 -B test_pilot.py -v
python3 -B timing.py
python3 -B reserve.py
python3 -B deadline.py
python3 -B decision.py --snapshot synthetic_snapshot.csv
# Optional source checks
python3 -B records.py /cache/capkova --fetch
python3 -B threshold.py /cache/capkova
F20_PILOT_DATA=/cache/capkova F20_EXTENSIVE=1 python3 -B test_pilot.py -v
python3 -B witness.py --full
~~~

Use --write only for explicit regeneration. [Proof](horizon.md) · [Measurement requirements](validation.md) · [Related work](../references.md)
