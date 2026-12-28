# A lower and upper bound that meet for one class of five-test policies

[Results and implementation](README.md) · [Earlier schedule](../schedule.md) · [Unrestricted lower bound](../lower/proof.md) · [Decision before the last packet](../../pilot/horizon.md)

## Claim and units

For the interval certificates defined below, minimizing over all ordered partitions of five gives **263.7272152877… minutes** of origin span on a continuous clock. Requiring whole seconds for both command ages and origin gaps gives **15,907 seconds**. Both minima use 2 / 1 / 1 / 1. Measurements, inventory and physical error realizations are continuous in both problems.

Measure time in seconds and charge in units of $1/7200$ Ah, so the inventory slope bound is 1. As in the [specimen model](../../../variation/theory.md), trim the lower endpoint of the reference interval up and the upper endpoint down by $u$. The constants are

$$
\begin{aligned}
 (a,b,u,d,D)&=7200(3809773/8500000,\ .968788,\ .032,\ .036,\ .020),\\
 A&=1250/1683,\qquad B=1250/1717,\\
 K&=19800,\qquad j=\rho=60,\qquad \eta=30.
\end{aligned}
$$

Here $[a,b]$ is the initial trim and $d$ its required width. A nominal lead $x$ commands a probe discharge at age $K-x$ after the specimen's first cutoff. Its actual start is within $j$ of that age. The end offset $t$ from target age $K$, for true charge $q$, obeys

$$
 -x-j+Bq\le t\le -x+j+Aq .
$$

