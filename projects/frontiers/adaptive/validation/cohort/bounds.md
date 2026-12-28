# A common recovery clock changes the rate of learning

[Definitions](pair.md) · [Proof with charge and start errors](pathcheck/) · [Many-test implementation](general.py) · [Staggered recovery origins](stagger.md)

Use the monotone, bounded-speed, fresh-specimen model of the [pair proof](pair.md). Retain the old anchor band. All specimens begin recovering together. Trials may overlap. A policy can use every received result and the absence of other results. The objective is worst-case diameter of the reference at $T$ after all data arrive. There is no other measurement channel. Here $[a,b]$ and $d$ always refer to the trimmed interval and inner goal. Cap at $w=b-a$ and add $2u$ to return to reference widths. When the original width is at most $2u$ it can persist unchanged.

## Bounds for arbitrary budgets

Permit actual start $h\pm\delta$, integrated charge within $e$, and an exact end stamp, all revealed only at true end plus lag $\tau$. The commitment must be made by $h-\delta$ and $h\ge\delta$. Assume $e\le r_+\delta$ and $K=LT\ge Ab+2j$. Define

$$
 A=L/r_-,\quad B=L/r_+,\quad \rho=L\tau,\quad j=L\delta,\quad D=2e,\qquad
 C=2j+(2-A-B)D,\quad K_0=(1-A)b-2j-(2-A)D .
$$

For $n$ trials let $k=(B/A)^n$, $t=(1-k)/(A-B)$, using $t=n/A$ when $A=B$. Put $R_n=1+(2-A)t$. Let $V_n$ be the trimmed price for the common origin. Write

$$
 f=\max\{D,[(A-B)b+C]/(2-B)\},\quad
 P_n=\frac{b-ka+tC}{R_n},\qquad
 Z_n=\frac{b-k(K_0-\rho)+tC}{R_n+k}.
$$

**Theorem 1.** If $w\le f$ the full prior width can persist. Otherwise

$$
 \max\{f,\min(P_n,Z_n)\}\le V_n\le P_n .
$$

For $n=1$ the price is exactly $P_1$. For any $n$ the bounds coincide if $a\ge K_0+P_n-\rho$. This is sufficient, without claiming necessity. Whenever this holds the best fixed schedule is optimal even allowing arbitrary adaptation to every arrival. The coincidence extends to an independent timestamp error $\eta$ if $D+2L\eta\le P_n$, using the [single-batch gate](../review/theory.md). The lower bound grants exact stamps and exact fixed lag. If actual reporting delays may vary in $[0,\tau]$, the worst case includes a constant delay $\tau$.

**Proof.** With leads $x=L(T-h)$ the required intervals for nominal decisions at each $v\in[a,b-d)$ are

$$
 Y(v)=Av-(1-A)(d-D)+j,\qquad X(v)=Bv+d-j-(1-B)D .
$$

A fixed batch must hit every $[Y(v),X(v)]$. Starting at $a$, choose the largest permitted $x$ up to $X(v)$ and advance to $[Bv+(2-A)d-C]/A$. No useful lower lead exceeds $Ab+j$ so the available lead range suffices. After $n$ moves the last attainable left endpoint before saturation is $ka+t[(2-A)d-C]$. It must reach $b-d$. This gives the upper price $P_n$ by [fixed-batch optimality](../review/theory.md). The [persistent-pair test](../endpoint.md) gives $f$.

