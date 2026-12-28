# A delayed start can reverse which diffusion mixture is easier to identify

**Theoretical working paper · C46 · 28 December 2026**

[Certificates](../../projects/charging/scripts/uptake_delay.py) · [Results](../../projects/charging/results/uptake_delay.csv) · [Independent tests](../../projects/charging/tests/test_uptake_delay.py) · [Zero-delay baseline](../uptake-horizon/)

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

[C41](../path-spread/) introduced the two synthetic laws. [C43](../uptake-timing/) considered known calibration, [C44](../uptake-amplitude/) established the order-three spherical kernel property, and [C45](../uptake-horizon/) considered a finite endpoint with access to the initial reading. The present comparison removes access to the initial level while retaining a known time origin. Our methods use sign-regular kernels and uniform approximation. See Karlin and Studden, *Tchebycheff Systems* (1966), Karlin, *Total Positivity*, vol. 1 (1968), and Rice, *The Approximation of Functions*, vol. II (1969). This theoretical comparison uses no measured samples. The prior-work review is preliminary.

## 2. A delayed window and its sensitivity

**Theorem.** There is a unique best fit. The contacts of its maximum error are exactly $S,x,y,T$ with $S<x<y<T$, and residuals $-d,d,-d,d$. These four observations alone achieve the same discrimination as the full window. When $T=\infty$ any strictly lesser separation can be attained at finite times by moving the last point sufficiently far out. The error strictly decreases with $S$ and strictly increases with $T$.

**Proof.** We supply the changes needed in the [C45 argument](../uptake-horizon/). For ordered positive-length increments of $F_r$, the ratio of the later to the earlier increment strictly decreases with $r$. No single positive multiple can match a nonconstant mixture in three such increments. Moreover the rate matching the first two increments exceeds the rate matching the last two. These assertions follow from the negative second and third ordered determinants proved in [C44, sections 2 and 5](../uptake-amplitude/). They include terminal increments ending at infinity, since the derivative integrals over disjoint log-time intervals still converge and are strictly signed.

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
* With rational trial inputs the checker uses the [C45 arithmetic](../../projects/charging/scripts/uptake_horizon.py), including the Machin-series enclosure for $\pi^2$, integer exponential bounds and a derivative tail bound. Both finite endpoint arguments account for the $\pi^2$ interval. At infinity the residual is exactly $1-g-o$. The alternating signs and minimum magnitude certify the lower bound.
* The checker isolates opposite derivative signs at relative offsets $\pm10^{-9}$ around each interior $z$ point. There are no other positive derivative zeros. In $z=\pi^2t$ units, $|R''(z)|\le(1+g)/z^2$ by $x^2e^{-x}\le1$ in each spherical mode. Taylor bounds over the two brackets plus endpoint values certify the upper bound. After division by two and rounding outward, every reported width is below $2\times10^{-18}$. The crossing brackets require strictly separated bounds on both sides.
* Tests include an independent series evaluator, nested windows, invalid trials, the alternating approximation to the late tail, the logarithmic endpoint increment and full replay.

**Decision.** For a free baseline, report the first available reading and the terminal time alongside precision. Late observation can conceal fast components even if the curve is available indefinitely. A large absolute spread in diffusion times by itself gives no reliable ranking here. Separating two specified model classes does not recover the distribution or prove a material mechanism. Unknown time origin, changing gains, surface kinetics, uncertain reference distributions and correlated errors lie outside this result. Next compare free baseline to a bounded independent baseline measurement while allowing uncertainty in time origin.
