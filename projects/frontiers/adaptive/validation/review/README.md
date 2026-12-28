# How many battery tests can run before the next decision?

F20 · 28 December 2026 · [Plan](plan.md) · [Proof](theory.md) · [Calibration and prior art](sources.md) · [Earlier sequential result](../variation/)

**For the lithium–sulfur example, scheduling six specimens in advance leaves a 137.20 mAh worst-case interval. Making one decision halfway through cuts it to 106.91 mAh. Waiting for each individual result reduces it to 96.63 mAh.** All three methods have the same six-specimen ceiling, prior data and ±30 second end clock. We compared against the best fixed start ages, allowing every age to differ.

The strongest engineering target in this comparison is **current repeatability**. At 680 mA nominal with a 100 mAh interval requirement and just one feedback opportunity, six specimens fail with ±6.8 mA hidden current variation even with a perfect end stamp. At ±1 mA they pass even without an end stamp. This conclusion assumes charge measurement within 10 mAh and a 32 mAh bound on departures from a common recovery history. Those budgets remain to be demonstrated.

These are sharp deterministic calculations and synthetic assay replays conditioned on published figure readings. No extra cycling, validation of a material or safety assessment took place. The result concerns measurement resolution. It conveys no increase in cell capacity.

## Source scale and controls

[Zhang et al. (2016)](https://doi.org/10.1016/j.electacta.2016.10.032) measured post-rest discharge of a nominal 3.4 Ah lithium–sulfur pouch. Use the six [previously extracted readings and graphical error allowances](../variation/evidence.md) after a first 1 C cutoff. Five readouts use 3.4 A and one uses 0.68 A. A large change in current and rest duration on the last point confounds transport, rate and recovery. A [second measured study](sources.md#a-measured-countercheck-on-the-endpoint-definition) was rejected for this purpose because it reports an earlier discharge and a later voltage recovery.

We ask for the **reference unspent accessible charge at 5.5 hours** from the first cutoff. Assume a nondecreasing inventory with speed at most 0.5 Ah/h, capped at 3.4 Ah. Every new specimen has a fresh history within ±32 mAh of that reference at every age, with the same slope and cap restrictions. The six historical readings give initial reference limits of 416.209–1,000.788 mAh. There is no concavity restriction on future responses.

The hypothetical assay starts within ±60 seconds of its nominal age. A hidden constant demand between 0.6732 and 0.6868 A catches the inventory at the first cutoff. A charge report has ±10 mAh error. When present, an independent timestamp records end age from the same known origin. The meter errors can vary independently and in adverse directions. Discharge must not change the assumed intrinsic recovery trajectory. This is a strong mechanistic condition. Fresh specimens could differ in state, rate sensitivity or kinetics beyond the assumed envelope.

A batch means all its nominal ages are fixed before any of its reports are used. Separate channels may run in parallel. A two-round design preassigns the first group, updates the complete history once, then assigns the remaining ages. The cost counts specimens, excluding wall time, aging between batches, rejected runs and equipment overhead.

| Six fresh tests, ±30 s end age | All ages fixed | Best two rounds | Feedback after each |
|---|---:|---:|---:|
| Wide 0–100 prior, ±1 point mismatch | 8.536 points | 5.100 points | 4.825 points |
| Lan marker prior, ±1 point mismatch | 4.604 points | 4.076 points | 4.034 points |
| Zhang prior, ±32 mAh mismatch | 137.197 mAh | 106.905 mAh | 96.626 mAh |

The first two rows use a separate nominal 81-minute target and the [Lan assumptions](../variation/evidence.md#lans-different-chemistry). They do not pool chemistries. The 3+3 split wins in all three rows. For Zhang, [90 pairs with mutually exclusive start requirements](conflicts.csv) certify that **every** split fails at 106.90508 mAh. Intersections of physical measurement regions and a last-batch check pass at 106.90510 mAh. [How the certificate works](theory.md#verifying-the-two-round-lower-bound-without-the-recursion)

[All budgets](widths.csv) · [First groups](starts.csv) · [Near-floor specimen counts](counts.csv) · [First benefit from ideal timing](first_gain.csv) · [Equal-goal controls](control.csv)

### When to improve the clock

With no intermediate feedback a perfect timestamp first strictly improves the Zhang optimum at **49** specimens. At six, no amount of clock improvement changes 137.197 mAh. With full feedback, moving from charge alone to ±30 seconds changes the six-test result from 99.828 to 96.626 mAh. At one shared requirement of 100 mAh the minimum counts are

| Assumed rate uncertainty | End error | Fixed | Two rounds | Sequential |
|---|---:|---:|---:|---:|
| ±6.8 mA | no stamp | 50 | 10 | 5 |
| ±6.8 mA | ±30 s | 49 | 10 | 5 |
| ±1.0 mA | no stamp | 22 | 6 | 4 |
| known 680 mA | no stamp | 20 | 6 | 4 |

The 49th-specimen effect is a small mathematical crossing, about 0.021 mAh. It is much smaller than uncertainty in the model itself. The [rate threshold](calibration.csv) is approximately **±1.09669 mA** for six tests, two rounds, all five splits considered. Bisection between 0 and 6.8 mA uses exact pass/fail tests and inclusion of smaller rate boxes. Both timestamps and charge-only give this threshold. A ±1 mA rate band allows 99.885 mAh in two rounds. The margin is only 0.115 mAh. An enlarged specimen uncertainty or an extra timing term can remove it. The bound concerns actual current throughout a trial under the constant-rate model. Reading a nominal command more precisely is insufficient.

**Start-time precision can reverse that pass.** In the ±1 mA charge-only case, [widening the start-error bound](rounding.csv) from ±60 to ±60.5 s gives a best two-round width of 99.99206 mAh. At ±61 s even the best split exceeds 100.0989 mAh. With a separate ±60 s physical deviation, one can budget half a second for rounding each planned nominal age to the nearest whole second. Use the ±60.5 s model at the unrounded nominal age for both planning and inversion. This gives a sufficient software precision test. Failure at ±61 s refers to an unknown perturbation of that size. It does not prove a coarser deterministic grid impossible.

## A metrology challenge with concrete predictions

[Replay](replay.csv) supplies two synthetic reference histories with targets **416.209 and 553.406 mAh**. Both meet the six old graphical constraints with separate specimen allowances. In the six optimal fixed tests both can report identical charges **and identical exact end ages**. At the last nominal start of 283.713 minutes, the two worlds actually start at 284.460 and 282.713 minutes. Their true 448.209 and 468.209 mAh returns can both read 458.209 mAh. They end at exactly the same age of 323.616 minutes.

For a round-number 107 mAh goal, the first group uses nominal ages 253.572, 264.907 and 277.729 minutes. The same two worlds can share three 448.209 mAh reports. Updating all prior anchors leaves 416.209–599.388 mAh. The next group then calls for 282.627, 284.958 and 287.337 minutes. At the last of these, even the **largest** possible low-world reading and **smallest** high-world reading are 53.197 mAh apart for the chosen specimen curves. This gap allows both current extremes, both start extremes and ±10 mAh reporting error. It holds for these two curves only. The all-curve guarantee bounds final interval width, without requiring every pair to be distinguished. Under nominal second-group readings the two posterior widths are 104.131 and 96.206 mAh.

The [replay code](replay.py) clips the low and high inner ramps from [the common-report proof](../endpoint.md) to the prior band. It then shifts each reference outward by at most 32 mAh, clipping again. Old specimens use their own vertical shifts. For each fixed demand, solving for the first intersection commutes with minima and maxima of the component affine lines because each line minus demand strictly decreases. The code checks every stop in rational arithmetic. Decimal ages in the text are for reporting. The tests use unrounded starts.

**Next decision.** Start with an instrument or software replay of the common and separating inputs, including the known time origin and an independent current reference. For physical transfer, validate the same-age response at different currents and matched repeats before using the specimen counts. If cutoff represents changing voltage polarization, a trip, or slow thermal redistribution driven by the assay, the common trajectory may fail. A small sample spread cannot establish a uniform ±32 mAh allowance. Even perfect clocks cannot repair that failure.

The [prior-work audit](sources.md) identifies parallel root search and patents explicitly covering closed-loop battery design with channel counts, batch counts and cell variability. The narrower contribution to investigate is the joint worst-case calculation with independent specimen variation and clock bounds. Publication and patent priority remain unestablished.

## Offline checks

Use Python 3.10+ and the neighboring F20 files. No packages are required for the main checks.

~~~sh
python3 -B test_review.py
python3 -B certificate.py
python3 -B replay.py
python3 -B evaluate.py
~~~

Append `--write` to each of the last three commands to regenerate its tables. [batches.py](batches.py) implements `fixed_width` for all starts fixed, `plan` for a specified split and width, and `bracket` for certified bounds. The implementation returns the first batch only. After seeing all reports in a group, use the full [variation update](../variation/theory.md#using-the-planner) and call `plan` on the new interval and remaining groups at the same goal. An empty first group on a passing decision means it can be skipped. Optional patent replay requires the separate cache in [sources.md](sources.md).
