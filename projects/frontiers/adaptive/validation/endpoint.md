# How much is an independent end timestamp worth?

F20 · [Update and bounds](endpoint.py) · [Numerical examples](timing.csv) · [Sequential design](sequence.md)

Recording when discharge finishes gives information about both the charge delivered and the recovery time. In the 81-minute example an independent **end age within ±60 seconds** suffices for the same worst-case diameter as an exact end age. This uses a separate ±60 second uncertainty on the start. The two clock errors may vary independently within their budgets. A duration calculated from the same command and charge counter does not provide independent information.

## Conditioning on a timestamp

Use [the common inventory model](design.md), $L<r_-\le r_+$, start $h\pm\delta$, reported charge $z\pm e$ and reported end age $t_e\pm\eta$. Write $s_-=t_e-\eta$, $s_+=t_e+\eta$. Intersect the physically possible charges with the timing window

$$
 l=\max(0,z-e,r_-(s_--h-\delta)),\qquad
 u=\min(Q,z+e,r_+(s_+-h+\delta)).
$$

If $l>u$, reject. For a charge $q$ in this interval, feasible actual end ages fill $[v(q),w(q)]$ where

$$
 v(q)=\max(s_-,h-\delta+q/r_+),\qquad
 w(q)=\min(s_+,h+\delta+q/r_-).
$$

Necessary and sufficient additional conditions are $F(w(l))\ge l$ and $F(v(u))\le u$. Indeed $F(v(q))-q$ and $F(w(q))-q$ are strictly decreasing and ordered. The endpoint tests give at least one $q$ for which zero is between the two, so continuity supplies the matching end. Every point of the time window is reachable by some constant rate and actual start, and the fast demand guarantees first stop. This update works without the extra error restrictions below.

## When two target values can share both reports

Keep the notation $A,B,H,j,D,x,U_x$ of [the sequential result](sequence.md). Assume from here on that $e\le r_+\delta$, so timing on its own need not reveal a discrepancy of $2e$ in charge. For $v\le y$ in the old target interval write $\Delta=y-v$. Define

$$
 C=D+2L\eta,\qquad
 R_x(v,y)=\max\{D,\ x+j+(1-B)D-Bv,\ Ay-x+j+(1-A)D\}.
$$

**Common-report criterion.** The pair is possible exactly when $y\le U_x(v)$ and either $\Delta\le C$ or $\Delta\le R_x(v,y)$.

**Necessity.** Forget the timestamp to obtain $y\le U_x(v)$. Denote true charges and end ages by $q_1,q_2$ and $t_1,t_2$ in the low and high worlds. Their discrepancies cannot exceed $D$ and $2\eta$. If $t_1\le T$, then $q_1\le v$, so $y\le k(v+D)$. If $t_2\ge T$, then $q_2\ge y$ and $v\ge g(y-D)$. Either case gives the $R_x$ condition. Otherwise $t_1>T>t_2$ and the slope bound gives $y-v\le q_2-q_1+L(t_1-t_2)\le C$.

**Sufficiency.** Construct two curves, then clip each pointwise between the least and greatest curves in the old prior

$$
 F_1(t)=\min(y,v+L(t-T)_+),\quad F_2(t)=\max(v,y-L(T-t)_+).
$$

They agree outside $[T-\Delta/L,T+\Delta/L]$. Clipping preserves both target values and leaves the curves unchanged on this interval in the nonnegative time domain. This follows from the existence of old-prior curves reaching $v$ and $y$ at $T$ and the slope limit.

- If $\Delta\le D$ or $y\le k(v+D)$, use the earliest, fastest possible stop of the high world. At that time the two curves differ by at most $D$. For the second condition with $\Delta>D$, evaluate at $h-\delta+(v+D)/r_+\le T-(\Delta-D)/L$. The high world has stopped by that age. Shift the low world's start later by the actual charge difference divided by $r_+$, within the allowed $2\delta$ span. Both then stop at the same instant.
- If $v\ge g(y-D)$ and $\Delta>D$, use the latest, slowest possible stop of the low world. It is at or after $T+(\Delta-D)/L$, by evaluating the curve at the latest delivery of $y-D$. The charge difference is again at most $D$. This end is no earlier than the high world's earliest feasible time for its charge since $D/r_+\le2\delta$. It is no later than that world's latest time. Pick a permitted start and rate giving the common end.
- Otherwise suppose $\Delta\le C$ and $y\le U_x(v)$. Put $q_2=k^{-1}(y)$ and $q_1=q_2-D$. The failures of the previous two conditions and the $U_x$ inequality give $v<q_1\le g^{-1}(v)<y-D$ and $q_2<y$. The high world stops at $t_2=h-\delta+q_2/r_+=T-(y-q_2)/L$. The low world can stop at $t_1=T+(q_1-v)/L$. The time $t_1$ exceeds the earliest delivery time of $q_1$ and the inequality $g(q_1)\le v$ puts it within the latest. The times are separated by $(\Delta-D)/L\le2\eta$. Both meters can report the respective midpoints.

