# When more specimens cannot resolve the answer

F20 · [Independent solver review](checks.md) · [Parent design](../design.md) · [Measured controls](../rates/)

If the actual delivery rate stays hidden, a faster recovery at one rate and a slower recovery at another can produce **the same reported charge at every possible start**. Measuring the rate independently can therefore be more valuable than adding more specimens. The result below concerns an observation model. It establishes no physical switching mechanism or safe operating time.

## A sharp limit for repeated tests

Take the common-curve model in the [F20 plan](../plan.md). Each fresh specimen follows the same initially unspent, nondecreasing inventory $F(t)$ in $[0,Q]$, with recovery speed at most $L$. Its initial value is free. Each report gives the charge at first meeting with constant demand. Only the report and nominal start are observed. The actual rate lies in $[s,f]$ with $L<s\le f$. Actual starts differ from the nominal start by at most $\delta$ and charge error is bounded by $e$. All combinations are allowed. Use the **same** instrument limits on every trial, with no previous observations or independent endpoint clock.

With $T\ge 2\delta+Q/s$, define $A=L/s$, $B=L/f$, $H=A-B$ and $D=2e$. Over all adaptive choices of nominal starts, the smallest possible worst-case interval width for $F(T)$ approaches

$$
W_\infty=\min\left(Q,\max\left(D,\frac{HQ+2L\delta+(1-B)D}{1+H}\right)\right).
$$

For the parent example $Q=100$, $T=1.35$ h, $L=65$ points/h and $[s,f]=[147,153]$ points/h, the floor is **1.70447 points** even with perfect timing and charge integration. With one minute of start uncertainty and 0.25 point of charge error it is **4.11689 points**. The example settings are illustrative. An independent measurement of actual current or duration, a known initial value, a different meter, or a narrower error model changes this problem.

The [general adaptive design](../sequence.md) reaches those limits in **four and three specimens**, respectively, in this example. The [Bellman checks](checks.md#3-adaptive-decisions-and-end-times) test individual steps of that recursion with and without an independent end timestamp. The following simpler argument establishes the limit without the recursion.

### Lower bound for every possible schedule

Write $[x]$ for clipping to $[0,Q]$. Constant curves separated by $\min(Q,D)$ can always share reports. For the other term consider two possible inventories

$$
F_+(t)=[Q+L(t-T)],\qquad
F_-(t)=\left[\frac{Q+L(t-T-2\delta)-(1-B)D}{1+H}\right].
$$

Both meet the shape and speed bounds. For *any* nominal start $h\ge\delta$, use actual start $h-\delta$ and rate $f$ for the higher curve, and $h+\delta$ and rate $s$ for the lower one. Put $v=(Q+L(h-T-\delta))/(1-B)$. Substitution in the stop equations gives charges $[v]$ and $[v-D]$, since $1+H-A=1-B$. Clipping preserves the fixed point and the rate condition makes it unique. Their midpoint is a valid report for both worlds. These same two curves survive all future choices of start, including choices based on earlier reports. The gap at $T$ gives the quoted bound.

See [two indistinguishable histories](twins.csv) for the parent’s one-step policy. Its possible widths after six tests still exceed 1.70447 and 4.11688 points on these transcripts. Following just the lower endpoint through successive ties in [the earlier scenarios](../worst.csv) can greatly understate worst-case uncertainty with a hidden rate.

### Upper bound using one bit per measurement

Write $W=W_\infty$. If $W=Q$ the bound is immediate. For a current interval $[a,b]$ of width at least $W$, put $u=(a+b-W)/2$. Consider the nominal start $h=T-\delta-u/s$. The target condition ensures $h\ge\delta$.

* If the report exceeds $u+e$, the actual charge exceeds $u$. Demand reached $u$ by $T$, so $F(T)>u$.
* Otherwise the actual charge is at most $u+D$. Its earliest stop at any charge $q$ is bounded below by $h-\delta+q/f$. The upper bound $q+L(T-h+\delta-q/f)_+$ increases with $q$. Thus $F(T)\le u+\max(D,Hu+2L\delta+(1-B)D)\le u+W$, since $u\le Q-W$.

Keeping $[u,b]$ or $[a,u+W]$ leaves width $(b-a+W)/2$. After $n$ observations the guaranteed width is at most $W+(Q-W)/2^n$. This proves sharpness in the limit. It gives a conservative finite-sample guarantee. [Proof implementation](floor.py) · [Bounds](floor.csv)

## Two measurements already change the optimal design

For those same settings, minimizing first-test uncertainty alone picks the wrong first start for a two-test objective. At the first optimum, reports $e$ and $Q-e$ tie in remaining width. The envelopes of subsequent uncertainty are different.

| Start and charge errors | Next width after the lower tie | Next width after the upper tie | Exact two-step optimum |
|---|---:|---:|---:|
| None | 4.88801 | 5.56334 | **5.23243** |
| 1 min, 0.25 point | 6.55672 | 7.22020 | **6.89510** |

The larger tie value is the sharp worst width if the first start is fixed at the one-step optimum and the second is chosen optimally. Planning both choices moves the first nominal specimen age earlier by 1.44 and 1.41 minutes respectively. This reduces the guaranteed two-measurement width by **5.95% and 4.50%**. All times are ages on separate specimens, so a later decision may use a smaller specimen age. There is no wall-clock cost in this objective.

[Exact rational results](horizon.csv) give a first start $h_1$ and two endpoint values $u_2,v_2$ for the next start. For the first report $z$, clip $\alpha=(z-e)/(Q-2e)$ to $[0,1]$ and take the affine rule $h_2=(1-\alpha)u_2+\alpha v_2$. To obtain the candidate $h_1$ in the two-stage case, balance the two next widths at the low and high branches, giving

$$
L(T-h_1)=\frac{AQ-B(1-A)Q+(B-A)(D+L\delta)}{A+B}.
$$

This formula is only used to propose the candidate for the two examples. The following optimization checks, independent of that derivation, certify its value in each.

**Lower certificate.** When $z=e$, one sufficient first-test constraint is $F(h_1-\delta+D/f)\le D$. The earliest fast test then stops at or below $D$. When $z=Q-e$, a sufficient constraint is $F(h_1+\delta+(Q-D)/s)\ge Q-D$. For each of these priors the [grid projection](grid.py) proves that *every* next start admits two different curves, sharing both reports, separated by at least the listed branch width. If the first start moves earlier, the low branch stays feasible by monotonicity. If it moves later, the high branch stays feasible. Equal branch widths thus give a lower bound for every two-stage policy.

**Upper certificate.** [horizon.py](horizon.py) maximizes the gap between two possible target values sharing both reports under the affine rule. Each trial is allowed its own curve matching the given target value within each world. This relaxation can only increase the worst gap. For reports outside $[e,Q-e]$ the clipped report remains compatible and gives the same second start. Projection checks the entire continuous report range and all 16 ways the four stops can fall before or after $T$. The upper bound matches the lower one exactly. The same checks with the first start held at the greedy value certify the larger tie entries above.

These are conditional mathematical results. The [source and reproduction notes](checks.md) describe exact arithmetic, synthetic fixtures and the independent checks. A prior-art review of noisy root finding, optimal recovery and adaptive experimental design remains necessary before claiming novelty.