For the causal lower bound use the [single-path argument](pathcheck/#why-feedback-cannot-help-on-the-upper-subinterval) with

$$
 c=\max(a,K_0+d-\rho).
$$

On **one** base transcript every interval with $c\le v<b-d$ must be hit. For each such $v$, two alternative histories can be kept consistent with this base until the last useful commitment time for that particular $v$. The alternatives for different $v$ need not all agree after the first of these times. Only decisions already made are counted. The construction uses the latest slow demand, an upward-biased reading, and alternative charge errors and times that reproduce both arrivals and silence. It does not require a lower bound on the size of the old band away from the target beyond that implied by the slope and endpoints.

Thus $b-kc+tC\le R_n d$. If $c\ge b-d$ this necessary inequality is automatic from $d\ge f$, by iterating from $b-d$. Substitution gives the stated lower price. The proof needs access only to useful lead ranges for the upper bound. A looser timestamp cannot invalidate the lower bound since additional information only helps. This lower bound may be weak for small budgets. The [two-trial result](pair.md) and the serial lower bound can both be stronger.

## Leading constant at known rate

Consider exact start and charge, known fixed current $r$, $A=B=L/r$, $K\ge Ab$ and any fixed $\rho\ge0$. Put

$$
 b_*=\min\left(b,\frac{K-(1-A)\rho}{A(2-A)}\right),\qquad
 c_*=\max(a,(1-A)b_*-\rho).
$$

**Theorem 2.** The sharp leading constant for one recovery origin is

$$
 \lim_{n\to\infty} n V_n = \frac{A(b-c_*)}{2-A}.
$$

For a nondegenerate trimmed prior this is positive. The full reference diameter exceeds the irreducible specimen width by order $1/n$. In comparison, new clocks on demand allow $w(A/2)^n$ above that width by [classical search](../review/sources.md). For a sufficiently early start, zero lag and $a=0$, feedback on a single clock cuts the leading constant of a fixed batch by a factor $A$. There is no claim of exponential resolution in a simultaneously recovering population.

### Finite access lower bound

With $R_n=1+n(2-A)/A$, Theorem 1 gives $V_n\ge\min(w/R_n,(Ab+\rho)/(R_n+1))$. There is another lower bound

$$
 V_n\ \ge\ \min\left\{\frac{w}{R_n},
 \frac{A(2-A)b-(1-A)K+\rho}{A(2-A)R_n+1}\right\}.
$$

Use the same base-trajectory argument with

$$
 c=\max(a,\min(c_0,c_T)),\quad
 c_0=(1-A)b+d-\rho,\quad c_T=\frac{(1-A)K-\rho+d}{A(2-A)}.
$$

We need only check $c<c_0$. Then $K<b-(1-A)c_0$ by $c_T<c_0$. Hence $s=K-Ac<b-c$. Even after clipping the constant $c$ to the old band, the earliest possible end of any assay on it is no earlier than $c/r$. Indeed that band includes $c$ at $c/r$ since its upper edge there is at least $b+u-s$ and its lower edge is at most $a-u$. A start at zero meets it precisely then by strict speed dominance.

For $v$ in the active interval, the last useful commitment can see only stops with lead at least $Y(v)+\rho$. If $Y(v)+\rho>s$, no report is possible by then on the base trajectory or either alternative from the path proof. Both alternatives lie above or on the clipped base. Otherwise when $Y(v)+\rho<s$,

$$
 (1-A)v+(2-A)d-\rho<c,
$$

by $c\ge c_T$. The alternative histories still agree with the base until this cutoff, with room to enlarge the gap slightly. In the known-rate, exact-meter case every earlier miss gives the same end in the two alternatives, independently of its arrival relative to the cutoff. A finite covered union is closed, so coverage for the strict cases includes the isolated equality by continuity. Apply $b-c\le R_n d$ as before. Combining these two lower bounds and taking limits yields the lower half of Theorem 2.

### An upper bound using only arrival flags

First suppose $p=Ab+\rho$, $e_*=(1-A)b-\rho>a$ and $K\ge p+Ae_*$. At age $T-Ab/L$, note which pilot results have arrived. Pilot index $z$ means start lead $p+Az$. A report by that age implies $q\le z$, so the trimmed upper endpoint is at most $p+z$. A pending report implies $q>z$ and the trimmed lower endpoint is at least $z$, even if the end will be after $T$, since $x\ge Ab$. These are inferences about the possible **final** report, available now from a single Boolean. The untrimmed bounds are obtained by adding $u$ to the upper and subtracting $u$ from the lower.

Place $m-1$ pilot thresholds equally between $a$ and $e_*$, excluding the endpoints. Take $a$ as an automatic lower bound and $e_*+p=b$ as an automatic upper bound. Use the first threshold that has returned and the preceding pending threshold, or the corresponding automatic endpoint. The remaining width is at most $p+(e_*-a)/m$ even if flags are out of order. Independent specimen departures can make the flags nonmonotone. A contradictory trim is already small enough. Every fixed resolving start for this bracket can wait until the decision age because its lead need not exceed $Ab$. With $m\to\infty$ and $m/n\to0$ this construction attains the desired leading constant.

For completeness, [probes](general.py) also supports hidden rates. Set $e_*=B[(1-A)b-\rho]/A$ and use leads $p+Az$. A returned flag gives upper bound $p+(A/B)z$ and the pending lower bound is unchanged. With $N=n-m+1$ remaining trials put $\lambda=(B/A)^{N+1}$. Take $z_0=a$, $z_m=e_*$ and $z_i=\lambda z_{i-1}+c'$ for a common offset $c'$ determined by the endpoints. This equalizes the untrimmed-by-prior fixed cost in the sense that the numerator

$$
 p+(A/B)z_i-(B/A)^N z_{i-1}
$$

is constant for all adjacent brackets. Each bracket has width at least $p$ and upper endpoint at most $b$ so no cap is needed. The computed fixed schedule for the actual intersection may use fewer trials. This gives a feasible finite bound whenever the pilot ages are accessible. No leading-constant claim for hidden rates is made here.

### Short access

If $c_*=a$, the fixed upper bound suffices. If $a<c_*$ and $b_*<b$, split the task. Run a fixed block at the top of the range concurrently with the pilots. Use the pilot construction on $[a,b_*]$ with decision lead $Ab_*$ and $e_*=(1-A)b_*-\rho$. Then $Ab_*+\rho+Ae_*=K$, so all pilots can start. The pilots give conditional bounds on any posterior portion in the lower range, even when the full posterior could also contain higher levels.

With $k$ upper starts, set $d_h=A(b-b_*)/[k(2-A)]$. Use leads $Ab-d_h-i(2-A)d_h$ for $i=0,\ldots,k-1$. They cover every required level $v\in[b_*-d_h,b-d_h]$. This includes an overlap of $d_h$ across the cut. For $d$ equal to the larger of $d_h$ and the lower-block price, any final interval wider than $d$ either has a left endpoint at least $b_*-d$ and is ruled out by the upper block, or has a portion of width above $d$ below $b_*$, ruled out by the lower block. The latter uses connectedness of the posterior at $T$.

Let $k/n\to(b-b_*)/(b-c_*)$ and use a growing sublinear number of pilots in the lower block. The two costs have equal leading constants. This proves the matching upper bound, including late access and lag. [Finite examples](availability.csv) use $a=0,b=1,L=1,r=10,\rho=0$ with $T=0.20$ or $0.12$. They illustrate convergence using explicit allocations. Small budgets revert to a fixed batch whenever the candidate has no advantage.

## What the theorem assumes about a battery

A cell whose rate can be read while current is flowing can leak extra information to the planner. A controller may also know a more precise actual start, or a changing load could affect inventory itself. Then this information game may be wrong. The no-feedback results require silent channels apart from arrival, adversarial error bounds and independent fresh specimens. They do not imply that repeated cycling of one physical cell supplies independent histories. The asymptotic statement subtracts the irreducible $2u$ first and assumes a known rate with perfect metering. It is a mathematical benchmark.
