# First stops under specimen variation and finite end precision

[Summary](README.md) · [Physical checks](evidence.md) · [Rational implementation](planner.py)

## What a report constrains

Let $F$ be a common reference and $F_i$ the unspent accessible charge of a fresh specimen. Each is nondecreasing on nonnegative ages, in $[0,Q]$, Lipschitz with constant $L$, and has free initial value. Assume

$$
\sup_t |F_i(t)-F(t)|\le u_i .
$$

The simultaneous departures are unrestricted inside these bounds. Every report uses a different specimen. Neither the charges already drawn nor the actual discharge rate change this unspent trajectory. A trial ends at the **first** meeting of the specimen with cumulative demand. Equality at zero ends the trial. The aim is to bound $F(T)$. Estimating the charge of one more random or worst-case specimen is a different task.

For fast demand with $r_->L$ use [the parent meter](../endpoint.md). Actual start lies in $h\pm\delta$, actual constant rate in $[r_-,r_+]$, and integrated charge in $z\pm e$. An optional reported end age $s$ has error at most $\eta$. These are independent deterministic intervals in each trial. Put $s_\pm=s\pm\eta$ or use infinite limits without a stamp. Form

$$
 l=\max(0,z-e,r_-(s_--h-\delta)),\qquad
 c=\min(Q,z+e,r_+(s_+-h+\delta)).
$$

Reject $l>c$. Define the latest feasible end at $l$ as $w=\min(s_+,h+\delta+l/r_-)$ and the earliest at $c$ as $v=\max(s_-,h-\delta+c/r_+)$. For specimen $i$ the update on the **reference** is exactly

$$
 F(w)\ge l-u_i,\qquad F(v)\le c+u_i .
$$

The fast-endpoint proof in [endpoint.md](../endpoint.md) gives the same inequalities on $F_i$ with $u_i=0$. Necessity follows immediately. For sufficiency take the minimum of $Q$, $F(t)+u_i$ and $c+L(t-v)_+$. The last cone stays above $F(t)-u_i$ by the second inequality. At $w$ the first two terms meet the floor and the last term is at least $c\ge l$. This specimen is permissible and meets the original report including any timestamp. Previous observations require all their anchors, and caps still apply to specimen readings. In particular, the allowance $u_i$ never loosens the meter or time interval.

### Why charge error is different

Take $T=1,Q=10,L=5$, exact rate 10, start 0.5 and $u=1$. A reference identically zero and a specimen identically one yield a charge of one, end age 0.6. A second world with reference $\min(4,2+5(t-0.6)_+)$ and a specimen one unit below it gives exactly the same charge and end age. Their targets are 0 and 4. Treating the mismatch as ±1 extra charge error and no curve variation, even **without** a timestamp, allows charge at most 2, end at most 0.7 and target at most 3.5. It would wrongly discard the second world. A vertical discrepancy can change when the stop occurs.

### Slower tests and strictness

[Crossings](crossings.py) also handles arbitrary positive rates with exact start and rate, charge interval $[l_i,c_i]$ and possibly no finite upper bound. It uses the [parent prefix proof](../first-stop.md) with two changes. Put $d_i(t)=r_i(t-h_i)$ and $T_i=h_i+l_i/r_i$. An upper reference anchor $(s,y)$ allows lower prefix $i$ iff

$$
 y+u_i\ \ge\ l_i-\min(L,r_i)(T_i-s)_+,
$$

strict when $s<T_i$ and $r_i\le L$. For every finite upper choose an instant $s_j\in[T_j,h_j+\min(c_j,Q)/r_j]$ whose elevated anchor $(s_j,d_j(s_j)+u_j)$ passes all those tests. Check $l_i\le Q$. The reference can be the minimum of the elevated cones, any compatible target anchor and $Q$. For each specimen take the minimum of $F+u_i$, $Q$ and its own original, unelevated stop cone if present. This last cone lies above $F-u_i$ because the corresponding elevated cone is in $F$. It independently permits its own prefix since $s_i\ge T_i$. Thus every selected upper can be realized with a first stop no later than its witness. Necessity uses the actual first stops. Strict endpoints survive each finite minimum.