The simultaneous charge and end-time packet arrives at most $\rho$ after the end. Its charge error is at most $D/2$ and timestamp error at most $\eta$. The decoder and [packet proof](../schedule.md#information-in-a-received-packet) apply unchanged after rescaling, using $j=60$ exactly. For an outgoing upper endpoint $y$ and required lower limit $m\le y-d$, receipt guarantees the limit when

$$
 Y(m,y)=m+j-(1-A)(y-D)\ \le x\le\
 X(m,y)=y-j-(1-B)(m+D).
$$

If still pending at $s+\rho$, the true end exceeds $s$. The lower limit is then at least $(x+s-j)/A-s_+$ by the first-cutoff law and slope bound. So it suffices to impose

$$
 x\ge S(m,s)=Am+j-s+A s_+,\qquad s_+=\max(0,s).
$$

This holds for either sign of $s$. At the final group take $s=d-D$. Then $S(y-d,s)=Y(y-d,y)$ and a decision is possible at offset 175.2 s, potentially before every return.

## What is being minimized

Fix an ordered composition $k_0,\ldots,k_{n-1}$ of 5, with one common recovery origin per group, in increasing order. Consecutive gaps $P_i$ are fixed. Each group commits its leads jointly. Only the initial upper endpoint $U=b$ is used for group 0. For later groups prescribe leads for every $U\in(a+d,b]$. Write $Q_i(U)$ for the largest lead in group $i$. It is nondecreasing, so lower upper endpoints permit later commitments.

A certificate consists of the leads and nondecreasing incoming lower requirements $M_i(U)\in[a,U-d]$, with $M_0(b)=a$ and terminal $M_n(y)=y-d$. No continuity, differentiability, linearity or prescribed number of steps is required. At group $i$, define

$$
 s_i(y)=P_i-Q_{i+1}(y)-j-\rho
$$

for $i<n-1$. At the final group use the constant above. For every $a+d<y\le U$ with $m=M_{i+1}(y)>M_i(U)$, require at least one of the group's leads to satisfy

$$
 \max(Y(m,y),S(m,s_i(y)))\le x\le X(m,y). \tag{1}
$$

Also require the **largest** lead to serve $y=U$ by (1) whenever $M_{i+1}(U)>a$, even if the incoming lower limit already suffices. This last convention is a restriction.

To execute, use the deadline $s_i(U)+\rho$ on the current target clock, incorporate packets visible through it and update every pending channel. If the upper endpoint decreases and more information is needed, repeat with the new endpoint. Each decrease needs a new packet, so the loop terminates. At closure either the target width already holds, the inherited lower limit suffices, or (1) gives the next required lower limit from a packet or a pending channel. A deadline extension cannot delay the next command past the earliest allowed start because the maximum next lead is nondecreasing. Discard any packets from earlier groups once closed. [Implementation](observe.py)

This is an optimization over sufficient certificates. A policy may exploit joint packet constraints, use a more informative silence rule, retain earlier packets, skip actions, schedule asynchronous origins or use the incoming lower endpoint to change a lead. The converse arguments below do not constrain all such policies.

## First remove the timing constraints

Relax (1) by dropping $S$ and allowing real leads. For an affine child requirement $L$, put

$$
 R(y)=X(L(y),y),\qquad H(y)=Y(L(y),y),\qquad W=R^{-1}\circ H.
$$

Set $L_n(y)=y-d$. For $i=n-1,\ldots,0$ define

$$
 L_i=L_{i+1}\circ W^{k_i}
$$

using $L=L_{i+1}$ for that step. Exponentiation means composition. On $[a+d,b]$ all child slopes are at least 1, $R,H$ increase, $W'>1$, $H\le R$, and $L(y)\le y-d$. These rational affine checks run for every partition in [continuous.py](continuous.py). Only the active part above $a$ matters.

**Lower requirement.** Necessarily $M_i(U)\ge\max(a,L_i(U))$. To prove it, assume the child bound already holds and relax the child requirements to $L$. Raising the child requirement can only shrink each interval in (1). To cover downwards from $U$ with one lead it must be at least $H(U)$, so cannot cover any point strictly below $W(U)$. For coverage of an open prefix just below $W(U)$ one of the finitely many remaining leads must be at least $H(W(U))$ by continuity. Repeat. If the incoming value were below $L(W^{k_i}(U))$, a required open band would remain uncovered. Whenever this argument is needed all these pullbacks exceed $a+d$, since $L(y)\le y-d$ and the active requirement exceeds $a$. This proves the bound by induction, including discontinuous $M_i$.

Eleven of the 16 compositions have $L_0(b)>a$. Even the relaxation excludes them. For the others the first group's largest lead has an **upper** bound. With $L=L_1$ define

$$
 q_0^*=R\!\left(W^{-(k_0-1)}(L^{-1}(a))\right).
$$

A larger lead misses a prefix too long for the remaining $k_0-1$ leads by the preceding argument. This bound allows the top lead to exceed $H(b)$, which can shorten a gap.

For $i\ge1$ put $m_i^*=L_i(b)$ and $q_i^*=H(b)$ with $L=L_{i+1}$. Write $p_i=Q_i(b)-q_i^*$ and $z_i=M_i(b)-m_i^*$. The top rule gives $0\le p_i\le R(b)-q_i^*$. Moreover

$$
 M_i(b)\ \ge\ L\!\left(W^{k_i-1}(R^{-1}(Q_i(b)))\right).
$$

Indeed the largest lead misses the prefix below $R^{-1}(Q_i(b))$. Apply the same coverage argument to the remaining leads. At $q_i^*$ the right side is $m_i^*>a$, and its slope in $Q_i(b)$ is at least one by the slope checks and $0<R'\le1$. Hence $z_i\ge p_i$.

## Timing prices and attainment

Let $\theta(t)=t$ for $t<0$ and $t/(1-A)$ otherwise. At $b$, the silence part of (1) implies

$$
 P_i\ge Q_{i+1}(b)+j+\rho+\theta(A M_{i+1}(b)+j-Q_i(b)).
$$

Evaluate the right side at the starred quantities to get $g_i$. In the four-group cases all starred arguments of $\theta$ are positive. Its supporting line there and $Q_0(b)\le q_0^*$ show

$$
 \sum_i(P_i-g_i)\ \ge\
 \sum_{i=1}^{n-1}p_i+
 \frac{A\sum_{i=1}^{n-1} z_i-\sum_{i=1}^{n-2}p_i}{1-A}\ \ge\ 0 .
$$

In the five-group case the first starred argument is negative. Its increment through $\theta$ is nonnegative. Drop that increment and use $z_i\ge p_i$ on the rest. The sum is bounded below by $\sum_i g_i-A(R_1(b)-q_1^*)/(1-A)$, where $R_1$ uses $L_2$. This looser bound already exceeds the time of the whole-second construction.

| Ordered group sizes | Lower bound, min (rounded) |
|---|---:|
| 2 / 1 / 1 / 1 | 263.72721529 |
| 1 / 2 / 1 / 1 | 267.63281899 |
| 1 / 1 / 2 / 1 | 267.42833389 |
| 1 / 1 / 1 / 2 | 267.39331702 |
| 1 / 1 / 1 / 1 / 1 | 290.72809265 |

For 2 / 1 / 1 / 1 set $P_i=g_i$, take $M_i=\max(a,L_i)$ for $i\ge1$, and use lead $H(U)$ for each singleton with its own untruncated $L$. The first pair is $q_0^*$ and $R(L_1^{-1}(a))$ with $L=L_1$. On singletons, $S(L(y),s_i(y))\le H(y)\le R(y)$ throughout the active domain, by checking the affine inequalities at the endpoints and positive horizons. At the last group the first inequality is equality. The greedy coverage argument now works in the forward direction. For the first pair use the larger lead down to $R^{-1}(q_0^*)$ and the smaller from there down to $L_1^{-1}(a)$. The most demanding left edges occur at the upper ends of those two ranges, and the right edges at their lower ends. Both pass by exact arithmetic in `optimum()`. This proves attainment on the continuous clock.

## Whole seconds with continuous observations

Only 2 / 1 / 1 / 1 can improve on 15,907 s. [steps.py](steps.py) builds the following **free-feedback lower bounds** without a grid approximation of either inventory or observations.

* At the last singleton the least possible top lead is $p=\lceil Y(U-d,U)\rceil$. Partition by this integer. On each resulting interval $(l,h]$, put $w=(p+j+(1-B)(D-d))/B$. The top is covered and $w\le l$. Every lead at least $p$ misses all terminal points below $w$, so the incoming requirement is at least $\max(a,w-d)$. The exact bound and lead are constant on the whole interval.
* Work backwards one singleton at a time. On a child interval $(l,h]$ with lower bound $m>a$, every nondecreasing top lead on that interval must reach at least $\lceil Y(m,l)\rceil$. The bound holds arbitrarily close to the excluded left endpoint by a right limit. The lead through $U$ must therefore dominate the prefix maximum of those integers. If no child bound is active we choose 1,800 s as an innocuous lead in the construction. Every active lower bound on a lead exceeds that value. No lower bound on an inactive lead is used.
* For that prefix maximum $q$, every earlier or current active interval with $q>\lfloor X(m,l)\rfloor$ has an uncovered portion at its left edge. Even the current interval has a nonempty such portion through $U$ because $U>l$. Thus the incoming requirement is at least the maximum $m$ over all such intervals, or $a$ if there are none. Larger actual child requirements or a larger lead cannot remove this obstruction. This constructs new step lower bounds on the very same intervals.
* The first pair, fixed at $b$, must hit every integer interval $[\lceil Y(m,l)\rceil,\lfloor X(m,l)\rfloor]$ for the stage-1 bounds above $a$. Finitely many leads and a limit from the right suffice to prove necessity. The smaller lead is at most the smallest right endpoint, 3,618. Among intervals with left endpoint above that value the least right endpoint is 4,599. Hence $Q_0(b)\le4599$.

At $b$ let $q_1,q_2$ range independently from their free-feedback minima through the floor of $X(m,b)$ using the corresponding child lower bound at $b$. For each candidate recompute the minimum required incoming level by the uncovered-prefix test using the candidate itself. It gives $m_1(q_1)$ and $m_2(q_2)$. We may use the free-feedback minima for $q_3$ and $m_3$ since increasing either only tightens the last gap. Substitute these values and 4,599 into the three silence prices at $b$, rounding each gap up individually. Relaxing the joint constraints this way leaves **19,656** pairs. Their minimum total is **15,907**, attained in the bound by exactly one pair, $(4859,4977)$, with $q_3=5019$. [Minimum by second lead](limits.csv) · [All partitions](groups.csv)

To attain it, compute the same program with each active left endpoint increased to

$$
 \left\lceil\max(Y(m,l),S(m,P_i-p-j-\rho))\right\rceil
$$

where $p$ is the child lead on that interval. All left limits now cover the entire step since $Y$ decreases there, $S$ is constant and $X$ increases. The last stage has already accounted for its increasing $Y(y-d,y)$. With gaps $(5241,5371,5295)$ the result equals the free-feedback tables exactly. The two first leads hit every active interval. The selected top covers its current step. All previous child steps in a singleton are either covered or inherited. Each calculation is rational, including step edges. [Tests](test_clock.py) independently walk the required prefixes, verify boundaries and show that shortening any one gap by a second fails at $b$ with the same leads.

The prices, real-valued optimum and table of commands belong to this fixed input model. One cannot infer a universal cost of rounding or a necessary experimental duration from their difference.
