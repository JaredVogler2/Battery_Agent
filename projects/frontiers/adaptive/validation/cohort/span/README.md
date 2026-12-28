# F20 · How soon can five fresh specimens begin recovering?

28 December 2026 · [Previous timing bounds](../deadlines/) · [Lower proof](necessity.md) · [Schedule proof](schedule.md) · [Measured inputs](../../variation/evidence.md)

**The [stronger lower bound](clock/general/) requires at least 220 min 14.58 s between the first and last recovery origins. A [whole-second plan spanning 265 min 7 s](clock/) suffices.** The exact optimum remains open outside a [specified family of interval policies](clock/proof.md). The latest bounds narrow the original 166.4178–285 minute bracket by about 62%. Time to the last readout is longer. An origin is the cutoff of the first discharge on a fresh specimen. The later trial measures recovery through a second discharge.

| Quantity | Necessary | Sufficient |
|---|---:|---:|
| Origin span, minutes | 220.243053… | 265.116666… |
| Nominal start resolution used in proof | Continuous | 1 s |
| Stop timestamp error used in proof | Exact | ±30 s |
| Feedback | All returned data and pending status | Use a moving deadline for the current group |

The [earlier 196.828034 minute lower bound](necessity.md) couples two possible histories through the very same five origin times. For a short campaign the first useful probe cannot even begin until all origins have been assigned. One high-target subfamily then forces several origins to be relatively late. A different admissible history demands several feedback rounds on those same specimens. The result allows deterministic adaptive decisions, unequal gaps, overlapping tests, arbitrarily many channels and exact clocks on the lower-bound side. [Eight rational cases](branches.csv)

The [215.242551 minute proof](lower/proof.md) further limits the order of assays on the same five physical specimens. It checks whether the adjacent laboratory decisions can actually use the preceding results. [Fifteen alternatives](lower/bounds.csv)

A [further improvement to 220.243053 minutes](clock/general/) uses two incompatible next decisions during the same silent interval. It also uses the same specimen start times in competing histories. This bound applies beyond the monotone interval schedules. The continuous-command gap remains 43.48 minutes.

The [new schedule](clock/) commits the two initial probes at 15,201 and 16,182 s and places later origins 5,241, 5,371 and 5,295 s apart. An explicit command table covers continuous observations. A 273-minute plan adds ten seconds of processing per decision and independent ±60 s cutoff error, with the gaps rounded up to whole minutes.

The **earlier positive plan** retains the earlier 2 / 1 / 1 / 1 grouping. Whenever a report lowers the current upper limit on inventory, the earliest necessary decision in the next group moves later. Recheck the pending channel at this later deadline. In particular, a controller can use a second reading that would have missed the original deadline. Set the origin gaps to 5,313, 5,371 and 5,296 s. The two first-group commands are at 15,213 and 16,189 s from the first origin. Subsequent ages depend on the reports. The same mathematical certificate also works with gaps of 89, 90 and 89 whole minutes and a one-second command grid. [Schedules](policies.csv)

## What is experimental?

The starting point is [Zhang et al., Electrochimica Acta 219 (2016), 502–508](https://doi.org/10.1016/j.electacta.2016.10.032), a 3.4 Ah Li–S pouch study. See the [figure audit](../../physical/sources.md) and [six selected observations](../../physical/zhang.csv). All six follow a first discharge at 1 C. The five fast readouts at 3.4 A use ±5 mAh figure sensitivity. The 300-minute readout at 0.68 A uses 858.788 mAh by subtraction and ±110 mAh sensitivity. The directly plotted symbol gives 861.408 mAh instead. Current and rest duration are confounded. The replay recalculates the anchor constraints from these quantities.

The rest is a deterministic experiment-design problem. Assume a monotone inventory in [0, 3.4] Ah of age since cutoff, speed at most 0.5 Ah/h, and fresh histories satisfying the same shape bounds within ±32 mAh of a common reference at every age. Constant hidden demand on each new trial is in [0.6732, 0.6868] A. It does not alter the underlying recovery. The stop is the first equality between delivered charge and inventory. Each command is committed by its earliest possible start. Actual start differs by at most 60 s. Charge error is at most 10 mAh. The stop and charge report is silent until delivered together, up to 60 s after actual stop. All error combinations are allowed.

The six historical observations give a reference interval 416.209–1,000.788 mAh at 330 minutes, with the lower value rounded here. The requirement is a final interval at most 100 mAh **wide** on every compatible transcript. These data do not establish the assumed recovery law, specimen agreement, instrument bounds, availability of replicate cells or exact preparation times. A failure of repeatability at a matched readout rate or an effect of the probe on inventory would undermine the interpretation. No physical experiment, battery improvement, probability of success or operating recommendation is claimed.

## A trial with uncertain cutoff times

The [wall-clock calculation](laboratory.md) admits ±60 s independent error in achieving each planned recovery origin, plus 10 s processing per decision, by reserving 274 minutes. The 266 min 20 s result above assumes perfect alignment and instant decisions. The two plans share the same virtual probe commands.

## Checks and decision

[Replay](span_replay.py) reconstructs synthetic monotone curves clipped to the measured anchor band. It checks exact first stops, historical compatibility, timing, command quantization and target containment. In 276 deterministic cases for the 266 min 20 s plan, 29 additional reports were used because of deadline extensions. There were 212 still pending when their respective group closed. The largest final interval was 100 mAh. These counts test implementation paths. The continuous guarantee comes from inequalities over the entire domain. [Replay counts](synthetic.csv)

Retain the moving-deadline calculation for offline assessment. The next useful check is an independent challenge of the coupled-origin lower proof and the role of late reports retained across several groups. Priority in the interval-search literature is unestablished. Compare the [earlier literature review](../../review/sources.md), [batch search](../../review/theory.md) and [censored observations](../stagger.md).

~~~sh
python3 -B test_span.py -v
python3 -B span_lower.py
python3 -B span_replay.py
~~~

Run in this directory with Python 3.10+ and the standard library. All analysis code is local. The replay additionally reads the existing six-observation figure audit. Use `span_replay.py --write` to regenerate the three tables. [Tests](test_span.py) include a separate elimination of 16 physical two-world inequality systems for the report rule.
