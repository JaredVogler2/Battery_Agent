# When does a second relaxation time help explain a grain's optical response?

**C65–66 · 28 December 2026 · Exploratory mathematical and empirical study**

[Plan](PLAN.md) · [Amplitudes](../../projects/charging/results/optical_relaxation_amplitudes.csv) · [Phase](../../projects/charging/results/optical_phase_joint.csv) · [Code](../../projects/charging/scripts/optical_relaxation.py) · [Tests](../../projects/charging/tests/test_optical_relaxation.py)

## Finding

On four of seven published optical spectra of Prussian blue particles, **adding even infinitely many positive relaxation times cannot reduce the worst multiplicative amplitude error** of one adjustable time. The other three spectra admit a strict improvement. The direction of the curvature of the reciprocal squared amplitude determines when adding a second time helps. A separate phase measurement constrains the explanation further.

The result concerns one error measure, a particular response family and seven selected panels. A minimum-error fit with one relaxation time does not establish one microscopic process. The data could reflect measurement noise, voltage normalization, optical transfer, contact or electrochemical dynamics.

## Data and assumptions

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* 13, 2316 (2022). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9051208/) · [Source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls) · [Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf). The authors describe diffusion and surface charging, derive an RC expression in Eqs. 1–5 and report Kramers–Kronig checks in Supplementary Figure 12. Our question concerns a narrower positive relaxation class. It makes no allegation of noncausality.

We use columns B–C of Figure2a and Figure2b, rows 2–21, and Figure3a–f, rows 2–16. We preserve exported frequencies, including the slightly displaced 5 and 10 Hz settings. Each panel is its own test. These are light responses of particles on indium tin oxide in aqueous potassium nitrate. Supplement §6 describes changing drive amplitudes to manage signal-to-noise ratio, then normalizing to 20 mV. We assume the resulting amplitudes are comparable across frequency and take positive phase lag as the negative of the tabulated phase. Phase is available only for Figure 2 among these examples. No independent measurement-error envelope was supplied for this analysis.

Let $f>0$ denote frequency in Hz. Write the optical transfer as $F(i f)$ where

$$
 F(s)=\int_{r>0} \frac{r}{r+s}\,d\mu(r),\qquad 0<\mu((0,\infty))<\infty .
$$

Here $\mu$ is positive and includes the unknown gain. At a single rate $r$ this gives the authors' first-order formula with $\tau=1/(2\pi r)$. The model assumes same-sign additive responses, a frequency-independent transfer from charge to light and a linear stationary small-signal experiment. A signed optical combination, separate filtering or variable electrode state can invalidate it.

## C65 · A finite test for whether more times help

At distinct increasing $x_i=f_i^2$ write $A_i>0$ for observed amplitudes and $z_i=A_i^{-2}$. Let $K$ be the smallest factor, interpreted as an infimum, such that each predicted amplitude lies between $A_i/K$ and $K A_i$. For $i<j<k$, let $L_{ik}$ interpolate $(x_i,z_i),(x_k,z_k)$ linearly. Define

$$
\begin{aligned}
B&=\max\left\{1,\ \max_{i<j}\left(\frac{z_i}{z_j},\frac{x_i z_j}{x_j z_i}\right),\
               \max_{i<j<k}\frac{L_{ik}(x_j)}{z_j}\right\},\\
D&=\max\left\{1,\ \max_{i<j<k}\frac{z_j}{L_{ik}(x_j)}\right\}.
\end{aligned}
$$

Omit empty maxima. **The single-time optimum has $K_1^4=\max(B,D)$. Every mixture has $K^4\ge B$. A second time improves the optimum strictly if and only if $D>B$.**

### Proof

