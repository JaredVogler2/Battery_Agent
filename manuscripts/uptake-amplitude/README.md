# How unknown amplitude changes the number of uptake readings needed

**Theoretical working paper · C44 · 28 December 2026**

[Analysis and certificates](../../projects/charging/scripts/uptake_amplitude.py) · [Results](../../projects/charging/results/uptake_amplitude.csv) · [Independent tests](../../projects/charging/tests/test_uptake_amplitude.py) · [Known-amplitude comparison](../uptake-timing/)

## Abstract

Under the ideal spherical step response, a nonconstant distribution of diffusion times can be separated from a single diffusion time by any two exact positive-time observations when step amplitude and baseline are known. **If the homogeneous fit can adjust its amplitude, every pair fits exactly and every triple fails to fit.** If it can also adjust the baseline, every triple fits and every quadruple fails to fit. These statements hold at arbitrary distinct positive times. They test rejection of a homogeneous explanation. Recovering the underlying distribution is a separate problem.

A determinant inequality for the spherical diffusion kernel gives these results. It also limits how many extrema can occur in the residual. We use this to certify the best achievable separation under bounded reading errors. For one synthetic example the critical error per reading falls from 0.991% of the step for known amplitude to 0.691% with free amplitude and 0.628% with both amplitude and baseline free. Early observations can have exponentially small discrimination even when the exact fit is impossible.

## 1. Setting and prior work

The model uses the classical spherical diffusion response to a prescribed surface concentration step (J. Crank, *The Mathematics of Diffusion*, 2nd ed., 1975, chapter 6). [C41](../path-spread/) discusses diffusion-time distributions and proves a strict two-time comparison. [C43](../uptake-timing/) treats timing uncertainty at known amplitude. Our proof uses classical methods of sign-regular kernels, Chebyshev systems and alternating approximation. Background includes Karlin and Studden, *Tchebycheff Systems* (1966), Karlin, *Total Positivity*, vol. 1 (1968), and Rice, *The Approximation of Functions*, vol. II (1969). The literature comparison is preliminary. We give the kernel-specific proof explicitly.

Assume spherical domains with uniform initial concentrations, constant diffusivity within each domain and the same normalized surface step. Use active-volume weights. For time $t$ in a reference unit write $z=\pi^2t$ and

$$
G(z)=1-\frac6{\pi^2}\sum_{n\ge1}\frac{e^{-n^2z}}{n^2},\qquad M(z)=E G(z/\tau).
$$

The positive diffusion time $\tau$ has a nonconstant distribution supported in $[a,b]$ with $0<a<b<\infty$. The reference curve $M$ sets the origin and unit of the vertical axis. Compare it with

$$
B(z)=o+gG(rz),\qquad r>0,\quad g>0.
$$

The competing fit has rate $r$, relative amplitude $g$ and either zero or unrestricted offset $o$. Relative parameters allow the two explanations to use different calibrations. A common unknown gain multiplying both predictions identically would cancel from an exact comparison. All precision statements here use a fixed unit of the reference step. The time origin is known.

## 2. Exact identifiability

| Homogeneous fit | Number of readings always fit exactly | Minimum readings ruling out an exact fit |
|---|---:|---:|
| Free rate, known amplitude and offset | 1 | 2 |
| Free rate and amplitude, known offset | 2 | 3 |
| Free rate, amplitude and offset | 3 | 4 |

The first row is [C41](../path-spread/). For the others, take observations in increasing time order. When the offset is known, use the cumulative responses $f_i(r)=G(rz_i)$. When it is unknown, use the successive increments $f_i(r)=G(rz_{i+1})-G(rz_i)$, then set the offset to match the first level. In the second case the first time may be zero. All $f_i$ are positive.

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

For the equal-weight mixtures $(0.5,1.5)$ and $(0.25,2.25)$ the thresholds are 6.699% and 20%. At the two respective [C43](../uptake-timing/) known-scale time pairs, gains of approximately 0.962912 and 0.894655 already give exact fits.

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
| 0.5, 1.5 | Zero | 0.004899 | 0.006574 | 0.024669, 0.218003 | 0.00690954038–0.00690954049 |
| 0.5, 1.5 | Free | 0.004793 | 0.006038 | 0.036635, 0.227969 | 0.00627676298–0.00627676309 |
| 0.25, 2.25 | Zero | 0.012926 | 0.021098 | 0.017238, 0.179905 | 0.02314365619–0.02314365630 |
| 0.25, 2.25 | Free | 0.012597 | 0.019356 | 0.025806, 0.194479 | 0.02062124692–0.02062124703 |

The free-offset witnesses include a reading at zero. If readings must all have strictly positive times, continuity preserves any strictly smaller separation bound for a sufficiently small positive first time. The finite witnesses use $z=80$ for the last point, or $t=80/\pi^2$. The CSV provides the precise interior $z$ values. At an error allowance of 0.007 the less dispersed example cannot be separated by **any** number of observations with free amplitude, even if the offset is known. C43's two observations suffice when amplitude and offset are known.

