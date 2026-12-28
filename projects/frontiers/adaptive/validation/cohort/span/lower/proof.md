# Lower bound from ordered origins and partial feedback

[Summary](README.md) · [Exact arithmetic](chain.py) · [15 alternatives](bounds.csv)

We work in the [earlier model](../necessity.md). Take perfect end timestamps and the maximum lag on every trial. A controller that wins with worse clocks and arbitrary lag also wins in this subproblem.

## 1. A restricted adversary

Multiply times in hours by the speed bound $L=0.5$. One unit is 120 min. Write $K=2.75$ for target age, $o$ for the recovery origin, $x=L(T-h)$ for the lead at nominal assay age $h$. The latest legal commitment is at $K+o-x-j$. We can defer any earlier commitment until then by remembering the selection. Keep
$$
 A=1250/1683,\quad B=1250/1717,\quad j=\rho=1/120,\quad D=.020.
$$
Here $j$ is the physical start allowance, $\rho$ the lag and $D$ the diameter of the charge error. All future and historical specimens in a world can follow the same monotone unit-speed-bounded curve in the historical zero-mismatch band. Its possible target interval is
$$
 [a,b]=[3809773/8500000,.968788].
$$
Shifting this curve down or up by .032 Ah and clipping to the physical range supplies the reference in that world. This meets every discrepancy bound. Thus retaining any two specimen targets separated by more than $d=.036$ Ah defeats the 100 mAh reference goal.

A useful extra observation is that **even a deliberately uninformative early assay cannot return instantly**. The 10-minute reading permits no less than .193316 Ah at scaled age $1/12+5(.193316)/34$. All specimen curves in this subproblem therefore start above .08155 Ah. [The code](chain.py) uses all six anchors and obtains a minimum commitment-to-return delay
$$
 R_0=B\min F(0)+\rho=.067705671\ldots
$$
where the minimum ranges over that historical band. A nonnegative inventory bound alone would give a much weaker result.

### Prior results used here

For retained targets $v<y$ with $y-v>D$, abbreviate
$$
 X(v,y)=y-(1-B)(v+D)-j,\qquad Y(v,y)=v-(1-A)(y-D)+j.
$$
A common exact-end response is possible for $x\ge X$ or $x\le Y$. See the [two-curve construction](../../../endpoint.md). The former is an early response and the latter is late. Exact common reports add point constraints to the band and preserve the intervening target interval. The constructions apply again on that restricted band. In particular, a query outside the useful interval $[Y(v,y),X(v,y)]$ can be wasted, even if committed after the posterior has shrunk. Shrinking the interval only shrinks the useful lead range.

On a subinterval $[c,U]$ we can impose a common prefix equal to $c$ clipped into the prior band up to scaled offset $-(U-c)$ from the target. The [delayed adversary](../../deadlines/#enforce-a-delay-without-easing-the-search-problem) permits withholding every informative result for at least
$$
 E(c)=B(c+D)+\rho
$$
after commitment, preserving the pair test. The earliest fast delivery of $c+D$ occurs at offset $-x-j+B(c+D)$. If this is before the prefix ends, we may return a fixed prefix answer and waste the trial. Otherwise, an earlier common stop can be moved to this delivery time. Each inventory is between $c$ and $c+D$ there, both demands can be realized since $BD\le2j$, and the midpoint charge works. In particular $x\le X(c,U)$ suffices for a delay of at least $E(c)$ even if a response would be uninformative. We can impose a new prefix after granting earlier reports, clipping it to the updated band. Whenever using a narrower interval we may first impose the prefix for $[c,b]$ to keep a prescribed early response delayed.

To apply this sequentially it suffices to keep a feasible band until each pending trial needs an answer. A still silent commitment can be resolved at its guaranteed delay using the then-current band. The prefix imposes the same delay for every pair in that band. Choosing the packet restricts the band further by point constraints, without invalidating earlier packets. In particular we never assume independent curves for the different simultaneous probes.

A trial that can be wasted throughout a subfamily can be answered with a common report at commitment, granting the controller extra information about its future packet. If committed later, impose this answer on the then-current band. Pending useful actions retain their delay because they still obey the same prefix and the pair construction works with the added anchors. One can equally grant their results at the ends of the delay windows, with the actual packet times known then. This relaxation permits simulating a controller that uses every observed absence.

Use the [affine batch bounds](../necessity.md#notation-and-two-auxiliary-results) $G_{n,r}$, upper bounds on the high endpoint solvable from a specified low by $n$ tests in $r$ rounds of free feedback. A round fixes all its actions before any of its answers. Define
$$
 H_n=G_{n,n-1},\qquad S_n=G_{n,n},\qquad H_1=S_0:v\mapsto v+d.
$$
Write $X_G(v)=X(v,G(v))$, $Y_G(v)=Y(v,G(v))$ and $Z_G(y)=Y_G(G^{-1}(y))$. The active lines are increasing. A first action before a continuation bounded by $G$ must have lead between $Z_G(U)$ and $X_G(c)$ if $U>G(c)$. Otherwise a strictly too-wide child survives. An interval with $U>H_n(c)$ requires all $n$ tests since $H_n\ge S_{n-1}$. It also requires all $n$ rounds in the delayed game. In particular a second commitment on silence before the guaranteed delay expires would fail by grouping those two and granting all future feedback. Windows of length $E(c)$ are left closed, right open, so this reasoning permits a response exactly at the next boundary.

Throughout, strict failures are used before taking limits. For example the limiting early pair at $x=X_G(c)$ means choosing $c'<c$ arbitrarily close and $G(c')<y'<G(c')+ \epsilon$ with $x>X(c',y')$. For a top endpoint $U$ use a lower target just below $G^{-1}(U)$ whenever the lead misses late with strict slack. Only necessary inequalities are passed to the limit.

