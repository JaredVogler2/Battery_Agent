# A shared-origin constraint across two different possible histories

[Summary](README.md) · [Rational checks](span_lower.py) · [Case ledger](branches.csv)

A schedule can adapt the next probe to its data. It cannot retrospectively change which specimens already started recovering. This distinction strengthens the [previous 166.4178 minute obstruction](../deadlines/) for the same five-assay example to **196.8280341488… minutes**. The proof gives the controller perfect end stamps and continuous nominal starts. It chooses the worst allowed delay, 60 s. Using every arrival and every absence is permitted. The argument concerns a hard guarantee on every compatible transcript.

## Notation and two auxiliary results

Use [scaled units](schedule.md) with $j=\rho=1/120$ here, corresponding to the **actual** 60 s start allowance and 60 s lag. Set

$$
 X(v,y)=y-(1-B)(v+D)-j,\qquad
 Y(v,y)=v-(1-A)(y-D)+j .
$$

The trimmed prior and goal are $[a,b]=[3809773/8500000,.968788]$ and $d=.036$. Work with identical possible specimen curves in the original anchor band. For either endpoint of a retained interval, shift its specimen down or up by $u=.032$ and clip the reference to that original band. This leaves the specimen within $u$ everywhere, preserves the old reports and realizes that endpoint minus or plus $u$ as appropriate. Thus a retained gap greater than $d$ defeats the required reference width. This is the [standard inner problem](../../variation/theory.md). Point constraints arising from new common reports in this proof are on the specimen curves themselves.

**Retention and delay.** A pair $v,y$ with $y-v>D$ can share a report at an equal actual end if $x\ge X(v,y)$ (early) or $x\le Y(v,y)$ (late). This follows from the [common-end constructions](../../endpoint.md) including clipping to any current band. Exact ends and charge boxes add only point anchors. Hence sharing both endpoints preserves the whole intervening target interval. Fixed batches can retain the pair through every miss.

For a subinterval $[c,U]$, restrict the specimen curves to a common prefix up to scaled target offset $-(U-c)$. Use the constant $c$ clipped to the current prior band. The prior upper edge there is at least $c$, and its lower edge is no larger than $c$. All targets through $U$ remain feasible by rising at a suitable speed and clipping to the band. This restriction can be made again on a new band after granting earlier reports.

Write

$$
 E(c)=B(c+D)+\rho,\qquad H_r(c)=rE(c)+Y(c,c+d)+j .
$$

Every **informative** response can be delayed at least $E(c)$ after commitment on this restricted class, retaining the ordinary common-end possibilities. In detail, the fastest delivery of $c+D$ is at scaled age $t_*=K-x-j+B(c+D)$. If it precedes the end of the prefix, use the fixed fast first stop there as an uninformative answer. Otherwise, for any common end that was earlier than $t_*$, both charges at $t_*$ are at most $c+D$ and at least $c$. The fast demand has already caught both curves and the latest slow demand there is at most $c$ by $BD\le2j$. Thus both can stop there and read $c+D/2$. The substitution works on the same curves in a batch. This is the [delayed adversary](../deadlines/) and needs the absence of a separate live signal.

If no informative commitment can occur before scaled absolute time $t$ and all origins are at most $\sigma$, then

$$
 K+\sigma-t < H_r(c)
$$

permits at most $r$ informative rounds on this subfamily. Group commitments into windows of length $E(c)$ starting at $t$, left closed and right open. They cannot require an informative answer from within the same window before its end. Grant every batch result at the window boundary and arbitrary adaptive group sizes. Earlier known prefix answers can be simulated. After window $r$, all leads are strictly below $Y(c,c+d)$, hence cannot rescue a failing posterior. Indeed choose a surviving gap just over $d$ and retain it with late common answers, with a sufficiently small positive enlargement for the strict slack. Granting all results before that final decision only favors the controller.

**Affine oracle.** Let $G_{n,r}$ be an upper bound on the high endpoint resolvable from lower endpoint $v$ by $n$ tests in $r$ such free rounds. Use $G_{0,r}(v)=G_{n,0}(v)=v+d$. For child line $G$ write $X_G(v)=X(v,G(v))$ and similarly $Y_G$. The relevant slopes of both functions are positive, checked exactly. A fixed first batch of size $k$ before $G=G_{n-k,r-1}$ cannot extend past

