# Five recovery tests need at least 220 minutes of origin span

F20 · 28 December 2026 · [Earlier lower proof](../../lower/proof.md) · [Sufficient schedules](../) · [Exact arithmetic](certificate.py) · [Tests](test_general.py)

Under the stated information model **220.2430534331 minutes is necessary** for any deterministic five-test schedule to guarantee a 100 mAh total interval at age 330 minutes. This improves [215.2425519705 minutes](../../lower/) by about 5 minutes. The continuous upper schedule takes about 263.727216 minutes between the first and last recovery origins. Its optimality proof covers a restricted class of schedules. The unrestricted gap remains about **43.48 minutes**. The final measurement or decision may come much later.

The lower bound allows overlapping tests, exact end stamps, continuous commands and all information from missing replies. Two facts give the improvement. While waiting for a result, two possible pairs of curves can force incompatible decisions on the next test. Across different histories, the same two physical samples can be forced to start recovering late by one history and far apart by another.

| First lead in scaled units | Minimum by case, minutes |
|---|---:|
| Below 0.565748… | 222.360339 |
| 0.565748… to 0.626048… | 220.243053 |
| 0.626048… to 0.656891… | 220.283106 |
| 0.656891… to 0.711389… | 220.842040 |

## Model and earlier lemmas

We use the same [six digitized measurements](../../../../variation/evidence.md) from [Zhang et al.](https://doi.org/10.1016/j.electacta.2016.10.032). The model assumes monotone available charge with speed at most 0.5 Ah/h, independent of readout, and discrepancy from a reference at most 32 mAh throughout. Each destructive readout draws a hidden constant 673.2–686.8 mA from an actual start within 60 s of the command, until demand meets inventory. Only the end packet is observable. It includes charge to ±10 mAh. Take exact end timestamps and the maximum 60 s lag. A guarantee for the original allowed errors must include these cases. There is no live reading of actual start, demand, voltage or cutoff. The historical plots do not establish these assumptions.

Scale the clock by 0.5, giving 120 minutes per unit. Reuse [Sections 1–2 and 4–5 of the earlier proof](../../lower/proof.md). In particular $A=1250/1683$, $B=1250/1717$, start allowance $j=1/120$, lag $\rho=1/120$, meter diameter $D=.020$. With identical specimen curves in the original historical band, preserving an interval wider than $d=.036$ in the trimmed prior $[a,b]=[3809773/8500000,.968788]$ defeats the reference objective. A lead $p$ commits at age $K-p-j$, where $K=2.75$. For targets $v,y$ separated by more than $D$, a useful lead must satisfy

$$
 Y(v,y)=v+j-(1-A)(y-D)\le p\le y-j-(1-B)(v+D)=X(v,y).
$$

Here a smaller lead can miss late and a larger lead can miss early. Equality also permits a common response. All such constructions preserve the interval between the two targets. A lead that misses a whole interval on one side misses every subinterval on that side. The [prefix argument](../../../deadlines/) allows delaying informative answers by at least $E(c)=B(c+D)+\rho$ on $[c,U]$. A lead at most $X(c,U)$ can be held silent this long, including an uninformative answer. Larger leads can be given a known uninformative packet. These facts apply on any updated anchor band. Granting old packets early lets a controller simulate their actual arrival and all preceding silence.

Write $G_{n,r}$ for the [affine upper endpoint bound](../../necessity.md) with $n$ tests in $r$ free feedback rounds. Use $S_n=G_{n,n}$, $H_n=G_{n,n-1}$, $H_1=S_0:c\mapsto c+d$, $X_G(c)=X(c,G(c))$, $Y_G(c)=Y(c,G(c))$ and $Z_G(y)=Y_G(G^{-1}(y))$. If $U>G(c)$ and continuation after one test has capacity at most $G$, a successful first lead must lie between $Z_G(U)$ and $X_G(c)$. Define $l_n(c)=Z_{S_{n-1}}(H_n(c))$. For $U>H_n(c)$ all $n$ separate rounds are necessary. On a suitable history the origins are forced to be used in increasing order, with the original gap bounds $P_{n,k}$ of [Section 2](../../lower/proof.md#2-ordered-origins). The first lead must be at least $l_n(c)$.

Strict failures below always precede taking limits. For example an early pair at $p=X_G(w)$ means taking a slightly smaller low and a high strictly above $G$ there. This loses arbitrarily little waiting time. A late pair approaching a top endpoint uses low just below $G^{-1}(U)$. All required price inequalities are weak in the limit.

## 1. A stronger gap when all rounds are needed

For $2\le n\le4$, $.535\le c$ and $H_n(c)<U\le b$, let $J_n(c)$ bound the first gap between sorted origins from below, and $R_n(c)$ their total span. We prove the following choices by induction. Set $J_2=R_2=E$. For each $n$ abbreviate

$$
 F=H_{n-1},\quad G=S_{n-2},\quad u=H_n(c),\quad
 p_0=X_F(c),\quad z=Z_G(u),\quad v_p=X_F^{-1}(p).
$$

For $n=3,4$ respectively take $e_n=.00625,.00975$ and use

$$
 J_n(c)=E(c)+e_n+l_{n-1}(v_z)-z,\qquad
 R_n(c)=J_n(c)+R_{n-1}(v_z).
$$

The $e_n$ are rational proof margins. The executable checks verify all comparisons below at both ends of the active ranges. Fix first lead $p$ in its necessary range $[l_n(c),X_{S_{n-1}}(c)]$. The ordered history from the earlier proof works for this first lead. In particular its origin is the smallest. A second action on silence before $E(c)$ would consume two tests in one round and fail.

**Low lead, $p\le p_0$.** The late pair with low approaching $t=F^{-1}(u)$ retains a gap exceeding $F$ there, using a high just above $u$ if needed. The second commitment waits at least $E(c)$, and its lead is at least $l_{n-1}(t)$ in the limit. This gives first gap at least $E(c)+l_{n-1}(t)-p_0$. Add the inductive span at $t$ when $n>2$.

**Intermediate lead, $p_0<p\le z$.** Put $c'=X_G^{-1}(p_0)\ge c$. On $[c',U]$ no second commitment on silence is possible before $E(c')$. Indeed $p\le X(c',u)$ permits this delay. The first test can retain a low interval with upper endpoint just above $G(c')$ by missing early. It can also retain a top interval just exceeding $G$ of its low by missing late, since $p<Z_G(U)$. A second test before either result would have to use a lead below $p$ on the former and above $p$ on the latter. Otherwise even the remaining $n-2$ unrestricted tests fail.

Now retain $[v,U]$ with $v=p-j+(1-A)(U-D)>c'$. The first lead misses late with $Y(v,U)=p$, still allowing delay through $E(c')$, and $U>G(v)$. Every remaining origin is needed. An origin less than $E(c')$ beyond the first can henceforth only have lead strictly below $p$, wasting it on that entire interval. Thus the first gap is at least $E(c')$. On the earlier ordered history the suffix must handle a low at least $c$ with all $n-1$ rounds necessary. Add $R_{n-1}(c)$ for $n>2$. The two arguments constrain the same fixed origins.

**High lead, $p>z$.** Put $q=X_G^{-1}(p)$. Use two possible pairs with lows $w=c$ and $w\to q$ from below and corresponding highs $y$ just above $G(w)$. Both first tests miss early. A second commitment on silence must hit both pairs to leave any chance with $n-2$ tests. This is impossible since $Y_G(q)>X_G(c)$, strictly for $p>z$.

To prolong silence on each pair use the common actual end at target offset

$$
 s=\min\{w+D-y,-p+j+Aw\}.
$$

Take actual charges $w,w+D$ and the common meter midpoint. The earliest feasible high-world end is $-p-j+B(w+D)\le s$ by the early miss and $BD\le2j$. The low world's latest end is at least $s$. Both charges are therefore feasible. The old lower edge at $s$ is at most $c$ and its upper edge at least $u+s\ge w+D$. Both prescribed values can reach the targets with unit speed, so clipping between old edges preserves them. The packet delay is $s+p+j+\rho$. Let $T_p$ be the smaller of these two limiting delays.

For two tests the second lead on the higher pair must reach $Y_G(q)$, even if its first packet is eventually seen. This forces a gap at least $T_p+Y_G(q)-p\ge E(c)$. For $n=3,4$, both $T_p$ and $E(v_p)$ are at least $E(c)+e_n$. Retain the ordered early child with low approaching $v_p$ and high just above $F$ there. On that child the first result can likewise be delayed through the longer deadline by imposing its own prefix. Until that deadline the controller sees exactly the silence just considered. This gives a first gap of at least $E(c)+e_n+l_{n-1}(v_p)-p$, plus suffix span $R_{n-1}(v_p)$ for the total. Both bounds take their minima at $p=z$ in the limit. The other lead ranges cost at least as much.

## 2. Four remaining probes on the upper part of the prior

Suppose the origin span is at most 225 minutes. A larger span already meets the claim. All origins are fixed before the first commitment since $x\le X_{S_4}(a)$ and $x+j+225/120<K$. Normalize that commitment to time zero and subtract its origin from all origins. An origin $r$ with lead $p$ commits at $r+x-p$. Thus any lower bound on the largest relative origin bounds total span.

Use the thresholds $p_0=Z_{H_4}(b)$, $p_1=Z_{G_{4,2}}(b)$, $p_2=Z_{H_3}(b)$ from the [earlier split](../../lower/proof.md#5-first-lead-cases), unrelated to the local pivot in Section 1. Suppose $p_0\le x<p_1$. Define

$$
 v=G_{4,2}^{-1}(b),\quad w=H_3^{-1}(b),\quad
 W=E(X_{S_3}^{-1}(x)),\quad y=Y_{S_1}(w),\quad
 \epsilon=y-l_1(v).
$$

Here $v\simeq.861818$, $w\simeq.892660$ and $\epsilon\simeq.021216$. Work with $v,w$ slightly below their limits so the corresponding round bounds fail strictly. The first lead misses late on $[v,b]$, and by the [silent gate](../../lower/proof.md#4-the-silent-first-path) no useful commitment is possible before $W$. We show the span must reach

$$
 C=W+2E(v)+y-x.
$$

Take the delayed prefix for $[v,b]$. Count useful remaining commitments in $[W,W+E(v))$. They form a fixed batch since every reply within the window is either already specified or from a test wasted on all of $[v,b]$. Before $W$ a lead below $x$ is also wasted. Prescribe wasted packets when the corresponding choices are made. They may be simulated at their actual times, preserving the initial silence until $W$. In particular we count no lead below $x$ or above $X(v,b)$ as useful.

* If a remaining probe is wasted before the window closes, at most three useful probes remain counting those already committed. Even on $[w,b]$ these require three rounds. After $W+2E(v)$ a span strictly below $C$ permits only leads below $y<l_1(w)$. Such leads cannot separate a surviving pair just over $d$ anywhere in that top interval. This is the [two-window argument](../../necessity.md#notation-and-two-auxiliary-results). We retain the weaker delay $E(v)$ throughout.
* If no useful lead occurs before $W+\epsilon$, shift the two windows to start there. Four tests in two rounds fail on $[v,b]$, and every later lead is below $l_1(v)$ since $\epsilon=y-l_1(v)$. If three or four leads occur in the first window, the batch bounds for partitions $(3,1)$ or $(4)$ fail even allowing immediate later feedback.
* With just one first-window lead before $W+\epsilon$ and no others in that window, let $h=X_{H_3}^{-1}(x)$. This lead is at least $x$. Since $W+\epsilon<E(h)<E(v)$, both it and $x$ can miss early together on a different family, preserving a gap above $H_3$ of a low approaching $h$. The remaining three origins must span at least $P_{3,2}(h)$. This applies before the first packet on either family. Back on $[v,b]$, any of the three still useful after the first window requires origin at least $W+E(v)+Y(v,b)-x$. Yet $P_{3,2}(h)>E(v)+y-Y(v,b)$. If span is below $C$, the smallest of the three is already too old and can be wasted throughout $[v,b]$.

It remains to handle **one or two fixed leads followed by two available origins**. On $[v,b]$ some first-batch replies must leave $[l,u']$ with $u'>H_2(l)$, since two fixed then two fixed cannot cover it. On that history the final two origins need separation at least $E(l)\ge E(v)$ by Section 1. On $[w,b]$ a possibly different set of first-batch replies must leave $[l',u'']$ with $u''>S_1(l')$, since two fixed then one cannot cover it. If the earlier remaining origin is below $W+E(v)+y-x$, it can now use only leads strictly below $y\le Y_{S_1}(l')$. It is wasted on a subinterval with low $l'$ and high just above $S_1(l')$, leaving one test insufficient. This applies even if it waits for the other test, since that entire subinterval can be fixed in advance with strict slack. Adding the origin separation proves $C$.

## 3. Remaining cases and checks

For $x<p_0$ reuse Case 0 unchanged. For $x\ge p_1$ use [Cases 2 and 3](../../lower/proof.md#5-first-lead-cases) without either auxiliary extension. Their wasted bounds are unchanged. In their notation, the early alternative now costs at least $W+z-x+J_4(c)+R_3(h)$ and the delayed one at least $E(h)+z-x+R_4(c)$. All inputs to Section 1 lie above .535. The exact checker uses the preceding proof's gates and ordered-origin inequalities. All new comparisons are affine on the indicated pieces, or checks that each affine candidate exceeds a lower bound. Endpoint evaluations suffice, including both limits at a split.

Run in this directory with standard Python 3.10 or later.

~~~sh
python3 -B certificate.py
python3 -B test_general.py -v
~~~

Tests reconstruct the binding case backward from batch partitions and intersect true first-stop windows for 48 strict interior pairs, including the old physical anchors. These checks supplement the proof. No five-cell experiment has been run here. A live current or stop signal, additional information linking specimens or a different error model needs a new lower-bound argument.
