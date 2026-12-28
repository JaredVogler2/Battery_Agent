# The most that voltage can tell us before a deadline

[Evidence](README.md) · [Solver](prefix.py) · [Error bounds](radii.csv) · [Warning limits](boundary.csv) · [First failing noise](critical.csv) · [Transfer](external.md)

## 1. What information is available?

Take finitely many known functions $v_i$ and durations $D_i$. One index is selected and hidden. Its voltage is observable from a **given** start marker. The observer does not know its cycle number, temperature, current, raw sampling times, previous history or remaining row count. It must give one point estimate of $D_i$ by $D_i-H$. It may decide earlier, even between measurements. Require $0\le H\le\min_i D_i$.

At each available time the reading is $v_i(t)+c+\epsilon(t)$ with $|c|\le b$ and $|\epsilon(t)|\le e$. The offset is fixed during that discharge. The other errors may vary arbitrarily. All combinations within the bounds are permitted. No probabilistic independence is needed. Processing and communication cost nothing here. Errors are absolute seconds of elapsed duration.

The observer gets either the entire history of a polygonal voltage function or successive readings on one common clock. For two indices use the prefix ending at $t_{ij}=\min(D_i,D_j)-H$, **including** a reading at that deadline. Compute the minimum $l$ and maximum $u$ of $v_i-v_j$ on that prefix.

## 2. Exact minimax error

Write $i\sim j$ if

$$
u-l\le4e,\qquad \max(u,-l)\le 2(e+b).
$$

These inequalities characterize the existence of one history compatible with both indices. The difference of their offsets with the appropriate sign must lie in

$$
[-2b,2b]\cap [u-2e,l+2e].
$$

For any $c_*$ in this intersection, take the midpoint voltage history. Use offsets $-c_*/2$ and $+c_*/2$ in the two worlds. The remaining errors fit. The least pointwise error allowing confusion at a fixed offset budget is

$$
e_{ij}=\max\{(u-l)/4,\;\max(u,-l)/2-b\}.
$$

**Theorem.** The smallest achievable worst absolute error for this library is

$$
R(H,e,b)=\frac12\max_{i\sim j}|D_i-D_j|,
$$

including identical indices. The result allows arbitrary history-dependent stopping and estimation. A randomized rule required to succeed for every seed cannot improve it.

**Necessity.** In the world with the earlier cutoff the rule must already have announced a prediction by the end of the shared prefix. On the other trajectory the very same information was supplied. The same prediction misses one of the two by at least half their separation. The midpoint construction can be continued separately after that point.

**Attainment.** Keep every index whose allowable interval of constant offset remains nonempty. Intersect its initial $[-b,b]$ with $[y(t)-v_i(t)-e,y(t)-v_i(t)+e]$ at each observation. At the distinct candidate deadlines in increasing order, process all readings through that deadline. If no remaining index has that deadline, continue. Otherwise announce the midpoint of the remaining smallest and largest durations. The true index survives and the rule cannot wait past its deadline. The two extreme remaining indices share this observed history through their earlier deadline. Their half spread is bounded by $R$. This uses only finitely many decisions even in the continuous case. It needs no first instant of strict rejection.

The [streaming decoder](prefix.py) covers the two discrete clocks. It fails on a missing required reading or empty library. A nonempty library shows compatibility with the observations. Its coverage of future cells is a separate issue.

### Early warning and equality

At fixed $e,b$ and desired error $a$, every pair more than $2a$ apart must be distinguished at its earlier deadline. In continuous time check both curves' knots and the deadline. The difference is affine between consecutive knots. Suppose observed extrema through the preceding knot are $l,u$. Adding another difference preserves overlap exactly while it remains inside

$$
[\max\{u-4e,-2(e+b)\},\ \min\{l+4e,2(e+b)\}].
$$

When the next segment first crosses this interval, interpolate the exact boundary time $s$. At $s$ the curves still overlap. Separation requires the deadline **strictly after** $s$. On a grid, when $s$ denotes the first strictly separating sample, equality is enough. A strict separation already at zero is available immediately on either clock.