The implementation reuses the parent's piecewise interval calculations. The formal line intercept shifts to $h_i-u_i/r_i$ for the upper test, the lower threshold becomes $l_i-u_i$ and the **actual** $T_i$ stays fixed. For instance at $r=L=1$, cap 1, common start zero, exact returns 0 and 1 are incompatible at zero mismatch. Any positive allowance on the second curve permits them, as checked by first-stop replay. This arbitrary-rate result concerns inversion only. The adaptive theorem below uses fast trials and a closed prior of point anchors.

## Finite adaptive reduction

Now take a constant $u$ for future tests. Previous point anchors on $F$ define a nonempty band with least curve $P$, greatest curve $R$ and target interval $[a,b]$. Prior tests can have other tolerances if converted to valid reference anchors. Assume the unperturbed common-report criterion depends only on the two target values and the meter, regardless of the enclosing prior. This is the [charge-only theorem](../sequence.md) or the [independent end theorem](../endpoint.md) under its additional error condition. For the identical-specimen planning problem write $V_n(a,b)$ for minimax posterior diameter after at most $n$ tests.

**Pair reduction.** Two reference targets $z\le y$ at distance at most $2u$ can always share a report. Use a curve $G$ inside the band with target their midpoint, the same specimen $G$ in both worlds, and shift the reference down or up by half the distance, clipped to $[P,R]$. For $y-z>2u$ they can share a report iff the ordinary problem permits a common report at targets $z+u,y-u$.

* Necessity follows because the two actual specimen targets bracket the inner pair, and a single fast report with no prior gives an interval of possible targets. The ordinary prior-independent criterion then applies.
* For sufficiency let ordinary curves $G_1,G_2$ in the old band attain the inner targets with a common report. Use those exact specimens and the two references $\max(P,G_1-u)$ and $\min(R,G_2+u)$. Both references belong to the band, attain $z,y$ and meet the discrepancy bounds. Every old report is still possible with its own specimen by the update proof.

When a policy guarantees a diameter on a band, it also guarantees that diameter on any sub-band. A report can leave a pair as its endpoints or can leave a larger interval containing it. Thus for a fixed trial it suffices to require that **every** pair sharing a report is within the next policy's reach. Conversely, any pair outside that reach can be retained in some report. Induction from zero remaining tests gives an interval-only game using the pair criterion, including for noisy end stamps. This argument needs no selection of an entire transcript in advance. For each final endpoint the final prior and specimen construction realize the complete transcript.

By the pair reduction, for proposed final diameter $d\ge2u$, a pair wider than $2u$ passes the continuation test exactly when the corresponding inner pair passes it at $d-2u$. Pairs no wider than $2u$ already pass. For $d<2u$ a pair of width $\min(b-a,2u)$ persists through every trial. Hence

$$
V_n^{(u)}(a,b)=
\begin{cases}
 b-a & b-a\le 2u,\\
 2u+V_n(a+u,b-u)& b-a>2u .
\end{cases}
$$

This is an equality of optimal costs. After an actual report, update the whole reference band before reducing the new target interval. A particular shifted report might conflict with old anchors away from $T$ in the identical-specimen problem. The proof requires the existence of a shared report, never that its numerical value survives the reduction.

## Deciding a requested width at any allowed clock accuracy

Work in the ordinary inner problem from here on. Reuse $a,b,d$ for its endpoints and requested diameter. Write

$$
A=L/r_-,\quad B=L/r_+,\quad H=A-B,\quad j=L\delta,\quad
D=2e,\quad C=D+2L\eta,\quad x=L(T-h).
$$

Require $0<B\le A<1$, $T\ge2\delta+Q/r_-$, $h\ge\delta$ and, for a stamped meter, $e\le r_+\delta$. No stamp means $C=\infty$. Define the [established floors](../endpoint.md)

$$
f(b)=\max\bigg(D,\frac{Hb+2j+(1-B)D}{1+H}\bigg),\quad
f_0(b)=\max\bigg(D,\frac{Hb+2j+(2-A-B)D}{2-B}\bigg).
$$

Ignore goals already met. A strict reduction requires $d\ge\min(f(b),\max(f_0(b),C))$ by the persistent pair ending at $b$. What follows decides all remaining finite-budget cases, including when the [older two-policy comparison](../endpoint.md) leaves an interval.

