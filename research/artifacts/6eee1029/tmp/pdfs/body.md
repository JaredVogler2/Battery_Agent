# How unknown amplitude changes the number of uptake readings needed

**Theoretical working paper · C44 · 28 December 2026**

[Analysis and certificates](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/scripts/uptake_amplitude.py) · [Results](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/results/uptake_amplitude.csv) · [Independent tests](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/tests/test_uptake_amplitude.py) · [Known-amplitude comparison](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-timing/README.md)

## Abstract

Under the ideal spherical step response, a nonconstant distribution of diffusion times can be separated from a single diffusion time by any two exact positive-time observations when step amplitude and baseline are known. **If the homogeneous fit can adjust its amplitude, every pair fits exactly and every triple fails to fit.** If it can also adjust the baseline, every triple fits and every quadruple fails to fit. These statements hold at arbitrary distinct positive times. They test rejection of a homogeneous explanation. Recovering the underlying distribution is a separate problem.

A determinant inequality for the spherical diffusion kernel gives these results. It also limits how many extrema can occur in the residual. We use this to certify the best achievable separation under bounded reading errors. For one synthetic example the critical error per reading falls from 0.991% of the step for known amplitude to 0.691% with free amplitude and 0.628% with both amplitude and baseline free. Early observations can have exponentially small discrimination even when the exact fit is impossible.

## 1. Setting and prior work

The model uses the classical spherical diffusion response to a prescribed surface concentration step (J. Crank, *The Mathematics of Diffusion*, 2nd ed., 1975, chapter 6). [C41](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/path-spread/README.md) discusses diffusion-time distributions and proves a strict two-time comparison. [C43](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-timing/README.md) treats timing uncertainty at known amplitude. Our proof uses classical methods of sign-regular kernels, Chebyshev systems and alternating approximation. Background includes Karlin and Studden, *Tchebycheff Systems* (1966), Karlin, *Total Positivity*, vol. 1 (1968), and Rice, *The Approximation of Functions*, vol. II (1969). The literature comparison is preliminary. We give the kernel-specific proof explicitly.

Assume spherical domains with uniform initial concentrations, constant diffusivity within each domain and the same normalized surface step. Use active-volume weights. For time $t$ in a reference unit write $z=\pi^2t$ and

$$
G(z)=1-\frac6{\pi^2}\sum_{n\ge1}\frac{e^{-n^2z}}{n^2},\qquad M(z)=E G(z/\tau).
$$

The positive diffusion time $\tau$ has a nonconstant distribution supported in $[a,b]$ with $0<a<b<\infty$. The reference curve $M$ sets the origin and unit of the vertical axis. Compare it with

$$
B(z)=o+gG(rz),\qquad r>0,\quad g>0.
$$

The competing fit has rate $r$, relative amplitude $g$ and either zero or unrestricted offset $o$. Relative parameters allow the two explanations to use different calibrations. A common unknown gain multiplying both predictions identically would cancel from an exact comparison. All precision statements here use a fixed unit of the reference step. The time origin is known.

\newpage

## 2. Exact identifiability

| Homogeneous fit | Number of readings always fit exactly | Minimum readings ruling out an exact fit |
|---|---:|---:|
| Free rate, known amplitude and offset | 1 | 2 |
| Free rate and amplitude, known offset | 2 | 3 |
| Free rate, amplitude and offset | 3 | 4 |

The first row is [C41](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/path-spread/README.md). For the others, take observations in increasing time order. When the offset is known, use the cumulative responses $f_i(r)=G(rz_i)$. When it is unknown, use the successive increments $f_i(r)=G(rz_{i+1})-G(rz_i)$, then set the offset to match the first level. In the second case the first time may be zero. All $f_i$ are positive.

**Kernel property.** For either choice, every order-two and order-three determinant with increasing times down the rows and increasing rates across the columns is strictly negative. Section 5 proves the claim.

For two such responses the ratio $X=f_2/f_1$ decreases strictly in $r$. The observed ratio is its weighted average over $r=1/\tau$, reweighting the law by $f_1$. There is a unique matching rate and a positive amplitude matching both values. For three responses put $Y=f_3/f_1$. As a function of $X$, $Y$ is strictly increasing and strictly convex. Indeed dividing each column of the order-three determinant by its first entry leaves rows $1,X,Y$ with $X$ decreasing across columns. The negative sign is exactly strict convexity. Jensen's inequality under the same reweighting places the observed ratio pair strictly above this curve. No single rate and amplitude can match all three. In particular a fit to the first two responses underpredicts the third.

### How wide an amplitude range makes every pair ambiguous?

Let $r_{ij}$ and $g_{ij}$ be the rate and gain matching cumulative observations at $z_i,z_j$. The ratio comparison above for $z_1<z_2<z_3$ implies

$$
r_{12}>r_{13}>r_{23},\qquad g_{12}<g_{13}<g_{23}.
$$

The fit to 1 and 2 underpredicts 3. Hence the 1 and 3 fit needs a lower rate and higher gain. It then overpredicts 2 since $f_2/f_1$ decreases with rate. Matching 2 and 3 requires a further decrease in rate and increase in gain.

Let $\mu=E\tau^{-1/2}$ and $\nu=E\tau^{-1}$. As a pair of times increases proportionally to infinity the gain tends to 1 since all fitted rates stay in $[1/b,1/a]$. As they decrease proportionally to zero the Poisson expansion gives

$$
G(z)=\frac6{\pi^2}\left(\sqrt{\pi z}-z/2\right)+o(z),\qquad
r_{12}\longrightarrow(\nu/\mu)^2,\qquad
g_{12}\longrightarrow g_*=\mu^2/\nu.
$$

To obtain the limits, use the expansion at $z$ and $cz$ for fixed $0<c<1$. The fitted gains stay bounded by the first equation and compact rate range. Subtracting $\sqrt c$ times the later equation from the earlier one gives $g_{12}r_{12}\to\nu$, while the leading term gives $g_{12}\sqrt{r_{12}}\to\mu$. Monotonicity under dilation now yields $g_*<g_{12}<1$ for every finite pair. Thus **all pairs admit exact fits with $|g-1|\le\delta$ precisely when $\delta\ge1-g_*$**. The fit is allowed to change with the pair.

For the equal-weight mixtures $(0.5,1.5)$ and $(0.25,2.25)$ the thresholds are 6.699% and 20%. At the two respective [C43](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-timing/README.md) known-scale time pairs, gains of approximately 0.962912 and 0.894655 already give exact fits.

## 3. The early-time limitation is stronger than parameter counting

The single comparison curve $g_*G((\nu/\mu)^2z)$ matches both algebraic terms over the entire early interval. For any upper time $T$ let $u=T/a$. Its absolute discrepancy for every $0\le t\le T$ is at most

$$
\frac{12}{\sqrt\pi}\sqrt{u}\ \frac{e^{-1/u}}{1-e^{-3/u}} .
$$

Indeed the remainder after the two terms in $G(z)$ is positive and equals

$$
\frac{6}{\pi^2}\sqrt{\pi}\int_0^z w^{-1/2}\sum_{n\ge1}e^{-\pi^2 n^2/w}\,dw .
$$

This follows by Poisson summation as in C41. Replace $w$ in each exponential by $\pi^2u$, use $n^2\ge1+3(n-1)$ and integrate $w^{-1/2}$. The fitted rate lies in $[1/b,1/a]$ because $\nu/\mu$ is a weighted mean of $\tau^{-1/2}$. Both remainders therefore lie between zero and the same bound. Their difference satisfies the displayed inequality.

