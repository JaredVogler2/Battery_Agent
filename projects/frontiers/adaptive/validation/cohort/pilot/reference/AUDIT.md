# Independent decision-time audit

[F20 measured check](README.md) · [Pilot theorem](../horizon.md) · [Difference from delayed fresh specimens](../../span/) · [Independent hold-out](HOLDOUT.md)

**No substantive error found in the common-origin deadline proof or tested implementations.** For the pilot assumptions a one-second command grid requires 50 specimens at a common origin. At this budget the earliest decision is $375173/2165$ s after the 330-minute target. The optimum with no specimen limit is $167551/2805$ s and first occurs at 227 specimens. The five-test result concerns a different, staggered-origin experiment. This audit does not optimize that experiment or validate a battery property.

## Test the interval cover by a different recursion

[Independent graph solver](audit.py) · [All thirteen checks](graph.csv)

Use scaled seconds divided by 7200 and charges in Ah. Write $A=0.5/0.6732$, $B=0.5/0.6868$, $j=\rho=60/7200$, $D=.020$, $d=.036$. With reference mismatch $u=.032$, the six old observations give a trimmed lower endpoint $a=3809773/8500000$ and upper endpoint $b=.968788$. The active lower member $v$ of a pair varies on $[a,c]$ with $c=b-d$. For nominal age $m$ in seconds use $x=(19800-m)/7200$. A probe with all results returned covers

$$[\lambda_m,R_m]=[(x-d+j+(1-B)D)/B,\ (x-j+(1-A)(d-D))/A].$$

Let $s$ denote the guaranteed visible true-stop horizon relative to target in scaled time. Then the decision occurs at $60+7200s$ seconds after the target. As the horizon moves earlier than $s=d-D$, the deadline condition changes each right endpoint to $R_m-w$ with

$$A w=(1-A)(d-D)+A\max(0,s)-s.$$

The answer on a fixed grid can be obtained directly by maximizing the smallest overlap. Order the commands by **increasing nominal age**, the order in which the interval cover moves from high to low charge. Begin at the first command with $\lambda_i\le c$, end at the first with $\lambda_m\le a$. Earlier commands cannot cover any required value. A later final age would have a smaller right endpoint and is dominated by this last index.

Let $S_n(i)$ be the greatest common shrink with which the high end down to $\lambda_i$ can be reached, ending on command $i$ with at most $n$ commands. Negative scores measure deficits rather than physical deadlines. For $n=1$ set $S_1(i)=R_i-c$. Then

$$S_{n+1}(i)=\max\left(S_n(i),\ \max_{k<i}\min(S_n(k),R_i-\lambda_k)\right).$$

A chain ending at $k$ needs exactly the additional overlap at its next step. Both endpoints decrease along the index order so no reversed step can help. The score is nonincreasing in $i$ by induction. At $i+1$ each old transition worsens and the new transition from $i$ is capped by $S_n(i)$. Hence the inner maximum lies at the crossing of a nonincreasing and an increasing sequence or an endpoint. Scan with a moving pointer as $R_i$ decreases. The code scales to integer edges with a common denominator. The full-grid limit is the minimum of the first coverage margin and all consecutive overlaps. Skipping a pair of adjacent grid points can only reduce the overlap across their gap. Failure to improve beyond this limit establishes saturation.

With 49 commands the optimum final score is **−0.091333… mAh**. At 50 it is **+0.091888… mAh**. This is a displacement on the $v$ axis, distinct from a charge error budget. Inverting the expression for $w$ reproduces every feasible rational time in [the pilot table](../horizons.csv), and gives infeasibility even at full observations on the 60 s grid. The recurrence uses no pilot schedule, path, bisection or endpoint rounding decisions.

## Why a policy cannot evade the graph bound

[Adversarial replay](adversary.py) · [Numerical margins](adversary.csv)

We checked the **printed decimal** alternatives in [witnesses.csv](../witnesses.csv) as exact rationals. The 51 pairs at one millisecond before the 50-command optimum still have disjoint nonempty integer hitting sets. The witness at the unrestricted optimum minus one millisecond still has an empty set. The smallest recorded excess over 100 mAh in the former is only about $8.76\times10^{-6}$ mAh. These differences are proof devices. There is no claim of physical resolution at this scale.

