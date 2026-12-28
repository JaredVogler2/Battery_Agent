# How much can two uptake readings reveal about a spread of diffusion times?

**Theoretical working paper · C43 · 27 December 2026**

[Certificates](../../projects/charging/scripts/uptake_timing.py) · [Numerical results](../../projects/charging/results/uptake_timing.csv) · [Tests](../../projects/charging/tests/test_uptake_timing.py) · [Spherical mixture theory](../path-spread/)

## Abstract

For a specified distribution of spherical diffusion times, two well-chosen observations can achieve exactly the same worst-case separation from a homogeneous fit as observing the entire normalized uptake curve. This statement assumes a known time scale and independent bounded reading errors. Uncertainty about the time scale changes the problem. We give global certificates for two synthetic mixtures and prove that as the possible scale ratio $k$ grows, the best two-time error tolerance falls as $(\log k)/k$. The asymptotically optimal ratio of earlier to later observation times tends to $3-2\sqrt2$.

In one equal-volume example, the best tolerance per reading falls from 0.991% of the full normalized step with known scale to 0.289% with eightfold scale uncertainty. The thresholds concern distinguishability under an ideal model. They do not measure the accuracy of an instrument or establish diffusivity in any cell.

## 1. Question and assumptions

The spherical step response is classical (J. Crank, *The Mathematics of Diffusion*, 2nd ed., 1975, chapter 6). [C41](../path-spread/) develops the time-dependent homogeneous fit and reviews work on distributions of diffusion times. This study also uses the classical ideas of uniform approximation and experimental design for model discrimination, including [Atkinson and Fedorov, 1975](https://doi.org/10.1093/biomet/62.1.57). We use maximum absolute error with a fixed number of readings and uncertainty in a common scale. The prior-work comparison is preliminary.

Assume uniform starting concentration, a common prescribed unit step in surface concentration, spherical diffusion with a positive constant diffusivity in each domain and volume averaging. Let $\tau$ denote a known nonconstant distribution of reference diffusion times with $0<a\le\tau\le b<\infty$, where $b$ is the essential supremum. The actual times are $s\tau$ with one unknown scale $1\le s\le k$. The competing homogeneous model has a free positive rate $r$, the reciprocal of its diffusion time. Both time origins and step amplitudes are known. The two observation times are fixed in advance.

Use dimensionless times $z=\pi^2 t$ with $t$ expressed in a single reference time unit. Define the scaled deficit and residual

$$
D(z)=\sum_{n\ge1}\frac{e^{-n^2z}}{n^2},\qquad
M_s(z)=E D(z/(s\tau)),\qquad R_s(z,r)=D(rz)-M_s(z).
$$

Mixture uptake minus homogeneous uptake equals $6R_s/\pi^2$. For $0<x<y$ define

$$
d_s(x,y)=\min_{r>0}\max\{|R_s(x,r)|,|R_s(y,r)|\},\qquad
H_k=\sup_{0<x<y}\min_{1\le s\le k}d_s(x,y).
$$

If each prediction may differ from the observed normalized uptake by at most $\epsilon$ independently at each reading, the two closed error boxes overlap exactly when their maximum coordinate difference is at most $2\epsilon$. Thus the critical per-reading tolerance is

$$
\epsilon_*=\frac{3}{\pi^2}H_k.
$$

Guaranteed separation requires **strictly smaller** error. Equality allows the midpoint observation. The model imposes no probability distribution on the errors.

## 2. Two points suffice at known scale

At a fixed scale the fitted homogeneous rate decreases strictly with time by [C41](../path-spread/). Hence the minimizing rate for a pair is between the two fitted rates. It is the unique solution of

$$
R_s(x,r)=-R_s(y,r)>0.
$$

The earlier residual decreases with $r$ and the negative later residual increases. In particular $d_s(x,y)\ge h>0$ if and only if some single rate has $R_s(x,r)\ge h$ and $R_s(y,r)\le-h$. The minimizing rate lies in $[1/(sb),1/(sa)]$. Continuity then gives a positive worst-scale separation for any fixed pair and bounded $k$.

**Known-scale theorem.** For $k=1$,

$$
H_1=\min_{r>0}\sup_{z>0}|R_1(z,r)|.
$$

To prove it, put $P(r)=\max_z R_1(z,r)$ and $N(r)=\max_z[-R_1(z,r)]$, adjoining zero and infinity where the residual vanishes. On the compact rate bracket the two functions are continuous. $P$ decreases and $N$ increases, strictly wherever their maxima are positive. At opposite ends of the bracket one or the other is zero. They balance at a unique positive common value because no constant rate fits a nonconstant mixture at two times. Take a positive and a negative extremum there. Both occur at finite positive times. Strictly decreasing fitted rate places the positive extremum first. Those two times already force the full-curve error by the balancing identity. No subset can force more.

For finite $k$ the supremum also occurs at a finite separated pair. As $x$ approaches zero or $y$ approaches infinity one can fit the other reading exactly, leaving an error tending uniformly to zero on the bounded rate and scale ranges. Coalescing times in a compact interval also give zero limiting error. At each fixed scale the full-curve optimum is unchanged by time dilation.

**Every nontrivial scale interval costs separation.** If $H_k=H_1$ for some $k>1$, an optimal fixed pair must attain the full-curve value at every scale. Equivalently, each pair $x/s,y/s$ attains $H_1$ against the reference mixture. The reference full-curve minimizing rate $r_*$ then minimizes the error at each such pair. Uniqueness of the balanced fit forces $R_1(x/s,r_*)=H_1$ for every $1\le s\le k$. The residual is real analytic on positive times since the exponential series and its volume average extend analytically to the open right half-plane by local uniform convergence. A positive constant on an interval would therefore be constant everywhere, contradicting decay to zero. Thus $H_k<H_1$.

## 3. Synthetic results and what finite precision permits

The examples reuse [C41's two equal-volume mixtures](../../projects/charging/results/path_spread.csv). The baseline observes at $t=0.1,0.3$. Both baseline and new pair face the full stated scale range. Entries below are rounded normalized uptake tolerances. The CSV brackets the globally best value to width below $10^{-9}$ in each row. The time pairs are certified near-optimal. The exact proposed times are the rational columns **z1** and **z2** divided by $\pi^2$.

| Reference times | Scale range | Earlier $t$ | Later $t$ | Baseline tolerance | Optimal tolerance |
|---|---|---:|---:|---:|---:|
| 0.5, 1.5 | 1 | 0.02723 | 0.25948 | 0.007551 | 0.009905 |
| 0.5, 1.5 | 1–2 | 0.04024 | 0.35543 | 0.006494 | 0.008410 |
| 0.5, 1.5 | 1–4 | 0.05999 | 0.46210 | 0.002807 | 0.005372 |
| 0.5, 1.5 | 1–8 | 0.08243 | 0.57513 | 0.001144 | 0.002887 |
| 0.25, 2.25 | 1 | 0.01969 | 0.23470 | 0.019664 | 0.032428 |
| 0.25, 2.25 | 1–2 | 0.02930 | 0.32041 | 0.019664 | 0.029204 |
| 0.25, 2.25 | 1–4 | 0.04534 | 0.41816 | 0.014062 | 0.021629 |
| 0.25, 2.25 | 1–8 | 0.06757 | 0.53525 | 0.006136 | 0.013619 |

At $\epsilon=0.005$, the first mixture is distinguishable by the proposed pair over scales 1–4, while the baseline is ambiguous. Over scales 1–8 **every fixed pair fails** for this mixture. The second mixture remains distinguishable by the proposed pair at that error over scales 1–8. These findings concern particular distributions. The class of all nonconstant mixtures includes ones arbitrarily close to a singleton, so it admits no uniform positive tolerance.

## 4. Global certificates without a timing grid

### Lower bound at the reported pair

For $p=1/s$ in $[1/k,1]$, propose positive balanced rates at both ends of a subinterval. Interpolate the rate affinely in $p$. All arguments of $D$ at both times are then affine in $p$. Prove $R_s(x,r)>h$ and $R_s(y,r)<-h$ throughout the subinterval, bisecting where necessary. This proves achievability uniformly over the continuum of scales. A separate rate at each scale is legitimate because it witnesses a lower bound against all homogeneous fits at that scale.

### Upper bound for all times

For $k>1$, it suffices to exhibit constants $w>0$, $m>0$ and positive rates $r_1(z),r_k(z)$ such that at **every** positive time

$$
r_1(z)+w r_k(z)=m,\qquad
|R_1(z,r_1(z))|<h,\qquad |R_k(z,r_k(z))|<h.
$$

Suppose a pair achieved separation at least $h$ at both endpoint scales. Let $q_1,q_k$ be the corresponding two balanced rates, each fixed across the pair. At the earlier time, strict decrease of $R_s$ with rate implies $q_1<r_1(x)$ and $q_k<r_k(x)$, so $q_1+wq_k<m$. At the later time the reversed inequalities imply $q_1+wq_k>m$. This contradiction excludes every pair. The auxiliary time-dependent rates provide inequalities only. The fitted homogeneous model still has one constant rate. For $k=1$ a single fixed rate with bounded residual suffices.

The endpoint scales suffice for this upper bound. We do not assume that checking just the endpoints would be valid for a lower bound. For each time interval, split the fixed total $m$ at each end to approximately equate the two residuals. Interpolate **the products** $z r_s(z)$ affinely. Their weighted sum remains $mz$ throughout and all arguments of $D$ are affine. Positivity and the absolute residual inequalities are checked on the whole interval.

### Candidate search and verification

The exploratory search balanced residuals for each scale and varied the pair to raise the smallest separation. For refinement, write $L_s(z)$ for the rate solving $R_s(z,L_s)=h$ near the early time and $U_s(z)$ for the rate solving $R_s(z,U_s)=-h$ near the late time. Candidate equations are

$$
L_s(x)=U_s(y)\quad(s=1,k),\qquad
L_1'(x)+wL_k'(x)=U_1'(y)+wU_k'(y)=0.
$$

They suggest $m=L_1(x)+wL_k(x)$. In the one-scale case the two derivatives vanish separately. The numerical search only proposes constants. The verifier needs no assertion of uniqueness, stationarity or optimizer convergence.

For each candidate scaled gap $g$ the program tests $h=g-10^{-9}$ below and $h=g+10^{-9}$ above. A chord through upper endpoint values of $D$ bounds it from above by convexity. The midpoint tangent of a finite truncation bounds it from below, since every omitted term is positive. After composing these lines with affine arguments it suffices to check their endpoint inequalities. [C39's exponential enclosure](../../projects/charging/scripts/diffusivity_order.py) uses integer arithmetic and outward rounding, enclosing the omitted tail by the last included exponential when the latter is at most $2^{-84}$. The derivative bounds refer to the same finite truncation as the tangent.

For the upper check on $0<z\le0.001$ use the constant proposed rates at the two scales and

$$
\sqrt{\pi z}-z/2\le\pi^2/6-D(z)\le\sqrt{\pi z}
$$

from [C28](../particle-populations/). With $c=1/(s\tau)$ this bounds $|R_s|$ by $2\sqrt z\,|E\sqrt c-\sqrt r|+z\max(Ec,r)/2$. For $z\ge128$, both deficits are at most $D(128\min(r,1/(sb)))$. The same weighted rate total holds in the tails. The middle needs 83–178 verified intervals across the examples.

The C41 baseline uses the same lower check and one adverse endpoint scale for its upper bound. The code encloses $\pi^2$ by the alternating series in Machin's identity and accounts for replacing it by a nearby rational in the baseline times. Indeed $|dD/d\log z|\le\sum n^{-2}/e<1$, so a relative perturbation below $10^{-15}$ changes either residual by less than $10^{-14}$. Final tolerance bounds round outward. Floating-point proposals influence subdivision efficiency only.

## 5. Limit of a poorly known time scale

**Theorem.** For any fixed nonconstant reference law on the stated bounded positive support, put $V=\operatorname{Var}(\tau^{-1/2})$ and $c_*=(\sqrt2-1)^2$. As $k\to\infty$,

$$
\epsilon_*(k)\sim\frac{3bV c_*}{\pi^2}\frac{\log k}{k}.
$$

Any asymptotically optimal pair satisfies $x/y\to c_*$ and $y/(b\log k)\to1$ in scaled time. No atom at the slowest time is required.

**Proof.** Let $c=x/y$ and $v=y/s$. Dilation gives $d_s(x,y)=d_1(cv,v)=d(c,v)$. At small $v$ let $r$ be the balanced rate for the rescaled pair. The Poisson expansion in C41 gives, with $\mu=E\tau^{-1/2}$ and $\nu=E\tau^{-1}$,

$$
R_1(z,r)=\sqrt{\pi z}(\mu-\sqrt r)-\tfrac12 z(\nu-r)+o(z).
$$

The expansion is uniform over the compact rate bracket. Substitute $cv$ and $v$ and set the sum to zero. Since $1+\sqrt c\ge1$, this gives $r=\mu^2+O(\sqrt v)$ uniformly for $0<c<1$ and

$$
d(c,v)=\frac V2\, v\,\frac{\sqrt c(1-\sqrt c)}{1+\sqrt c}+o(v).
$$

The shape factor has unique maximum $c_*$ at $c=c_*$. If $y\ge b\log k$, the scale-one gap is bounded by $M_1(y)\le(\pi^2/6)e^{-y/b}=O(1/k)$. Otherwise apply the uniform small-time formula at $s=k$. Together these give the asserted upper constant for $H_k$ of $bV c_*/2$.

For the lower bound first fix $0<c<1$ and show $d(c,v)=\exp[-v/b+o(v)]$ at large $v$. Write $L(v)=E\exp[-v(1/\tau-1/b)]$. The essential supremum gives $\log L(v)=o(v)$ by retaining mass arbitrarily close to $b$. The first mode gives

$$
M_1(v)=e^{-v/b}L(v)(1+o(1)).
$$

At balance $D(rcv)+D(rv)=M_1(cv)+M_1(v)$. Since $r\ge1/b$, the first mode in the denominator and summing the coefficient bounds in the numerator give $D(rv)/D(rcv)\le(\pi^2/6)e^{-(1-c)v/b}$. The same bound holds for $M_1(v)/M_1(cv)$ by averaging. Consequently

$$
\frac{D(rv)}{M_1(v)}=\frac{L(cv)^{1/c}}{L(v)}(1+o(1)).
$$

The leading ratio starts at one and decreases strictly, because its logarithmic derivative in $v$ is $(\log L)'(cv)-(\log L)'(v)<0$ by strict log convexity of a nondegenerate Laplace transform. Thus $d(c,v)=M_1(v)-D(rv)$ is bounded below by a positive multiple of $M_1(v)$ for all sufficiently large $v$.

Choose $c=c_*$ and $y=(1-\delta)b\log k$ for fixed $0<\delta<1$. Over $v\in[y/k,y]$, the large-time bound dominates $(\log k)/k$, since one can choose the exponential rate arbitrarily close to $1/b$. On any intervening compact interval the continuous gap is strictly positive. At the small end the uniform expansion gives a lower coefficient arbitrarily close to $(1-\delta)bV c_*/2$. Send $\delta$ to zero and convert to per-reading tolerance. Finally the upper bound requires $y/(b\log k)\to1$ and the unique maximizing shape factor forces $c\to c_*$. This proves the theorem.

## Decision and reproduction

The original fixed pair loses discrimination under scale uncertainty. Treat a bounded scale range as an explicit model input and report the error tolerance alongside any timing comparison. The asymptotic limit describes very broad ranges and is not a numerical approximation for the eight finite cases. Unknown uptake amplitude, baseline, timing offset, altered surface boundary, stochastic replication, adaptive measurements and uncertainty in the distribution shape are outside these guarantees. No cell protocol follows from these synthetic results.

Run the following from the repository root with standard Python. The tests include direct C41 series comparisons, the small- and large-time coefficients, interval arithmetic checks and replay of the certificates. Add --write to the second command to regenerate the CSV.

~~~sh
python3 projects/charging/tests/test_uptake_timing.py
python3 projects/charging/scripts/uptake_timing.py
~~~