At $T=0.01$ the two examples have discrepancies below $1.90\times10^{-22}$ and $1.93\times10^{-11}$ respectively, even with continuous observation. These upper bounds use $\pi>3$ in the prefactor. Increasing sampling density alone cannot overcome bounded errors that permit a common midpoint trace.

## 4. Finite precision and optimal separation

Let $d$ be the infimum over fits of the maximum absolute residual $M-B$ on the chosen observations. With a closed allowance of $\pm\epsilon$ at each reading under **each** explanation, the boxes are disjoint for $\epsilon<d/2$ and overlap for $\epsilon>d/2$. At equality they overlap when the optimum is attained, as for the full curve proved below.

### Why three or four contacts suffice

Two distinct fits with zero offset differ in sign at most once, by the order-two ratio test in Section 2. With free offsets their difference has at most two zeros. Three would imply equal consecutive increments and hence identical rate, gain and offset. Thus a trial fit with residual signs $+,-,+$ at three successive points forces every zero-offset fit to incur at least the smallest displayed magnitude. A better fit would have to cross the trial fit twice. With free offsets use $-,+,-,+$ at four points. For these statements an endpoint at infinity is allowed by taking limits of strict inequalities.

For the entire curve including its limits, these lower bounds are sharp at the optimal contacts. First, a best fit exists. Gain one and offset zero with rate chosen to match the half-uptake time give error strictly below $1/2$ on the compactified time interval, by monotonicity on each side. For a sublevel of error $e<1/2$, the endpoints imply $|o|\le e$ and $1-2e\le g\le1+2e$. Rates tending to zero or infinity would leave a constant on all finite positive times along a convergent subsequence of gain and offset. No such constant has error below $1/2$. This bounds the rates away from both limits.

The derivative of the residual with respect to log time has at most two positive-time zeros. Otherwise a single positive multiple of the derivative kernel would fit its mixture at three times, contradicting the same determinant and Jensen argument as in Section 2. Hence the only possible contacts of maximal absolute error are the two endpoints and at most two interior extrema. The zero-offset fit cannot have a contact at zero.

At a best fit the contacts must alternate. Here is a direct argument. Write $F=G(rz)$ and $f=dF/d\log z$. Perturbations of gain and log rate span $F,f$ to first order. The ratio $f/F$ decreases strictly from $1/2$ to zero. This follows from strict log concavity of $f$ in log time, because $F/f$ is the integral of $f(w-v)/f(w)$ over $v>0$ in log coordinates $w$, and these ratios increase strictly. Thus any contact signs with at most one change can be matched strictly by a linear combination of $F,f$ on the positive contacts. A small parameter change of that sign improves the maximum error.

For free offset the perturbations also include 1. As a function of $F$, $f$ is strictly concave since $df/dF=d\log f/d\log z$ decreases strictly. Signs with two changes can be matched by subtracting a secant through two intervening points from $f$ and choosing the overall sign. Fewer changes need only an affine function of $F$. The improvement arguments are uniform by continuity near the finite contact set, compactness away from it and continuous parameter derivatives up to the endpoints. This proves alternation and forces both interior extrema plus the terminal limit, with the initial endpoint added for free offset. Approaching the limit with a finite time gives arbitrarily close discrimination. The numerical results below certify finite witnesses directly.

### Numerical comparison

The reference pairs are C41's $t=0.1,0.3$ and C43's reported known-scale pair for each mixture. Add $t=1$ to both, and include $t=0$ whenever the offset is free. The final column brackets the best possible per-reading tolerance for **any** set of observations by a full-curve upper bound and a finite lower witness.

| Reference times | Offset | C41 pair plus | C43 pair plus | Finite witness interior times | Best tolerance interval |
|---|---|---:|---:|---|---|
| 0.5, 1.5 | Zero | 0.004899 | 0.006574 | 0.024669, 0.218003 | 0.00690954038-0.00690954049 |
| 0.5, 1.5 | Free | 0.004793 | 0.006038 | 0.036635, 0.227969 | 0.00627676298-0.00627676309 |
| 0.25, 2.25 | Zero | 0.012926 | 0.021098 | 0.017238, 0.179905 | 0.02314365619-0.02314365630 |
| 0.25, 2.25 | Free | 0.012597 | 0.019356 | 0.025806, 0.194479 | 0.02062124692-0.02062124703 |

The free-offset witnesses include a reading at zero. If readings must all have strictly positive times, continuity preserves any strictly smaller separation bound for a sufficiently small positive first time. The finite witnesses use $z=80$ for the last point, or $t=80/\pi^2$. The CSV provides the precise interior $z$ values. At an error allowance of 0.007 the less dispersed example cannot be separated by **any** number of observations with free amplitude, even if the offset is known. C43's two observations suffice when amplitude and offset are known.

**Verification.** A floating-point search solves for two stationary points, a rate and an error $d$, using $o=0$ or $o=d$ and $g=1-o-d$. At the first interior point the proposed residual is $+d$, at the second $-d$. The checker uses only the rounded candidates. It encloses alternating residuals at the finite witnesses, then verifies opposite derivative signs at offsets $\pm10^{-11}$ in $z$ around each proposed extremum. The two-zero limit above excludes any further extrema. Within each bracket monotonicity of both component curves bounds the difference from their endpoint values. Include the endpoint residuals $-o$ and $1-o-g$. For each baseline the alternating magnitudes alone bound the optimum on those observations.

Specifically, let $u,v,w$ be the three positive baseline arguments. For zero offset, solve for $r$ by matching the following ratio for $F(z)=G(rz)$ to its value for $F=M$,

$$
\frac{F(v)+F(w)}{F(u)+F(v)}.
$$

Match the denominator by scaling with $g$. This produces equal and opposite consecutive residuals. For free offset include the initial reading at zero. Match $(F(w)-F(u))/F(v)$ instead and set $g=M(v)/G(rv)$. Set $o$ to half the remaining unshifted residual at $u$. Both ratios decrease strictly with $r$ by the order-two sign, splitting the overlapping intervals into disjoint increments in the second case. The checker verifies the resulting signs and magnitudes directly, including the uncertainty in representing $\pi^2$ for the baseline times.

The [C39 enclosure](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/scripts/diffusivity_order.py) and [C43 arithmetic](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/scripts/uptake_timing.py) use rational arguments, integer bounds for exponentials and a checked bracket for $\pi^2$. The omitted tail of the derivative of the deficit series at argument $z$ is bounded by $2^{-84}/z$ because the last included exponential is at most $2^{-84}$ and the successive ratio is at most $e^{-z}$. The tolerance intervals are rounded outward. All calculations use synthetic model inputs.

## 5. Proof of the kernel property

Let $w=\log z$, $\partial=d/dw$, and $S(z)=\sum_{n\ge1}e^{-n^2z}$. Up to a positive constant the log-time derivative of $G$ is $f(w)=zS(z)$. Write $W_j(h)=\det[\partial^{i+k}h]_{i,k=0}^{j-1}$. We prove $W_2(f)<0$ and $W_3(f)<0$. The first follows from [C41](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/path-spread/README.md), which shows that $-zS'(z)/S(z)$ is strictly increasing with positive derivative. Exponential rescaling $h\mapsto C e^{\alpha w}h$ with $C>0$ preserves these signs by triangular row and column operations.

