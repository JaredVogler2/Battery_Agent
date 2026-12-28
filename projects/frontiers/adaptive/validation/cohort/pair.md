# Two destructive assays with one recovery origin

[Study](README.md) · [Exact arithmetic](elapsed.py) · [Independent projection](audit/) · [More specimens](bounds.md)

This is an information bound for a model. No assertion of chemical reversibility or actual instrument precision is needed for the proof.

## Model and statement

Start both recovery clocks at wall time zero. The target is the value at age $T$ of a common reference $F$. The reference and each fresh specimen's unspent accessible inventory $F_i$ are nondecreasing with slopes bounded by $L$, in $[0,Q]$. Each specimen stays within $u$ of the reference pointwise. Previously measured anchors on the reference may be retained. They give a target interval $[a_0,b_0]$. A trial starts at a chosen age $h\ge0$ and stops at the first equality $q=r(t-h)=F_i(t)$ with an unknown constant $r\in[r_-,r_+]$ chosen separately each time. Take $0<L<r_-$. The unspent history is assumed independent of this measurement and of the current. [Measurement interpretation](../variation/evidence.md)

In this section starts are exact. Charge and true end age both become known at age $t+\tau$, with fixed $\tau\ge0$. There is no other signal, even of the actual current. Absence of a report is observable. Both discharges may run at once. Starts cannot be backdated. Count at most two trials. Minimize the largest diameter of the reference interval after **all** responses, including late results. The worst case is over all histories consistent with the anchors, clocks and allowed differences. A deterministic guarantee also has to hold for every realized choice if randomness is used.

If $b_0-a_0\le2u$, that entire width can survive any number of trials. Otherwise trim to $a=a_0+u$, $b=b_0-u$, write $w=b-a$, and add $2u$ back to each price below after capping it at $w$. Put

$$
 A=L/r_-,\qquad B=L/r_+,\qquad H=A-B,\qquad K=LT,\qquad \rho=L\tau .
$$

Assume $K\ge Ab$. The lead $x=L(T-h)$ decreases as a specimen ages. An end has lead $x-p$, where $p=L(t-h)=\alpha q$, $B\le\alpha\le A$.

**Theorem.** The one-test price is $D_1=(Ab-Ba)/2$. For two, the serial price with nondecreasing start ages and instantaneous access to the full first result is $d_s$ and the price with both starts fixed in advance is $d_f$. The common-clock price is

$$
 d_*=\max\{d_s,\min(d_f,d_o,d_p)\},
$$

where

$$
\begin{aligned}
 d_0&=Hb/(2-B),\\
 d_s&=\max\{d_0,[A^2b+(H-AB)a]/(2+A)\},\\
 d_f&=(A^2b-B^2a)/[A(2-B)+2B],\\
 d_o&=\frac{Ab(A^2+AB-B^2)+B^2\rho}{A[(2-B)(A+B)+2B]},\\
 d_p&=\max\left\{
 \frac{A^2(A+B)b+AB\rho-B(B-A+AB)a}{A(2A+B)+2B},\
 \frac{(A^2+A-B)b+B\rho}{2+2A-B},\
 \frac{A(A+B)b+B(\rho-K)}{2A+B}
 \right\}.
\end{aligned}
$$

In the code the reported ordinary and pilot prices include the ordered lower bound and all prices include the cap and add-back. The $d_o$ branch starts the first trial as late as possible for that goal. The $d_p$ branch sometimes starts much earlier to leave time for feedback. A tie may be settled with a fixed pair. If $w\le d_0$, all final prices are the original width. Otherwise $d_0<D_1<w$ when $H>0$, and the same strict inequalities hold at $H=0$. The fixed pair attains a strict improvement over one trial by substitution in $d_f$. It suffices to analyze $d_0\le d<D_1$ when seeking an improvement.

## Proof

**Information at an end.** For an admissible report the new trimmed target limits are

$$
 z=\max(a,q-(p-x)_+),\qquad y=\min(b,q+(x-p)_+).
$$

An inverted trimmed interval already meets the requested full diameter. This follows by adding the two level anchors $q\pm u$ at $t$ to the prior, with the physical caps. Intersect the *untrimmed* bands to check consistency. A clipped vertical shift of the reference supplies a compatible new specimen. See [specimen reduction](../variation/theory.md) and [equal-end construction](../endpoint.md).