## 2. Ordered origins

Suppose $n\le4$ probes remain and $U>H_n(c)$. Define
$$
 l_n(c)=Z_{S_{n-1}}(H_n(c)),\qquad
 P_{n,k}(c)=kE(c)+l_{n-k}(c)-X_{H_{n-1}}(c),\quad 1\le k<n.
$$
In particular $l_1(c)=Y(c,c+d)$. There is a history on which the probes must be committed in **strictly increasing origin order**. The gap from the first origin to the $(k+1)$st must be at least $P_{n,k}(c)$. The same bounds apply recursively to every suffix, using its length for $n$. These are constraints on the physical origin set, so they also apply in comparisons with other histories.

To prove this, the first lead $p$ is at least $l_n(c)$ and at most $X_{S_{n-1}}(c)$. For $n>1$ put $F=H_{n-1}$. The batch recursion gives
$$
 H_n(c)\ge F(Y_F^{-1}(X_F(c))),\qquad
 X_F(F^{-1}(H_n(c)))\ge X_{S_{n-1}}(c).
$$
If $p\le X_F(c)$, keep a late child with low $v$ very close to $F^{-1}(U)$ and high $U$. If $p>X_F(c)$, use the early pair at $v=X_F^{-1}(p)$ in the limit. In either case $v\ge c$, the child high exceeds $F(v)$, and $p\le X_F(v)$ up to arbitrarily small slack. Grant the report after $E(c)$. No second commitment can yet have occurred. Iterate on the child. The $k$th later commitment is at least $E(c)+(k-1)E(v)$ later, and its lead is at least $l_{n-k}(v)$. Hence its origin gap is at least
$$
 E(c)+(k-1)E(v)+l_{n-k}(v)-X_F(v)
 \ \ge\ P_{n,k}(c).
$$
The last expression is positive. The derivative for replacing $v$ by $c$, both preceding batch inequalities and monotonicity of the suffix bounds are checked by `structural()` on the full active domain. Positivity makes the adversarial ordering unique even if a policy would have preferred another order. This proves the assertion inductively.

## 3. What one missing feedback link costs

Consider the last three of four origins already subject to the preceding bounds at low $c$. On a different retained interval $[v,u]$ suppose $u>S_2(v)$ and let
$$
 \Delta=X(v,u)-Y(v,u),\qquad h=E(v)-\Delta.
$$
For the instances below, both successive gaps among these three origins exceed $\Delta$, so the possible useful commitment windows occur in strict origin order. If **both** gaps are below $h$, the neighboring windows end too soon to use their immediate predecessor's answer. Indeed the greatest possible time difference between adjacent commitments is the origin gap plus $\Delta$. Thus the first two choices are fixed, and the last choice may depend only on the first answer. Uninformative pilots cannot improve this pattern. Before any informative response, losing one would leave just two probes. Afterward an out-of-window probe can be answered without reducing the remaining interval. We can grant the first answer before the final commitment even if it normally arrives later.

This pattern fails on every instance where `overlap` is called. Put $F=H_2$, the capacity of two simultaneous queries. The first lead must lie in
$$
 [p_0,p_1]=[Z_F(u),X_F(v)].
