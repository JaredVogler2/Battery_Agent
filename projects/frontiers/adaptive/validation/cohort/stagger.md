# How far apart to start recovering

[Main comparison](README.md) · [Algorithm](stagger.py) · [Synthetic replay](campaign.py) · [Common-origin proof](bounds.md) · [Independent certificates](deadlines/)

An **origin** is the moment the first discharge reaches its specified cutoff and a specimen starts recovering. A **start** is the later onset of the probe discharge on that specimen. We assign recovery origins on the wall clock and choose individual probe ages. This requires a separate preparation for each trial, with access to nominally identical histories. We count no time for preparing the original discharge or reading results after the last command.

## Guaranteed schedule with censored feedback

Use the assumptions and notation of [Theorem 1](bounds.md), allowing timestamp error $\eta$ and lag in $[0,\tau]$. Require $D+2L\eta\le d$ where $d$ is the requested reference width less $2u$. We know $d\ge f$. In the last group collect the full results. In earlier groups, commit decisions using only the data available at the chosen deadline. Ignore every late result thereafter. Full archival updates could only improve the conclusion.

For a group choose $s\ge d-D$ and decision age $T+s/L+\tau$ in the group's own clock. If a trial starting nominally at $h$ is still pending, the stop has not occurred by $t=T+s/L$. With $x=L(T-h)$ and $j=L\delta$, the specimen must be above the smallest demand at this age, giving the closed necessary reference anchor

$$
 F(t)\ge r_-(t-h-\delta)-u .
$$

Thus the trimmed lower target is at least $(s+x-j)/A-s$, with strict inequality if the right side is active. A trial visible by the deadline gives the [ordinary pair criterion](../endpoint.md). A result may be visible even if its stop is later than $t$ because lag can be shorter. The decoder accepts a stamp compatible with arrival by the deadline. Use the last reported interval of a fresh specimen plus the prior band.

For a continuation that resolves $[v,y]$ if $y\le G(v)$, the required lead interval for the next batch uses $y=G(v)$ at each active $v$. It suffices to cover all such intervals with

$$
 X(v)=y-(1-B)v-j-(1-B)D,\qquad
 Y(v)=\max\big\{v-(1-A)y+j+(1-A)D,\ Av+j-(1-A)s\big\}.
$$

The first term in $Y$ and the upper bound $X$ guarantee success for a shared report because the unresolved pair would exceed $G(v)-v\ge d\ge D+2L\eta$. The second term rules out shared silence for that pair. To justify **closed** posterior updates, if a strictly losing pair survived, perturb its left endpoint slightly upward within the interval. Continuity preserves the strict loss, and the perturbation can avoid all finitely many equalities to a silence threshold. The perturbed left endpoint cannot obey the silence anchor at any hit, yet a hit exists. If that trial returned, the full-report argument already precludes the pair.

At gap $d$ the second term does not exceed the first since $s\ge d-D$. As the gap increases for fixed $v$, $X$ increases, the first lower bound decreases and the second stays put. Hence $Y\le X$ throughout by the floor check at $d$. Both lower candidates grow with $v$ at slopes at least $A$ where active. The new branch intersects the old one when $G(v)-v=D+s$. The [previous interval-cover proof](../review/theory.md) therefore supplies a sufficient design using the upper lead's backward minimum, the inverse of the lower lead and the same reach-map composition for the whole batch. This is implemented in [Stage.boundaries and choose](stagger.py) with exact rational knots. The last group uses only the first term of $Y$. Recompute the remaining ages using the updated band. A redundant group can be skipped mathematically. The decoder assigns one redundant assay in that case to reserve the empty return value for completion.

At $v\le b-d$ the largest $Y$ for all groups is at most $Ab-d+j+(1-A)D$. No nominal start needs a larger lead. Clip down to that value before committing, which still hits every interval covered by an even larger lead. Including start uncertainty, the maximum commitment lead is $M=Ab-d+2j+(1-A)D$. Thus an origin spacing of

$$
 \Delta=(M+s)/L+\tau
$$