The warning limit is the smallest of $\min D_i$ and $\min(D_i,D_j)-s$ over the required pairs, retaining all binding strict conditions. If a required pair never separates there is no valid warning. The [table](boundary.csv) records exact fractions and the attainment flag. Never round an unattained warning upward. At independent ±5 mV a 60 s error target needs warning strictly below about 1,073.81642 s in the continuous interpolation, or at most 1,046.802 s on the two discrete clocks. At ±2 mV the corresponding limits are 11,004.0504 s (strict) and 10,994.0688 s (attained). Changes at a single flat plateau can move the first distinguishing observation by hours.

## 3. What if the true trace is only near a library entry?

Suppose each candidate $i$ stands for a rectangular family. Its duration may differ by up to $\Delta$ s and its voltage by up to $\delta$ mV at every time on the needed prefix. All combinations are allowed with no coupling of time and voltage errors. Assume $\Delta\le H$ and $H+\Delta\le \min D_i$. The first condition ensures nominal voltage support even for the latest possible deadline. Then the exact minimax radius becomes

$$
\Delta+R(H+\Delta,e+\delta,b).
$$

For sufficiency, apply the nominal policy at the earlier deadlines with the enlarged pointwise radius. For necessity, choose the two nominal indices realizing $R$. Shift the shorter duration earlier by $\Delta$ and the longer later by $\Delta$. Their common observation still exists, since any pointwise error inside the enlarged radius can be decomposed into model and measurement terms. Equal indices and opposite duration errors give the same lower bound when $R=0$. This proof uses independent duration variation and does not enforce an electrochemical terminal equation.

At $H=5,460$ s, ±2 mV and no offset on the index clock the 10/11 pair already forces **51.3414 s**. That leaves at most **8.6586 s** of independent duration mismatch for a one-minute guarantee even without voltage mismatch. The three-reading construction below still attains that margin, since all its queries are much earlier than the deadlines. With independent voltage mismatch of at least **0.4 mV**, cycles 2 and 4 are already confusable on this clock. These are requirements of this model. [Actual later discharges](external.md) break them.

## 4. Four fixed slots versus three adaptive samples

Fix ±2 mV pointwise, no offset, 91 minutes warning and a one-minute tolerance on [20 recorded windows](windows.csv). On either 30 s clock the following four pairs require readings in disjoint sets. A pair must be separated by **more** than 4 mV at a sampled instant by its earlier deadline. Otherwise midpoint readings fool every fixed choice. All four duration gaps exceed two minutes.

| Cycles | Half duration gap, s | Eligible slots, s inclusive |
|---|---:|---:|
| 3, 5 | 71.0676 | 0 only |
| 15, 18 | 60.1416 | 3,780–4,530 |
| 2, 4 | 115.9884 | 4,560–4,680 |
| 5, 11 | 83.9502 | 4,710–10,350 |

The [direct check](geometry.py) also shows the corresponding real-time intervals. The [minimum hitting set](sparse.py) of all 153 obligations admits fixed slots 0, 4,320, 4,560 and 4,710 s. All four precede even the earliest deadline. This proves four are necessary and sufficient on either discrete clock.

**Three are enough when we can choose the last one.** Use 0, 4,470 and either 4,650 or 4,800 s. The early branch applies for a second voltage at or above 2,055 mV. The [policy](selector.py) returns the midpoint of all compatible durations. Exhaust both branches for every pair using the intersection of their allowed readings at each instant. On the second reading the intersection must also meet the branch condition. At ±2 mV the largest feasible half gap is 51.3414 s. The 10/11 pair attains this even with every voltage reading available. A decision by 4,800 s gives at least 10,295.7216 s warning here.

**Two cannot work even with freely chosen instants in the polygonal model.** The first query must occur before 14.66913 s (rounded). After that the 3/5 pair is indistinguishable for the entire available time. For every possible first instant in the necessary interval the four curves 2, 4, 15 and 18 have range less than 4 mV. Indeed each is affine there and the ranges at the endpoints are 3.100 and 2.9661 mV or less. The range is convex, so a common first response keeps all four alive. One remaining query would have to distinguish both 2/4 and 15/18. Their separation regions are disjoint. On the index clock the same proof uses just the start reading.

