# When five probe discharges can replace fifty

F20 · 28 December 2026 · [Initial questions](plan.md) · [Controller](campaign.py) · [Proofs](pair.md) · [Earlier and competing work](references.md)

**31 December 2026** · [Review manuscript](../../../../../manuscripts/recovery-scheduling/) · [Supplementary proof and proposed experiment](../../../../../manuscripts/recovery-scheduling/supplement.pdf) · [Exact sequential mismatch thresholds](../../../../../manuscripts/recovery-scheduling/serial.csv) · [Reproduce the results](../../../../../manuscripts/recovery-scheduling/REPRODUCE.md)

**The recovery origin can matter as much as the instrument.** Under an explicit error model scaled to published lithium–sulfur data, fifty fresh specimens are necessary and sufficient for a 100 mAh interval if their recovery clocks start together and testers accept whole-second commands. Five suffice when recovery origins can be staggered. The improvement comes from using one specimen's result to select a useful probe age on another. The battery stores no extra charge as a result.

This is a mathematical result and an offline prototype. We reused six readings from [Zhang et al.](https://doi.org/10.1016/j.electacta.2016.10.032) and deliberately stressed synthetic cell histories. The authors' physical experiment did not validate these prospective tolerances or run these schedules. A reversal in a key physical assumption could make the sample counts irrelevant.

![Five separate experiments start recovering in four groups. The second test is still running when the controller decides. A separate chart lists specimen requirements for one common origin.](timing.svg)

[Independent timing data, the earliest guaranteed report deadline and a model rejection test](pilot/). The five-cell budget excludes calibration and separate reference specimens.

## The comparison

After a first cutoff, estimate the unspent accessible charge of a reference history **330 minutes later**. The [earlier data extraction](../variation/evidence.md) gives initial limits of 416.209 to 1,000.788 mAh. Use an assumed 0.5 Ah/h maximum recovery speed, 3.4 Ah capacity cap and up to ±32 mAh uniform departure of each fresh specimen from the common history. Start its new discharge at a commanded age within ±60 seconds. A hidden, steady current in 680 ± 6.8 mA runs until delivered charge first equals the specimen's accessible inventory. The inventory is assumed unaffected by that readout. There are no measurements during the test. The true start and rate remain hidden. A result gives charge within ±10 mAh and an independent end age within ±30 seconds, arriving up to a minute after cutoff.

The goal is a **worst-case width of at most 100 mAh** for all compatible reference values, after every available result. This is the total width between the lowest and highest possible values. All tests have separate specimens and sufficient channels. Cells can be recovering, under discharge or awaiting the report at the same time. Each group shares an origin. The next group's probe ages use the earlier returns and the information that other probes have yet to finish or report.

| Specimens allowed | Group sizes | Consecutive origin gap | First to last origin | Widest of 66 simulations |
|---:|---|---:|---:|---:|
| 50 | 50 | same origin | 0 | exact grid count, no simulation needed |
| 11 | 4 + 7 | 88 min | 88 min | 97.691 mAh |
| 10 | 5 + 5 | 91 min | 91 min | 97.764 mAh |
| 7 | 2 + 2 + 3 | 88 min | 176 min | 99.667 mAh |
| 6 | 2 + 2 + 2 | 97 min | 194 min | 97.471 mAh |
| 5 | 2 + 1 + 1 + 1 | 95 min | 285 min | 99.295 mAh |

All rows allow the same meter uncertainty and use a one-second grid. The times are **origin spans**. The final probe and report take additional time. The one-origin number is an optimum. The others are achievable budgets. The [serial solver](../variation/) rules out four specimens even ignoring acquisition deadlines at the same tolerances. For five tests, [the first bounds](deadlines/) were 166.4178 and 285 minutes. The [lower proof using pending results](span/clock/general/) and [whole-second moving deadlines](span/clock/) narrow this to **220.243053… through 265 min 7 s**. The unrestricted optimum remains open.

* **Start command resolution.** With a continuous command age the common-origin count is 49. Thirty-second spacing at zero phase needs 68. A whole-minute command cannot guarantee this goal at any sample count. Two histories more than 103.14 mAh apart can match at every such start. [Path construction, phase sensitivity and whole-minute proof](pathcheck/)
* **Current repeatability.** Tighten just the current band to 680 ± 1 mA. Thirty whole-minute starts now suffice on the same clock. Five whole-minute tests also work with a 91-minute gap and groups 1 + 2 + 1 + 1. Four whole-second tests work with an 87-minute gap. These are prospective designs. [All eleven schedules](campaigns.csv)
* **An unfinished test still says something.** After allowing for up to one minute of reporting delay, a missing result gives a lower bound on how long the cell sustained the draw. The planner can use this bound without waiting. In the plotted example, a first group result was unavailable at the decision. The protocol ignores that eventual reading and still gives a final interval of 746.96–767.01 mAh containing the simulated 766.96 mAh. [Why this works and how to run it](stagger.md)

There were 726 simulated campaigns, 3,392 distinct trial events and 752 reports still pending at an intermediate decision. All final intervals contained the simulated target and met the requested width. Some stopped early. [Largest sampled cases](replay.csv) · [Spacing search](spacing.csv) · [Independent verification of the five displayed staggered schedules](deadlines/)

## Methods results

1. [Two assays](pair.md) have an exact formula covering hidden current, reporting lag, specimen mismatch and a finite time to the target, with exact starts and readings. A pilot can be better than the latest useful first start. At the Zhang scale, even instantaneous feedback gives the same 187.655 mAh as a fixed pair. Separate clocks can reach 141.515 mAh at those exact-meter settings. [All examples](pair.csv) · [Counterexample and separate solver](audit/)
2. [Any number of assays](bounds.md) can be limited by a single trajectory on which the controller is forced to commit many starts before feedback could matter. With perfect meters and a known constant rate, the leading uncertainty above the specimen floor is proportional to one divided by the number of tests. We derive the constant even when the first age available to the experimenter is restrictive. [Classical feedback search](../review/sources.md) can give exponential improvement if ages are free. [Finite calculations](separation.csv) · [Policies using only whether a report arrived](availability.csv)
3. [A staggered controller](stagger.md) obtains a guaranteed bound with integer commands, imperfect timestamps and late results. Exact elimination over charge, time and specimen histories found no counterexample in [130 continuous constraint systems](deadlines/). This checks the mathematical implementation independently of sampling.

## What could change the result

A live current signal, a waveform, a separate actual-start timestamp or reliable knowledge about variation between channels could make smaller budgets possible. If recovery is affected by applied load, if cutoff shifts with history or if the speed and mismatch bounds fail, the guarantee can break. Neither independent graphical readings nor synthetic trials validate these assumptions. A [pulse comparison](../physical/pulse.md) already challenges a universal common-inventory interpretation. A new [charge reconstruction in alkaline cells](alkaline/) finds later cutoffs with less delivered charge, with an important sensitivity to specimen variation.

Before adopting the model, compare matched cells at common rest ages and randomized readout rates. Check actual current, true start, end age, decision receipt time and reference charge with independent instruments. Hold out entire cells and batches when setting tolerances. Test whether an earlier cumulative withdrawal changes the apparent unspent inventory. Compare the adaptive rule to the best fixed rule at equal counts and to a measured-current controller. A consistent violation of the reference band at the declared tolerances rejects the guarantee. Those measurements have not been made here.

## Reproduction

Use Python 3.11 or later. The following checks require only the standard library and the repository files.

~~~sh
python3 -B test_cohort.py
python3 -B results.py
python3 -B timeline.py
(cd audit && python3 -B test_audit.py && python3 -B checks.py --random 650)
(cd pathcheck && python3 -B test_pathcheck.py && python3 -B record.py)
(cd deadlines && python3 -B test_deadlines.py && python3 -B certify.py)
(cd alkaline && python3 -B test_alkaline.py)
~~~

Use --write on results.py or timeline.py for deliberate regeneration. [Source and patent replay](references.md) includes optional external checks. No script interfaces with lab equipment.
