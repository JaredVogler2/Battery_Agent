# Does staggering recovery really reduce 50 specimens to five?

**F20 independent audit · 28 December 2026** · [Study](../../projects/frontiers/adaptive/validation/cohort/) · [Timing theorem](../../projects/frontiers/adaptive/validation/cohort/span/clock/proof.md) · [Rational verifier](scheduling.py)

**The count comparison holds under the stated model. The exact timing optimum has a narrower scope.** The question is whether a reference cell's accessible inventory 330 minutes after cutoff can be confined to a 100 mAh **total width**. With one-second commands, 50 specimens starting recovery together are necessary and sufficient. Five specimens are necessary and sufficient if their origins can be staggered. A span of 265 min 7 s between first and last origins suffices, followed by up to 332 min 55.2 s to decide. These are worst-case information limits under assumed tolerances. There is no measured tenfold gain in laboratory throughput.

**Subsequent result.** A [different lower-bound argument](../../projects/frontiers/adaptive/validation/cohort/span/clock/general/) now requires an origin span of at least 220.243053 min. The calculation below addresses the restricted optimum and sensitivity.

**31 December extension** · [Article](../../manuscripts/recovery-scheduling/article.pdf) · [Supplementary proof, pp. S4–S5](../../manuscripts/recovery-scheduling/supplement.pdf) · [Exact thresholds](../../manuscripts/recovery-scheduling/serial.csv) · [Run the checks](../../manuscripts/recovery-scheduling/REPRODUCE.md). On a whole-second clock with unlimited waiting, five probes suffice through **113911/3440 mAh** (about 33.113663 mAh). Six suffice through **23139/688 mAh** (about 33.632267 mAh). At the latter endpoint 228 common-origin probes suffice. Any larger departure defeats every finite budget under these assumptions. The earlier 33.147277–33.147278 mAh bracket below allows continuous commands. The four-group timetable at 32 mAh has an additional timing constraint.

## A sensitivity large enough to change the conclusion

I changed just the allowed departure $u$ of every specimen from the reference, including the six historical constraints. The trimmed prior stays at 448.209–968.788 mAh to display precision. The available width inside the trim becomes $100-2u$ mAh.

| Assumed $u$, mAh | Minimum specimens at one origin, integer seconds | Consequence for staggering |
|---:|---:|---|
| 32.00 | 50 | Five work in four groups |
| 32.20 | 54 | All five-test certificates with four or fewer groups in the stated class fail, even with free feedback |
| 33.15 | 94 | Five fail even with immediate sequential answers and arbitrary origins |
| 33.60 | 198 | Five still fail |
| 33.63226744… at the exact boundary | 228 | Any larger mismatch defeats every finite budget with whole-second commands |

