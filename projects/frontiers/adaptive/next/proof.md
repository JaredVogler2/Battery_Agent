# Proof of the observation-time result

[Study, definitions and source](README.md) · [Exact checker](certify.py)

Write time in hours. The measured ratios are $y_i$ at $t_i=1,2,4,6,12,24$ with error $\epsilon$ in percentage points. The two response classes have a unit of mass equal to one percentage point. The sum of mass and baseline is at most 100. Define
$$
G_j(x)=1-e^{-x}\sum_{r=0}^{j-1}x^r/r!.
$$

## 1. Exact agreement through the first hour

Let $E(t)=\sum a_i G_5(k_i t)$ with weights $(9,40.5,50.5)$ and rates $(0.222,0.723,3.335)$ per hour. For $0\le t\le1$ define a cumulative onset measure
$$
A(t)=E(t)+E'(t)/4.
$$
It starts at zero and is nondecreasing. Each derivative term is $a_i k_i^5 e^{-k_i t}t^3[4+(4-k_i)t]/96\ge0$. Give all started mass a first-order rate of 4 per hour. The response $\int_0^t G_1(4(t-u))dA(u)$ solves $P'=4(A-P)$ with zero initial value. So does $E$. Uniqueness gives equality on the entire hour, including the earlier proposal at minute 50.

At one hour, pending mass is $c=E'(1)/4$. Switch on the remaining mass in two parts at that instant. For $s=t-1\ge0$ set
$$
P(t)=E(1)+cG_1(4s)+69.035G_1(0.15815s)
+(100-E(1)-c-69.035)G_1(10s).
$$
All parts are positive. Direct enclosure verifies both curves against all six markers within one point ([table](coincident.csv)). Exact agreement throughout a continuum uses a continuous distribution of starts. Approximating this measure by finite sums gives arbitrarily close agreement by uniform continuity of the delayed kernel on the compact interval. Both fits have slack. This is an existence result and says nothing about how often such onset distributions arise.

## 2. The family-wide certificate

For E with at most $j$ stages per path, a waiting time can be written as $\sum_{r=1}^j c_r X_r$ with independent unit exponentials and $c_r\ge0$ (pad shorter paths with zeros). Their sum $S=\sum X_r$ is Gamma$(j,1)$ independent of $U_r=X_r/S$, by the change of variables to the simplex. Conditional on $U$ the waiting time is $S\sum c_rU_r$. This reduces the entire class to mixtures of $G_j(kt)$ at arbitrary positive rates. The reverse inclusion uses equal-rate stages.

For P, let $D$ denote the deadline in hours. For $t\ge D$ every path is equivalent to some already recovered mass plus the rest starting at $D$ with its original rate. The sum is preserved. For $D=1$ this is exact over every time used in the second-hour test. For $1<D<2$ the only earlier datum is at hour one. Its coefficient in the lower-bound functional below is nonpositive. Replacing $P(1)$ by the larger $P(D)$ can only decrease that functional, so the bound still applies. Feasible examples use a constant baseline and new modes starting exactly at $D$.

Let $m$ be the proposed new time in minutes and take $\sigma=1$ for P and $-1$ for E. Use $\tau(t)=\max(0,t-D)$ and $j=1$ for P, $\tau(t)=t$ for E. Each row of [dual.csv](dual.csv) supplies weights $w_i$ and a fee $h\ge0$ such that
$$
h+\sigma G_j(k\tau(m/60))+\sum_i w_i G_j(k\tau(t_i))\ge0,\quad
h+\sigma+\sum_iw_i\ge0.
$$
The second inequality covers the baseline. Integrating and applying the data bounds gives
$$
\sigma Q(m/60)\ge-100h-\sum_i(w_i y_i+\epsilon|w_i|).
$$
Here $Q$ denotes the candidate response. Reverse the sign for E to get its upper bound.

### Checking every positive rate

At zero and at infinity the kernel inequality is a rational sum. Its derivative divided by $k^{j-1}/(j-1)!$ is a sum of terms $a\tau^j e^{-k\tau}$ over distinct positive rational times. With $z=e^{-k/60}$ it is a polynomial in $z$. Descartes' rule bounds its positive roots by the number of sign changes in the time-ordered nonzero coefficients. The checker finds that many disjoint derivative sign changes at positive rates, using the centers in the table with radius $10^{-11}$. This exhausts all stationary points. At each bracket the monotonicity of every kernel encloses the weighted sum, whose lower bound is nonnegative. Exponentials are enclosed by the [rational Taylor routine](../../../charging/scripts/rest_certificate.py) through argument 96, then by $[0,10^{-40}]$. The latter estimate follows from the check at 96. Every coefficient in the input files is read as a rational decimal.

## 3. Optimality over whole minutes

Use $\epsilon=1$, deadline 60 minutes and $j=5$ for E. At minute 81 the supporting inequalities give $P-E>4.1334$ points. The first two [feasible paths](paths.csv) have a difference below 4.1335 at 81. For every other integer from 60 to 120 the absolute difference of this same pair is below 4.128. That is an **upper bound** on the separation of the two families at those times.

For any later interval $[a,b]$, monotonicity bounds the absolute difference by $\max(P(b)-E(a),E(b)-P(a))$, evaluating both curves in minutes. Successive bisection covers minutes 120 through 2160 by boxes with bound below four. At 2160 both values exceed 96 and neither can exceed 100. Section 1 covers all earlier minutes through 60 with a different pair. This proves uniqueness on the grid without assuming either path is pointwise optimal elsewhere. A continuous-time optimum is a separate question.

## 4. Timing and model sensitivity

For uncertainty of ±$d$ minutes in the new readout, the smallest signed margin uses P at $81-d$ and E at $81+d$ by monotonicity. The clock errors are nuisance parameters allowed to differ under the two explanations. A known shared offset would require a different comparison. For every row the checker verifies an opposite bound from explicit feasible curves less than 0.00003 points away from the supporting inequality.

A negative signed margin signals overlap here because the original ordered pair is still feasible and each family's predictions form an interval. Mixtures give intermediate predictions at fixed time. Allowing a connected interval of times preserves connectedness by continuity. The main clock case includes zero timing error. Similarly, the path with tolerance 1.98 and the E path at 1.5 reverse the ordering at minute 81 if each allows two points of input error.

The [deadline and stage cases](limits.csv) vary one condition at a time. The families are nested as either limit increases. The latest permissible whole-minute onset preserving separation at this particular readout is 69, and the largest number of stages preserving it is nine. A ten-stage counterexample overlaps by less than 0.002 points. This is an arithmetic sensitivity of a digitization, far below usable image precision.
