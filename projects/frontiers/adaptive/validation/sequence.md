# The first test depends on how many specimens are left

F20 · [One observation](design.md) · [Exact code](sequence.py) · [Trials](sequence_trials.py) · [Independent two-step calculation](check/)

**Problem.** The aim is to resolve the available inventory $F(T)$ using $n$ fresh, nominally identical specimens. Each run gives the consumed charge at first stop. Actual rate, start and stop time are unobserved for this section. The same instrument bounds apply to each trial and every combination inside them remains possible. The nominal start can depend on previous reports. We minimize the largest diameter that can remain after the last test.

**Result.** A finite recurrence for the exact optimum gives a different first start with two tests than with one. In the illustration with a 147–153 points/h meter, a one-minute start uncertainty and 0.25 point charge error, the best first start moves from 60.60 to **59.18 minutes**. The guaranteed two-test width falls from **7.220 to 6.895 points**. Three tests can reach **4.117 points**. Under the model even an unlimited budget cannot improve on this last number. [Independent end stamps](endpoint.md) change the attainable bound.

This is an analytic design under deterministic error budgets. The rate variation is hidden from the analyst and independent of the integrated charge error. Do not interpret the example rate range as measured performance. The [rate-dependent surface](design.md#4-uncertain-rate-response-of-the-material) is a separate model.

## Set-up

Use the assumptions and anchor prior of [the fast-readout problem](design.md). The previous data leave target interval $[a,b]\subseteq [0,Q]$. Put

$$
 A=L/r_-,\qquad B=L/r_+,\qquad H=A-B,\qquad j=L\delta,\qquad D=2e.
$$

Assume $0<B\le A<1$ and $T\ge 2\delta+Q/r_-$. A decision $x=L(T-h)$ is permitted whenever $x\le L(T-\delta)$. We can use a nominal start later than $T$. Define the two report transforms

$$
 g(q)=\min(q,(1-A)q+x-j),\qquad
 k(q)=\max(q,(1-B)q+x+j).
$$

For any two possible target values $z\le y$, the one-report proof gives the following condition for a common report

$$
 y\le U_x(z)=k(g^{-1}(z)+D).
$$

The right side is increasing and convex in $z$. The criterion holds for **any** existing anchor prior that allows both endpoints. This removes the need to keep an entire function class in the decision recursion. Actual data still have to be checked against all previous anchors.

## A pairwise test and an irreducible limit

For $y-z\ge D$, expanding $U_x(z)\le y$ gives an interval of admissible $x$. Larger gaps are excluded when these weak inequalities hold. Equal gaps at the boundary can still be attained.

$$
\begin{aligned}
 X(z,y)&=y-(1-B)z-j-(1-B)D,\\
 Y_1(z,y)&=z-(1-A)y+j+(1-A)D,\\
 Y_2(z,y)&=\frac{(1-B)z-(1-A)y+(2-A-B)j+(1-A)(1-B)D}{H},\\
 \max(Y_1,Y_2)&\le x\le X.
\end{aligned}
$$

For $H=0$ replace the $Y_2$ condition by $y-z\ge 2j+(1-B)D$. In all cases an interval exists exactly when

$$
 y-z\ge f(y)=\max\left(D,\frac{Hy+2j+(1-B)D}{1+H}\right).
$$

Indeed, the $Y_1$ condition asks for $(2-B)(y-z)\ge Hy+2j+(2-A-B)D$. Its slack exceeds the other condition's slack by $(1-A)(y-z-D)$. The lower limits on $x$ never exceed the allowed $L(T-\delta)$ when the pair passes. For $Y_1$ use $Ay+j$. For $Y_2$ substitute $y-z\ge f(y)$ to obtain at most $(Ay+(1-A-B)j-A(1-B)D)/(1+H)$.

Consequently a width below $\min(b-a,f(b))$ is impossible. Pick the corresponding pair ending at $b$. At or below that separation, $U_x(z)\ge y$ for every start, including equality by continuity. The same two target values remain in at least one posterior at each trial. This remains true as anchors accumulate. For a finite history the final prior supplies one curve for each endpoint that explains every report. [Independent constructions](check/) also give explicit fixed curves with indistinguishable reports for *every* start when no earlier observations are present.

## Backward recursion for a desired final diameter

Fix a goal $d\ge f(b)$ with $d<b-a$. On $0\le z\le b$ let $G(z)$ be the largest right endpoint at most $b$ for which an interval starting at $z$ can meet this goal with the remaining budget. With no further tests $G(z)=\min(b,z+d)$. We will maintain that $G$ is continuous, concave, nondecreasing, piecewise affine and has slopes at most one. Before reaching $b$ its slopes are positive. Write $P(y)=\min\{z:G(z)\ge y\}$.

Suppose we add one test to the front of that policy. An interval $[z,y]$ with $y\le G(z)$ already qualifies. Otherwise it qualifies exactly when some permitted $x$ ensures

$$
 U_x(v)\le G(v)\qquad \text{for all } v\in[z,P(y)].
$$

For necessity, a strict violation at $v<P(y)$ leaves two compatible targets separated beyond the next policy's reach. A strict violation at the right boundary also gives one just to the left by continuity. For sufficiency, take $v$ to be the lowest possible target after the next report. If $v\ge P(y)$ the remaining problem is already covered. Otherwise the largest remaining target is bounded by $U_x(v)$. This argument uses intervals and the common-report criterion, so it includes adaptive adversaries choosing the reports.

Convexity of $U_x-G$ reduces the condition to the two endpoints. Along $(v,G(v))$, both $Y$ functions are increasing because $G$ has slopes at most one. The left endpoint's lower bound is therefore redundant. At the right endpoint, $Y_i(P(y),y)\le X(P(y),y)$ follows from the irreducible limit because $y-P(y)\ge d$. Thus a single comparison suffices

$$
 \mathcal Y(y)=\max_i Y_i(P(y),y)\le \mathcal X(z)=X(z,G(z)).
$$

Only $Y_1$ is needed for $H=0$. The next reach is the inverse of $\mathcal Y$ applied to $\mathcal X$, capped at $b$. More precisely, on $[0,P(b)]$, take the largest $y\in[G(z),b]$ meeting the comparison. For $z\ge P(b)$ use $b$.

**Why the shape persists.** On $[G(0),b]$, $P$ is convex with slopes at least one. Hence $\mathcal Y$ is increasing and convex, with slopes at least $A$. Meanwhile $\mathcal X$ is concave with slopes at most $B$, and $\mathcal X(P(b))\ge\mathcal Y(b)$. Before the first crossing of $\mathcal Y(b)$ it can only increase. Beyond the crossing the new reach stays at $b$. Its rising part is concave by composition, with positive slopes at most $B/A\le1$. The induction also retains $G(z)\ge\min(b,z+d)$ because one can ignore any surplus test.

## Finite arithmetic with the goal still unknown

Over a subproblem with ceiling $b$, represent the reach as the minimum of $b$ and forms $pz+sd+c$. Initially there is one triple $(1,1,0)$. All retained $p,s$ are positive. The inverse $P(y)$ on its active range is the maximum of $(y-sd-c)/p$ over the same triples. Substitution makes $\mathcal X$ the minimum of affine expressions $p'z+s'd+c'$ and $\mathcal Y$ the maximum of affine expressions $uy+vd+g$.

Each pair of such expressions contributes the new triple

$$
 \left(\frac{p'}u,\frac{s'-v}u,\frac{c'-g}u\right).
$$

Here $u>0$ and $v<0$. A line of $\mathcal X$ with $p'\le0$ can be omitted. At $P(b)$ it is at least $\mathcal Y(b)$, hence also to the left. Positive-slope lines keep the cap beyond $P(b)$. If $G(0)=b$ already, the uncapped affine minimum at zero is at least $b$, and the formal inverse at $b$ is nonpositive. The pair test at $(0,b)$ then ensures all new lines are also at least $b$ there.

**A faster envelope check.** When $H>0$, put $z_0=(BD-2j)/H$. Every retained form obeys $c=(1-p)z_0+(1-s)D$. The base form passes through $(z_0,D,z_0+D)$ and substitution into both edge transforms gives the same $x_0=Az_0+j$. All subsequent intersections preserve the identity. Thus for $d>D$ the order of the forms is the order of the lines $pu+s$ at $u=(z-z_0)/(d-D)$. A sorted lower hull drops redundant lines. Continuity covers $d=D$.

The code then prunes a form when it is never needed in the lower envelope on

$$
 z\ge0,\quad z+d\le Q,\quad d\ge D,\quad d\ge Hz+2j+(1-B)D .
$$

The last inequality is $d\ge f(z+d)$ apart from the separate $D$ check. This region covers the entire active part of every subproblem. We intersect half planes with rational arithmetic, discard any portion above $Q$, and remove ties occupying zero area. Continuity gives the values at the boundary from the interior. A region with no interior permits no strict reduction in the first place. If no forms remain, the cap always applies in the admissible region.

After $n$ iterations the optimum for $[a,b]$ is

$$
 V_n(a,b)=\min\left(b-a,\ \max\left(f(b),\ \max_{(p,s,c)}(b-pa-c)/s\right)\right).
$$

For scheduling, substitute this goal into the previous iteration. Choose $x$ between $\mathcal Y(b)$ and the two endpoint upper limits, respecting the start constraint. The code prefers the early/late one-step balance within that interval and shortens the effective budget when an earlier step already attains the optimum. Recompute on the observed posterior. The optimal diameter depends only on the current endpoints, while rejection of inconsistent reports uses the complete anchor history.

**Finite attainment with hidden rates.** If $A>B$, the largest remaining slope $p$ can be bounded by the recursion $p\mapsto(p-1+B)/(1/p-1+A)$ as long as $p>1-B$. It is at most $p^2 B/A$, since the difference after clearing the positive factors reduces to $(1-p)[A(1-B)+B(1-A)p]\ge0$. Hence the largest slope after $n$ iterations is at most $(B/A)^{2^n-1}$. As soon as this bound reaches $1-B$ or less, the *next* iteration has no positive $X$ slope and the floor has been reached. This gives a finite bound on the budget needed, even when rate uncertainty is small. With $A=B$ and perfect timing and charge, the width instead contracts geometrically.

## Checks and interpretation

[budgets.csv](budgets.csv) covers four rate bands and two sets of errors through six specimens each. [sequences.csv](sequences.csv) records one maximally ambiguous path for each budget. To find the adversarial report, [sequence_trials.py](sequence_trials.py) splits the full feasible report range at all posterior slope changes, then checks endpoints and intersections between affine future-cost terms and posterior width. Each selected report attains the predicted remaining cost. Earlier results with the same start but different reports may be easier.

[worlds.csv](worlds.csv) realizes both extremes for each full path. For either extreme pin the target to that value, retain all report floors and take their least curve as in [design.md](design.md). The table supplies a true time, constant rate and integrated charge on **that same curve** for each run. Since the rate exceeds the maximum recovery speed, a verified equality is the first stop. Independent elimination checks one- and two-stage results [here](check/). The general recurrence and its simplifying assumptions still need external mathematical review.

## Scope

This theorem concerns one fixed meter, a common current-independent inventory, unconstrained nominal start after the earliest permissible time and an independent bounded error box per fresh trial. Recording the end time, learning the actual rate, correlated sensor biases and a material with current-dependent accessibility all change the decision problem. The diagram and budgets describe a measurement design, with no measured improvement in capacity or cell safety.
