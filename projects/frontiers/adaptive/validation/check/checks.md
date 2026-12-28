# Independent review of the F20 inverse and experimental design

[Repeated trials and the hidden-rate limit](README.md) · [Plan](../plan.md) · [First-stop model](../first-stop.md) · [One-trial design](../design.md)

The independent calculation found no disagreement with the inverse or the one-trial timing methods in the cases below. It did find a counterexample to interpreting a sequence of locally worst reports as a worst-case guarantee for repeated trials with uncertain delivery rate. [The two-step proof](README.md#two-measurements-already-change-the-optimal-design) addresses that distinction.

## 1. Actual-stop enumeration

[enumerate_lp.py](enumerate_lp.py) assigns one variable $q_i$ to the **actual first stop** of each trial, including trials with only a lower bound. The cap is the natural upper bound. Add the target as an extra knot $(T,y)$. Each stop has time $t_i=h_i+q_i/r_i$. Enumerate all possible orders of these knots, including ties.

* Tied knots have equal time and charge. Adjacent distinct knots require $\Delta t>0$ and $0\le\Delta q\le L\Delta t$.
* For each stop $i$ and **every** earlier knot $j$, require $q_i-q_j<r_i(t_i-t_j)$. This is precisely positive inventory above demand at the earlier knot. If that knot precedes the test start, the inequality holds automatically.

These linear constraints are exact. Join neighboring knots by straight lines, extending constantly on both sides. The demand gap is linear between knots and remains positive until the first meeting. A simultaneous meeting is allowed. A zero-length test stops at its own start. If no knots precede a positive stop, constant extension keeps demand below it on approach.

Fourier–Motzkin elimination removes each variable by requiring every lower bound to be below every upper bound, strictly if either bound is strict. All arithmetic uses fractions. Project onto $y$ and merge the interval pieces while preserving open boundaries and gaps. This avoids the parent solver’s method of independently choosing upper anchors. Its factorial cost confines this approach to small problems.

[Domain checks](domains.csv) compare feasibility, exact endpoints and both endpoint flags against [inverse.py](../inverse.py). The numerical input for the 70 S11 settings is the [Lan marker table](../../markers.csv), transformed directly from pixel rows using $(551.5-y)100/432$. See [source provenance](../../README.md#data-and-reproduction) and [the publication](https://doi.org/10.1002/advs.202400953). Seven settings were infeasible. None of the remaining S11 cases exposed the open-boundary behavior.

The synthetic pair grid in [audit.py](audit.py) examines all 300 unordered pairs with repetition from 24 row types, three target times and four speeds. Among these 3,600 checks, 695 feasible intervals excluded their lower endpoint and three excluded their upper endpoint. Another 100 synthetic triples use seed 203110. They include exact readings, one-sided bands and readings exceeding the cap. Failures raise an exception before the table is returned.

## 2. Global checks on nominal start

[grid.py](grid.py) uses a different linear program for the fast regime where all trial rates exceed $L$. Create a grid of inventory values at **all combinations** of anchor times, target time, unknown stop time and relevant rates. Enumerate the unknown time’s position among the known times. For each time edge require a nonnegative increment no larger than $L\Delta t$. For each rate edge require a nonnegative decrease no larger than $\rho\Delta r$. The common-curve case needs only a single column. Linear interpolation in each coordinate and constant extension give an admissible curve or surface. Edges of zero length require equal values.

For stop time $t$ and charge $q$, impose

$$h-\delta+q/r_+\le t\le h+\delta+q/r_-,\qquad |q-z|\le e.$$

Each time in this interval is realizable. The speed condition makes that stop a unique first meeting. For the rate-dependent surface, set $r_+=r_-$ so the trial rate is known. Projection leaves a union of polyhedra in nominal start $h$, report $z$ and target value. Pair two copies with the same start and report and project to the start and their target difference.

For a claimed optimum $W$, we check the maximum gap at the proposed start exactly equals $W$. Then retain all gaps at least $W$ and project the polygons onto the start axis. If their union covers $[\delta,\infty)$, **no possible nominal start can do better**. This checks continuous starts independently of differentiating or intersecting the parent formulas.

[Design checks](designs.csv) include 200 synthetic cases with seed 180009, two priors with off-target constraints and all 32 first-step penalty/rate combinations from [the F20 scenario](../simulate.py). Each claimed adversarial report was also replayed through the parent update. These checks cover [retime.py](../retime.py) and [surface.py](../surface.py) for the listed instruments. They do not separately certify optimization over a continuum of selectable rates. Synthetic cases are mathematical tests only. No new battery measurements or safety tests took place.

## 3. Adaptive decisions and end times

[bellman.py](bellman.py) checks a step of the [sequential design](../sequence.md) by projecting two grids as above. When [end time is exact](../endpoint.md), retain the stop time and equate it between the grids. With hidden end times, each grid chooses its own. Both worlds must share a reported charge and nominal start. This comparison uses the original first-stop constraints, independently of the analytical pair rule or the choice of start.

Let $x\le y$ be two target values compatible with that shared observation. With $n-1$ further tests the proposed cost is

$$V_{n-1}(x,y)=\min(y-x,\max_i(p_ix+r_iy+c_i)).$$

It increases under interval inclusion. To test whether the next report can leave cost at least $w$, project $y-x\ge w$ and $p_ix+r_iy+c_i\ge w$ onto the start axis for each affine term and pair of grids. Taking the union over pairs suffices because the posterior endpoints are attained. Coverage of $[\delta,\infty)$ excludes any better schedule. Repeating with both inequalities strict at the proposed start rules out worse reports. Tests shifting the three-specimen claim by $\pm10^{-6}$ point detect both errors under both observation models.

For $n=1$ the continuation is just the gap. For $n>1$ the check takes the preceding affine forms from [sequence.py](../sequence.py), so each test checks one Bellman step conditional on the previous formula. The [separate two-stage certificate](README.md#two-measurements-already-change-the-optimal-design) uses no such forms. These are finite checks, with no claim of a second general proof or validation of a noisy end clock.

[Full results](bellman_full.csv) cover **746 exact decisions**. The 96 F20 cases span four assumed rate bands, two error settings, one to six specimens and both observation models. Further synthetic tests use 80 hidden-time priors through four specimens (seed 6666), 80 exact-time priors through three (953) and 30 exact-time priors with information away from the target through three (114). A separate 1,200 one-step designs (210) compare the hidden-time result with [retime.py](../retime.py). Exact-time checks impose $e\le r_+\delta$.

Finally, seed 9984 supplies 4,000 histories with zero, one or two previous reports. Test the target interval and its two halves for a shared charge and end report. **9,181 of 12,000 pairs** admit a returned witness. Check each against the posterior and directly against both worlds' constraints. For each of the **2,819 rejected** pairs, scan every possible end time between $h-\delta$ and $h+\delta+Q/r_-$. At a fixed time each world's charge lies in an interval cut out by the timing, inventory, prior and target bounds. Both intervals must be nonempty and their separation at most $2e$. Between adjacent anchor or target times all the individual inequalities are affine, so intersecting their solution intervals checks every time without sampling. All rejections agreed. These counts describe synthetic fixtures, with no estimate of frequency in a battery population.

## Reproduction

Use Python 3.11+ and the standard library in this directory. The independent kernels do not import the methods under review. The comparison and transcript code imports them explicitly.

~~~sh
python3 -B test_check.py -v
~~~

The default suite includes [a short subset](bellman.csv) of 76 decisions, 48 one-step comparisons and 288 timestamp pairs. Run `python3 -B bellman.py --full` to verify the full saved summary. Only the timestamp rows classify pairs as compatible or incompatible.

To regenerate saved results, run the following commands in this directory.

~~~sh
python3 -B audit.py
python3 -B horizon.py > horizon.csv
python3 -B floor.py > floor.csv
python3 -B bellman.py --write
python3 -B bellman.py --full --write
~~~

The two-stage and asymptotic tests use the assumed parameters in [simulate.py](../simulate.py), with no prior anchors, common inventory and a hidden rate interval of 147–153 points/h. Repeated tests presume fresh specimens with a common clock origin for the definition of specimen age. The closed-form limit, exact history pair and binary interval update are in [floor.py](floor.py). The tests substitute both hidden trajectories directly into the stop equation across clipped and unclipped regions. The projected upper/lower certificates in [horizon.py](horizon.py) use the same independent grid kernel.
