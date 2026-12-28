# Can the five-cell schedule tolerate different cutoff times?

[Timing study](README.md) · [Allocation and tests](margin.py) · [Capacity and lag model](schedule.md) · [Eight schedules](margin.csv)

**Allow 274 minutes between the planned first and last recovery origins for the first timing trial.** Use gaps of 91, 92 and 91 minutes between the cutoffs of the four groups, including two specimens in the first group. In the assumed model this allows ±60 s per independent cutoff and 10 s total for each decision, in addition to the original late-packet and instrument bounds. The required calendar time is longer. Neither the first discharge nor the final readout is included in those 274 minutes.

This result assumes the controller **knows each achieved origin** on a common clock and timestamps subsequent ages relative to it. An error in *measuring* the origin would also affect the start and end boxes. We have allowed no extra measurement error here. The five cutoffs come from natural discharges. They cannot be forced into alignment by altering the cells' histories.

## A conservative way to allocate time

Suppose each cutoff misses its planned wall time by at most $h$ seconds independently. Let $p$ include the **total** time to process decisions and deliver the next commands after checking all earlier time-stamped data in that group, including extensions. This is separate from the 60 s report lag. Keep observability as in the original problem. An unreturned packet may enter the calculation only as a lower bound until its arrival.

Let $m_i$ be the three real-valued gap minima in [the restricted schedule family](schedule.md). Use the schedule on virtual gaps $v_i$ with

$$
 m_i \le v_i \le P_i-2h-p,
$$

where $P_i$ are the planned gaps in seconds. In our checks choose the lesser of the right endpoint and the earlier whole-second gap. The earliest possible commitment for group $i+1$ moves at most $h$ earlier. The latest snapshot in group $i$ moves at most $h$ later, including cases with two different cutoffs in the first group. Each channel has its own relative-age snapshot. Use only data received by that channel's deadline, even if other readings become visible while processing. If a decision moves later, replay snapshots in order. Any added wall time beyond the final snapshot is bounded by $p$ even if a computation spans the next snapshot. By the original lead inequalities the next command can still be sent by its earliest possible start.

Consequently the least planned grid gap in this family for tick $g$ is $g\lceil(m_i+2h+p)/g\rceil$. For given total time maximize the minimum spare time across the three gaps. Allocate the next tick to a gap with the smallest spare time. If the achieved minimum is $s$, improving on it would require at least

$$
 \sum_i g\big(1+\lfloor(m_i+s)/g\rfloor\big)
$$

seconds. The code verifies that this is above budget. This gives the best guaranteed uniform reserve within this construction. Correlated errors, late information from previous groups and different policies could allow other schedules.

| Planned origin span | Planned gaps, seconds | Guaranteed ± cutoff error with 10 s processing, rounded down |
|---|---|---:|
| 266 min 20 s | 5313, 5371, 5296 | Cannot certify 10 s processing |
| 268 min, whole minutes | 5340, 5400, 5340 | 8.77 s |
| 268 min, optimized | 5346, 5404, 5330 | 11.64 s |
| 270 min | 5386, 5444, 5370 | 31.64 s |
| 272 min 50 s | 5443, 5501, 5426 | 60.10 s |
| 274 min | 5460, 5520, 5460 | 68.77 s |

The fastest plan permits only ±0.1005 s even with instantaneous processing in this construction. In the 274-minute trial plan budget only ±60 s, leaving at least 17 s at every transition when using virtual gaps of 5313, 5371 and 5296 s. Use whole-second **probe** commands even for minute-aligned planned origins. Late reporting beyond the stated 60 s allowance could invalidate an inference from silence entirely.

## Stress tests and exit rule

[Corner checks](corners.csv) crossed 69 synthetic monotone histories per schedule with all 32 assignments of opposite cutoff errors to five specimens. These gave 2,976 actual successive-group commitment checks per schedule, with some histories ending early. The same histories recur across schedules. The tests check wall time against real stop and packet logic, including extensions and command rounding. They do not characterize the distribution of physical cutoffs.

Before selecting five specimens, measure the deviations of repeated discharges under the same conditioning, current and cutoff. Record misses and assay timing violations. Do not select on recovery outcome. If cutoff variation exceeds the reserved time, increase the gaps or repeat a feasibility analysis on the actual timestamps. A compliance failure cannot be counted as a successful five-cell result. The target recovery model needs separately measured evidence from the [proposed pilot](../pilot/plan.md).

~~~sh
python3 -B margin.py
python3 -B test_span.py -v
~~~
