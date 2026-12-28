# How much uncertainty can a fresh specimen remove?

F20 · [Working planner](planner.py) · [Results](README.md) · [Any-speed inverse](first-stop.md)

The aim is to estimate the unspent inventory at a common age $T$. The experiment actually measures charge delivered up to a later or earlier endpoint. The design variable is the **start** of the test. The guarantee is an interval diameter, in percentage points, under deterministic bounds. A midpoint estimate has half that worst absolute error. No probability or independent noise distribution is assumed.

## 1. Which reports are possible?

First assume $F$ is common to all currents and meets the [monotonicity, slope and first-stop assumptions](first-stop.md). Each actual start may differ from its nominal $h$ by up to $\delta$ hours, with $h\ge\delta$. The constant rate lies in $[r_-,r_+]$ where $r_->L$. The absolute error in the final integrated charge is at most $e$. All values in each error box are allowed separately for each trial. A shared calibration error across trials or charge computed from an erroneous current and clock can require a different model.

For fixed actual start and rate $r$, $F(h+q/r)-q$ is strictly decreasing in $q$. Hence the stop is unique, continuous in start and rate, nondecreasing in start and nonincreasing in rate. For example, increasing $h$ by $u$ changes the stop by at most $Lu/(1-L/r)$, by evaluating both fixed-point equations. The attainable charges for a single curve form an interval.

Let $l=\max(0,z-e)$ and $u=\min(Q,z+e)$ for a reported $z$. If $l>u$ reject. A stop in the band is possible precisely when

$$
F(h+\delta+l/r_-)\ge l,\qquad F(h-\delta+u/r_+)\le u.
$$

The first guarantees that the latest, slowest trial reaches the lower charge. The second bounds the earliest, fastest trial. Continuity supplies an admissible combination in between.

Each observation therefore adds a floor and a ceiling at known times. We can also use direct point intervals. For any floor $(s,y)$ and ceiling $(v,x)$ check $y\le x+L(s-v)_+$. This is sufficient as well as necessary. The least curve is the maximum of zero and all $y-L(s-t)_+$. The greatest is the minimum of $Q$ and all $x+L(t-v)_+$. Both satisfy all anchors if the checks pass. [retime.py](retime.py) implements these formulas exactly as Band. This class of priors is preserved after each observation.

## 2. A sharp one-trial minimax result

Let the old possible interval for $F(T)$ be $[a,b]$, with width $w=b-a$. Put $s=T-h$, $A=L/r_-$, $B=L/r_+$, and $D=2e$. For a consistent report the new interval is precisely the old one intersected with $[g(l),k(u)]$, where

$$
g(q)=q-(Aq-L(s-\delta))_+,\qquad
k(q)=q+(L(s+\delta)-Bq)_+.
$$

Both functions are increasing. Extend their definitions to real arguments for the algebra. Their inverses are

$$
g^{-1}(y)=y+\frac{(Ay-L(s-\delta))_+}{1-A},\qquad
k^{-1}(y)=y-\frac{(L(s+\delta)-By)_+}{1-B}.
$$

**Theorem.** The maximum remaining width over every permitted report equals

$$
W(h)=\max\left[
 \min\{b,k(g^{-1}(a)+D)\}-a,\quad
 b-\max\{a,g(k^{-1}(b)-D)\}
\right].
$$

At least one worst case keeps an old endpoint. The code returns a report attaining the bound.

**Proof.** Write $m,M$ for the smallest and largest true stops possible under the old prior and trial error box. They are attained by the least and greatest curves at the respective clock and rate extremes. Fixing $F(T)=y$ adds both an upper and lower anchor. The projected interval of true stops then has endpoints

$$
m_y=\max\{m,k^{-1}(y)\},\qquad M_y=\min\{M,g^{-1}(y)\}.
$$

This follows either by evaluating the new extremal curves or intersecting the old stop interval with the two new point inequalities. All intermediate stops are possible by interpolating the curves and the trial settings continuously. This argument incorporates the cap and all previous reports, including constraints away from $T$.

