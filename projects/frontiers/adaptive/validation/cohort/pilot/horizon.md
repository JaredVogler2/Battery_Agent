# How soon can the charge interval be certified?

[Study](README.md) · [Exact arithmetic](deadline.py) · [Clock results](horizons.csv) · [Constructed histories](witness.py) · [Packet decoder](decision.py)

**A decision can precede the last result.** For the common-origin comparison, 50 specimens, one-second nominal commands and at most 60 s lag, the earliest guaranteed decision is **375173/2165 seconds after the 330-minute target**, about 173.2901 s. Waiting 174 s suffices if the decision clock also has one-second resolution. With any number of specimens and the same command grid the limit is 167551/2805 s, about 59.7330 s. A very large batch can accommodate an observation horizon slightly *before* the target since the assumed recovery slope is bounded.

For the existing five-specimen schedule we get a **sufficient** time of 175.2 s after the last specimen's target age. Its absolute time also includes the spread of origins. No optimization over all staggered policies is asserted.

This is a deterministic mathematical result conditional on bounded errors and trusted pending status. No actual measurement is precise to a millisecond here. The small fractions allow independent verification of a boundary. **Continue logging the whole test** even after a provisional interval can be issued. There is no recommendation to stop drawing current at the decision instant.

## Model and scope

Use the [six historical constraints](../../variation/evidence.md), [common clock](../pathcheck/) and [packet model](../span/schedule.md). Each fresh test is performed once on a separate specimen. There is no state-of-charge, voltage, actual-start or live current signal. A nominal start must be committed by the earliest possible physical start. A channel sends its stop time and charge together at an unknown lag between 0 and 60 s. All arrivals up to and including the decision time are visible. A separate channel-health guarantee is assumed. Timing computer failures, packet loss, disconnections, changes of rate within a test and instrument feedback invalidate the model.

Work in Ah. Actual time in seconds is divided by 7200 to express it on a clock scaled by the assumed maximum recovery speed of 0.5 Ah/h. Set

$$
 K=2.75,\quad A=1250/1683,\quad B=1250/1717,\quad
 j=\rho=1/120,\quad D=.020,\quad \eta=30/7200.
$$

These represent target age, slope divided by minimum and maximum current, start error radius, maximum lag, twice the charge error and stop timestamp radius. A nominal age $h$ in seconds has lead $x=K-h/7200$. At actual end $t$ relative to the target in scaled units, measured charge before meter error is $q$ with $-x-j+Bq\le t\le-x+j+Aq$. The assumed specimen inventory grows monotonically at most one scaled charge unit per time unit. The first equality to the faster charge demand is unique.

With mismatch allowance $u=.032$, trim the reference lower endpoint up and upper endpoint down by $u$. By the [specimen reduction](../../variation/theory.md) start with $[a,b]=[3809773/8500000,.968788]$ and require width $d=.100-2u=.036$. For a lower endpoint $v$, put

$$
 X(v)=Bv+d-j-(1-B)D,\qquad Y(v)=Av-(1-A)(d-D)+j .
$$

## The observation deadline shifts just one edge of the interval

Let the decision be at age $19800+60+7200s$ seconds. It must include any packet whose true stop was at or before scaled offset $s$. For $-d\le s\le d-D$, define

$$
 H_s(v)=A(v+\max(0,s))+j-s=Y(v)+\Delta,\quad
 \Delta=(1-A)(d-D)+A\max(0,s)-s .
$$

Then the exact common-clock problem for this fixture is to hit **every closed interval**

$$
 [H_s(v),X(v)],\qquad a\le v\le b-d,
$$

with permissible leads. An inverted interval cannot be hit. This condition holds even allowing adaptive scheduling and unknown lag. For larger $s$, use the usual $Y$ edge. We need no result for $s<-d$ since infeasibility is monotone in the deadline.

### Sufficiency

For a packet, the additional lower bound on the trim is the minimum of $q-\max(0,t)$ in its charge and end box intersected with the demand inequalities. The upper bound is the maximum of $q+\max(0,-t)$. Both follow directly by extending to target age using the slope and monotonicity bounds. The extrema occur at the smallest charge with its latest feasible end and largest charge with its earliest end. Compare the [two-reading inequality](../span/schedule.md), which uses $D+2\eta=.028333\ldots<d$. In particular, if the final trimmed interval contains endpoints $l<y-d$, the report could not have come from a lead in $[Y(y-d),X(y-d)]$. One may additionally use that the end lies between receipt minus maximum lag and receipt.