By adjusting the gain, a single time is equivalent to finding a line $a+bx$ between $z_i$ and $K^4 z_i$ with $a,b\ge0$. Zero coefficients describe limits. The two pair bounds express nondecreasing response of this line and nonincreasing response after division by $x$. For a triple the allowable middle interval must intersect the interpolated interval, giving the two chord inequalities. These tests suffice by the planar half-plane form of Helly's theorem. Three data constraints are covered by the chord test. With a sign constraint, an inconsistent triple would already contradict a pair bound. Equivalently, intersect the intervals for the intercept as the nonnegative slope varies. Strictly positive coefficients are available with arbitrarily small additional tolerance.

For a positive mixture, $S(x)=|F(i\sqrt{x})|^2$ is a positive mixture of $1/(1+u x)$. Indeed, for any two positive inverse rates $v,w$, the real cross term is

$$
\frac{1+x v w}{(1+xv^2)(1+xw^2)}
 =\frac{v}{v+w}\frac1{1+xv^2}+\frac{w}{v+w}\frac1{1+xw^2}.
$$

Thus $1/S$ is increasing and $(1/S)/x$ decreasing. Its second derivative equals $-2\,\mathrm{Var}_x[u/(1+xu)]/S(x)$, where the probability measure reweights the mixing law by the kernel and normalizes. Concavity supplies the first chord bound. Equality on a binding chord forces a single time whenever the optimum is attained by positive finite rates.

Conversely, any finite positive sum $S(x)=\sum_j w_j/(x+a_j)$ with distinct $a_j>0$ is a squared magnitude of the stated kind. Its zeros are negative and strictly interlace its poles by strict decrease between successive poles. Replace each numerator and denominator factor $x+d$ by $s+\sqrt d$ and take the positive square root of the leading gain. Interlacing gives positive residues by evaluating each residue at its pole.

If $D>B$, an optimal line touches the upper limits at the two ends of a binding triple and the lower limit in the middle. Both coefficients must be positive, since a constant or a line through zero would then attain a pair bound. No upper contact can lie between two lower contacts, as this would make $B$ active. Choose $h,k>0$ in gaps so all lower contacts lie strictly inside $(h,k)$ and all upper contacts outside. Add to the line a sufficiently small positive multiple of

$$
 -\frac{(x-h)(x-k)}{x+d}
 =-x-\frac{hk}{d}+\frac{(d+h)(d+k)}{d}\frac{x}{x+d},\qquad d>0.
$$

Every contact moves strictly inward. The result has the form $a'+b'x+c'x/(x+d)$ with all three coefficients positive. Its reciprocal has two negative poles separated by the zero at $-d$ and positive residues. The preceding factorization constructs two positive relaxations. Finiteness of the observations gives strict improvement.

### Bounds beyond three points

We also bracketed the unrestricted optimum. On a selected set of $n$ squared frequencies choose $b=0$ or 1 and a polynomial $P$ with $2\deg P+b<n$. The partial fraction coefficients

$$
\lambda_i=\frac{(-x_i)^b P(x_i)^2}{\prod_{j\ne i}(x_j-x_i)},\qquad
\sum_i\frac{\lambda_i}{t+x_i}=\frac{t^b P(-t)^2}{\prod_j(t+x_j)}\ge0
$$

give $\sum_i\lambda_i S(x_i)\ge0$. Therefore $K^4$ is at least the sum of $|\lambda_i| A_i^2$ over negative coefficients divided by its counterpart over positive coefficients. We use a gridded linear program to propose alternating observations. Interpolating $P$ from its values on the positive indices makes the quotient a ratio of squared norms. A singular vector proposes roots. Decimal trial roots and residues are checked with fractions, yielding a lower bound over all rates and an upper bound from an explicit positive sum. No exclusion depends on the grid. The bounds agree to within 0.000001 in factor for all reported comparisons.

## What the amplitude data say

The table gives approximate optimal factors. The last column counts deletions of one frequency that preserve equality of the two optima.