Two values $a\le y_1\le y_2\le b$ can produce the same report exactly when $m_{y_2}-M_{y_1}\le D$. Because $m\le M_{y_1}$ and $m_{y_2}\le M$, this reduces to $k^{-1}(y_2)-g^{-1}(y_1)\le D$. If the intervals overlap choose $m_{y_2}$ as a shared true stop. Otherwise report the midpoint between the nearest true stops.

Thus the largest possible separation at a given $y_1$ is $\min(b,k(g^{-1}(y_1)+D))-y_1$. Before it hits the cap this is convex in $y_1$ by composition of increasing convex functions. After clipping it decreases. Its maximum therefore uses $y_1=a$ or the first point giving $y_2=b$, giving the stated formula. If even $a$ reaches $b$, the whole prior width persists. This proves attainability for each prior, including one with many past observations.

**Instrument with uncertain actual rate.** Before clipping at $w$, the two expressions are the maximum of at most eight affine functions of $s$. Expand both positive parts using the increasing outer functions. The maximum is convex and piecewise linear, so evaluate pair intersections and the boundary $s=T-\delta$, allowing nominal starts later than $T$. For $L=0$ the width is constant. The implementation also tries the center to resolve ties. This solves the **one-trial** problem. Two intervals of equal width in different locations can have different prospects on the next trial when the actual rate is uncertain.

## 3. Known, selectable demand

When $r_-=r_+=r$ set $c=L/r$, $d=r\delta$ and $p=r(T-h)$. The last quantity is the charge the nominal demand would use by the target. Write $R=\max(p-a,b-p)$. Then

$$
W(p)=\min\left(w,\ D+c\max\{0,R+d-D,2d-D\}\right).
$$

To verify this directly, expand the theorem's two unclipped terms. In addition to the three terms inside the maximum, the expansion includes $(R-w+d)/(1-c)$. If $D+c(R+d-D)\ge w$, clipping already gives $w$. Otherwise the extra term is smaller than $R+d-D$. This gives the formula, even for a target outside the possible stop window.

Minimize $R$ by taking $p=(a+b)/2$ or, if necessary, the largest feasible value $r(T-\delta)$. With no timing or meter error and a feasible midpoint, a full reading contracts the worst width by the exact factor $L/(2r)$. Keeping only whether the reported charge reached $p$ gives the two one-sided bounds $g(p-e)$ and $k(p+e)$. At a feasible midpoint the worst width from that sign alone is

$$
\min(w,w/2+e+c(d-e)_+).
$$

The negative outcome may have an open boundary. Its supremum suffices for interval diameter. A prior value $F(T)=p$ permits the exact mid-charge stop under nominal timing. The positive branch attains the width. A binary comparison uses less information than a charge measurement.

**Choosing a rate.** The optimized width for a fixed $r$, before clipping, is

$$
D+L\max\{0,\delta+(w/2-D)/r,\ 2\delta-D/r,\ 2\delta-T+(b-D)/r\}.
$$

The last term covers early targets. The four lines in $1/r$ can be optimized exactly over any closed permitted interval above $L$. With full access to midpoints and $w\ge2D$, one minimizer for $\delta>0$ is $w/(2\delta)$ clipped to the permitted rates. One term falls as $r$ increases and one rises. With $w<2D$ the slowest permissible rate is optimal, with possible ties. For zero drift the fastest rate is always an optimum. Increasing current buys little when uncertainty in the time origin dominates the error.

**Sequential guarantee.** Suppose $T\ge\delta+Q/r_{\min}$ so all midpoints are feasible at all permitted rates, and demand is known for every trial. For any prior the best one-trial width is then a nondecreasing function of $w$ alone. After an observation the class of priors is unchanged and its new width is known. By induction, repeatedly minimizing the one-step worst width solves the finite-horizon problem for a fixed number of fresh specimens and the same available instruments. Each adversarial report in the construction leaves a nonempty prior, so a single real curve can account for the entire resulting history. This is a worst-case result for deterministic designs. It excludes trial duration, cost and specimen-to-specimen mismatch from the objective.

## 4. Uncertain rate response of the material

The [published rate controls](rates/) challenge the assumption of a common curve. For **known** rates replace it with $F(t,r)$, where the loss caused by increasing demand is nonnegative and at most $\rho$ points per point/hour of increase. The slope limit in time remains $L$. The new prior consists of surfaces satisfying