On the other hand, if the channel is **verified pending**, then at time $s$ its specimen still exceeds its delivered demand. Hence the trimmed lower endpoint satisfies

$$
 l\ge (x+s-j)/A-\max(0,s).
$$

The bound remains safe when the right side is negative. For $x\ge H_s(y-d)$ it implies $l\ge y-d$. Thus the lead covering $v=y-d$ excludes a wider interval in either case. This argument also handles a terminal endpoint of the range. The result applies to closed outer bounds and so is safe if a feasible reference is unique. At $s=d-D$, $H_s=Y$. A fixed schedule covering earlier full-result intervals then needs no later information to meet this target width.

### Necessity, including policies using nonarrival

The direction that matters here is a missed interval on **one common transcript** even if later starts use the early observations. Give the experiment exact end stamps and fix every lag at its maximum. These are permitted adversarial values. Use the [common base path proof](../pathcheck/#why-feedback-cannot-help-on-the-upper-subinterval), with two changes.

1. The last potential useful commitment has moved earlier by $\Delta$ on the scaled clock, so the earlier prefix proof still applies.
2. For late probes we need both alternatives to remain silent through the proposed decision. They do not have to return matching packets afterward.

Here are the details. Take the constant $a$ clipped to the historical band as base, use latest slow draws, and report the true charge plus 10 mAh. Suppose the policy misses one of the closed intervals. It must commit only finitely many starts through the deadline. If the missed point is $b-d$, move it slightly to the left. Increase the gap slightly to $d'>d$, so $y=v+d'<b$, keeping every earlier miss strict against $X(v)+d'-d$. The lower edge $H_s(v)$ does not depend on the enlargement. The final useful commitment can see only stops through the offset

$$
 z=-H_s(v)-j-\rho .
$$

Use the two specimen curves from the common path construction. From $a$ rise at unit slope from offset $-(y-a)$ to $v$. The high curve continues to $y$ by offset zero. The low curve stays at $v$ until zero and then rises at unit slope to $y$. Clip both into the old band. Make corresponding references by shifting down and up by $u$ respectively and clipping again. These are admissible and separate the true targets by $d'+2u$. The required prefix inequality is $y+z<a+D$. It follows with slack from the earlier path condition $a\ge(1-A)b+d-\rho-2j-(2-A)D$, since $\Delta\ge0$ and $v<b-d$. Thus both specimens stay between the base path and base plus $D$ through the visible prefix. All early probes $x>X(v)+d'-d$ admit the common-end construction. If the base end is visible, use its end and report. Otherwise use the common fast end if beyond $z$, or a reachable common end just beyond $z$ while the two charges are still within $D$. Both worlds mimic every visible base message through the last useful commitment and agree with each other through the decision. The bridge case protects the timing of silence itself.

For any lead $x<H_s(v)$ choose the latest slow start. Such a draw begins after $z$. At offset $s$ its demand is strictly below $v+\max(0,s)$, or zero if unstarted. The smaller specimen has **exactly** this inventory there. For $s\ge0$ it is still on the catching-up ramp since $s<d'$. For $s<0$ it is already on its constant segment since $s\ge-d$. Clipping cannot change this value. The old upper envelope at zero is at least $b$, and falls by at most $-s$ before zero. The old lower envelope there is at most $a$ and increases at most at unit slope. Both worlds therefore give silence through the deadline. All later decisions after the policy departs from the base can only commit leads below the same threshold. A previously committed lead stays fixed. Thus the two alternatives remain indistinguishable. This proves necessity.

## Solving and certifying the grid problem

Starting at $v=a$, choose the greatest legal $x\le X(v)$. It covers up to $v'=(x-Y(0)-\Delta)/A$. If $v'\le v$ before reaching the end, points just to the right are inaccessible. Otherwise iterate until $b-d$ is covered. The largest allowed lead at each step maximizes the covered endpoint, so this is a minimum-count algorithm.

Use bisection only to find a candidate sequence. For a given increasing sequence the largest shift it can handle is the minimum of

$$
 x_i-Y(X^{-1}(x_{i+1}))\quad(i<n),\qquad
 x_n-Y(b-d).
$$

Check the first lead against $X(a)$ separately. Recompute the greedy path exactly at that shift, then at its immediate right limit. At the latter, replace every transfer and final boundary by a strict one. The initial boundary is unchanged. Finite grid spacing makes this a certificate for every larger shift. [Tests](test_pilot.py) independently cover **downward** from $b-d$ using the other edge first. All arithmetic for the decisions is rational.

| Grid | Specimens | Earliest guaranteed decision after 330 min |
|---|---:|---:|
| 1 s | 49 | Impossible even with all reports |
| 1 s | 50 | 173.290069 s |
| 1 s | 55 | 156.407852 s |
| 1 s | 100 | 88.211547 s |
| 1 s | 227 | 59.732977 s, no further gain |
| 10 s | 55 | 172.936721 s |
| 10 s | 116 | 93.236952 s, no further gain |
| 30 s | 68 | 172.151501 s |
| 30 s | 69 | 170.973672 s, no further gain |
| 60 s | Any | Impossible even with all reports |

[Command file](commands.csv) gives the 50 nominal probe ages in decreasing order. The last margin in the file is terminal overreach. The other margins measure overlap with the following interval. The input start grid is aligned to the common cutoff. The decision can be on a continuous clock. The rational times in [horizons.csv](horizons.csv) are authoritative.

One millisecond before the 50-specimen optimum, [51 constructed pairs](witnesses.csv) require disjoint sets of integer command ages on that same base transcript. At one millisecond before the unlimited optimum, a single pair escapes every age. Its earliest separating integer age is 14,752 seconds and the latest is 14,751 seconds, an empty set. [Witness replay](witness.py) reconstructs all six old observations and both current histories. The optional full run checks 19,862 integer-second ages for that pair, from the earliest physically allowed command through an age whose earliest start is after the proposed decision. Even later starts cannot supply information.

## From a simultaneous cohort to five staggered tests

The [existing final lead](../span/schedule.md) for trimmed upper value $y$ is exactly $Y(y-d)$ after including a half-second rounding allowance in $j$. If the final report is missing at the 175.2-second deadline, $s=d-D$ and the lower bound becomes $y-d$. Otherwise use the ordinary final-packet update. This works after every certified earlier history. The earlier groups and the size of the five-cell budget are unchanged.

For context, one can bound when a packet must actually arrive. At a true stop after the target,

$$
 t\le -x+j+A(y+2u+t).
$$

Hence the receipt age is at most $K+\rho+\max(0,(A(y+2u)-x+j)/(1-A))$ on the scaled clock. Use the finite-capacity bound too where appropriate. For each single-probe group, $x$ is affine in the input upper limit, so testing the interval endpoints suffices. Upper ages for all messages in the four groups are 458.784, 395.196, 374.789 and 367.563 minutes respectively, rounded up. In contrast, the final interval can be issued at a last-group age of 332.92 minutes plus computation. This compares upper bounds. It does not measure a typical saving.

## Decoder exercise

[decision.py](decision.py) evaluates [a synthetic snapshot](synthetic_snapshot.csv) with 17 pending channels in the 50-cell example. The interval is 684.067 to 708.935 mAh, rounded to three decimals, containing the synthetic target near 708.50 mAh. The CSV uses exact ratios. Numeric decimal strings are also accepted. The entry point assumes the supplied record is a snapshot taken at the specified deadline and includes the scheduled order. It checks individual timing and charge consistency and basic interval feasibility. It does not authenticate instrument status or prove joint physical feasibility of a submitted file.

[396 simulated campaigns](packets.csv) use the measured anchor band, 33 reference settings, two uncertainty patterns and six clock configurations. All contain the simulated reference. Repeated settings and adversarial choices deliberately include cases where every packet remains pending. These exercise the implementation, independently of the analytic guarantee. A zero-message decision requires positive independent assurance that every channel could have reported. Lost messages, clock drift outside the tolerances or a failed current path require abandoning this inference.
