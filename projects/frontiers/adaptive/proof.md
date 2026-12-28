# How the recovery limits are certified

[Study and assumptions](README.md) · [Parallel model](recovery.py) · [Delayed model](onset.py) · [Serial model](stages.py)

## A common argument

For observations $y$ at listed times and weights $w$ with $\sum |w_i|=1$, if $w\cdot Q\ge -C$ for every permitted curve, then
$$
\max_i |Q(t_i)-y_i|\ \ge\ w\cdot(Q-y)\ \ge\ -C-w\cdot y.
$$
A feasible curve supplies an upper bound. We use numerical optimization to find candidate curves and weights. Rational checks cover **all** positive rates in the proposed classes. Rounding or uncertainty in the input observations is separate. Moving every observation by at most $\delta$ changes the optimum uniform error by at most $\delta$ by the triangle inequality.

## Immediate and delayed parallel responses

First let $Q(t)=b+\int(1-x^t)\,d\mu(x)$ for $b\ge0$, finite $\mu\ge0$ on $0<x<1$. Each $x$ is the fraction of remaining deficit after an hour. For a proposed upper curve $b+a(1-x^t)$, select three or four active times from the fit. Choose $w$ so the polynomial
$$
P(z)=\sum_i w_i (1-z^{t_i})
$$
vanishes with its derivative at the candidate $x$. With four support times impose $\sum w_i=0$ as well. Solve by signed minors and normalize. Choose the sign for a positive first nonzero coefficient and verify $\sum w_i\ge0$. These checks establish $P\ge0$ on $[0,1]$. Indeed there are at most four nonzero terms, hence at most three positive roots counting multiplicity by Descartes' rule. A double root at $x$ and the root at 1 exhaust them. Thus $C=0$. All residuals, including those at unused times, are checked. One way to obtain the candidates is to equate the errors at the active times to alternating signs of the same magnitude, setting $b=0$ for the three-point case.

For a start at time $s$ the response is zero until $s$ and $1-e^{-k(t-s)}$ subsequently. If $s\le d<1$ hour, then at every observation
$$
1-e^{-k(t-s)}=(1-r)+r(1-e^{-k(t-d)}),\qquad r=e^{-k(d-s)} .
$$
Consequently **all** earlier starts can be represented by an initial constant plus modes starting at $d$, with the same total amplitude. Permit a constant and cap its sum with the mode amplitudes at 100. As $d$ grows below 1 h this class only expands. The upper constructions actually use no constant.

For $d=m/n$ hours put $z=e^{-k/n}$, $h_i=nt_i-m$. At support times 1, 2, 4 and 12 h choose $c,w$ by signed minors so that
$$
P(z)=c-\sum_i w_i z^{h_i}
$$
has double roots at the two proposed retentions in onset.py. Check $c>0$, $\lambda=c-\sum w_i\ge0$. The polynomial has at most five terms. The two double roots exhaust its positive roots, so $P\ge0$. Each unit of amplitude including the constant contributes at least $-\lambda$ to the weighted response. Hence $C=100\lambda$. The two-branch fit uses masses $a,100-a$ and the two roots, found by alternating errors at the four support times. The rates and weights in the CSV are rounded for readability. The verifier uses exact powers of rational numbers. The certified gaps between upper and lower bounds are below $10^{-10}$ points at both specified delays.

## A different model with sequential steps

After a common time zero, independent exponential waits of rates $k_1,\ldots,k_j$ in a path must finish before that path contributes. The response is proportional to the probability of finishing by time $t$. For $j\le4$, let $E_i$ be four independent unit-rate exponentials. Use coefficients $a_i=1/k_i$ for the required waits and set unused coefficients to zero. Write
$$
\sum_i a_i E_i=S\sum_i a_i U_i,\quad S=\sum_i E_i,\quad U_i=E_i/S .
$$
Changing variables to $S$ and three independent simplex coordinates gives density proportional to $S^3 e^{-S}$ times a uniform simplex density. Thus $S$ has a unit-rate gamma distribution of shape four and is independent of the shares. Conditioning on $U$ gives a mixture of four equal-rate waiting-time sums, with rate $1/\sum_i a_iU_i$. This includes single exponentials and unequal-rate paths. It allows any positive mixture of such paths and a nonnegative constant. There is no delayed start in this class.

For $G_j(v)=1-e^{-v}\sum_{i=0}^{j-1}v^i/i!$, take the functional on $G_4(kt)$ with weights proportional to

| Hours | 1 | 2 | 4 | 6 | 12 |
|---|---:|---:|---:|---:|---:|
| Integer weight | 3470 | −2970 | 2343 | −1097 | 122 |

Their sum is positive. The weighted curve is zero at $k=0$ and positive at infinity. Dividing its derivative by $k^3/6$ gives $\sum w_i t_i^4 e^{-kt_i}$. This polynomial in $e^{-k}$ has at most four positive roots. Four disjoint sign changes are verified near rates 0.25824, 0.47921, 1.34421 and 2.53579 per hour. Each derivative root is covered by an interval of radius $10^{-7}$ using the more precise centers in the code. Monotonicity of each CDF in its argument bounds the weighted value throughout each interval. All lower bounds are positive. Thus the functional is nonnegative at every rate and on every mixture. Dividing by the absolute weight sum yields an error floor above **1.73027 points**.

The counterexample for five stages uses $\sum_\ell A_\ell G_5(k_\ell t)$ with amplitudes 9, 40.5, 50.5 and rates 0.222, 0.723, 3.335 per hour. All six residuals are enclosed below 0.924 points in absolute value. A path is a mathematical representation of timing. Exponential bounds use the [existing rational Taylor verifier](../../charging/scripts/rest_certificate.py). A separate [test](test_adaptive.py) compares grid optimizations and incomplete gamma functions with these results.

## Scope

[Dehon and Latouche](https://scispace.com/papers/a-geometric-interpretation-of-the-relations-between-the-1yx5t989rp) studied the geometry of generalized Erlang laws. [Barato and Seifert](https://scispace.com/papers/skewness-and-kurtosis-in-statistical-kinetics-1xl3rzxk22) use moment bounds to learn about kinetic steps. Those ideas and the gamma decomposition are background. The candidate contribution here is a small set of weighted inequalities on discrete battery recovery observations with explicit uncertainty budgets, compared against delayed alternatives. Establish priority separately. This analysis cannot distinguish serial pathways from changes in the observation function, changing rates, clock offsets or other mechanisms.
