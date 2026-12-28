# Independent check of the common-origin two-assay result

28 December 2026 · [Model and closed form](../elapsed.py) · [Projection](audit.py) · [Comparison](comparison.csv) · [Checks](checks.py)

The first proposed formula failed when a fast early probe left a very wide range reaching the **upper** prior endpoint. Adding that missing constraint changed one synthetic answer from 2.5641 to 2.7907 units of charge. The corrected expression agrees exactly with direct continuous optimization in 21 named cases and 650 additional deterministic parameter draws. These comparisons test the mathematics and the proposed fallback rule. They establish neither priority nor empirical reliability.

## The retained counterexample

Let $Q=b_0=T=100$, $a_0=u=\tau=0$, $L=1$ and the hidden rates range from 10 to 20. Measure charge and end age exactly. Write the lead of a planned start $h$ as $x=L(T-h)$, so earlier starts have larger leads. The discarded answer proposed width $100/39$, starting at $x=670/39$ with fallback $f=290/39$.

Suppose the first rate is 20 and charge is $3400/39$. The end lead is $500/39$, before fallback, with posterior $[3400/39,100]$. To resolve the high end the second lead must be at least $290/39$. To resolve the low end it can be at most $270/39$. **Even instant feedback cannot resolve this report at the proposed width.** The independent optimizer gives width $120/43$, with $x=690/43$ and $f=310/43$.

The missing restriction can also be seen directly. Use the trimmed endpoints $a=a_0+u,b=b_0-u$, a core width goal $d$ and $A=L/r_-, B=L/r_+$. When the fastest first rate gives a posterior reaching $b$, the transition charge is $(b-x)/(1-B)$. The smallest permitted lower endpoint can then be too small for the second action to cover. In the regime $d<(Ab-Ba)/2$ and $d\ge(A-B)b/(2-B)$ one needs

$$
 x\le \frac{(B-A+AB)b+2(1-B)d}{B}.
$$

If violated, choose a charge strictly between $\max(a,(b-x)/(1-B))$ and $(Ab-2d)/B\le b-d$. The inner posterior reaches $b$ and exceeds width $d$, with incompatible second lead bounds. This is why checking only the low prior endpoint and available time misses an obstruction.

## How the independent calculation works

[Projection code](audit.py) imports the earlier generic [Fourier–Motzkin engine](../../check/enumerate_lp.py). It imports no cohort prices, branches or optimizer. The [comparison script](checks.py) calls the sibling formula **after** the projection. All scalars are fractions.

The sole prior is $F(T)\in[a_0,b_0]$. Trials start at nonnegative ages of the same clock. Each has an independently hidden constant rate in range, revealed through delivered charge and duration at first cutoff. There is no information about termination until that pair arrives after a known lag. An immediate status channel during latency, a rate trace on launch or a shared unknown calibration would change the problem. Use the [fresh-specimen model](../../variation/theory.md) with a monotone reference, common speed cap $L<r_-$, and specimen histories allowed to differ uniformly from the reference by $u$.

Let the first charge be $q$, its duration times $L$ be $p$ and $c=x-p-L\tau$ be the report lead. Range constraints are $0\le q\le Q$ and $Bq\le p\le Aq$. The reference bounds after this first test are

$$
 m=\max(a_0,q-u-(p-x)_+),\qquad
 M=\min(b_0,q+u+(x-p)_+).
$$

Consider a **full** width goal $w\ge2u$ less than the prior width. Only a posterior with $M-m>w$ needs another test. With $d=w-2u$ the admissible second leads are the interval

$$
 l=A(M-u)-d,\qquad h=B(m+u)+d.
$$

This is the single-assay common-pair result from [the endpoint proof](../../endpoint.md) and [the mismatch reduction](../../variation/theory.md#finite-adaptive-reduction). For intuition, a stop before the target can leave a large upper tail. The extremal early constraint uses the fastest rate, starting from the low end. A late stop can leave a large lower tail, governed by the slowest rate at the high end. The interval criterion relies on a **shared report existing**, even when a particular charge is excluded by earlier anchors.

A deterministic policy with no first report yet follows a single path, so write $f\le x$ for the lead at which that path would start the other assay. Waiting for every possible first report can be represented by a sufficiently negative $f$. Permit an adaptive response even on the boundary $c=f$ in the optimizing problem. Three kinds of failure suffice.

1. The needed action interval is empty, $l>h$.
2. The assay is too late either way, $l>f$ and $l>c$.
3. A fallback launched before the report is too early, $f>h$ and $f>c$.

Indeed if $c\ge f$, one can choose any lead at most $c$ after receipt. Otherwise the action is $f$. The algorithm splits into $p\le x$ and $p\ge x$, expands the maxima and minima, and eliminates $q,p$ separately for each failure. The unresolved-width condition and failure comparisons are strict. This yields a union of six or fewer polytopes in $(w,x,f)$.

For fixed $(w,x)$ the first kind is independent of $f$. The second kind excludes an open lower ray of $f$, the third an open upper ray. All have finite thresholds when nonempty. Thus no $f\le x$ works iff there is an independent failure, a lower ray covers $x$, or a lower and upper ray intersect. For each last case eliminate $f$ in the intersection, **using distinct possible first reports** for its two sides. Rays just touching leave the boundary feasible. This step requires no enumeration of policy types.

We can restrict $x$ to $[0,LT]$. If $x<0$ both assays start after $T$. In inner coordinates the pair $b,\max(a,b-Ab)$ can both give charge $b$ at the slowest rate on every such start. A low curve rises after $T$ to $b$ and a high curve stays at $b$. Outward shifts by $u$ give admissible reference endpoints. Starting at $x=0$ and ignoring the second assay already matches that obstruction.

Each resulting forbidden set has a domain in $x$ and inequalities $w<k+sx$. The script checks the signs and strictness explicitly. Build the minimum of the lines within each domain, then minimize the **maximum** of those piecewise affine functions and the $2u$ floor. Check all segment endpoints, intersections and one-sided limits, and reconstruct the largest feasible fallback. If the initial interval is at most $2u$, a common midpoint specimen suffices to retain it indefinitely. For such rows the projection stores zero placeholders for actions.

A second projection checks the sibling design's actual action rule, including use of $f$ when $c=f$ and for a fixed pair, and the smaller of $h$ and $f$ when feedback arrives early. A winning policy under that more restrictive convention plus the relaxed lower calculation brackets both tie conventions at the same width in the checked examples.

## Controls and replay

The [saved inputs and answers](comparison.csv) use hours and points except for Zhang, where charge is in Ah, demand and slope in A. The [earlier marker priors](../../variation/evidence.md) enter only through their target intervals. With exact future instruments, the Lan result is 4.20742 points and Zhang gives 187.655 mAh. In both examples the fixed pair is optimal for all three reporting lags considered, 0, 60 and 1,800 seconds. These findings concern those target intervals as sole priors. The earlier measurement assumptions and source limitations still apply. The other cases include short pilot access, equal rates, a rate close to the speed bound, positive mismatch, a cap much larger than the prior, and an empty-width prior.

The reproducible draws use seed 4211. The speed is one, $A$ and $B$ range over twentieths with $0<B\le A<1$, and other parameters vary across integer or rational grids. They are numerical stress tests. They do not represent a sample of deployed systems. Run in this directory using the standard library and sibling files.

~~~sh
python3 -B test_audit.py
python3 -B checks.py --random 650
~~~

The first command runs the counterexample, saved cases, meter-boundary replay, line-envelope tests and 25 randomized comparisons. Add `--write` to the second to regenerate the comparison. An equality of values does not require unique optimal start times.