For one trial, the [common-report criterion](../endpoint.md#when-two-target-values-can-share-both-reports) implies that a trimmed interval $[z,y]$ of width above $d$ requires and admits exactly these leads

$$
 Ay-d\le x'\le Bz+d. \tag{1}
$$

Indeed every pair $[v,v+d]$ inside the interval needs a hit of $[Av-(1-A)d,Bv+d]$ to exclude strictly wider pairs. Take the largest left and smallest right endpoint. A gap $d_0$ ending at $b$ cannot be excluded by any test. The common-report argument applies even after earlier results. In particular any start with $x>Bv+\Delta$ can retain a pair $[v,v+\Delta]$ through an early end, and $x<A(v+\Delta)-\Delta$ can retain it through a late end. These statements about the trim mean retaining the full endpoints $v-u,v+\Delta+u$.

**First lead.** With the full report available but requiring $x'\le x$, the exact constraints on the first are

$$
 M=Ab-d\le x\le U=\min\left\{
 K,\frac{2d+(B-A+AB)a}{A},\
 b-\frac{(1-B)(Ab-2d)}{B}\right\}. \tag{2}
$$

For necessity of the lower bound in a causal pair, a lower lead would retain a top pair of gap just above $d$ and every subsequent lead would be even smaller. For a *free* serial pair the lower constraint can be relaxed. We justify the serial **price** separately below. For the first upper bound involving $a$, a violation retains $[a,y]$ with $y$ just above $(Ba+2d)/A$ and below $\min(b,x+(1-B)a)$. This defeats (1). For the bound involving $b$, a violation retains $[v,b]$ with $v$ between $\max(a,(b-x)/(1-B))$ and $(Ab-2d)/B$. The latter quantity is at most $b-d$ by the floor. Again (1) fails. Both arguments need only common reports, regardless of the old anchors.

Conversely all first stops after $T$ leave width at most $(Ab-x)_+\le d$, by maximizing $y-z$ at $q=b$. For an unresolved stop before $T$, $z\ge q$, $y\le\min(b,x+(1-B)z)$. The maximum of

$$
 A\min(b,x+(1-B)z)-Bz,\qquad z\ge a,
$$

occurs at $a$ or at the bend $(b-x)/(1-B)$. Both give at most $2d$ by (2). The additional ordering constraint is harmless since $Ay-d\le M\le x$. The bend is to the right of $a$ since $d<D_1$. This proves that (1) is nonempty for every child. Omitting the bend restriction led to a [failed pilot design](audit/).

Combining $M\le U$ gives $d_s$. If the second start may instead be assigned to a younger specimen, the lower limit on $x$ in (2) becomes $(Ab-2d)/B-(1-A)b$. Below this, a retained late pair $[v,b]$ with $v$ just below $(Ab-2d)/B$ defeats (1). Above this, every late posterior has $z\ge x+(1-A)q$, $y\le\min(q,b)$. The worst value of $A\min(q,b)-B[x+(1-A)q]$ occurs at $q=b$. This relaxed lower limit is at most $M$ by the floor. Its comparison to $U$ gives the unrestricted serial price

$$
 d_{\rm free}=\max\left\{d_0,\frac{A(H+AB)b+B(H-AB)a}{2(A+B)}\right\}.
$$

For a known rate that is $A^2w/4$. It can be smaller than $d_s=A^2w/(2+A)$. The initial draft conflated these comparisons. The tests separately compare the free value with the [older serial solver](../variation/planner.py) and the time-constrained result with [physical projection](audit/).

**The causality test.** For $x$ in (2), a causal schedule exists exactly when

$$
\begin{aligned}
 Y&=\min(M,Z)\le G=\max(Ba+d,G_1),\\
 Z&=A[x-(1-B)d]/B-d,\qquad
 G_1=[B(x-\rho)+Ad]/(A+B).
\end{aligned}\tag{3}
$$

All unresolved reports come from stops before $T$. They obey $q<b-d$ and $Bq\le p<x-d$. Thus $y\le\min(b,(x-(1-B)d)/B)$, so $Ay-d\le Y$. In particular $x>Ba+d$, since $x\ge M$ and $d<D_1$.

*Construction.* If (3) holds, reserve the lead $f=G\le x$ for the second start. On receiving an earlier report, skip the trial when resolved, otherwise take $x'=\min(f,Bz+d)$. This is no earlier than the reserved age and satisfies (1). If still waiting or tied, use $f$. Any unresolved result arriving that late has $p\ge x-f-\rho$, hence $z\ge\max(a,(x-f-\rho)/A)$. Substitution gives $f\le Bz+d$, and the other end follows from $Y\le f$. A fully fixed solution may take $f=Ba+d$ when $Y\le Ba+d$.

*Necessity.* Suppose $Y>G$. On a path with no report yet a deterministic policy chooses a definite second lead $f$ or never starts. We prove it has to start and $f\ge Y$. The following witnesses approach the largest required $Ay-d$ yet arrive too late to permit that lead after observing them. We restrict to $q\ge a$ with $q+x-p\le b$. Every such early observation is admissible **even with arbitrary old anchors**. Indeed the old lower envelope at its end is at most $a-u$ and the upper envelope at least $b+u-(x-p)$. Intersecting with the new anchor $q\pm u$ is possible and gives the stated trimmed limits.

1. If $x\le Bb+(1-B)d$, take $\alpha=B$ and $q$ increasing to $(x-d)/B$. Then $Ay-d\to Z=Y$ and the arrival lead tends to $d-\rho<Y$.
2. If $Bb+(1-B)d<x\le Ab+(1-A)d$, take $\alpha=(x-d)/(b-d)$ and $q$ increasing to $b-d$. Now $Ay-d\to M=Y$ with the same arrival limit.
3. If $x>Ab+(1-A)d$, take $\alpha=A$ and $q$ increasing to $(b-x)/(1-A)$. The limit exceeds $a$ by (2) and is below $b-d$. Then $Ay-d\to M=Y$. The arrival lead tends to $(x-Ab)/(1-A)-\rho<M$. The strict inequality is justified below.

Every witness near its limit has $y-z>d$. In each case a second action taken after the result would violate (1). The same action on the no-report path has to serve the entire sequence, proving $f\ge Y$.

For the inequality in case 3 put $X_c=Ab+(1-A)(M+\rho)$ and $J=((A+B)M-Ad)/B+\rho$. We need $x<X_c$. Here $G_1<M$ gives $x<J$. If $\rho\ge(2-A)b/2$, then $X_c>b$ since $d<Ab/2$ and (2) gives $x<b$. Otherwise put $d_c=[(H+AB)b+B\rho]/(2+B)$. For $d\ge d_c$, $J-X_c=A(2+B)(d_c-d)/B\le0$. At $d=d_c$ the difference between $X_c$ and the last upper limit in (2) is $H[(2-A)b-2\rho]/(2+B)\ge0$. For $d<d_c$ that difference strictly grows. This proves the needed inequality. Using a fixed charge close to $b-d$ indiscriminately here could conflict with old upper anchors.

Finally force the opposite inequality on $f$. Put $q_m=\max(a,(x-f-\rho)/A)$. We can take unresolved early ends with $q$ decreasing to $q_m$ from above and

$$
 x-f-\rho<p<x-d,\qquad p\ge x+q-b,\qquad Bq\le p\le Aq.
$$

To see this, $f>d$, $x-d>Ba$, and $q_m<b-d$. The last inequality at the second argument follows from $f+\rho>(x-Ab)/(1-A)$ in case 3 and $f>d$ in cases 1 and 2, combined with $x\le Ab+(1-A)d$ there. More explicitly in case 3 the inequality gives $q_m\le\max(a,(x-f-\rho)/A)<(b-x)/(1-A)<b-d$. Also $x+(1-A)q_m<b$ by the same reasoning and (2). Thus for nearby $q>q_m$ each lower bound is below both upper bounds, allowing equality between $Bq$ and $Aq$ when the rate is known. These reports are still pending at the reserved lead, so (1) requires $f\le Bq_m+d$. Equivalently $f\le\max(Ba+d,G_1)=G$, a contradiction.

**Eliminate the first lead.** Since $M>Ba+d$, (3) is the union of $Z\le Ba+d$, $Z\le G_1$ and $M\le G_1$. The first two are easiest at $x=M$ because $Z$ increases faster. They give $d_f$ and $d_o$. The last requires $x\ge J$, so compare $J$ to each part of $U$. These are exactly the three pilot bounds. With no feedback a fixed second action needs to hit every unresolved interval. The same high witnesses or [fixed-batch recurrence](../review/theory.md) give $d_f$. This completes the proof.

## A known-rate transition

At $A=B$, $a=0$ and zero lag, the fixed and ordinary costs are $Ab/(4-A)$ and $Ab/(6-2A)$. The pilot has to pay at least $2A^2b/(2+3A)$ and $(2Ab-K)/3$. It wins strictly over the ordinary branch only for $A<1/4$ and $K/(Ab)>2-3/(6-2A)$, and its cost stops decreasing by $K/(Ab)=4/(2+3A)$. On the synthetic $A=0.1$ scale a deliberately earlier assay can help. On the measured-scale narrow prior the fixed pair can already be optimal. [Examples](pair.csv)