ensures even the earliest commitment in the next group can use the decision. This is a sufficient bound. It need not be the optimum among controllers retaining late results or choosing different spacings depending on the outcome. The [spacing table](spacing.csv) enumerates ordered positive group sizes in increasing group count up to five, stopping at the first certified count. It uses 22 bisections in a common $s$ between $d-D$ and $b-a-D$ for each candidate. The top endpoint makes the censoring term redundant. It reports the smallest upper span found within that search. Ties at the minimum permitted slack use the first successful order. Use the rational calculation for scheduling.

## A necessary span for any controller

Suppose every origin lies between 0 and $S$. On the base transcript in the [path proof](pathcheck/), the last useful commitment for $v$ is no later than $S+T-(Y(v)+j)/L$, where now $Y(v)=Av-(1-A)(d-D)+j$ for the final gap. Even the oldest clock can have reported stops only through that wall age minus the chosen worst lag. Replace $\rho$ in the path test by $L(\tau-S)$. This argument works even for adaptive placement inside the allowed span. If $c\le v<b-d$, the relevant visible cutoff is before $T$ by the same strict prefix inequality. Negative effective lag is a conservative grant of earlier information.

Write $k,t,R_n,C,K_0$ as in [Theorem 1](bounds.md). Put $c_n=(b+tC-R_nd)/k$. If $c_n>a$, even an ideal observer needs

$$
 S\ge\max\{0,\tau+(c_n-K_0-d)/L\}.
$$

Otherwise report zero. In the table this bound uses the actual ±60 s uncertainty, even when the constructive plan spends an extra half second on rounding. This argument is a lower bound, with possible large gaps to achievable plans. An [independent timing proof](deadlines/) improves it for five tests.

## Numerical interpretation and replay

Use Zhang's [six graphical anchors](../variation/evidence.md) at their separate currents. In new trials assume the 680 mA rate within ±6.8 mA, actual starts within ±60 seconds of issued commands, charge error at most 10 mAh, independent end age error within 30 seconds, absolute lag up to 60 seconds and pointwise specimen difference at most 32 mAh. The target at 330 minutes has prior width 584.5794 mAh. The goal of 100 mAh leaves $d=36$ mAh, above $D+2L\eta=28.33$ mAh. A nominal command may be rounded to the nearest second by using a design allowance of ±60.5 s. Keep the unrounded center for the observation update and the issued integer for the actual event. Origin gaps are multiples of a minute. The model assumes an exact origin and a controller that can register the deadline. Additional origin error or latency requires reanalysis.

[Campaigns](campaigns.csv) gives seven schedules with the stated ±6.8 mA band. Four more use ±1 mA. For one-minute command ticks the planner widens ±60 s to ±90 s to cover the rounding, while physical uncertainty around the issued command stays at ±60 s. Each intermediate batch uses the same local decision age regardless of the number of returns. To replay the policy offline, call the following from this directory.

~~~python
from campaign import Campaign

c = Campaign((2,1,1,1), 95*60)
band = c.prior
first = c.next_starts(0,band)
print([seconds for _,seconds in first])
# Element i is None if still waiting. Otherwise enter (charge in Ah,
# reported end age in h) using exact decimal strings or Fractions.
band = c.advance(0,band,first,[None,None])
print(band.limits(c.model.pair.T))
print(c.next_starts(1,band))
~~~

The [replay table](replay.csv) retains every trial of the widest sampled case per schedule. Local times exclude the origin offset. The decision flag excludes late data. The decoder has no device interface. Its inputs require correct metadata, physical bounds and availability flags.

For each schedule run 66 synthetic cases, covering 11 equally spaced target values and three slopes $0,L/2,L$, each twice. Clip each line through its target to the least and greatest historical reference curves. Verify that all six old observations have feasible shifted specimens. For every future trial take a constant shift within ±32 mAh and clip to physical levels. Draw the hidden rate, errors and shift from their edges and a discrete interior using fixed seeds. Solve the first crossing by intersecting each affine piece with demand, preserving all minima and maxima since the residuals are strictly decreasing. Verify each solution by direct substitution, check every deadline before each commitment, and require target containment and final width. These are stress cases, with no estimate of real-cell success probability. The continuous guarantee comes from the interval argument, independent of the samples.