### Active constraints

For $v\le y$ define

$$
\begin{aligned}
X(v,y)&=y-(1-B)v-j-(1-B)D,\\
Y_1(v,y)&=v-(1-A)y+j+(1-A)D,\\
Y_2(v,y)&=\{(1-B)v-(1-A)y+(2-A-B)j+(1-A)(1-B)D\}/H .
\end{aligned}
$$

$Y_2$ is used only for $H>0$. Suppose a remaining policy can cover precisely the intervals $[v,y]$ with $y\le G(v)$, where $G$ is continuous piecewise affine, slopes in $[0,1]$, and $G(v)\ge\min(b,v+d)$. Initially $G(v)=\min(b,v+d)$. End the stored graph at the first $p_b$ reaching $b$. For $v<p_b$ write

$$
X(v)=X(v,G(v)),\qquad
Y(v)=
\begin{cases}
\max(Y_1,Y_2)(v,G(v)) & G(v)-v<C,\ H>0,\\
Y_1(v,G(v)) & \text{otherwise}.
\end{cases}
$$

Indeed the next test must prevent common reports for any gap **strictly larger** than $G(v)-v$. Up to gap $C$ the blind pair test applies. Above $C$ the exact-end pair test applies. Expanding these tests as in [sequence.md](../sequence.md) gives exactly $Y(v)\le x\le X(v)$. At a gap equal to $C$, only larger gaps matter, so use $Y_1$. If $H=0$ the additional blind condition is $G(v)-v\ge2j+(1-B)D$ when the gap is below $C$. The floor test already guarantees it. In every case the active lower bounds are at most $X(v)$. For the exact test use $G(v)-v\ge f_0(G(v))$, and when the blind constraint applies also $d\ge f(b)$. The start restriction $x\le L(T-\delta)$ can be imposed at the end. The active $Y_1$ is at most $Ab+j$. Substituting the blind floor into $Y_2$ bounds it by $[Ab+(1-A-B)j-A(1-B)D]/(1+H)\le Ab+j$.

### A backward minimum replaces convexity

$Y_1$ rises with slope at least $A$. When present, $Y_2$ rises with slope at least one. Because $G(v)-v$ cannot increase, introducing the additional requirement as $v$ grows can give an upward jump. The inverse $I$ of $Y$ joins the jump by a **horizontal** segment. Equivalently $I(x)$ is the rightmost $p\le p_b$ such that $Y(v)\le x$ for every $v<p$. Use $p_b$ for values above the range. The inverse is continuous with slopes in $[0,1/A]$.

A target interval $[z,y]$ with $y>G(z)$ qualifies after one more test iff some $x$ passes all constraints at $v\in[z,p)$, where $p$ is the first point with $G(p)=y$. The last lower bound involves $Y(p^-)$ because a strict loss needs $G(v)<y$. A failed weak inequality at any such $v$ permits a larger shared child pair by continuity on the active branch. This proves necessity. The same inequalities exclude every failing pair and prove sufficiency.

Let $S(z)=\min_{z\le v\le p_b}X(v)$. The new reach is exactly

$$
G_{\rm new}(z)=G\big(I(S(z))\big)
$$

up to saturation, and $b$ beyond $p_b$. To see why looking all the way to $p_b$ is valid, any feasible $p$ needs $Y(p^-)\le X(v)$ for $z\le v<p$. For **all** later $v\ge p$ it holds automatically since $Y(p^-)\le Y(v)\le X(v)$, using a left limit at the last endpoint. Conversely, choosing $x=S(z)$, clipped down to the maximum allowed start parameter, works until $p=I(S(z))$. This $p$ is at least $z$. Flat pieces of $G$ cause no ambiguity since only $G(p)$ is requested.

The suffix minimum $S$ is continuous, piecewise affine, nondecreasing and has slopes at most $B$, as $X'=G'-(1-B)\le B$. Thus the new reach has slopes in $[0,B/A]$ and dominates $G$. This completes induction without assuming that the reach stays concave. A right-to-left scan constructs $S$ by cutting each segment at the current running minimum. The implementation inserts intersections with the outer function's knots at each composition. A rational proposed goal receives an exact pass or fail. Bisection in the goal gives certified brackets. The method avoids claiming a closed formula for all optimal widths.

