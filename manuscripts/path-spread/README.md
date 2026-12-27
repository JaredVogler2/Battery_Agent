# A time-dependent fitted diffusion coefficient from a time-independent mixture

**Theoretical working paper · C41 · 27 December 2026**

[Reproduce](../../projects/charging/scripts/path_spread.py) · [Numerical cases](../../projects/charging/results/path_spread.csv) · [Tests](../../projects/charging/tests/test_path_spread.py) · [Particle populations](../particle-populations/) · [Size uncertainty](../diffusivity-bins/)

## Main result

Under a spherical surface-concentration step, a distribution of positive diffusion times has a strictly increasing apparent diffusion time. At fixed radius the inferred diffusivity therefore **decreases** with observation duration even if every domain has a constant diffusivity. A comparison with a single particle of equal mean diffusion time reverses exactly once. In a synthetic example, a bounded change in normalized uptake of just over 0.00755 per reading can make the mixture and a homogeneous model indistinguishable at two designated times, when the same allowance applies to each model.

[Song and Bazant (2013)](https://scispace.com/papers/effects-of-nanoparticle-geometry-and-size-distribution-on-cncphsiwiu?utm_source=chatgpt&utm_medium=tool) study geometry and size distributions in diffusion impedance. [Their 2018 work](https://scispace.com/papers/electrochemical-impedance-imaging-via-the-distribution-of-2etwfaef8o?utm_source=chatgpt&utm_medium=tool) addresses inversion of a distribution of diffusion times. Those papers establish relevant background. Here we analyze two **time-domain step** measurements under a prescribed surface boundary, a different observable from electrical impedance. The literature comparison is preliminary.

## Model

Let active-volume weights define a probability distribution over parallel domains with equivalent diffusion radius $L$, scalar diffusivity $D$ and $\tau=L^2/D$ bounded between $0<a<b<\infty$. The initial concentration is uniform. Each domain has the same prescribed unit step in surface concentration and exchanges no material directly with other domains. Define

$$
F(t,\tau)=1-\frac6{\pi^2}\sum_{n=1}^{\infty}n^{-2}e^{-n^2\pi^2t/\tau},
\qquad A(t)=E F(t,\tau).
$$

$A$ is volume-averaged uptake. Under the ideal unrestricted boundary control of [C28](../particle-populations/), $1/A$ is also the infimum of peak surface rise relative to the required final mean rise. Real particles may have connected domains, different local surface concentrations and significant interfacial impedances.

## Strict drift of the fitted time

**Theorem.** For a nonconstant distribution the unique $\tau_*(t)$ satisfying $F(t,\tau_*)=A(t)$ is strictly increasing for $t>0$, with limits $(E\tau^{-1/2})^{-2}$ at zero and $\operatorname{ess\,sup}\tau$ at infinity.

**Proof.** Write $S(y)=\sum_{n\ge1}e^{-n^2 y}$ and $H(y)=-yS'(y)/S(y)$. First establish that $H$ increases strictly. For $y\ge1$ assign probabilities proportional to $e^{-n^2y}$. Differentiating gives $H'=E_y n^2-y\operatorname{Var}_y(n^2)$. Bound the variance by the second moment about 1 and the normalizing denominator below by $e^{-y}$. Since $y e^{-cy}$ decreases for $y\ge1$ and $c\ge3$,

$$
y\operatorname{Var}_y(n^2)
\le\sum_{n\ge2}(n^2-1)^2 e^{-(n^2-1)}
\le\frac{9e^{-3}}{1-(8/3)^2e^{-5}}<1.
$$

The ratio of consecutive terms is largest at $n=2$. Thus $H'>0$. For $0<y\le1$ Poisson summation gives

$$
S(y)=\frac{\sqrt\pi}{2\sqrt y}\phi(y),
\quad\phi(y)=1-\sqrt{y/\pi}+2\sum_{n\ge1}e^{-\pi^2n^2/y}.
$$

Let a dot denote differentiation with respect to $\log y$ and put $z_n=\pi^2 n^2/y$. Then $\ddot\phi=-\sqrt y/(4\sqrt\pi)+2\sum(z_n^2-z_n)e^{-z_n}$. Because $z^{5/2}e^{-z}$ decreases above $\pi^2$,

$$
\frac2{\sqrt y}\sum z_n^2 e^{-z_n}
\le 2\pi^4\sum_{n\ge1}n^4 e^{-\pi^2 n^2}
\le \frac{200e^{-9}}{1-16e^{-27}}<\frac1{4\sqrt\pi}.
$$

Thus $\ddot\phi<0$. Positivity of $\phi$ implies strict concavity of $\log S$ in $\log y$, proving the claim about $H$. The differentiated series converge locally uniformly on positive arguments.

Now $\partial_\tau F=-6t\tau^{-2}S(\pi^2t/\tau)<0$, proving existence and uniqueness of the fitted time by continuity on $[a,b]$. Take $0<t_1<t_2$ and set $F_i(\tau)=F(t_i,\tau)$, $h=F_2\circ F_1^{-1}$. We have

$$
h'(F_1(\tau))=\frac{t_2 S(\pi^2t_2/\tau)}{t_1 S(\pi^2t_1/\tau)}.
$$

The logarithmic derivative with respect to $\log\tau$ is $H(\pi^2t_2/\tau)-H(\pi^2t_1/\tau)>0$. As $F_1$ decreases, $h$ is strictly concave. Jensen yields $A(t_2)<h(A(t_1))=F_2(\tau_*(t_1))$. Strict decrease of $F_2$ proves $\tau_*(t_2)>\tau_*(t_1)$.

At short times $F=(6/\sqrt\pi)\sqrt{t/\tau}-3t/\tau+o(t)$ uniformly on the compact support, by the same Poisson identity. Comparing leading terms gives the first limit. For the second take $b$ as the essential supremum and $p_\epsilon=\Pr(\tau>b-\epsilon)>0$ for $0<\epsilon<b$. The first mode and the sum of all mode coefficients bound the deficit by

$$
\frac{6p_\epsilon}{\pi^2}e^{-\pi^2t/(b-\epsilon)}
\le1-A(t)\le e^{-\pi^2t/b}.
$$

Taking logs, dividing by $t$ and sending $\epsilon$ to zero after the large-time limit gives decay rate $\pi^2/b$. Applying the same first-mode bounds to the fitted singleton forces $\tau_*\to b$. This completes the proof.

## One reversal and a sharp measurement test

For a nonconstant distribution, the harmonic and arithmetic means of $\sqrt\tau$ and its positive variance give

$$
(E\tau^{-1/2})^{-2} < (E\sqrt\tau)^2 < E\tau < b.
$$

The theorem and continuity imply exactly one crossing against either middle value. At common $D$ these represent equal mean length and equal mean squared length respectively. Two different mixtures can have multiple crossings, as [C39](../diffusivity-order/) illustrates.

A useful bracket follows from $\partial_{\tau\tau}F=6t\tau^{-3}S(y)[2-H(y)]$ with $y=\pi^2t/\tau$. Set $\gamma=H^{-1}(2)/\pi^2$. On the full support $F$ is convex in $\tau$ when $t\le\gamma a$ and concave when $t\ge\gamma b$. The mean-time crossing lies between those times. For mean length differentiate in $\sqrt\tau$ instead. The sign factor becomes $3-2H(y)$ and the corresponding $\gamma=H^{-1}(3/2)/\pi^2$.

Let $x=A(t_1)$ and $x_-=F_1(b)$, $x_+=F_1(a)$. The sharp feasible band for the second observation is

$$
\frac{x_+-x}{x_+-x_-}F_2(b)+\frac{x-x_-}{x_+-x_-}F_2(a)
\le A(t_2)\le h(x).
$$

Concavity gives the chord and Jensen bounds. Endpoint mixtures attain the lower edge, a singleton attains the upper edge, and mixing those distributions fills the band. For exact mixture data $(x,y)$ strictly below the upper edge, the nearest homogeneous pair in maximum norm occurs between the two individual fitted times. One residual magnitude increases as the other decreases. Solve $F_1(u)+F_2(u)=x+y$ to balance them. If the separation is $d$, two independent closed error boxes of radius $\epsilon$ around the competing predictions intersect for some singleton exactly when $2\epsilon\ge d$.

| Equal-weight mixture | Matched to time 1 by | Gap at 0.1 | Gap at 0.3 | Crossing | Half separation |
|---|---|---:|---:|---:|---:|
| 0.5, 1.5 | Mean time | +0.02429 | −0.01159 | 0.18294 | 0.007551 |
| 0.25, 2.25 | Mean length at common D | +0.01381 | −0.05045 | 0.11473 | 0.019664 |

Times use a single reference diffusion time as unit. Gaps are mixture minus reference uptake. In the first case the fitted time rises from 0.90114 to 1.11842. The closest constant time is 0.96160. For a check without an optimized fit, every time at least 0.96 gives first uptake at most 0.78006 versus 0.79477 observed in the example. Every smaller time gives second uptake at least 0.97217 versus 0.95693. Both discrepancies exceed 0.014, ruling out simultaneous agreement even with ±0.007 allowed for each model. The tolerances are dimensionless synthetic examples.

## A second check using the whole transient

For $I_k=\int_0^\infty t^k[1-A(t)]\,dt$, termwise integration of nonnegative terms and the sums of reciprocal fourth and sixth powers give

$$
I_0=\frac{E\tau}{15},\qquad I_1=\frac{2E\tau^2}{315},\qquad
K=\frac7{10}\frac{I_1}{I_0^2}=\frac{E\tau^2}{(E\tau)^2}.
$$

The first mixture has $K=1.25$ against 1 for a homogeneous particle. For diameter $d$ and $\tau=d^2/(4D)$ at common diffusivity the histogram predicts $K_0=E d^4/(E d^2)^2$, independent of $D$. **Only if** $E(\tau\mid d)=d^2/(4D)$ continues to hold does $K-K_0=E[\operatorname{Var}(\tau\mid d)]/(E\tau)^2$ quantify additional spread. Uncertain coarse tails can materially alter the fourth moment. See [C42](../size-moments/) for sharp moment bounds on two published histograms.

For finite horizon $T$, put $k=b/\pi^2$ and $R=1-A(T)$. The unseen contributions to $I_0,I_1$ are at most $kR$ and $(Tk+k^2)R$ because all modes decay at least as rapidly as $\exp(-t/k)$. These bounds require a credible maximum time.

## Reproduction and decision

Run `python3 projects/charging/tests/test_path_spread.py` from the repository root. Use `python3 projects/charging/scripts/path_spread.py --write` to regenerate the CSV. The calculation bisects the crossings and the equal-error fit. After $N$ modes the omitted deficit is at most $6e^{-(N+1)^2\pi^2t/b}/(\pi^2 N)$. The code uses 200 modes on the tested range. Rounding errors are separate. Numerical tests check limiting cases and do not prove the theorem.

Use separated observation times when comparing fitted diffusivities. Check the step boundary, initial state, volume weighting, uncertainties and slow tail before interpreting drift. A drift consistent with a static mixture does not identify the cause. A measured reversal of the predicted drift beyond error would falsify this ideal model. No particular internal particle structure or battery performance follows from these examples.