**Verification.** A floating-point search solves for two stationary points, a rate and an error $d$, using $o=0$ or $o=d$ and $g=1-o-d$. At the first interior point the proposed residual is $+d$, at the second $-d$. The checker uses only the rounded candidates. It encloses alternating residuals at the finite witnesses, then verifies opposite derivative signs at offsets $\pm10^{-11}$ in $z$ around each proposed extremum. The two-zero limit above excludes any further extrema. Within each bracket monotonicity of both component curves bounds the difference from their endpoint values. Include the endpoint residuals $-o$ and $1-o-g$. For each baseline the alternating magnitudes alone bound the optimum on those observations.

Specifically, let $u,v,w$ be the three positive baseline arguments. For zero offset, solve for $r$ by matching the following ratio for $F(z)=G(rz)$ to its value for $F=M$,

$$
\frac{F(v)+F(w)}{F(u)+F(v)}.
$$

Match the denominator by scaling with $g$. This produces equal and opposite consecutive residuals. For free offset include the initial reading at zero. Match $(F(w)-F(u))/F(v)$ instead and set $g=M(v)/G(rv)$. Set $o$ to half the remaining unshifted residual at $u$. Both ratios decrease strictly with $r$ by the order-two sign, splitting the overlapping intervals into disjoint increments in the second case. The checker verifies the resulting signs and magnitudes directly, including the uncertainty in representing $\pi^2$ for the baseline times.

The [C39 enclosure](../../projects/charging/scripts/diffusivity_order.py) and [C43 arithmetic](../../projects/charging/scripts/uptake_timing.py) use rational arguments, integer bounds for exponentials and a checked bracket for $\pi^2$. The omitted tail of the derivative of the deficit series at argument $z$ is bounded by $2^{-84}/z$ because the last included exponential is at most $2^{-84}$ and the successive ratio is at most $e^{-z}$. The tolerance intervals are rounded outward. All calculations use synthetic model inputs.

## 5. Proof of the kernel property

Let $w=\log z$, $\partial=d/dw$, and $S(z)=\sum_{n\ge1}e^{-n^2z}$. Up to a positive constant the log-time derivative of $G$ is $f(w)=zS(z)$. Write $W_j(h)=\det[\partial^{i+k}h]_{i,k=0}^{j-1}$. We prove $W_2(f)<0$ and $W_3(f)<0$. The first follows from [C41](../path-spread/), which shows that $-zS'(z)/S(z)$ is strictly increasing with positive derivative. Exponential rescaling $h\mapsto C e^{\alpha w}h$ with $C>0$ preserves these signs by triangular row and column operations.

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

The parenthesis increases for $u\ge6$ and exceeds $1/10$. Cauchy–Schwarz bounds $(Lh)^2$ by $(\sum e^{-u})(\sum u^4 e^{-u})$. The first sum is at most $e^{-6}/(1-e^{-18})<1/300$. This gives the required strict sign.

**Large arguments, $z\ge8/5$.** Use $h=S(z)$ and $L=\partial^2+(2z-1)\partial+z^2$ with coefficients frozen. For $u=n^2z$,

$$
Le^{-u}=(u-z)^2 e^{-u},\qquad
L^2e^{-u}=\left[(u-z)^4-4u(u-z)^2+2u^2\right]e^{-u}.
$$

The first mode contributes zero to $Lh$ and positively to $L^2h$. For $n\ge2$, $v=(u-z)^2/u\ge18/5$, so $1-4/v+2/v^2>0.04$. Cauchy–Schwarz bounds $(Lh)^2/h$ by $\sum_{n\ge2}(u-z)^4e^{-u}$ times a fraction at most $e^{-3z}/(1-e^{-5z})<0.01$. This completes the determinant proof. Both series permit termwise differentiation locally on positive arguments.

**From local to ordered determinants.** For three functions $p,q,h$ with $p>0$, negative first-pair Wronskian and negative three-function Wronskian, divide their evaluation columns by $p$. The coordinate $q/p$ decreases, and $h/p$ is strictly convex as a function of $q/p$ since its second derivative has sign given by the three-function Wronskian divided by $(q/p)'^3$. Thus determinants at three ordered points are negative. Apply this first to $f,f',f''$ with derivatives in log time. It gives the negative three-function Wronskian of any three ordered translates of $f$, evaluated by shifting all arguments together. Their first-pair Wronskian is negative by strict log concavity. A second application proves the order-three sign for $f(\log z_i+\log r_j)$. Log concavity gives the order-two sign directly.

Rows for increments are integrals of these derivative rows over ordered disjoint log-time intervals. Determinant multilinearity preserves the strict signs. For cumulative responses subtract each preceding row, working from the bottom, to obtain such increments starting at log time $-\infty$. All integrals converge. This proves the kernel property used throughout.

## Reproduction and decision

~~~sh
python3 projects/charging/tests/test_uptake_amplitude.py
python3 projects/charging/scripts/uptake_amplitude.py
~~~

Use --write on the second command to regenerate the CSV. Tests include independent series and high-precision determinant checks, fitted nuisance parameters, both kernel regimes, a deliberately invalid witness and full replay.

**Decision.** Include calibration uncertainty when interpreting early uptake. Establishing a nonconstant diffusion-time distribution requires the spherical model and ruling out other causes of curvature. Unknown time origin, finite interfacial kinetics, nonuniform initial concentration, changing baseline, correlated model discrepancy and uncertainty in the reference distribution are outside these certificates. Next test bounded independent calibration information and timing uncertainty jointly against a finite observation horizon. These mathematical observations do not specify cell operation or hardware.