For the third determinant replace the operators $1,\partial,\partial^2$ in both rows and columns by $1,\partial,L$ with $L=\partial^2+c\partial+d$, holding $c,d$ fixed during differentiation at the point. This leaves the determinant unchanged. Taking the Schur complement of its positive first entry $h$ gives diagonal terms

$$
W_2(h)/h<0,\qquad L^2h-(Lh)^2/h .
$$

It suffices to make the latter positive since the complement is symmetric.

**Small arguments, $z\le8/5$.** Use Poisson summation and rescale to

$$
h=\sqrt{z/\pi} S(z)=\tfrac12(1-\sqrt{z/\pi})+\sum_{n\ge1}e^{-u_n},
\qquad u_n=\pi^2n^2/z.
$$

Here $h>1/8$ and $u_n>6n^2$. Set $L=\partial^2-\partial/2$ to annihilate the first two terms. On each exponential, with $u=u_n$,

$$
Le^{-u}=u(u-3/2)e^{-u},\qquad
L^2e^{-u}=u^4\left(1-7/u+41/(4u^2)-9/(4u^3)\right)e^{-u}.
$$

The parenthesis increases for $u\ge6$ and exceeds $1/10$. Cauchy-Schwarz bounds $(Lh)^2$ by $(\sum e^{-u})(\sum u^4 e^{-u})$. The first sum is at most $e^{-6}/(1-e^{-18})<1/300$. This gives the required strict sign.

**Large arguments, $z\ge8/5$.** Use $h=S(z)$ and $L=\partial^2+(2z-1)\partial+z^2$ with coefficients frozen. For $u=n^2z$,

$$
Le^{-u}=(u-z)^2 e^{-u},\qquad
L^2e^{-u}=\left[(u-z)^4-4u(u-z)^2+2u^2\right]e^{-u}.
$$

The first mode contributes zero to $Lh$ and positively to $L^2h$. For $n\ge2$, $v=(u-z)^2/u\ge18/5$, so $1-4/v+2/v^2>0.04$. Cauchy-Schwarz bounds $(Lh)^2/h$ by $\sum_{n\ge2}(u-z)^4e^{-u}$ times a fraction at most $e^{-3z}/(1-e^{-5z})<0.01$. This completes the determinant proof. Both series permit termwise differentiation locally on positive arguments.

**From local to ordered determinants.** For three functions $p,q,h$ with $p>0$, negative first-pair Wronskian and negative three-function Wronskian, divide their evaluation columns by $p$. The coordinate $q/p$ decreases, and $h/p$ is strictly convex as a function of $q/p$ since its second derivative has sign given by the three-function Wronskian divided by $(q/p)'^3$. Thus determinants at three ordered points are negative. Apply this first to $f,f',f''$ with derivatives in log time. It gives the negative three-function Wronskian of any three ordered translates of $f$, evaluated by shifting all arguments together. Their first-pair Wronskian is negative by strict log concavity. A second application proves the order-three sign for $f(\log z_i+\log r_j)$. Log concavity gives the order-two sign directly.

Rows for increments are integrals of these derivative rows over ordered disjoint log-time intervals. Determinant multilinearity preserves the strict signs. For cumulative responses subtract each preceding row, working from the bottom, to obtain such increments starting at log time $-\infty$. All integrals converge. This proves the kernel property used throughout.

## Reproduction and decision

~~~sh
python3 projects/charging/tests/test_uptake_amplitude.py
python3 projects/charging/scripts/uptake_amplitude.py
~~~

Use --write on the second command to regenerate the CSV. Tests include independent series and high-precision determinant checks, fitted nuisance parameters, both kernel regimes, a deliberately invalid witness and full replay.

**Decision.** Include calibration uncertainty when interpreting early uptake. Establishing a nonconstant diffusion-time distribution requires the spherical model and ruling out other causes of curvature. Unknown time origin, finite interfacial kinetics, nonuniform initial concentration, changing baseline, correlated model discrepancy and uncertainty in the reference distribution are outside these certificates. Next test bounded independent calibration information and timing uncertainty jointly against a finite observation horizon. These mathematical observations do not specify cell operation or hardware.


\clearpage

# How long must an ideal uptake trace be to distinguish a mixture?

**Theoretical working paper · C45 · 28 December 2026**

[Analysis and certificates](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/scripts/uptake_horizon.py) · [Numerical bounds](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/results/uptake_horizon.csv) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/tests/test_uptake_horizon.py) · [Full-curve comparison](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-amplitude/README.md)

## Abstract

For a spherical concentration step, consider a known mixture of diffusion times and a homogeneous alternative with unknown rate and amplitude. How much bounded reading error can be tolerated before the two explanations overlap? We prove that the optimal tolerance increases strictly with observation duration. Three observations capture all the discrimination of a continuous trace. A free baseline raises the count to four, including time zero. We derive the exponentially small short-duration limit and its first correction. The correction distinguishes the two baseline assumptions.

For a synthetic equal-weight mixture of diffusion times 0.25 and 2.25, a 2% error allowance on each explanation puts the critical observation horizon at approximately 0.590536 with known baseline or 0.935556 with free baseline. For the narrower mixture 0.5 and 1.5 even the entire curve cannot overcome 1% error. All times are in the same reference unit as the diffusion times. These are limits under an ideal model.

## 1. Question and assumptions

Use the classical spherical step solution from J. Crank, *The Mathematics of Diffusion*, 2nd ed. (1975), chapter 6. Domains have uniform initial concentration, independent diffusion at constant diffusivity and a common prescribed concentration step at the surface. A domain's diffusion time is $\tau=L^2/D$ for radius $L$ and diffusivity $D$. Use active-volume weights and a nonconstant distribution supported on $[a,b]$, where $0<a<b<\infty$. Write

$$
G(z)=1-\frac{6}{\pi^2}\sum_{n\ge1}\frac{e^{-n^2z}}{n^2},
\qquad F_r(t)=G(\pi^2rt),\qquad M(t)=E F_{1/\tau}(t).
$$

Compare the known reference $M$ to $B(t)=o+gF_r(t)$ with $r,g>0$ and offset $o=0$ or $o\in\mathbb R$. Time zero and reference step units are known. On $[0,T]$ define

$$
d(T)=\inf_B\max_{0\le t\le T}|M(t)-B(t)|,\qquad
\epsilon_*(T)=d(T)/2.
$$

With closed error boxes of radius $\epsilon$ at every observation under **each** explanation, separation is possible precisely when $\epsilon<\epsilon_*(T)$. At equality a midpoint trace fits both explanations since a minimizer exists. The threshold for an allowance applied only to the homogeneous fit against exact reference values is $d(T)$.

[C41](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/path-spread/README.md) introduced both synthetic examples. The labels mean_time and mean_length indicate which moment matched a unit reference there. Here the homogeneous model can adjust its rate freely. [C43](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-timing/README.md) treated known amplitude and [C44](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-amplitude/README.md) allowed unknown amplitude and offset on the full curve. This analysis extends C44 to bounded durations. The kernel and alternation arguments use classical ideas from Karlin and Studden, *Tchebycheff Systems* (1966), Karlin, *Total Positivity*, vol. 1 (1968), and Rice, *The Approximation of Functions*, vol. II (1969). The literature review is preliminary.

### Scope relative to earlier work