| Panel | Pair floor | Single time | All mixtures | No gain after deletion |
|---|---:|---:|---:|---:|
| 2a | 1.1134 | 1.1175 | 1.1175 | 19/20 |
| 3a | 1.8395 | 1.8396 | 1.8396 | 15/15 |
| 3b | 1.0453 | 1.0888 | 1.0459 | 0/15 |
| 3c | 1.2857 | 1.2857 | 1.2857 | 15/15 |
| 3d | 1.2280 | 1.2501 | 1.2358 | 1/15 |
| 3e | 1.1218 | 1.1234 | 1.1234 | 15/15 |
| 3f | 1.3177 | 1.7711 | 1.3583 | 0/15 |

[Deletion results](../../projects/charging/results/optical_relaxation_deletions.csv). The changes in 3b and 3f survive all single deletions. The large discrepancy in 3a falls to 1.2633 on omitting the highest frequency. Over the overlapping range through 10.00021429 Hz the classification of every panel is unchanged. With the stricter common cutoff 2.5 Hz only 3b and 3c improve. These checks reuse points and cannot establish population prevalence.

**Noise metric.** To check the influence of weak signals, we added a uniform absolute allowance $e$ in fractions of each observed peak, using peak-normalized $A_i$. Replace the reciprocal intervals by $[(A_i+e)^{-2},(A_i-e)_+^{-2}]$, using an infinite upper limit at zero. The pair and chord checks use the most favorable ends. For example, a chord between lower limits cannot exceed the middle upper limit. Dropping the opposite chord test gives a necessary mixture condition. Retaining both is exact for a single time in the closure. [Additive results](../../projects/charging/results/optical_relaxation_absolute.csv) put the one-time errors at 2.19–5.02% of peak. Panel 3a, the worst by relative error, needs only 2.19% of peak. Under this metric a single time attains the mixture floor to within 0.000001 of peak for 2a, 3a and 3e. No calibrated noise model selects one metric.

## C66 · Timing supplies an independent constraint on the model

The binding amplitude triple in 2a is 0.01, 0.5 and 40 Hz. At the optimum the only relaxation time is 2.635835 s. This follows from equality at the two endpoint bounds and strict concavity for a nondegenerate spectrum. This number optimizes worst-case amplitude agreement. Its predicted phase lag differs from 2b by up to **3.311°**. A free phase offset reduces this to 2.957°, a free offset and signed delay to 2.953°. For an affine phase adjustment the optimum is half the largest absolute deviation of an interior residual from the chord through two others, by the same three-constraint argument. These checks treat phases as consistently unwrapped.

### Joint test without fixing the number of times

For a finite positive sum, poles and zeros of $F$ interlace on the negative real axis. Form a band from each positive pole rate to the next zero rate, with the final band extending to infinity. Let $\xi$ be its union's indicator. Writing the phase lag in radians and taking a reference frequency $f_0$ gives

$$
\begin{aligned}
\phi(f)&=\int_0^\infty \xi(t)\frac{f}{t^2+f^2}\,dt,\\
\log\frac{|F(if)|}{|F(if_0)|}&=
\int_0^\infty \xi(t)\left(\frac{t}{t^2+f^2}-\frac{t}{t^2+f_0^2}\right)\,dt .
\end{aligned}
$$

Integrating one band yields the difference of the corresponding arctangents and log magnitudes of the two factors. Conversely any disjoint bands with strictly positive starts and a final infinite band give positive residues by interlacing. Limits of finite positive sums preserve bounds at all measured positive frequencies.

For observed lags $v_i$ and log amplitudes $y_i$, choose real weights $p,q$ with $\sum q_i=0$. If fitting an unknown phase offset and signed delay, also set $\sum p_i=\sum f_i p_i=0$. With amplitude factor $K$ and lag allowance $e$ in radians, a necessary condition is

$$
p\cdot v+q\cdot y \le
 e\sum_i |p_i| + \log K\sum_i |q_i|
 +\int_0^\infty\left[\sum_i\frac{p_i f_i+q_i t}{t^2+f_i^2}\right]_+dt .