The two constructions with equal true ends also work without any end report. In particular the $R_x$ condition alone is sufficient. The argument allows prior information away from the target.

## Planning several tests

With exact end timestamps $C=D$. The criterion reduces to

$$
 y\le\max\{k(v+D),g^{-1}(v)+D\}.
$$

The right side is increasing and convex. Thus the [same sequential proof](sequence.md) applies, now keeping $X$ and $Y_1$ only. The irreducible limit becomes

$$
 f_0(b)=\max\{D,(Hb+2j+(2-A-B)D)/(2-B)\}.
$$

In the pruning domain use $d\ge f_0(z+d)$ in place of $d\ge f(z+d)$. With one trial the optimal decision is $x=(Ab+Ba-HD)/2$, obtained by balancing the early and late ambiguities. With a fixed budget the best first start can be different.

Call the exact-end and no-end optimum widths $V_0$ and $V_{\rm blind}$ **at the same budget**. Let $w=b-a$. For a stamp of error at most $\eta$, the true optimum $V_\eta$ satisfies

$$
 \max\{V_0,\min(w,f(b),C)\}
 \ \le\ V_\eta\ \le\
 \min\{V_{\rm blind},\max(V_0,C)\}.
$$

For the lower bound give the analyst a perfect end clock, or retain the pair ending at $b$ of width $\min(w,f(b),C)$ through every trial. For the upper bound either discard the stamps, or choose as for a perfect end clock and update the prior with the **actual** error budget. Any posterior wider than $C$ has endpoints that could also share a perfect end report. An exact-end posterior can therefore contain this whole interval. Its remaining optimal cost is at least as large by monotonicity under inclusion. Repeating this argument gives the guarantee. A separate sufficient condition closes large-error cases. In the third pair construction the end difference is bounded above by $2\delta+(q_2-D)/r_- - q_2/r_+$, and $q_2\le b$. The other two constructions need no end difference. Therefore if

$$
 2\eta\ge 2\delta+b(1/r_- - 1/r_+)-D/r_-,
$$

every possible endpoint pair without an end report can still share one. This holds in later trials because the upper target bound can only decrease. Induction by interval inclusion gives $V_\eta=V_{\rm blind}$ at every budget. The sufficient thresholds are 48.02 seconds for perfect starts and charge, and 101.90 seconds for the bounded-error example. This condition closes three otherwise unresolved rows in the [timing table](timing.csv). All 108 listed finite-budget intervals have equal lower and upper limits. Other settings can give a bracket.

As the budget increases both general limits converge to

$$
 \min(w,f(b),\max(f_0(b),D+2L\eta)).
$$

For $H>0$ both extreme policies reach their respective limits in finitely many steps, so the time-limited optimum also reaches the displayed value.

## Consequence for the instrument

At $L=65$ points/h, $r=147$–$153$ points/h, $Q=b=100$, $a=0$, $\delta=1/60$ h and $e=0.25$ point, the perfect-end floor is **2.83601 points**, attained with four specimens. Any independently bounded end error through **64.6896 seconds** preserves this width. At 90 seconds the limit is **3.75 points**. At approximately 100.16 seconds or more the no-end limit of **4.11689** applies. These are tolerances on the end age measured from a known common recovery origin. An arbitrary switch timestamp is inadequate if the actual recovery origin is unknown.

The time-stamped limit is still positive even with perfect starts and perfect charge. With the same hidden rate interval, the limit falls from **1.70447** to **1.10086** points. Learning the actual demand *after* choosing a start cannot place that start exactly where it would have gone with the rate known in advance.

[Timed reports](timed_paths.csv) · [Two compatible sets of specimen settings](timed_worlds.csv) · [Replay](timed_trials.py). For each extreme, pin that target value in the final prior and evaluate its least curve. The table provides actual starts, rates and delivered charges that make the true end ages and reported charges identical in the two worlds. These examples use exact end stamps. They remain admissible when a nonzero stamp error is allowed.
