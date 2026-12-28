# Sharp bounds for batches of recovery assays

[Review](README.md) · [Algorithm](batches.py) · [Independent certificates](certificate.py) · [Prior art](sources.md)

## Reduction to ordered intervals

Use exactly the [specimen model and common-report theorem](../variation/theory.md). The target is a reference inventory $F(T)$ with prior bounds $[a_0,b_0]$ from point anchors. Each fresh specimen has its own monotone $L$-Lipschitz inventory within $u$ of $F$ at every age, between 0 and $Q$. Demand at an unknown constant rate $r\in[r_-,r_+]$ starts within $\delta$ of a chosen age $h\ge\delta$ and stops at first equality. The delivered charge has error at most $e$. A separate observation of end age has error at most $\eta$, if present. All error combinations are permitted. Require $0<L<r_-$, $T\ge 2\delta+Q/r_-$ and, with a stamp, $e\le r_+\delta$.

A batch fixes all its nominal start ages before seeing any reports from that batch. Quantities such as wall time or extra specimens consumed by a failed trial are outside the objective. We fix positive batch sizes in advance. Within those counts the policy can skip redundant experiments.

If $b_0-a_0\le 2u$, any number of batches leaves that whole width possible. Otherwise work with $a=a_0+u$, $b=b_0-u$ and subtract $2u$ from the desired width to get $d$. Add $2u$ back to the final cost. The [pair reduction](../variation/theory.md#finite-adaptive-reduction) works batch by batch. In particular, a pair shares an entire fixed batch iff it can share each individual test. After the first shared report the posterior is again an anchor prior containing the pair. Existence of the next common report depends only on the pair and instrument. Induction preserves both endpoints, hence the entire interval between them. Reports may differ between tests. The final prior guarantees that fixed reference curves and individual specimens can explain the entire history.

Use

$$
 A=L/r_-,\quad B=L/r_+,\quad H=A-B,\quad D=2e,\quad j=L\delta,\quad
 C=D+2L\eta,\quad x=L(T-h).
$$

Without a stamp take $C=\infty$. Suppose a continuation policy can resolve exactly the inner intervals $[v,y]$ with $y\le G(v)$, as in the [sequential derivation](../variation/theory.md#active-constraints). Include the prior ceiling $b$, and let $p_b$ be the first argument reaching it. The base case is $G(v)=\min(b,v+d)$. Test a nontrivial goal at or above the sequential floor. At $v<p_b$ put $y=G(v)$ and

$$
 X(v)=y-(1-B)v-j-(1-B)D,\qquad
 Y_1(v)=v-(1-A)y+j+(1-A)D,
$$
$$
 Y_2(v)=\frac{(1-B)v-(1-A)y+(2-A-B)j+(1-A)(1-B)D}{H}.
$$

Set $Y=\max(Y_1,Y_2)$ when $H>0$ and $G(v)-v<C$. Else use $Y=Y_1$. When $H=0$ and the gap is below $C$ the blind floor condition on the gap also applies, already guaranteed by the floor test.

For a proposed upper endpoint $y_0>G(z)$, put $p$ equal to the first point reaching $y_0$. A batch starting from interval $[z,y_0]$ must put at least one action inside **each** closed interval $[Y(v),X(v)]$ for $z\le v<p$. The [one-action criterion](../endpoint.md) says that hitting this interval excludes every shared upper endpoint above $G(v)$ for this $v$. If every action misses it, a sufficiently small **positive** increase above $G(v)$ can still be shared by all of them. The minimum of finitely many positive increases is positive. This also explains the branch at equality with $C$. The losing child is strictly wider, so only $Y_1$ applies there.

## One batch of any size

Let $S(z)=\min_{z\le v\le p_b}X(v)$ and let $I(x)$ be the rightmost endpoint through which $Y(v)\le x$ for all smaller arguments, saturating at $p_b$. The inverse fills jumps horizontally. Use $R=I\circ S$. The [one-at-a-time proof](../variation/theory.md#a-backward-minimum-replaces-convexity) shows $Y$ increases, $Y\le X$, $R(z)\ge z$, and $0\le R'\le B/A$ on its segments. Unlike $Y$, $X$ need not increase.

**For a batch of $k$ before this continuation the new reach is $G\circ R^k$.** Use the same $R$ all $k$ times. Rebuilding it after each test would grant extra feedback.

* Sufficiency follows by using $x=S(z)$ to cover $[z,R(z))$, then beginning at $R(z)$ and repeating. Clip actions down to $L(T-\delta)$ if needed. Every active lower bound is below this maximum, so clipping loses no coverage.
* For necessity sort the $k$ actions in increasing order and suppose they cover through $p$. The smallest action cannot exceed any $X(v)$ for $z\le v<p$. If it exceeds $Y(p^-)$ reduce it to that value, retaining its coverage. Now it also does not exceed **any** subsequent $X(v)$, since $X\ge Y$ and $Y$ increases. Consequently it is at most $S(z)$ and cannot cover past $R(z)$. Any remaining part to the right must be covered by the other $k-1$ actions. A single junction point cannot help extend coverage. A finite family covering arbitrarily close on the right also covers that point by continuity of $X$ and monotonicity of $Y$. Induct. This is the usual greedy argument for hitting intervals with points, here for a continuum with a possibly nonmonotone upper endpoint.

The composition preserves continuity, monotonicity, piecewise affinity and slopes at most one. Thus it is a legitimate continuation for a previous batch. Actual reports always update the **whole** original anchor prior before the next call. Setting all batch sizes to one recovers the existing sequential decision.

## Closed price for all starts fixed

With no continuation we use $G(v)=v+d$ until saturation. Then $X$ is increasing, so $S=X$. One greedy advance before clipping to $b-d$ has the form

$$
 R_1(v)=\frac{Bv+(2-A)d-2j-(2-A-B)D}{A}.
$$

For $H>0$ on the blind branch take its minimum with

$$
 R_2(v)=Bv+\frac{(1-B)[d-2j-(1-B)D]}{H}.
$$

For $H=0$ on that branch require $d\ge 2j+(1-B)D$ instead. Ignore saturation and require the $n$th advance from $a$ to reach $b-d$. Feasible goals above the relevant floor give nondecreasing advances. Conversely, since the maps are increasing, reaching $b-d$ from below implies that $b-d$ maps to at least itself. That is the needed endpoint floor inequality.

The first slope $B/A$ is larger than $B$. Thus along a nondecreasing trajectory the minimizing branch can only switch from 1 to 2. Both functions increase, so a passing goal is equivalent to requiring

$$
 R_2^{n-k}\big(R_1^k(a)\big)+d\ge b,\qquad 0\le k\le n.
$$

For clarity on the converse, if the trajectory stalls or decreases at the start then the repeated minimizing arm there already fails this test. Otherwise the trajectory increases, making its minimizing word one of the displayed choices. Each left side is affine with strictly positive coefficient of $d$. Intersect the resulting lower bounds with $d\ge D$. With only one arm, keep only $k=n$. [fixed_width](batches.py) evaluates them in linear time in the number of rational operations.

Let $P_0,P_\infty$ be these exact-end and blind prices, each capped at the inner width. For a finite clock the price is exactly

$$
 P_\eta=\min(P_\infty,\max(C,P_0)).
$$

Indeed below $C$ every active constraint uses the blind test. At or above $C$ every one uses the exact-end test. This single clipping rule can fail for multiple rounds, where the continuation gap varies. In the [earlier stress case](../variation/theory.md#two-trial-certificate), two preassigned experiments cost $87022/2125=40.95153$ points while a feedback step costs $57477026/1598425=35.95854$ points.

At the nontrivial exact-end floor with $H>0$ and $e\le r_+\delta$, the floor binds $R_1(b-d)=b-d$. Strict increase prevents any finite fixed batch reaching it from below. The sequential policy can reach it finitely. At an intermediate clock the gate itself can instead determine the price and permit finite attainment without feedback.

### Classical restriction

For known constant rate, no clock or meter errors and no mismatch, $A=B$ and $R_1(v)=v+(2-A)d/A$. Each batch of $k$ expands the resolvable interval length by $1+k(2-A)/A$. Consequently the final diameter is the initial diameter divided by the product of those factors across batches. In particular a single test per batch gives the classical $(A/2)^n$ factor. See [Gal and Miranker](sources.md) before claiming any priority for that result.

## Verifying the two-round lower bound without the recursion

For the Zhang case with ±30 s timestamps, [conflicts.csv](conflicts.csv) contains exact rational pairs for a goal of 106.90508 mAh. For each split $k+(6-k)$ the parent-zero rows give $k+1$ pairs in the prior. Each can share an observation at every start **except** an open interval. Those intervals are disjoint. Hence at least one pair can remain after *any* $k$ starts. For its child rows (parent ID equals zero-based pair number plus one), there are $7-k$ nested pairs, again with disjoint separating intervals. Each exceeds the goal. The last $6-k$ starts cannot destroy them all. One undivided batch is also covered by this obstruction, since it could be run with feedback ignored.

[certificate.py](certificate.py) verifies the intervals by inserting each pair into the [physical linear inequalities](../variation/crosscheck.py), projecting onto nominal start and taking the complement of the union. Verification of the stored lower witnesses uses no reach functions. It does rely on prior-independent pair retention. For the 106.90510 mAh upper witness, intersect the physical two-world polygons for the three proposed first starts. The 36 distinct vertices satisfy the last-batch test. At this goal the inner width exceeds the gate and the remaining three-test requirement is an affine inequality on the target endpoints. Thus vertex checks suffice. This upper verification uses the closed parallel formula at the last batch.