$$
Whichever value is chosen, the first report can retain either $[v,w]$ or $[z,u]$, where
$$
 w=p_0+j+(1-B)(v+D),\qquad z=p_1-j+(1-A)(u-D).
$$
Direct checks give $w>S_1(v)$ and $u>S_1(z)$. Both remaining tests are needed in **each** case. The middle lead, fixed across these reports, must therefore be at most $X(w-d,w)$ for the first and at least $Y(z,z+d)$ for the second. Otherwise it misses every elementary separating interval on that child and the final test cannot succeed. The latter lower bound strictly exceeds the former upper bound. The [independent check](test_lower.py) constructs four disjoint required intervals, two per report.

Thus at least one of these two adjacent gaps reaches $h$. Including the gap to the first of the four origins gives a total span over those four of at least
$$
 J(c;v,u)=h+\min\{P_{4,1}(c)+P_{2,1}(c),P_{4,2}(c)\}.
$$

### Strengthening the four-probe bound

Call the bound on the four-origin span $R(c)$. Normally take $P_{4,3}(c)$. On two short ranges, use a positive increment $\epsilon$ from the table below and split by the first of those four leads, $p$.

* If $p\ge X_{H_3}(c)+\epsilon$, the early child in Section 2 raises $v$ by at least $\epsilon/X_{H_3}'$. Keeping this gain in the telescoping calculation increases $P_{4,3}$ by $((2B+A)/X_{H_3}'-1)\epsilon$.
* Otherwise $[v,u]$ with $u=H_4(c)$ and $v=H_3^{-1}(u)+\epsilon$ can be retained late since $Y(v,u)\ge X_{H_3}(c)+\epsilon$. Apply $J(c;v,u)$.

Use the lesser of these two bounds. The two arguments can share the same first remaining origin. Indeed $U>H_4(c)$ requires four separate rounds before that split, and the ordering argument in Section 2 works for every first lead. No other remaining commitment can precede its answer.

## 4. The silent first path

Suppose the span is at most 216 minutes, since otherwise the claimed lower bound already holds. Call the first committed lead $x$ and its origin $o$. The lead cannot exceed $X_{S_4}(a)=.7113892382\ldots$ since $S_4(a)<b$. Its commitment is therefore after all five origins have been assigned. Normalize the time of this commitment to zero and subtract $o$ from all origins. An origin $r$ and lead $p$ commit at relative time $r+x-p$. The first origin used need not be the earliest. The maximum relative origin is a lower bound on total span.

**Silent gate.** For a threshold $z$, put
$$
 m=\min(x,z),\quad g=X_{S_3}^{-1}(m),\quad W(x,z)=E(g).
$$
On the all-silent path no other lead at least $z$ can be committed before $W(x,z)$ in any application below. Consider the first such commitment. For low just below $g$, the first action and that action can both miss early on an interval exceeding $S_3$ of its low. All intervening leads below $z$ and the first lead admit silence until that commitment by the delayed prefix for the low and $b$. Indeed $z\le X(g,b)$ and $x<X(g,b)$ in these uses. The remaining three tests fail even if all their results are granted sequentially. This argument permits those three choices to include probes already initiated on silence.

For the short extensions of silence used below, prior leads below $z$ and the first lead remain delayable through $E(q)$ by using a prefix with low at least $q$ and high $b$. Every additional lead at least $z$ must wait until $W(x,z)$ and thus cannot deliver a packet before $W(x,z)+R_0>E(q)$. Consequently the same commitments on silence apply across the compared histories. This last check prevents a very early but otherwise wasted test from revealing a different prior through its arrival.

## 5. First-lead cases

Set $p_0=Z_{H_4}(b)$, $p_1=Z_{G_{4,2}}(b)$, $p_2=Z_{H_3}(b)$, respectively about .565748, .626048 and .656891 Ah. These labels are local to this section.

**Case 0, $x<p_0$.** Keep $[v,b]$ late with $v$ approaching $H_4^{-1}(b)$ from below. Four remaining probes need four rounds. The last origin is at least $3E(v)+l_1(v)-x$.