$$
 G((Y_G^{-1}\circ X_G)^k(v)).
$$

Indeed it must hit every interval $[Y_G(z),X_G(z)]$ up to the lower edge reaching the proposed upper endpoint. Missing one allows a slightly larger pair than $[z,G(z)]$ to survive. Greedy rightward placement gives the displayed bound. Take the maximum of all these affine candidates and $v+d$, then the secant over $[a,b-d]$, which majorizes that convex maximum. This includes variable batch counts and grants any secant slack. The [batch proof](../../review/theory.md) explains the endpoint conventions. The function `oracle` performs the exact recursion.

## Why the origins are already committed

Assume a winning policy with $\sigma\le200/120$. Normalize the first origin to zero. We can defer all probe commitments to their latest legal instants by memorizing any earlier selections, without using additional information. Let $x$ be the first lead, on the specimen with origin $o$. Its commitment time is $t_0=K+o-x-j$. The first lead obeys

$$
 x\le X_{G_{4,4}}(a)=.7113892382\ldots
$$

because a larger lead can retain $a$ and an upper endpoint just above $G_{4,4}(a)<b$ even with all later feedback free. Consequently $t_0>200/120$. **All origins are fixed before the first probe can provide any information.** Their offsets must be identical under all histories in this proof. Earlier program decisions can be remembered, and extra unused specimens can be granted within the span.

## Family 1 forces the other origins to be late

Take $C=.8$ and target interval $[C,b]$. The first-lead bound gives $K+\sigma-t_0<H_3(C)$, so there are at most three informative rounds. Four tests cannot suffice since $G_{4,3}(C)=.9677409983\ldots<b$. In particular a first-window pilot that can return a fixed answer before $t_0+E(C)$ is impossible for a winning policy. If it is committed on the silent path, choose that fixed answer, wasting a test. All other informative returns can still be delayed as above. Thus the first group is exactly the commitments made on silence before $t_0+E(C)$.

Let $k$ be that group's size. With $G=G_{5-k,2}$, sort its leads in increasing order. Necessary upper limits $U_1,\ldots,U_k$ start with $X_G(C)$ and iterate $X_G\circ Y_G^{-1}$. Necessary lower limits $L_k,\ldots,L_1$ start with $Y_G(G^{-1}(b))$ and iterate $Y_G\circ X_G^{-1}$. These are the rightward and leftward greedy covers. Each action must contribute, since even the relaxed cover fails with one fewer action. Neighboring coverage intervals must overlap or touch, so each ordered bound follows by induction.

| $k$ | Lower limits in increasing order | Upper limits in increasing order |
|---:|---|---|
| 1 | 0.626048 | 0.687703 |
| 2 | 0.586362, 0.656891 | 0.655969, 0.711501 |
| 3 | 0.591911, 0.636249, 0.674478 | 0.635085, 0.673474, 0.706575 |

Four and five first-window commitments fail the cover. Branch by $k$ and the rank of $x$. Define a bound on every other origin $o_i$ of the form

$$
 o_i\ge o+W-x .
$$

There are two sources of this inequality.