[Loughlin, Derrah and Ruthven (1971)](https://scispace.com/papers/on-the-measurement-of-zeolitic-diffusion-coefficients-25v84c4syl?utm_source=chatgpt&utm_medium=tool) related departures from a single spherical diffusion curve to measured zeolite size and shape distributions. [Berens and Huvard (1981)](https://scispace.com/papers/particle-size-distribution-of-polymer-powders-by-analysis-of-4hpdq8aqcj?utm_source=chatgpt&utm_medium=tool) fitted fractions of polymer powders of different diameters from sorption curves. The physical effect of a size distribution and inverse fitting of a mixture have long precedents.

Earlier work also covers [nonlinear uniform approximation of exponential curves](https://scispace.com/papers/vector-valued-approximation-and-its-application-to-fitting-nk9wqi03vk?utm_source=chatgpt&utm_medium=tool), [spacing observations to distinguish competing models](https://scispace.com/papers/optimal-design-for-model-discrimination-choosing-the-best-4sx1zxkews?utm_source=chatgpt&utm_medium=tool) and [support points for exponential regression discrimination](https://scispace.com/papers/optimal-discrimination-designs-for-exponential-regression-9fn13cc1po?utm_source=chatgpt&utm_medium=tool). The last record is listed as posted content. The candidate contribution here is narrower. We characterize the optimal **finite-duration uniform error for this spherical kernel**, with a competing free gain and optional offset, and derive its first baseline-dependent short-time correction. The contact points depend on the specified distribution and horizon. One set of three or four fixed times is not asserted to work optimally for all mixtures.

We screened SciSpace records and abstract excerpts on 28 December 2026 using two questions.

- How does a particle size distribution affect the transient uptake curve and fitted diffusivity in diffusion-controlled sorption in spherical particles compared with a single radius?
- What are the best uniform approximations and optimal experimental designs for discriminating between a mixture of exponential decay curves and a single decay with unknown amplitude and offset?

These excerpts cannot establish novelty. Full-text comparison should address variation-diminishing kernels, nonlinear minimax approximation, sorption kinetics and experimental design. The [companion determinant proof at a fixed revision](https://github.com/JaredVogler2/Battery_Agent/blob/56571977d80ca28ccc64343f8430e807cf420c5b/manuscripts/uptake-amplitude/README.md#5-proof-of-the-kernel-property) supplies the analytic input for the contact count.

## 2. A finite duration has a unique best fit

**Theorem.** For each $T>0$ there is a unique minimizer. Its residual $R=M-B$ reaches its maximum magnitude at exactly the following points, with $0<x<y<T$.

| Baseline | Times | Residuals |
|---|---|---|
| Known | $x,y,T$ | $d,-d,d$ |
| Free | $0,x,y,T$ | $-d,d,-d,d$ |

On these points alone the best error is already $d(T)$. Additional observations cannot increase this separation. Both $d(T)$ curves are continuous and strictly increasing, with the free-baseline curve strictly below the known-baseline one at every positive finite $T$.

**Kernel input.** [C44, sections 2 and 5](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-amplitude/README.md) proves strict negative signs for all order-two and order-three determinants of the spherical kernel with increasing times down the rows and increasing rates across columns. This holds separately for positive cumulative responses, successive disjoint increments and derivatives with respect to log time. Consequently the ratio of a later response to an earlier one strictly decreases with rate. Three such responses of a nonconstant mixture cannot be matched by a single positive multiple of the kernel. Indeed dividing three rows by the first gives $1,X,Y$ with $Y$ strictly convex in $X$. Reweighting the mixture by its first response and applying Jensen shows that a fit to responses 1 and 2 underpredicts 3. Thus the rates matching successive pairs obey $r_{12}>r_{23}$ for all three types of response.

**Existence.** For fixed $T$ put $u=M/M(T)$ and $H_r=F_r/F_r(T)$. At each interior time $H_r$ increases in $r$, and $u$ is an average of $H_r$ weighted by the terminal responses. A rate outside $[1/b,1/a]$ can be moved to the nearest endpoint keeping $c=gF_r(T)$ fixed. This moves $H_r$ toward $u$ everywhere. The new residual lies between the old one and $M-o-cu$, an affine function of $u$ with the same endpoint residuals. The maximum error cannot increase.

Take $c=M(T)$ and $o=0$. Choose the rate matching $H_r=1/2$ at the time where $u=1/2$, possible by the weighted average. Strict monotonicity in time makes the maximum error $e<M(T)/2$. Any fit with error at most $e$ has $|o|\le e$ and $|c-M(T)|\le2e$. Together with the rate restriction this gives a compact search set with $c>0$. There is a minimum, positive by the three-response property.

**Alternation.** The derivative of $R$ has at most two positive zeros. Three would violate the three-response property for log-time derivatives. At a best fit the signed contacts must alternate at least twice for known baseline and three times for free baseline. To see this, put $F=F_r$ and $f=dF/d\log t$. By C44, $f/F$ strictly decreases and $f$ is strictly concave as a function of $F$. Perturbing gain and log rate gives any first-order change in the span of $F,f$. This matches any sign pattern with at most one change on the positive contacts. A free offset adds a constant, allowing two changes by subtracting a secant from $f$ through intermediate points and choosing the overall sign. Fewer changes then need only an affine function of $F$. Matching the residual signs strictly would improve the fit by a sufficiently small perturbation, using continuity near the finite contacts and compactness elsewhere. The artificial rate restriction used for existence does not constrain perturbations in the original problem.

Only the endpoints and at most two interior extrema can be contacts. The initial residual vanishes for known baseline. This forces the stated times. To determine sign, use the three cumulative responses in the first case, or three successive increments between the four contacts in the second. The signs $-,+,-$ of mixture minus fit on these responses would give $r_{12}<r<r_{23}$ by the ratio test, impossible. Thus the terminal residual is positive.

**Optimality and uniqueness.** For any trial curve giving the indicated alternating signs, no rival can have strictly smaller maximum error than the smallest contact magnitude. Otherwise their difference would alternate strictly across the three responses. The ratio of two homogeneous responses is strictly monotone across these rows when rates differ and constant at equal rates. This precludes alternation. Even weak signs $+,-,+$ for a rival minus an optimal fit force identical rates and gains. With free baseline the offset then agrees by the opposite contact signs. The same argument proves finite-set optimality. Equality between the two baseline minima would make a zero-offset fit optimal with free baseline, contradicting the required contact at zero.

**Dependence on duration.** Compactness as above applies locally uniformly in $T$ upon scaling time to $[0,1]$. A fixed strictly sub-half-error trial at a given horizon remains so in a sufficiently small neighborhood. The minimum therefore varies continuously. Equal minima at $T_1<T_2$ would give the same fit by uniqueness. Its terminal contact at $T_1$ would become a third interior extremum, impossible. Moreover, writing $d_\infty$ for the full-curve minimum,

$$
0<d_\infty-d(T)\le 1-M(T)\le e^{-\pi^2T/b}.
$$

The finite-horizon residual continues increasing beyond $T$ because both derivative zeros have already occurred. Its further increase is bounded by that of $M$ since $B$ increases. The last bound uses the positive series weights summing to one. This controls the remaining benefit of extending an already long trace.

## 3. How rapidly short traces lose discrimination

For a **finite** nonconstant mixture let $a$ be its smallest time and $w>0$ its mass there. Put $q=a/T$ and use $s=\sqrt2-1$ for known baseline or $s=1/2$ for free baseline. Write $C=1/(1-s)$. As $q\to\infty$,

$$
\boxed{\displaystyle
\epsilon_*(T)=\frac{3w}{2\sqrt\pi}\,q^{-3/2}e^{-q}
\left[1-\frac{3/2+C(1+\log(q/C))}{q}
+O\!\left(\frac{\log^3 q}{q^2}\right)\right].}
$$

The leading term is identical under either baseline assumption. The ratio of free to known tolerance first falls below unity by $(1-1/\sqrt2)(\log q)/q+O(1/q)$. This is an asymptotic statement for a fixed mixture. For moderate $q$ the certified table below is preferable.

**Proof.** By the Poisson summation formula in C44, with $c=6/\sqrt\pi$,

$$
G(\pi^2u)=c\sqrt u-3u+P(u),\qquad
P(u)=c\int_0^u x^{-1/2}\sum_{n\ge1}e^{-n^2/x}\,dx .
$$

Write $L(t)=E P(t/\tau)$. The first image at the fastest time dominates. Substituting $z=1/x-q$ in that integral gives

$$
L(T)=wcq^{-3/2}e^{-q}
\left[1-\frac{3}{2q}+O(q^{-2})\right],
\qquad
W(v)=\frac{L(Tv^2)}{L(T)}
=v^3e^{-q(v^{-2}-1)}(1+O(1/q)).
$$

The second estimate is uniform for $0<v\le1$. The first image contributes the factor $\int_0^\infty e^{-z}(1+z/q)^{-3/2}dz$, with the expansion above by Taylor's theorem. Other images and slower times are exponentially smaller because of the fixed gap. Also $W$ is increasing and convex in $v$ since differentiating the integral cancels the inverse square root and leaves positive increasing exponentials.

**Reducing to a quadratic.** Write $\mu=E\tau^{-1/2},\ \nu=E\tau^{-1}$. For any bounded coefficients of $p(v)=p_0+p_1v+p_2v^2$ with $p_0=0$ if required, take

$$
o=L(T)p_0,\qquad g\sqrt r=\mu+\frac{L(T)p_1}{c\sqrt T},
\qquad gr=\nu-\frac{L(T)p_2}{3T}.
$$

These define positive $g,r$ for large $q$. The rate tends to $(\nu/\mu)^2<1/a$, so $gP(rTv^2)/L(T)$ is uniformly exponentially small. Therefore $R(Tv^2)/L(T)=W(v)-p(v)$ up to an exponentially small term. It suffices to exhibit one near-optimal trial with alternating contacts. This avoids assuming that every near-optimal fit admits a uniform parameter expansion.

**The terminal layer.** Define

$$
y=1-\frac{\log(q/C)}{2q},\quad z=y-\frac{1}{2q},\quad
e=\frac12\left(\frac{z(1-s)}{1-sz}\right)^2,\quad
p(v)=e\left[2\left(\frac{v-sz}{z(1-s)}\right)^2-1\right].
$$

Then $p(0)$ is zero or $e$ as required, $p(sz)=-e$, $p(z)=e$ and $p(1)=1-e$. At $y$, expansion and direct differentiation of the integral for $W$ give

$$
W(y)=C/q+O(\log^2q/q^2),\qquad W'(y)=2C+O(\log^2 q/q).
$$

Indeed $q(y^{-2}-1)=\log(q/C)+O(\log^2q/q)$ and $W'(y)=2q e^{-q(y^{-2}-1)}(1+O(1/q))$. The quadratic satisfies $p(y)=e+C/q+O(\log q/q^2)$ and $p'(y)=2C+O(\log q/q)$. Hence at $sz,y,1$, adding zero first for free baseline, the residual alternates with magnitudes $e+O(\log^2q/q^2)$ in units of $L(T)$. This gives the lower bound by Section 2.

For the upper bound, on $[0,z]$ we have $|p|\le e$. Here $W$ is exponentially small up to $v=0.9$, and $p$ is positive from 0.9 to $z$ for large $q$, where $W\le W(y)=O(1/q)$. On $[z,1]$ use the tangent of $W$ at $y$ as a lower bound. The derivative difference at $y$ times the interval length is $O(\log^3 q/q^2)$ and $p''$ is bounded. Thus $W-p\ge-e-O(\log^3 q/q^2)$. For the upper side, the chord of $W$ from $z$ to 1 has slope tending to infinity and eventually exceeds $p'$ in slope throughout. Therefore $W-p\le W(1)-p(1)=e$ there. We have proved $d(T)/L(T)=e+O(\log^3 q/q^2)$. Expanding $e$ proves the formula.

## 4. Certified examples

The two mixtures use equal active-volume weights. Entries are critical errors **per reading** as fractions of the reference step, rounded for display. The full-curve row uses C44.

| Horizon | 0.5, 1.5 known | 0.5, 1.5 free | 0.25, 2.25 known | 0.25, 2.25 free |
|---:|---:|---:|---:|---:|
| 0.025 | 6.8723e-12 | 6.6386e-12 | 3.3801e-7 | 3.2070e-7 |
| 0.1 | 0.00008514 | 0.00007879 | 0.00159275 | 0.00144779 |
| 0.2 | 0.00130277 | 0.00118323 | 0.00732928 | 0.00660863 |
| 0.5 | 0.00556368 | 0.00503733 | 0.01850416 | 0.01651636 |
| 1 | 0.00685030 | 0.00622111 | 0.02261617 | 0.02015264 |
| 2 | 0.00690946 | 0.00627668 | 0.02313708 | 0.02061540 |
| Full | 0.00690954 | 0.00627676 | 0.02314366 | 0.02062125 |

By strict increase there is at most one horizon where $\epsilon_*(T)$ equals a specified allowance. Each number below is the center of a certified bracket of radius $10^{-8}$. Guaranteed separation requires a duration **strictly above** the true crossing. A dash means the full curve cannot reach that tolerance.

| Allowance | 0.5, 1.5 known | 0.5, 1.5 free | 0.25, 2.25 known | 0.25, 2.25 free |
|---:|---:|---:|---:|---:|
| 0.1% | 0.18203923 | 0.18811154 | 0.08626633 | 0.08872565 |
| 0.5% | 0.43749515 | 0.49475571 | 0.16081906 | 0.16970953 |
| 1% | - | - | 0.24871697 | 0.27157402 |
| 2% | - | - | 0.59053599 | 0.93555643 |

For the wider mixture the free baseline costs about 4% in duration at 0.1% allowance and about 58% at 2%. The latter lies close to the free-baseline ceiling. The duration penalty can be substantial even when the loss in ultimate tolerance is modest.

### Verification

The [CSV](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/results/uptake_horizon.csv) has 60 fixed horizons and both sides of 12 crossings. A decimal Newton solve proposes interior contacts, rate, gain and error. For inverse searches the horizon replaces the fixed target error among the unknowns. The checker uses only the rounded proposals and rational bounds, independently of convergence accuracy.

* The fields z1 and z2 are exact rational trial locations in $z=\pi^2t$ units. The fields time_1 and time_2 are rounded displays. The terminal horizon uses $t$ units. Trial coefficients describe a comparison curve. Only the lower and upper tolerance fields certify the optimized value.
* The checker uses [C39 integer exponential bounds](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/scripts/diffusivity_order.py), [C43 series enclosures](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/scripts/uptake_timing.py), the [C44 derivative tail](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/scripts/uptake_amplitude.py) and a Machin-series interval for $\pi^2$. The terminal argument is enclosed with that interval. The smallest signed alternating residual provides the lower bound for every fit.
* Opposite derivative signs at relative offsets $\pm10^{-9}$ around both trial locations certify the two stationary-point brackets. Section 2 excludes any further extrema. For the residual in $z$ units, $|R''(z)|\le(1+g)/z^2$ since $x^2e^{-x}\le4/e^2<1$ in each spherical mode and their weights sum to one. Taylor's theorem with the enclosed central slope bounds deviations over each bracket. Including both endpoints gives the uniform upper bound. The critical error intervals after division by two and outward rounding have width at most $3\times10^{-18}$ in reference units.
* Tests independently compare a direct eigenfunction series, check common time rescaling and the tail and crossing inequalities, reject invalid witnesses and exercise the short-time correction against the scaled first image. The numerical short-time test is a check on the expansion. The finite-horizon certificates use the full spherical series.

~~~sh
python3 projects/charging/tests/test_uptake_horizon.py
python3 projects/charging/scripts/uptake_horizon.py
~~~

The second command checks the saved CSV byte for byte. Add --write to regenerate it. Python standard library only.

### Independent short-duration calculation

Run `python3 projects/charging/tests/short_uptake.py` for the following comparison. The [second solver](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/tests/short_uptake.py) uses the original spherical eigenfunction sum with up to 480 decimal digits and scalar updates for rate and extrema. It avoids the image expansion in the fit. It agrees with all six overlapping certified intervals. At $q=320$, another 30 digits change the tolerance by less than $10^{-18}$ relatively. Each entry shows fitted tolerance divided by the leading term, followed by the corresponding two-term prediction. Both mixtures agree at the displayed precision for these rows.

| $q=a/T$ | Known baseline, fit / prediction | Free baseline, fit / prediction |
|---:|---:|---:|
| 80 | 0.887587 / 0.877816 | 0.875692 / 0.864028 |
| 320 | 0.963087 / 0.962058 | 0.958604 / 0.957343 |
| 1,000 | 0.986061 / 0.985914 | 0.984254 / 0.984071 |

At $q=20$ the expansion underestimates the full tolerance by about 11-13%. At $q=1000$ it agrees to within 0.019%. Use the full series to make decisions at moderate durations. The high-precision checks are numerical evidence for the limiting formula. Only the separate rational calculations give the certified intervals.

## Decision and limits

Report observation duration with any amplitude-uncertain claim of distinguishability. Under the model, increasing observation density at a fixed duration cannot surpass the stated threshold. The optimum for free baseline uses the initial level. Excluding that level or imposing an earliest observation time can change attainability. The two examples assume a fixed known reference shape and absolute time scale. Unknown origin, finite surface kinetics, variable diffusivity, correlated discrepancy, and errors in the reference distribution can alter the comparison. Rejecting a homogeneous response does not recover the underlying distribution or establish a particular material mechanism. No empirical cell observations enter this work. A next test is to combine bounded independent gain information with a positive earliest observation time.


\clearpage

# A delayed start can reverse which diffusion mixture is easier to identify

**Theoretical working paper · C46 · 28 December 2026**

[Certificates](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/scripts/uptake_delay.py) · [Results](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/results/uptake_delay.csv) · [Independent tests](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/tests/test_uptake_delay.py) · [Zero-delay baseline](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-horizon/README.md)

## Abstract

We test when a known mixture of spherical diffusion times can be distinguished from a single diffusion time with free amplitude and baseline. Delaying the first observation strictly reduces the maximum tolerable error, even with continuous observation thereafter. The initial loss scales as the square root of the delay. Near the last admissible start, the required terminal time diverges logarithmically. For a finite mixture observed from a very late start, the leading discrimination signal decays at the rate of its **second slowest** diffusion time.

For equal weights at diffusion times 0.25 and 2.25 with a 2% error allowance under each explanation, the latest-start boundary lies between 0.0001361447880 and 0.0001361447882. Beyond it, even the full remaining curve cannot guarantee separation. A second example with times 0.5 and 1.5 is initially harder to distinguish, yet eventually easier. These are dimensionless synthetic comparisons.

## 1. Model, provenance and prior work

Use J. Crank's spherical step solution (*The Mathematics of Diffusion*, 2nd ed., 1975, chapter 6). Assume uniform initial concentration, constant diffusivity within each independent domain, a common prescribed surface concentration step and active-volume weights. Let the diffusion time be $\tau=L^2/D$ for radius $L$ and diffusivity $D$. Use a nonconstant law on $[a,b]$ with $0<a<b<\infty$. In reference step units write

$$
F_r(t)=1-\frac6{\pi^2}\sum_{n\ge1}\frac{e^{-n^2\pi^2rt}}{n^2},
\qquad M(t)=E F_{1/\tau}(t),\qquad B(t)=o+gF_r(t).
$$

The alternative has unrestricted offset $o$ and positive gain $g$ and rate $r$. The reference shape, time scale and origin are known. Time since the step lies in $[S,T]$ with $0\le S<T\le\infty$. Include the limiting value at infinity when using that endpoint. Let

$$
R=M-B,\quad d(S,T)=\inf_{o,g,r}\|R\|_{\infty,[S,T]},\qquad
\epsilon_*(S,T)=d(S,T)/2.
$$

Independent closed error allowances of $\pm\epsilon$ per reading under **each** explanation permit guaranteed discrimination with optimally chosen observations precisely when $\epsilon<\epsilon_*$. A midpoint curve witnesses overlap for any larger allowance including equality since a minimum exists. The tolerance is relative to the original full step. Renormalizing by the change remaining after $S$ would pose a different question.

[C41](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/path-spread/README.md) introduced the two synthetic laws. [C43](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-timing/README.md) considered known calibration, [C44](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-amplitude/README.md) established the order-three spherical kernel property, and [C45](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-horizon/README.md) considered a finite endpoint with access to the initial reading. The present comparison removes access to the initial level while retaining a known time origin. Our methods use sign-regular kernels and uniform approximation. See Karlin and Studden, *Tchebycheff Systems* (1966), Karlin, *Total Positivity*, vol. 1 (1968), and Rice, *The Approximation of Functions*, vol. II (1969). This theoretical comparison uses no measured samples. The prior-work review is preliminary.

## 2. A delayed window and its sensitivity

**Theorem.** There is a unique best fit. The contacts of its maximum error are exactly $S,x,y,T$ with $S<x<y<T$, and residuals $-d,d,-d,d$. These four observations alone achieve the same discrimination as the full window. When $T=\infty$ any strictly lesser separation can be attained at finite times by moving the last point sufficiently far out. The error strictly decreases with $S$ and strictly increases with $T$.

**Proof.** We supply the changes needed in the [C45 argument](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-horizon/README.md). For ordered positive-length increments of $F_r$, the ratio of the later to the earlier increment strictly decreases with $r$. No single positive multiple can match a nonconstant mixture in three such increments. Moreover the rate matching the first two increments exceeds the rate matching the last two. These assertions follow from the negative second and third ordered determinants proved in [C44, sections 2 and 5](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/uptake-amplitude/README.md). They include terminal increments ending at infinity, since the derivative integrals over disjoint log-time intervals still converge and are strictly signed.

Normalize each curve by subtracting its value at $S$ and dividing by its increment from $S$ to $T$. The normalized homogeneous curve increases strictly with rate at every interior time by the increment ratio property. The normalized mixture is a weighted average of these curves. Moving any outside rate to the nearest endpoint of $[1/b,1/a]$ while fixing the fitted endpoint values therefore moves the residual toward an affine interpolation of its endpoint errors. The uniform error cannot increase. Match both endpoints and choose the rate matching the normalized half-height time. Monotonicity gives a trial error strictly below half the total mixture increment. This sublevel bounds the fitted increment above and away from zero. The compact rate range then bounds the gain above and away from zero and bounds the offset. Existence follows. Three increments rule out zero error.

Write $f=dF_r/d\log t$ with limiting endpoint values zero. The same C44 determinant argument applied to $f$ precludes three positive derivative zeros of $R$. As a function of $F_r$, $f$ is strictly concave. Thus a perturbation in the span of $1,F_r,f$ can match any pattern with at most two sign changes on the finite set of maximal errors, using a secant through intervening points for two changes. This would strictly improve the approximation. Hence all four contacts must occur and alternate. Reversed signs would force the rate matching the first two increments to be smaller than that matching the last two, by the ratio property. The signs are as stated.

Any fit no worse on these contacts must differ from the optimum with weak signs $+,-,+$ on the three successive increments. Ratios of two homogeneous increments form a strictly monotone sequence for different rates, so this forces equal rates, gains and offsets. The same comparison shows that **any** trial with strictly alternating errors supplies a lower bound on $d$ by its smallest contact magnitude. Strict monotonicity in the endpoints follows by restriction and uniqueness. Equal values on nested windows would make an endpoint contact of the smaller window a third interior extremum of the larger one.

### Marginal loss at the first observation

Let $s_i=(-1)^{i+1}$ for $i=0,1,2,3$ and form a four-row matrix $J$ with rows $(1,F_r,f)$ at the contacts in order. Define $\omega_i$ proportional to the absolute determinant after deleting row $i$, normalized to sum to one. Strict concavity gives positive weights and $\sum_i\omega_i s_i J_i=0$. At positive finite endpoints,

$$
\partial_S d=-\omega_0 R'(S),\qquad \partial_T d=\omega_3 R'(T).
$$

Both endpoint slopes are strictly positive since only the two interior derivative zeros occur. For fixed $T$ and $S$ approaching zero, put $\mu=E\tau^{-1/2}$ and evaluate coefficients at the zero-delay optimum. Then

$$
d(0,T)-d(S,T)=\omega_0\,\frac6{\sqrt\pi}(\mu-g\sqrt r)\sqrt S+o(\sqrt S).
$$

**Regularity details.** The two stationary points are simple. To see this, use the log-time derivative kernel from C44. At any three ordered rates its three translates have negative order-two and order-three Wronskians in log time. Dividing by the first translate gives coordinates $1,X,Y$ with $X$ strictly decreasing with nonzero derivative and $Y$ strictly convex as a function of $X$. Replacing one of two repeated time rows by its log-time derivative still gives a nonzero determinant of constant sign, since a tangent and a distinct secant have different slopes. Thus the kernel rows at $x,y$ together with a derivative row at either point form a strict order-three system in rate. Dividing those rows by the positive row at $x$, the ratio at $y$ strictly decreases with rate and the third ratio is strictly convex or strictly concave in it. Strict Jensen rules out a scaled singleton matching the mixture in all three rows. A multiple zero would give just such a match.

The six equations for four alternating levels and two zero slopes now have nonsingular Jacobian. The level rows have zero derivatives in the two interior positions by stationarity, and the four columns from offset, gain, log rate and error are nonsingular by the signed weights above. The remaining diagonal entries are nonzero curvatures. The implicit function theorem applies and the nearby branch remains optimal by alternation and the derivative-zero count. Differentiating the levels and multiplying by $\omega_i s_i$ gives the displayed sensitivities. At zero use the right derivative in $\sqrt S$ from the Poisson expansion in C44.

To see strict positivity of the square-root coefficient, let $\nu=E\tau^{-1}$. At zero delay the first two increments are equivalent to cumulative readings at $x,y$. Their matching rate is strictly greater than $r$ by the contact signs, and strictly less than $(\nu/\mu)^2$ by C44's rate ordering and short-time limit. Since $R$ increases up to $x$, its leading square-root coefficient cannot be negative. If it vanished, $g\sqrt r=\mu$ and the next coefficient $3(gr-\nu)$ would be negative. This contradiction proves strictness.

### The last admissible start

For fixed $S$ the gain from extending the endpoint is bounded by

$$
0<d(S,\infty)-d(S,T)\le 1-M(T)\le e^{-\pi^2 T/b}.
$$

The finite-window residual keeps increasing past $T$, and its increase is bounded by that of $M$. As $S\to\infty$ the tolerance tends to zero since a nearly constant alternative fits an increasingly flat tail. Thus any allowance between zero and $\epsilon_*(0,\infty)$ has a unique boundary $S_*$ with $d(S_*,\infty)=2\epsilon$. For $S<S_*$ there is a unique terminal threshold $T_*(S)$, with separation possible strictly above it. Here continuity at a collapsing window follows from the vanishing mixture increment.

Assume a finite mixture with largest time $b$ of weight $w_b$, and write $\lambda_b=\pi^2/b$, $A_b=6w_b/\pi^2$. Evaluate the following constants at the optimum on $[S_*,\infty]$. As $S\uparrow S_*$,

$$
T_*(S)=\frac{1}{\lambda_b}
\log\frac{\omega_3 A_b}{\omega_0 R'(S_*) (S_*-S)}+o(1).
$$

Indeed use $\rho=e^{-\lambda_b T}$ at the terminal point. The fitted rate exceeds $1/b$ since it exceeds the rate matching the last two increments. Thus every fitted deficit term has power strictly above one in $\rho$ locally. The level system is continuously differentiable up to $\rho=0$ with terminal residual derivative $-A_b$ there. Higher powers admit a continuously differentiable extension by zero to the left, including rate derivatives. The same signed-weight calculation gives $\partial_\rho d=-\omega_3 A_b$ at zero. Solving the level equation to first order in $S_*-S$ proves the result.

## 3. A late start reveals the second slowest time

**Theorem.** Take a finite mixture with distinct times after combining equal ones. Let $b$ be largest and $a_2$ second largest, with respective weights $w_b,w_2$. Put $p=b/a_2>1$. Then

$$
\epsilon_*(S,\infty)\sim
\frac{3w_2}{\pi^2}\,D_p e^{-\pi^2 S/a_2}.
$$

The constant $D_p$ is the uniform distance on $[0,1]$ from $u^p$ to the span of $1,u,u\log u$, interpreting $u\log u=0$ at zero. The result holds even when higher spherical modes of the slowest component decay more slowly than the fastest remaining signal.

**Scalar approximation.** Let $v$ be the root in $(0,1)$ of $\log v=p(v-1)$, put $k=v^{1/(p-1)}$ and choose $y\in(0,1)$ satisfying

$$
y^{p-1}[1-(p-1)\log y]+(p-1)y^p k(1-v)=1.
$$

The first root is unique by strict concavity and the second by strict increase. Set

$$
D_p=\tfrac12(p-1)y^p k(1-v),\quad
\alpha=D_p,\quad\beta=1-2D_p,\quad\gamma=(p-1)y^{p-1}.
$$

Then $u^p-\alpha-\beta u-\gamma u\log u$ takes the values $-D_p,D_p,-D_p,D_p$ at $0,ky,y,1$. The interior points are stationary. Multiplying the second derivative by $u$ gives $p(p-1)u^{p-1}-\gamma$ with only one zero, so these are all extrema. A nonzero difference in the approximating space cannot cross three times by the same derivative argument. This proves optimality.

**Returning to the full spherical series.** Let $u=e^{-\lambda_b(t-S)}$ and write $A=(6w_b/\pi^2)e^{-\lambda_b S}$ and $B_2=(6w_2/\pi^2)e^{-p\lambda_b S}$. Take $\delta=B_2/A$ and use the trial fit

$$
r=(1+\gamma\delta)/b,\qquad
g=w_b(1+\beta\delta)e^{\lambda_b S\gamma\delta},
\qquad o=1-g-B_2\alpha .
$$

The fitted first deficit mode is $A(1+\beta\delta)u^{1+\gamma\delta}$. Taylor expansion in $\delta$ is uniform since $u(\log u)^2$ is bounded. The discrepancy in the higher modes of the slowest component is smaller than the scale $B_2$. More explicitly each exact slow mode $n\ge2$ has magnitude $A n^{-2} e^{-(n^2-1)\lambda_b S}u^{n^2}$. Its fitted multiplier is

$$
(1+\beta\delta)e^{-(n^2-1)\lambda_b S\gamma\delta}
u^{n^2\gamma\delta}.
$$

Using $1-e^{-x}\le x$ and bounded $n^2u^{n^2}|\log u|$, the summed absolute difference is $O(B_2(1+S)e^{-3\lambda_b S})$. All other modes except the first at $a_2$ sum to $o(B_2)$. Consequently, uniformly on the entire remaining trace,

$$
R/B_2=\alpha+\beta u+\gamma u\log u-u^p+o(1).
$$

This trial bounds the optimum above and gives four alternating lower witnesses in reverse $u$ order. Section 2 therefore gives $d/B_2\to D_p$. Simply dropping the higher modes of the slowest component before fitting could give the wrong scale.

## 4. Synthetic comparisons

Each example has equal weights at the indicated diffusion times. The numbers are critical error fractions of the original reference step. The endpoint $T$ is measured from the original step. The observed duration is $T-S$.

| First time $S$ | 0.5, 1.5 at $T=1$ | 0.5, 1.5 full tail | 0.25, 2.25 at $T=1$ | 0.25, 2.25 full tail |
|---:|---:|---:|---:|---:|
| 0 | 0.00622111 | 0.00627676 | 0.02015264 | 0.02062125 |
| 0.0001 | 0.00611480 | 0.00616995 | 0.01963277 | 0.02009077 |
| 0.001 | 0.00587496 | 0.00592896 | 0.01842777 | 0.01886100 |
| 0.01 | 0.00501239 | 0.00506211 | 0.01379709 | 0.01413460 |
| 0.05 | 0.00297578 | 0.00301420 | 0.00400997 | 0.00413313 |
| 0.075 | 0.00205654 | 0.00208865 | 0.00162588 | 0.00168216 |
| 0.1 | 0.00136583 | 0.00139187 | 0.00063046 | 0.00065445 |

The full-tail square-root loss coefficients for $\epsilon_*$ are approximately 0.010542 and 0.051903 respectively. At $S=10^{-5}$ the observed loss divided by $\sqrt S$ is 0.010586 and 0.052261. Both agree with the limiting predictions to within 0.7%.

The full-tail ranking reverses between 0.0649384257 and 0.0649384259. This certifies at least one crossing. Uniqueness of this crossing is open. For these binary examples the second slowest time is the smaller time. Since $D_3\approx0.07931847$ and $D_9\approx0.22848374$, the wider-to-narrower tolerance ratio eventually scales as $(D_9/D_3)e^{-2\pi^2 S}$. At $S=0.5$ the two leading asymptotic predictions are within 0.15% of the certified values.

| Mixture | Allowance | Lower bound on $S_*$ | Upper bound on $S_*$ |
|---|---:|---:|---:|
| 0.5, 1.5 | 0.5% | 0.0109013806985 | 0.0109013806987 |
| 0.25, 2.25 | 1% | 0.0223334064959 | 0.0223334064961 |
| 0.25, 2.25 | 2% | 0.0001361447880 | 0.0001361447882 |

For the last row, the 2% allowance is close to the zero-delay ceiling of 2.0621%. This makes the threshold particularly sensitive to the first observation. Each terminal threshold below is the center of a certified interval of radius $10^{-9}$.

| $S$ | Critical terminal time $T_*(S)$ |
|---:|---:|
| 0 | 0.935556428 |
| 0.00001 | 1.004625482 |
| 0.00005 | 1.141145661 |
| 0.0001 | 1.369377787 |
| 0.000125 | 1.648521340 |
| 0.000135 | 2.171226685 |
| 0.0001360447881 | 2.727373371 |
| 0.0001361347881 | 3.252333819 |
| 0.0001361437881 | 3.777265434 |
| 0.0001361446881 | 4.302210016 |

The last four starts reduce the distance to the bracket center by a factor of ten each time. The successive delays in the terminal threshold approach $2.25\log(10)/\pi^2\approx0.52493$ as predicted. An independent evaluation of the contact minors gives $\omega_3 A_b/(\omega_0 R'(S_*))\approx0.0156963$. Substituting the bracket center for $S_*$ in $(S_*-S)e^{\pi^2 T_*(S)/b}$ gives values within 0.02% of that prediction for these four rows. The high numerical resolution illustrates the model limit. It does not specify attainable instrument precision.

## 5. Verification and decision

~~~sh
python3 projects/charging/scripts/uptake_delay.py
python3 projects/charging/tests/test_uptake_delay.py
~~~

The first command checks 176 rows byte for byte. Use --write to regenerate. Only the Python standard library is needed. The four trial contacts are start, z1 divided by $\pi^2$, z2 divided by $\pi^2$ and finish. The time_1 and time_2 fields are rounded for display. The fit parameters and interior points are decimal trial values. The tolerance endpoints bound the optimum.

* A Newton iteration proposes equal unshifted residuals at the first and third contacts and at the second and fourth, with two stationary interior points. Bisection proposes crossing brackets. Neither search supplies the verification.
* With rational trial inputs the checker uses the [C45 arithmetic](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/charging/scripts/uptake_horizon.py), including the Machin-series enclosure for $\pi^2$, integer exponential bounds and a derivative tail bound. Both finite endpoint arguments account for the $\pi^2$ interval. At infinity the residual is exactly $1-g-o$. The alternating signs and minimum magnitude certify the lower bound.
* The checker isolates opposite derivative signs at relative offsets $\pm10^{-9}$ around each interior $z$ point. There are no other positive derivative zeros. In $z=\pi^2t$ units, $|R''(z)|\le(1+g)/z^2$ by $x^2e^{-x}\le1$ in each spherical mode. Taylor bounds over the two brackets plus endpoint values certify the upper bound. After division by two and rounding outward, every reported width is below $2\times10^{-18}$. The crossing brackets require strictly separated bounds on both sides.
* Tests include an independent series evaluator, nested windows, invalid trials, the alternating approximation to the late tail, the logarithmic endpoint increment and full replay.

**Decision.** For a free baseline, report the first available reading and the terminal time alongside precision. Late observation can conceal fast components even if the curve is available indefinitely. A large absolute spread in diffusion times by itself gives no reliable ranking here. Separating two specified model classes does not recover the distribution or prove a material mechanism. Unknown time origin, changing gains, surface kinetics, uncertain reference distributions and correlated errors lie outside this result. Next compare free baseline to a bounded independent baseline measurement while allowing uncertainty in time origin.