Use the pilot's clipped base at $a$, latest start and slowest demand with true charge plus 10 mAh, and maximum lag. For one printed reference pair subtract the two mismatch contributions to get inner targets $v,y$ with $d'=y-v>d$. The old support inequalities are reconstructed directly from [the six experimental rows](../../../physical/zhang.csv). The two alternatives use the common ramp and later catch-up in the [pilot proof](../horizon.md). Write

$$g=v+\max(0,s),\quad H=A g+j-s,\quad
z=-H-j-\rho,\quad t_c=D-d'.$$

Here $z$ is the last true stop visible at the last commitment able to use a lead at least $H$, taking all lags at their maximum. The checks give $z<t_c$, $y+z<a+D$, and the old supports allow the lower specimen to take value $g$ at $s$. The common clipping operation preserves order, the unit slope and these gap bounds. A clipped vertical shift yields each reference. The six old reports can then be realized independently by the old observation construction. Our replay checks compatibility of their lower and upper supports and the prior endpoints.

* For $x<H$ choose the latest slow draw in both worlds. At $s$ the virtual demand is below $g$, or the probe has not started. They therefore remain silent through the decision. These starts are after $z$.
* For $x>B(v+D)-j+d'-D$, at $t_c$ the earliest fast demand exceeds $v+D$, an upper bound on the high specimen there. Let $\tau$ be that high fast stop. Then $\tau<t_c$. Both alternative charges are within $D$ of one another through $t_c$. They may admit a common end despite hidden starts because $BD\le2j$.
* More explicitly, let $t_0$ be the base's latest slow stop. When $t_0\le z$, use it and the base report. Both charges lie between the base charge and that charge plus $D$. Their earliest reachable times at those charges are no later than $t_0$, by $BD\le2j$, and latest reachable times are no earlier. When $t_0>z$ and $\tau>z$, use $\tau$ with a midpoint report. The low specimen can reach the same end by the same start margin. In the remaining case $\tau\le z<t_0$ choose **any** end strictly between $z$ and $\min(t_0,t_c)$. Both fast stops are earlier and both latest stops are later, since both alternatives dominate the base. The feasible end set is continuous as start and rate vary. Charges still differ by at most $D$. The two reports can agree and neither is visible at the commitment.
* Thus every base observation, including silence, is matched through the last useful commitment. A later change of policy can commit only to a lead below $H$. Such probes remain silent. Exact stamps and maximum lags suffice as admissible adversarial choices. Even a policy with full access to receipt times gains no information on these paths. A channel broadcasting live current, actual start or a verified **physical** stop before packet arrival would change the proof.

The independent checker computes those inequalities at the two sides of each printed integer requirement. Demand at a fixed time is monotone in command age, extending each boundary check to every command on that side. This complements the [direct trajectory replay](../witness.py) without reuse of its root-solving code.

## Arrival, box and gate checks

[Polygon checker](boxes.py) constructs separate linear half-planes for actual charge $q$, actual end offset $t$, the stamp box, the charge box, and $-x-j+Bq\le t\le -x+j+Aq$. With a received message, also require $\text{receipt}-\rho\le t\le\text{receipt}$. Enumerate all vertices plus intersections with $t=0$. On this split polygon the minimum of $q-\max(0,t)$ and maximum of $q+\max(0,-t)$ are vertex values. These match [gate.py](../gate.py) without receipt constraints and [decision.py](../decision.py) with them on all 90 exact cases. Receipt tightened 35. At receipt equality the packet must be included. One millisecond earlier the pending bound still includes the constant-inventory case. Pending is safe only if all messages due by then would be available.

For the standalone minimum deviation in [gate.py](../gate.py), let $q$ move over feasible charges. Both extreme end functions are nondecreasing with slope between zero and $1/r_-$ in consistent units, even when clipped by the stamp. Since $r_->L$, the extremal inequalities binding a reference reduce to its value at the latest end of the smallest charge and the earliest end of the largest charge. Along the line connecting those two points, continuity gives a feasible charge within the discrepancy band. This proves the two point constraints are sufficient in addition to necessary. Comparing each lower extension to every upper constraint yields the reported half-gap formula. It assumes independently variable errors and a fresh specimen for every probe.