The integer count changes from 49 to 50 between **31.973449 and 31.973450 mAh**, then to 51 between **32.027810 and 32.027811 mAh**. These digits measure mathematical sensitivity. The [six readings](../../projects/frontiers/adaptive/validation/variation/evidence.md) from [Zhang et al.](https://doi.org/10.1016/j.electacta.2016.10.032) provide no estimate of mismatch this precise. The 31.865 mAh figure there is a minimum allowance compatible with a concave reference under one image-error assumption. It supplies no upper bound for new cells. The scheduling theorem drops concavity.

## Direct check of the lower bounds

Use seconds and $1/7200$ Ah units as in the timing proof, with $A=1250/1683$, $B=1250/1717$, $j=60$, $D=144$ and trimmed endpoints $a,b$. Write $w=7.2(100-2u)$ with $u$ in mAh. For a pair $v,v+w$ the required lead interval is

$$
A v+j-(1-A)(w-D)\le x\le Bv+w-j-(1-B)D .
$$

**One shared origin.** Here is a shorter proof specific to this example. Even without packet lag, the common-prefix margin $a-[(1-A)b+w-(1-A)D-2j]$ exceeds 1,330 seconds at $u=32$. Use the constant $a$ clipped to the historical zero-mismatch band as a base, with earliest starts and fastest draws. Suppose the resulting path misses a lead interval. Enlarge $w$ slightly to $w'$ preserving strict misses and $v+w'\le b$, moving $v$ slightly left first if necessary. Both alternatives follow the clipped base until offset $-(v+w'-a)$ from the target. Then rise at unit slope to $v$. The upper continues to $v+w'$ at the target and holds, the lower waits at $v$ until the target then rises to catch up. Clip to the same historical band. Shift the references outwards by $u$ in their respective worlds, clipping to physical bounds. All specimens within a world can use its unshifted curve. The two references now differ by over 100 mAh.

The margin means every potentially useful lead commits before the paths diverge. For an early miss, earliest fast demand catches the upper by offset $-(w'-D)$, when the gap is at most $D$. Delay the lower start by at most $BD$. For a late miss the latest slow demand catches the lower after offset $w'-D$ when the gap is again at most $D$. Advance the upper start by at most $AD$. Both shifts fit the 120 s start range. Clipping preserves the order and cannot increase the gap. The checkpoint values used here lie within the historical band by its unit slope and endpoint limits. Both worlds can return the midpoint charge at exactly the same time. Before the last useful commitment every visible answer matches the base, and all later choices necessarily miss late. This covers feedback from silence. The converse uses the [received-packet inequalities](../../projects/frontiers/adaptive/validation/cohort/span/schedule.md) with $D+2\eta<w$. Sweeping downward, the smallest integer lead covering the largest unresolved pair extends coverage furthest. Iteration gives the table.

At the last feasible mismatch, lead 5,043 must be available to cover the top and leads at or below 5,042 are needed below. The intervals of $v$ covered by these adjacent integers just touch at

$$
w=\frac{(A-B)5043+(A+B)j+B+(A+B-2AB)D}{A+B-AB}
=\frac{101349}{430}.
$$

For smaller $w$ an open gap appears. No other integer can fill it since both endpoints increase with lead. Even independently staggered origins cannot distinguish that pair on this relative-age grid. This is also consistent with the [earlier fixed-grid floor](../../projects/frontiers/adaptive/validation/cohort/pathcheck/grid.csv) plus the change in $2u$.

**Free feedback and timing.** I propagated the maximum reachable upper endpoint $G(v)$ from a lower endpoint $v$, starting at $G(v)=v+w$. A batch of $k$ before that continuation can reach at most $G((H^{-1}\circ R)^k(v))$, where $R(v)=X(v,G(v))$ and $H(v)=Y(v,G(v))$ in the timing proof. This is the forward version of interval covering. Each missed pair can share an exact-end report, preserving the interval for the continuation. Four fully sequential commands at arbitrary real ages reach at most **847.069 mAh** from $a$ versus the required **968.788**. The five-command free-feedback necessary bound crosses between **33.147277 and 33.147278 mAh** mismatch.

For the [restricted schedule](../../projects/frontiers/adaptive/validation/cohort/span/clock/), 11 of 16 partitions fail even with free feedback. The timing argument for the others requires jointly committed groups, fixed gaps, monotone maximum lead and incoming requirement, and especially protection of the top endpoint by the largest lead even when inherited information suffices. The increase in required incoming level dominates a positive top-lead increment, paying for the possible saving in the following gap. The five-group case separately discounts its first negative timing argument. I recover **263.7272152878 minutes** as the continuous minimum. Checking integer lead expirations against all 2,592 table rows and pricing 19,656 possible pairs of intermediate top leads gives a unique minimizing pair in the bound, 4,859 and 4,977 s. The feasible gaps are 5,241, 5,371 and 5,295 s. This checks the restricted theorem. Policies carrying old packets forward or conditioning on both endpoints may do better. The [separate 215.242551… minute lower bound](../../projects/frontiers/adaptive/validation/cohort/span/lower/) for broader policies was not independently rederived in this check.

## Priority and experimental decision

[Gal and Miranker](https://doi.org/10.1016/0097-3165%2877%2990074-7) address parallel and sequential slope-constrained root search. [Ambainis et al., Definition 1](https://home.adelphi.edu/sbloch/papers/ptqwap/ptqwap.pdf) already seek a narrow interval with delayed binary answers. [Leng and Kempe](https://arxiv.org/pdf/2303.06488) allow cost to depend on the hidden target but withhold that cost during search. [Hutter et al.](https://arxiv.org/pdf/1310.1947) exploit censored running times. See [other precedents](../../projects/frontiers/adaptive/validation/cohort/references.md). The most defensible candidate is the coupling of an irreversible age deadline, uncertain first-stop measurement and informative silence to an exact specimen-count separation. General adaptive testing, interval covering and delayed feedback are established. Priority remains open.

Validate load-independent recovery and specimen agreement first. Require matched histories, randomized probe order, calibrated current and synchronized independent clocks. The model assumes no live start or current information, a known first cutoff, bounded lag and fault-free silence. Extra telemetry can weaken the lower bounds. Dropped packets can break the upper guarantee. A [separate OXIS comparison](../../projects/frontiers/adaptive/validation/cohort/pilot/reference/) shows how similar relaxation voltages can hide different remaining service under another protocol. It cannot directly calibrate this post-cutoff target.

Run `python3 -B research/novelty/scheduling.py` from the repository root. The check uses exact rational arithmetic and the command CSV without importing the original planners.