**Case 1, $p_0\le x<p_1$.** Keep $[v,b]$ late, now with $v$ just below $G_{4,2}^{-1}(b)$. Until $W(x,x)$ the only possible further commitments have leads below $x$ and can also be wasted late. There must be at least three informative rounds after that gate. The span is at least $W(x,x)+2E(v)+l_1(v)-x$. To see the final term, if all commitments after two more delay windows have leads strictly below $l_1(v)$, grant all earlier outcomes. The two-round bound leaves a gap strictly exceeding $d$. Take a surviving pair just over $d$ and waste every later lead on that pair. This is the [earlier window argument](../necessity.md#notation-and-two-auxiliary-results).

**Cases 2 and 3, $x\ge p_1$.** First keep an early interval with low tending to $c=X_{H_4}^{-1}(x)$ and high just over $H_4$ there. This requires four separate rounds. Write $r$ for the smallest of the four remaining origins. Their ordered gap bounds and $R(c)$ from Sections 2–3 apply. Use a second family as follows.

| Case | First lead | Limiting low $v$ | Limiting high | $z$ |
|---|---|---|---|---|
| 2 | $p_1\le x<p_2$ | $H_3^{-1}(b)$ | $b$ | $p_2$ |
| 3 | $p_2\le x\le X_{S_4}(a)$ | $X_{H_3}^{-1}(x)$ | $H_3(v)$ | $Y_{H_3}(v)$ |

In Case 2 the first action misses late, in Case 3 early. In both cases we can keep a gap just exceeding $H_3$ of a slightly smaller low. Take $W=W(x,z)$, $m=\min(x,z)$ and
$$
 h=X_{H_3}^{-1}(m),\qquad q=h+\delta.
$$
All uses satisfy $g<h\le q<v$, $x,z<X(v,b)$ and $E(q)<W+R_0$. Inspect the all-silent history strictly before $E(q)$.

1. **Wasted.** If origin $r$ is not committed with lead at least $z$ before $E(q)$ and $r<E(q)+z-x$, it can be wasted on the second family. Indeed if not already used, every future lead is strictly below $z$. If used with a smaller lead, fix the common late report. Choose the low sufficiently close to the limit to preserve this strict miss. The other three origins need three separate rounds.
   * In Case 2 any earlier leads below $z$ before $W$ can also be wasted, so the span is at least $W+2E(v)+l_1(v)-x$.
   * In Case 3 put $w=X_{S_3}^{-1}(x)$ and $z_0=Y_{S_3}(w)$. Then $r\ge W(x,z_0)+z_0-x$. Otherwise the same silent gate on the interval just exceeding $S_3$ at a low approaching $w$ lets the first action miss early and $r$ miss late, leaving three unrestricted tests insufficient. The other three origins are at least $P_{4,1}(c)$ beyond $r$ and span at least $P_{3,2}(v)$. Add both to the bound on $r$.
2. **Early.** If $r$ is committed with lead at least $z$ before $E(h)$, the gate gives $r\ge W+z-x$. Both the first action and this action can miss early at a low just below $h$ and high just above $H_3$ there. Use that low for the delayed prefix with $b$. The other three origins again start at least $P_{4,1}(c)$ beyond $r$ and span at least $P_{3,2}(h)$.
3. **Middle.** If that commitment occurs from $E(h)$ up to but excluding $E(q)$, then $r\ge E(h)+z-x$. The two actions can miss early retaining $[q,m+j+(1-B)(q+D)]$. Use Section 3 on the remaining three. The bound is $E(h)+z-x+J(c;q,m+j+(1-B)(q+D))$.
4. **Delayed.** Otherwise $r\ge E(q)+z-x$, so the span is at least $E(q)+z-x+R(c)$.

In the early and middle alternatives, another remaining probe committed by the time of $r$ on silence would have lead at least $z+P_{4,1}(c)>X(h,b)$. It could be wasted too, contradicting the need for all three remaining actions. Thus the early and middle continuations can be tested on three fresh actions. In the wasted alternative $r$ can also be unused. A strict miss in any of these arguments allows taking the intervening perturbations arbitrarily small, keeping the actual commitments fixed until the specified time.

## 6. Exact constants and checks

| Range of first lead | $\epsilon$ in Section 3 | $\delta$ in Section 5 |
|---|---:|---:|
| First .0085 Ah of Case 2 | .0135 | .017 |
| First .0085 Ah of Case 3 | .012 | 0 |
| Elsewhere | 0 | 0 |

These are selected proof witnesses. At zero $\epsilon$ use $P_{4,3}$ directly, and at zero $\delta$ omit the middle alternative. Each inequality to check is affine on the corresponding piece. Prices are affine or minima of affine functions, whose minima on each interval occur at its ends. [chain.py](chain.py) evaluates both endpoints with rational arithmetic including one-sided limits. The check extends Case 0 down to zero lead and its price increases for negative leads. The weakest alternative is delayed in Case 2 at $x=p_1$. Its bound is **215.24255197054785… minutes**. This leaves room for stronger obstructions and for different policies.