1. **After the window.** Put $H=G_{4-k,2}$. Any instrument still uncommitted must have $o_i\ge o+E(C)+Y_H(C)-x$. Otherwise all its future leads are strictly below $Y_H(C)$. The first batch cannot have covered the continuation $H$, since $G_{4,3}(C)<b$. Therefore it can retain some $v,y=H(v)+\epsilon$ with arbitrarily small positive $\epsilon$. On this subinterval the restricted instrument can always be given an uninformative late response because $Y_H(v)\ge Y_H(C)$. Grant free revelation of those fixed constraints on both endpoints whenever queried. The remaining $4-k$ tests in two rounds still fail. This argument works if that instrument is never used. It applies to any such origin individually.
2. **Within the window.** For $k>1$ let $m$ be the smallest ordered lower bound among the other $k-1$ leads. Pick $c'<C$ such that $X_{G_{3,3}}(c')<\min(x,m)$. The table uses a single conservative $c'$ for the entire rank and branch interval, rounded down to .001 Ah. No second commitment can occur before $t_0+E(c')$. If it did, the first two leads on this silent transcript could both retain $[c',G_{3,3}(c')+\epsilon]$ using early matches, leaving three unrestricted tests insufficient. Those leads are below $X(c',b)$, so the delayed $[c',b]$ construction can keep the transcript silent until the second commitment. Consequently each additional first-group origin satisfies $o_i\ge o+E(c')+m-x$.

Use $W=E(C)+Y_H(C)$ for $k=1$, otherwise the minimum of this and $E(c')+m$. There is also an **upper** constraint. When $k=3$, at least two of the other four origins satisfy $o_i<o+E(C)+U_3-x$, since their commitments were in the first window.

## Family 2 requires multiple rounds on those same origins

Grant the first outcome even before the remaining decisions. This is a relaxation. Let $x_* = Y_{G_{4,2}}(G_{4,2}^{-1}(b))=.6260481935\ldots$. The answer to the first trial can retain a different interval $[c,U]$ on each side of this pivot.

**Late branch, $x<x_*$.** Take $c=x-j+(1-A)(b-D)$ and $U=b$. Since $Y(c,b)=x$, a late common report preserves this interval. We have $G_{4,2}(c)<b$. For the remaining four tests any lead greater than $M=X(c,b)$ can be made uninformative, via an early common report retaining both endpoints. In particular those earlier actions cannot convey useful information before $K+o+W-x-M-j$. If one has been committed, its answer can be prescribed while retaining the interval, and a delayed prefix on the updated band imposed before the subsequent informative decisions. Equivalently use the fixed prefix from the outset and prescribe such a common report whenever it occurs. The two-round obstruction therefore gives

$$
 \sigma\ge W-x-M-j+H_2(c).
$$

Use the left limit at $x_*$ only as an infimum in this formula.

**Early branch, $x\ge x_*$.** Let $c=X_{G_{4,3}}^{-1}(x)$ in the limiting calculation. Use a lower endpoint just below $c$ and an upper endpoint just above $G_{4,3}$ there, so that the first trial retains both by an early common report. This interval needs four more rounds. In the limit $M=X_{G_{3,3}}(c)$ bounds the next lead, since otherwise the next action can also retain an interval exceeding the free three-test capacity. Write $t_L=K+o+W-x-M-j$. No remaining probe can be committed before this in the limit. By the same argument,

$$
 \sigma\ge W-x-M-j+H_3(c).
$$

All limiting inequalities follow by taking the lower endpoint up to $c$ with strict child failures. The origin restrictions from Family 1 stay fixed in this limit.

**A second-origin test when $k=3$.** In the early branch start the four-round partition at the first remaining commitment, which is at $t_L$ or later in the limiting calculation. Exactly one commitment must be in that first window of length $E(c)$. Two such commitments would leave at most three nonempty rounds even if the last two receive unrestricted feedback. Equally, a fixed uninformative pilot wasting one remaining assay would leave too few. Put $J=G_{2,2}$. All but at most one of the four remaining origins must therefore satisfy

$$
 o_i\ge o+W-x-M+E(c)+Y_J(c).
$$

To see this, grant the first-window result. Its single action cannot have protected the continuation $J$ on the whole interval. The first-window cover using child $J$ is bounded by $G_{3,3}\le G_{4,3}$. Choose its surviving pair $[v,J(v)+\epsilon]$. A remaining origin below the displayed limit allows only leads strictly below $Y_J(c)$ after $t_L+E(c)$, so can return a common late report on that pair. The other two tests cannot solve it even sequentially.

This contradicts Family 1 whenever

$$
 W-M+E(c)+Y_J(c)> E(C)+U_3 .
$$

The margins are 11.40, 3.22 and 13.77 minutes for the three early $k=3$ ranks. This is a count of specimen slots, including multiplicities if some origins coincide.

## Audit and decision

[All eight cases](branches.csv) give the first-lead bounds, match selection, timing gate, $W$, span lower bound and any origin conflict. Intersect each rank interval with $x\le X_{G_{4,4}}(a)$ and split at $x_*$. Every final inequality is affine within that interval, so the code evaluates both endpoints with rational arithmetic. Even omitting the second-origin test gives **189.15596 minutes**. Including it leaves the two-first-commitment, smaller-lead, early-match row as the weakest lower bound, **196.828034… minutes**. Both are below 200, the provisional upper limit assumed in the contradiction.

This is a necessary condition in the stated deterministic measurement model. It gives no policy attaining the lower limit. Sharper arguments could retain the other deadlines after a new report instead of granting entire batches of results at once.