$$
F(t,r)-F(v,j)\le L(t-v)_++\rho(j-r)_+.
$$

This model allows the rate loss to vary with time. It needs a defensible bound at every relevant time and rate. It does not describe current history or a release rate modified by time under load. A fitted lower bound on $\rho$ cannot justify using that number as an upper limit.

The right side is a directed distance satisfying the triangle inequality. Checking every floor against every ceiling with this distance is sufficient by the same extremal-cone proof. At any given rate the projection to a time curve shifts each floor down and each ceiling up by the corresponding rate cost. Intersections with these shifted constraints are exact because any allowed section can be extended by the same cones. [surface.py](surface.py) implements the section and verifies feasibility.

For target $F(T,r_0)\in[a,b]$ and trial rate $r>L$ put

$$
x=\rho(r_0-r)_+,\quad y=\rho(r-r_0)_+,\quad E=x+y,\quad
a'=a+x,\quad b'=b-y.
$$

The stop imposes $[g(l)-x,k(u)+y]$ on the target. Apply the two-value proof with $g^{-1}(a')$ and $k^{-1}(b')$ in place of the original endpoint inverses. If $E\ge w$, the original endpoints can give a common report. Otherwise the width is the old calculation on $[a',b']$ plus $E$. In both cases

$$
W=\min(w,D+E+c\max\{0,\max(p-a',b'-p)+d-D,2d-D\}).
$$

Aim at the **shifted midpoint** $(a'+b')/2$, subject to the start limit. For example, if measuring faster than the reference, plan for less recoverable charge and start later. Select the smallest width over the finite set of permitted instruments. With full access to midpoints the same monotonicity and sequential argument applies because the reduced width is $w-E$. When $E\ge w$ any timing is equally uninformative in the worst case.

## 5. What might be new?

**The fixed-rate, exact-clock diameter is already in a 1968 result.** Over the feasible midpoint search range write $f(p)=p-q(T-p/r)$ for a known demand and instantaneous, correctly timed start. Its zero is $F(T)$, and its secant slopes are between $m=1$ and $M=1/(1-L/r)$ from the clock perturbation bound above. A charge error of $\pm e$ gives the same absolute error in this function. F. L. Chernous'ko, [original article](https://www.mathnet.ru/eng/zvmmf7252), *Zh. Vychisl. Mat. Mat. Fiz.* 8(4), 705–724 (1968), [English translation](https://doi.org/10.1016/0041-5553%2868%2990152-3), uses the two-sided slope restriction (1.1) on p. 706. With those substitutions the three cases of **equation (2.13), p. 713**, give exactly our midpoint width with $\delta=0$. The simple noiseless factor and noisy midpoint update cannot be presented as new.

For verification the [original PDF](https://www.mathnet.ru/php/getFT.phtml?jrnid=zvmmf&paperid=7252&what=fullt&option_lang=rus) had SHA-256 e2c3a34173baddcdaf2de6565dc6fec8e6a9c2a157810d265dbe8eeb34e71bf9. The tests reproduce the three-case formula separately. If one bound on the function error is used to cover clock drift, its radius can be taken as $e+L\delta/(1-L/r)$. This loses information on *where* the curve can move. It can greatly overstate the width for rates close to the slope limit. [Numerical comparison](classical.csv) · [Sequence under hidden rates](sequence.md)

Other relevant work includes K. Sikorski on [bisection](https://doi.org/10.1007/BF01459080) (1982), E. Novak on [increasing Lipschitz functions](https://doi.org/10.1007/BF02227451) (1991) and Sundaresan, Sunil and Balasingam on [fast offline battery capacity estimation with performance bounds](https://doi.org/10.1109/EPEC56903.2022.10000219) (2022). These were screened by title and abstract. The last uses a battery's voltage and state-of-charge relation. The [measured controls](rates/) also show why assuming one rate-independent inventory requires a separate check.

The candidate contribution is the treatment of **first-stop capacity measurements** with hidden discharge rate, end-time observations and a fixed budget of fresh specimens. The rate-sensitive model here addresses a separate source of ambiguity. We have not established priority for these results, identified a patentable invention or demonstrated improved physical performance.