### Two-trial certificate

Use $Q=100,L=140,T=4/5$, rates 170 to 250, $\delta=1/20$, exact charge, $\eta=3/25$, $u=2$ and no old data. Units are hours and points. These settings were selected after searching for a case with a strict gap in the old bounds. They are a mathematical stress test. The [old bounds](intermediate.csv) on the inner problem shifted by four give 35.519553 to 36.359081. The exact two-trial goal is

$$
d_*=\frac{57477026}{1598425},\qquad h_*=\frac{108893}{263270}\ {\rm h}.
$$

The inner interval is $[2,98]$. Put $s=d_*-4<C=33.6$. Starting with width $s$ and adding one trial gives the following exact inner reach knots.

| $v$ | $G_1(v)$ |
|---:|---:|
| 0 | 5699193/94025 |
| 708257/63937 | 256298/3761 |
| 4116757/63937 | 98 |

Write $m=G_1(2)=5827067/94025$ and $p=4116757/63937$. The first action $x_*=L(T-h_*)=203446/3761$ satisfies $x_*=X(2,m)=Y_1(p,98)$. The suffix criterion passes at equality. In particular $98-p>C$, so the upper child's boundary uses the exact-end inequality.

For any $x\ge x_*$ the pair $[2,m]$ can share a report, and for $x\le x_*$ the pair $[p,98]$ can share one. These are the two equal-end constructions in [endpoint.md](../endpoint.md). Each retained inner interval $[a',b']$ requires at least $s$ at the last trial. Indeed

$$
X(a',a'+s)=\max(Y_1,Y_2)(b'-s,b').
$$

The lower branch ties $Y_1$, the upper ties $Y_2$. Decreasing $s$ decreases the left side and increases both right-side terms, while $s<C$ keeps the blind condition active. Adding four back proves the matching lower bound for every schedule.

### Independent continuous check

[Crosscheck](crosscheck.py) uses the parent review's [exact Fourier–Motzkin engine](../check/enumerate_lp.py), separately encoding the physical constraints. In each world use a true stop time $t_i$, delivered charge $q_i$ and reference level $f_i$ at that time. Require

$$
h-\delta+q_i/r_+\le t_i\le h+\delta+q_i/r_-,\qquad
|f_i-q_i|\le u,\qquad |q_1-q_2|\le2e,\qquad |t_1-t_2|\le2\eta .
$$

Omit the last condition without timestamps. Enforce cap, monotonicity and slope between $(T,z_i)$ and $(t_i,f_i)$, enumerating the two time orders in each world. A permitted reference segment extends by constants, and a clipped vertical shift gives a specimen attaining $q_i$. Demand is faster than recovery, so the equality must be first. Eliminate all variables except $h,z_1,z_2$. Intersect with each segment's region of strict child loss and project again onto $h$. These [forbidden intervals](clock_check.csv) cover every permitted first start except $h_*$. The two active second-stage intervals also have their own singleton winning starts. This checks each transition using physical coordinates. The multi-step check takes the preceding reach knots as input. Additional tests compare the exact-end and blind decisions to the [separate affine-envelope algorithm](../sequence.py).

### Using the planner

~~~python
from fractions import Fraction as R
from planner import Band, Game, Meter, Trial, observe

m = Meter(147, 153, R(1, 60), R(1, 4))
game = Game(65, 100, R(27, 20), m, eta=R(1, 60), mismatch=1)
band = Band(65, 100)
interval = band.limits(game.target)
lower, policy = game.budget(interval.low, interval.high, 4)
goal = policy.width

# After an actual pair of observations, update by calling this function.
def next_trial(band, policy, measured_charge, measured_end_age, remaining):
    trial = Trial(policy.start, m)
    band = observe(band, trial, measured_charge, game.mismatch,
                   measured_end_age, game.eta)
    interval = band.limits(game.target)
    return band, game.decide(interval.low, interval.high, remaining, goal)
~~~

Supply an integer, fraction or decimal string for each scalar. A missing start on a passing decision means the interval already meets the goal. If a report is inconsistent, check the physical assumptions, metadata and instruments before using the calculation further.