$$

This support bound is sharp in the closure for each contrast. Select the positive intervals of the rational integrand, trim a possible start at zero and append a distant terminal band if needed. More generally any density between zero and one can be approximated on these finitely many integrable kernels by indicator bands matching cell averages, after truncating tails. The closed response set is therefore convex. Separation after adding the error box and nuisance subspace makes the family of all contrasts sufficient for feasibility in the closure, including pure amplitude tests with $p=0$. Closure need not guarantee a finite physical fit at equality.

[Calculation](../../projects/charging/scripts/optical_phase.py) · [Trial bands and weights](../../projects/charging/scripts/optical_phase_trials.json). We used a linear program over frequency intervals with densities between zero and one to propose contrasts and trial bands. Each partially occupied interval contributes a central band of the chosen width. Stored trials include a high terminal band where required. Replay enforces nuisance cancellation with fractions, isolates all positive roots of the rational kernel with SymPy, integrates sign intervals using 50-digit mpmath interval calculations and bounds root neighborhoods by width times a kernel bound. Feasible upper errors come from directly integrating the trial bands. Tests separately evaluate partial fractions and numerical quadrature. The brackets describe numerical model discrepancies.

| Allowed amplitude factor | Fixed phase reference | Free offset and delay |
|---|---:|---:|
| 1.1175 | 3.25016–3.25039° | 2.92896–2.92905° |
| 1.1200 | 2.72685–2.72686° | 2.30593–2.30595° |
| 1.1300 | 2.72685–2.72686° | 2.26163–2.26164° |
| 1.1500 | 2.72685–2.72686° | 2.21428–2.21429° |

At 1.15 the lower contrasts use **only phase**, so even unlimited amplitude error cannot lower either phase floor. The difference between 1.1175 and 1.12 shows that near the amplitude optimum, slight extra amplitude flexibility can materially change the best possible timing fit. The paper describes synchronized acquisition. The signed delay is a sensitivity parameter, with no inference that a delay actually occurred.

## Prior work and decision

The screen covered [amplitude-only relaxation recovery](https://scispace.com/papers/recovery-of-distribution-of-relaxation-and-retardation-times-2yv8fynvrk), [positive exponential approximation](https://scispace.com/papers/chebyshev-approximation-to-data-by-positive-sums-of-5evyt9h27x), [Stieltjes reconstruction](https://scispace.com/papers/reconstructing-stieltjes-functions-from-their-approximate-2rpihlk3) and the [complete Bernstein representation](https://scispace.com/papers/bernstein-functions-theory-and-applications-1xeexh2387). The exponential representation applied to the reciprocal transfer underlies the phase formula. The elementary interlacing proof here avoids needing the full representation theorem. These were targeted indexed-reference checks. Priority for the exact improvement criterion, error bounds and optical application still requires comparison with earlier network synthesis and approximation results.

Repeat on independent particles with a measured noise floor at each frequency and simultaneous calibrated phase. Test frequency-dependent optical gain before assigning omitted dynamics to diffusion. The [contact study](../optical-controls/) and [geometric study](../optical-depth/) ask different questions of the same publication.

## Verification

The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transformed published measurements into original mathematical bounds and aggregate comparisons. No author endorsement is implied. The shared loader pins the original workbook SHA-256. Use Python 3.11+, NumPy, SciPy, xlrd 2.0.1, SymPy 1.14.0 and mpmath 1.3.0. Add --write to an analysis command to rebuild the tables.

~~~sh
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls -o /tmp/niu.xls
python3 projects/charging/scripts/optical_relaxation.py /tmp/niu.xls
python3 projects/charging/scripts/optical_phase.py /tmp/niu.xls
NIU_WORKBOOK=/tmp/niu.xls python3 projects/charging/tests/test_optical_relaxation.py
~~~