### The discrete recursion

A state consists of the remaining identities $S$, the earliest available slot and the remaining reading count. A set with duration diameter at most twice the tolerance needs no further observation. Otherwise the next slot must be no later than the first remaining deadline. At a proposed slot sort the voltage centers. Every possible observation retains a subset of some consecutive group with spread at most $2e$. Each maximal such group really can remain, by intersecting its intervals. Thus it is necessary and sufficient that every maximal group can finish at strictly later slots with one fewer reading. Shrinking a group can only help. Dropping a noninformative choice is safe because on one path the whole state would still need to succeed with fewer readings at a later time. The program memoizes the latest feasible next slot and uses bitsets for the last reading. For a fixed design, hit every pair's separating slots, removing redundant constraints and dominated choices. These are standard enumeration principles. [Computed schedules](budgets.csv) include a common deadline and a missed-start challenge. Constant bias can couple successive outcomes. The discrete budget recursion here is restricted to independent pointwise error.

### An exception for an ideal clock, and a sharp noise budget

With freely chosen instants the two late regions for 2/4 and 5/11 overlap for only **1.004526 s** at ±2 mV. That is enough for three fixed queries in this interpolation. Specifically, the first two disjoint obligations still need one sample each, leaving just one for the late pair of obligations. In the small overlap $(4,684.302,\ 4,685.306526\ldots)$ s, the absolute 2/4 difference falls linearly while the 5/11 difference rises linearly. To maximize the weaker separation choose their intersection at about **4,684.590004 s**. The other two queries at 0 and 4,310 s cover every remaining obligation at the resulting margin. At any larger noise radius than 2 mV all eligible sets can only shrink. The [exact threshold](fixed.csv) for failure of **any three fixed instants** is therefore **2.0201465667 mV**, rounded. Equality at the exact fraction already fails.

In contrast the maximum available 2/4 separation occurs at 4,650.0372 s. Put that time on the early branch and keep all other choices. Checking all pairs and both branches gives the first failure at **2.4017020257 mV**, matching the entire continuous history. The two discrete clocks have their own sharp values, **2.4014526423 mV** on the interpolated grid and **2.4000000000 mV** by index. These decimals describe the interpolation exactly to the shown precision. None is an assertion of submillivolt data accuracy or an instruction to program a timer that precisely.

## 5. Timing uncertainty, measurement support and implementation

Allow each query to occur at an independently unknown time within ±$j$ s, with the first restricted to $[0,j]$. The origin remains known. For a polygonal curve the attainable values over each allowed interval are exactly the interval between its extrema at endpoints and internal knots. Expand each by ±$e$. For a pair of candidates, let $L$ be the larger unexpanded lower endpoint and $U$ the smaller upper endpoint at one reading. The pair can share it iff $2e\ge L-U$. The second reading must also satisfy $U+e\ge2055$ for the early branch or $L-e<2055$ for the late branch in mV. These tests are exact because choices at distinct readings are uncoupled.

For the unmodified three-query rule and $e=2$ mV the first failure occurs at **$j=0.860784375$ s**. The falling initial segment of cycle 3 reaches the cycle 6 start plus 4 mV after $30.0492(2435.7-2430.6-4)/(2435.7-2397.3)$ s. At that delay the late branch can confuse these cycles and no other pair more than 120 s apart can yet share all readings. For smaller delays this pair remains separated by its first sample. [Jitter checks](jitter_stress.csv) also hold the first query exact. The initial slope is a chord over a sparse record, and a real voltage step can be much faster. Clock offset, a noisy start detector, uncertainty in the two cutoff labels, waveform-dependent errors and instrument delay need their own bounds.

These 20 curves are the only candidates in the finite results. Changing the library changes the required readings. In particular, [a real attempt to predict later discharges](external.md) failed even without adding any simulated perturbation.
