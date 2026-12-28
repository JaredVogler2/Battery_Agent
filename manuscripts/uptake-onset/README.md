# When can five measurements distinguish diffusion models better than any four?

**C47–C49 · Mathematical working paper · 28 December 2026**

[Onset calculations](../../projects/charging/scripts/uptake_onset.py) · [Four versus five](../../projects/charging/scripts/uptake_five.py) · [Known start](../uptake-delay/) · [Reproduce](#6-verification-and-limits)

## Abstract

Under an ideal surface concentration step, four observations suffice to distinguish a specified mixture of spherical diffusion times from a single diffusion time with free gain and offset, when the start time is known. We allow each explanation to place the step anywhere in an interval of width $h$ immediately before the instrument clock starts. The apparatus observes the same times under both explanations.

For sufficiently small positive $h$, four fixed readings still attain the best possible separation. The first moves away from zero by an amount proportional to $h$. The loss of discrimination scales as $\sqrt h$ with a larger leading coefficient than for a known delay. For a larger uncertainty in one example, we bound the optimum over **all** four-time designs and exhibit five readings that strictly improve on it. The gain in tolerated error is only about 0.195% relative. The contribution is a limit on the observation count. These are normalized mathematical examples. No improved battery or physical measurement precision is inferred.

## 1. Question and measurement model

A step can occur before the first recorded sample. A known delay removes information. Uncertainty in that delay can also let competing explanations fit different parts of their predicted curves to the same data. We quantify both effects for a classical spherical step response (J. Crank, *The Mathematics of Diffusion*, 2nd ed., 1975, chapter 6).

Take uniform initial concentration, constant diffusivity within each sphere, an instantaneous prescribed surface step and a known nonconstant volume-weighted distribution of diffusion times $\tau=L^2/D$ in a compact subset of $(0,\infty)$. Write

$$
F(t)=1-\frac6{\pi^2}\sum_{n=1}^\infty\frac{\exp(-\pi^2 n^2 t)}{n^2},\qquad
M(t)=E F(t/\tau).
$$

The clock runs from 0 to a fixed finite $T>0$. The time since the step at clock zero is $s$ under the mixture and $b$ under the homogeneous fit. Both lie in $[0,h]$. For a fixed set of reading times $E_0\subset[0,T]$ define

$$
R(t)=M(t+s)-o-g F(r(t+b)),\qquad
d_h(E_0)=\inf_{s,b,o,g,r}\sup_{t\in E_0}|R(t)|,\quad
\epsilon_h(E_0)=d_h(E_0)/2.
$$

The gain $g$ and rate $r$ are positive, the offset $o$ unrestricted. Each fit selects **one** age for its whole curve. We compare the sets of possible data under the two explanations. The actual experiment has one start. Forcing both explanations to use the same unknown parameter value would answer a different question. There is no separate clock jitter at individual readings.

With absolute errors at most $\epsilon$ per reading under **each** model, separation is guaranteed below $\epsilon_h$ and impossible above it. For the latter, a common midpoint trace suffices. At equality a minimizing fit gives overlap when attained. All examples compare strict bounds. Let $\epsilon_h^*$ denote the full-window value. The optimal four-reading tolerance is the supremum over fixed designs of size four. Adaptive schedules, probabilities and repeated noise averaging are outside this definition.

### Relation to prior work

- [Ruthven and Loughlin (1971)](https://scispace.com/papers/effects-of-particle-shape-and-size-distribution-on-the-5b8x23w28s?utm_source=chatgpt&utm_medium=tool) discuss size and shape effects on transient diffusion. [Schumacher et al. (1999)](https://scispace.com/papers/determination-of-diffusion-coefficients-from-sorption-1mm3e7bv8p?utm_source=chatgpt&utm_medium=tool) account for finite gas expansion in sorption measurements. A distributed rise time changes the boundary condition itself.
- [Devan and White (2007)](https://scispace.com/papers/short-time-transient-analysis-of-intercalation-of-an-ion-3btrwik0pb?utm_source=chatgpt&utm_medium=tool) analyze short-time spherical intercalation under sinusoidal forcing. [Levi et al. (2005)](https://scispace.com/papers/the-effect-of-slow-interfacial-kinetics-on-the-5ahhtiub4c?utm_source=chatgpt&utm_medium=tool) examine current transients in graphite with slow interfacial kinetics. Comparing the integrated uptake here with measured battery current would require a forward model and measurement-specific error analysis.
- [Biedermann et al. (2005)](https://scispace.com/papers/optimal-discrimination-designs-for-exponential-regression-9fn13cc1po?utm_source=chatgpt&utm_medium=tool) consider the number of support points for local exponential discrimination designs. [Skanda and Lebiedz (2013)](https://scispace.com/papers/a-robust-optimization-approach-to-experimental-design-for-25wugb0ng6?utm_source=chatgpt&utm_medium=tool) study robust discrimination of dynamical models. We use worst absolute error, a specified spherical mixture and two admissible onset ranges.

These comparisons use indexed abstracts and constitute a preliminary literature screen. Earlier work in this series gives the [kernel order](../path-spread/), [calibration argument](../uptake-amplitude/), [finite window](../uptake-horizon/) and [known delay](../uptake-delay/). Scientific priority remains open.

## 2. Comparing two shifted fits

**Lemma.** The ratio of the positive derivatives of two homogeneous fits has at most one turning point unless constant. If the denominator fit has zero age at clock zero, the ratio cannot have an interior minimum unless constant.

Write $m_j(z)=\sum_{n\ge1} n^{2j}e^{-n^2z}$, $A=m_1/m_0$ and $C=-A'/A^2$. We first show that $C$ strictly decreases on the positive half-line. Direct differentiation gives

$$
-m_1^3 C'=N=m_1^2 m_2+m_0m_1m_3-2m_0m_2^2 .
$$

For $z\ge1$ divide each moment by $e^{-z}$. The first two modes alone give the normalized expression $27v(1-4v)$ with $v=e^{-3z}<0.05$. Beyond these, the tails of the scaled $m_0,m_2$, divided by $v$, are bounded respectively by

$$
\frac{e^{-5}}{1-e^{-7}}<0.007,\qquad
\frac{81e^{-5}}{1-(4/3)^4e^{-7}}<0.55.
$$

These follow by bounding successive ratios from the third mode onward. The positive terms can only increase. The subtracted term grows by at most $2v[0.007(1+16.55v)^2+0.55(1+v)(2+32.55v)]<4.4v$. The first two modes contribute more than $21.6v$.

For $0<z\le1$ let $H=\sqrt\pi/(2\sqrt z)$, $c=\sqrt{z/\pi}$ and $u_n=\pi^2n^2/z$. Divide $m_0,\ldots,m_3$ respectively by $H,H/(2z),3H/(4z^2),15H/(8z^3)$. Poisson summation and differentiation give

$$
\begin{aligned}
(p_0,p_1,p_2,p_3)&=(1-c,1,1,1)+2\sum_{n\ge1}e^{-u_n}P(u_n),\\
P(u)&=\left(1,1-2u,1-4u+\frac43u^2,
1-6u+4u^2-\frac8{15}u^3\right).
\end{aligned}
$$

All differentiations converge locally uniformly on $z>0$. For $u\ge\pi^2$ the polynomial signs are $+,-,+,-$ and magnitudes at most $1,2u,4u^2/3,8u^3/15$. For $k=0,1,2,3$,

$$
\sum_{n\ge1}u_n^k e^{-u_n}/c
\le \frac{\pi^{2k+1/2} e^{-\pi^2}}{1-4^k e^{-3\pi^2}} .
$$

Each summand is largest at $z=1$ since $u^{k+1/2}e^{-u}$ decreases there and beyond. Then bound the successive ratios. The four corrections are bounded in magnitude by $c(0.0002,0.004,0.025,0.1)$, using $9.86<\pi^2<9.87$, $\sqrt\pi<1.773$ and $e^{-9.86}<0.0000523$. Thus

$$
\begin{aligned}
16z^4N/H^3&=3p_1^2p_2+15p_0p_1p_3-18p_0p_2^2\\
&\ge c[3-0.024-1.56-18(0.025\cdot2.025+0.0002\cdot1.025^2)]>0 .
\end{aligned}
$$

Now let $\lambda_i=\pi^2r_i,\ z_i=\lambda_i(t+b_i)$ for fits 0 and 1. The logarithmic derivative of the derivative ratio (1 over 0) is $J=\lambda_0 A(z_0)-\lambda_1 A(z_1)$. At a zero with $\lambda_i A(z_i)=w$,

$$
J'=w^2[C(z_1)-C(z_0)].
$$

Since $A'$ equals minus a strictly positive variance, $\lambda_1>\lambda_0$ implies $z_1>z_0$ at each zero. Every zero is then a strict downward crossing. There is at most one, giving a maximum of the ratio. Reverse rates give only upward crossings. Equal rates give a monotone ratio, constant for equal shifts. If $b_0=0$ and $\lambda_1\le\lambda_0$, the strict increase of $zA(z)$ from C41 together with $b_1\ge0$ gives $J\ge0$. This proves the lemma.

**Two lower bounds.** Fix $s$ and suppose a trial fit gives residuals of magnitude at least $d>0$ at ordered points.

1. At four points with signs $-,+,-,+$ a trial with $b=0$ rules out a strictly better fit at any nonnegative age. Otherwise the rival minus the trial would have the same four signs. The mean value theorem on the successive intervals would give derivative ratios above, below and above one, contradicting the lemma.
2. At five points with alternating signs, a trial of **any** age rules out improvement. Four successive intervals would force the ratio to cross one at least three times.

The curves are continuous at zero, which suffices even for unbounded first derivatives. To cover uncertain $s$ we must verify the bounds for **every** admissible $s$ at the same sampling times. Trial parameters can depend on $s$.

## 3. C47. Small uncertainty changes the first observation

**Theorem.** For all sufficiently small $h>0$ there are four fixed times $p_h,x_h,y_h,T$ attaining $\epsilon_h^*$. At the least separated pair $s=h,b=0$ the four residuals alternate $-,+,-,+$ with equal absolute value. Use the optimal $g_0,r_0$ for $h=0$ and set

$$
\mu=E\tau^{-1/2},\qquad \nu=g_0\sqrt{r_0},\qquad c_*=6/\sqrt\pi.
$$

By C46, $0<\nu<\mu$. With $\omega_0$ the initial contact weight defined below,

$$
p_h=\frac{\nu^2}{\mu^2-\nu^2}h+o(h),\qquad
\epsilon_0^*-\epsilon_h^*=
\frac{c_*\omega_0}{2}\sqrt{\mu^2-\nu^2}\sqrt h+o(\sqrt h).
$$

A known delay with the same terminal time costs only the coefficient obtained by replacing $\sqrt{\mu^2-\nu^2}$ with $\mu-\nu$.

**Local construction.** C45–46 give the zero-age optimum with contacts $0,x_0,y_0,T$, exactly two interior stationary points, both simple, and positive endpoint slope at $T$. For the fit with $s=h,b=0$ put $q=\sqrt h,\ p=hL$. Solve for the four alternating levels and derivative zeros at $p,x,y$ in the seven variables $o,g,\log r,d,L,x,y$. Multiply the derivative equation at $p$ by $q$. The Poisson expansion gives, near fixed positive $L$,

$$
\begin{aligned}
R(hL)&=-o+c_*q\left(\mu\sqrt{1+L}-g\sqrt{rL}\right)+O(q^2),\\
qR'(hL)&=\frac{c_*}2\left(\frac{\mu}{\sqrt{1+L}}-\frac{g\sqrt r}{\sqrt L}\right)+O(q).
\end{aligned}
$$

The expansions extend smoothly from $q\ge0$ at zero, since the terms after the algebraic terms and their derivatives vanish exponentially fast, uniformly on the given support. The second line at zero has a simple root $L_0=\nu^2/(\mu^2-\nu^2)$. The first four level equations have zero derivatives in $L,x,y$ at $q=0$. Their other columns are independent by C46. In detail, let $\sigma_i=(-1)^{i+1}$ for $i=0,\ldots,3$. The four rows $(1,F(r_0t),r_0t F'(r_0t))$ at the original contacts have strictly positive absolute three-row minors, with the third entry interpreted as zero at time zero. Normalize the four absolute minors obtained by deleting row $i$ to sum to one, giving $\omega_i$. The signed weights $\omega_i\sigma_i$ annihilate the three columns and have nonzero product with the sign column. The last three equations have nonzero diagonal derivatives in $L,x,y$. The implicit function theorem gives the branch and first-time expansion.

The branch controls the full interval. Away from zero the two simple stationary points persist and no others appear by uniform convergence on compact sets. Near zero the derivative has leading part $(c_*/2)(\mu/\sqrt{t+h}-g\sqrt r/\sqrt t)$ plus a uniformly bounded remainder. For $t/h$ sufficiently small the sign is negative. For $t/h$ sufficiently large and $t$ small the sign is positive by $\mu>\nu$. In the intervening compact range the scaled derivative converges in first derivative as well as value to the simple-root expression above. Hence the only new extremum is the minimum at $p_h$. The residual at zero remains negative by continuity and exceeds that minimum. Differentiating the level equations in $q$ and summing with the signed weights eliminates the fitted parameters. Only the first row contributes an explicit term, giving $d'(0)=-c_*\omega_0\sqrt{\mu^2-\nu^2}$ in the $q$ coordinate.

**Uniformity over reference ages.** Keep those four times fixed. At each $s\in[0,h]$, solve only the four alternating level equations for $o,g,\log r,d$ with $b=0$. Their Jacobian remains invertible. Treating the four reference values and four times as inputs gives a continuous local solution uniformly for small $h$ by the same level system (the fit is smooth in its parameters at zero). At fixed times,

$$
\frac{d}{ds}d(s)=\sum_{i=0}^3\omega_i(s)\sigma_i M'(t_i+s).
$$

Here the weights are computed at the new fit. The first term is negative of order $h^{-1/2}$ uniformly, its weight tending to a positive limit, and the others remain bounded. Thus $s=h$ minimizes the bound. Section 2 excludes improvement by any $b\ge0$. The full-interval fit just constructed gives the matching upper bound. This proves the theorem.

## 4. C48. Timing budgets for two specified mixtures

Set $T=1$ in model units. Compare the uncertainty width $h$ above with a **known** delay $S$ restricting the window to $[S,1]$ from the actual step, using C46. We keep the latter experiment's absolute endpoint fixed. The uncertain case observes an entire unit of clock time, so it can even reach a slightly later physical time. These are two distinct measurement problems.

| Equal-weight times | Allowed error per model | Known delay boundary | Unknown age width boundary | Ratio |
|---|---:|---:|---:|---:|
| 0.5 and 1.5 | 0.6% | 0.0004205633 | 0.0000174266 | 24.13 |
| 0.25 and 2.25 | 2% | 0.0000088885 | 0.0000011451 | 7.76 |

Values are approximate. The [numerical intervals](../../projects/charging/results/uptake_onset.csv) bracket each loss of guaranteed discrimination within $2.1\cdot10^{-10}$ time units. The tolerated error is nonincreasing in $h$ because feasible parameter sets are nested. Thus a certified passing and failing endpoint suffice even without global strict monotonicity. The reported precision is numerical. Both target errors lie near the respective zero-uncertainty limits (0.62211% and 2.01526%), so these ratios should not be generalized.

For $h=10^{-8}$ the first reading occurs at $6.497h$ and $1.517h$ respectively, close to the asymptotic predictions. At $h=10^{-4}$ the ratios have fallen to 5.389 and 1.307. The small-$h$ optimum is a local result. With times 0.5 and 1.5, at $h=0.0002$ the four-contact construction with $b=0$ **fails** to control the entire window. Its residual at zero is about +0.01971 against the four-contact magnitude 0.01108. This failure motivated the next comparison.

## 5. C49. A strict advantage over every four-reading schedule

Keep equal weights on 0.5 and 1.5 and set $h=0.0002,\ T=1$. The optimal per-model tolerances satisfy

| Allowed observations | Lower bound | Upper bound |
|---|---:|---:|
| Any four fixed times, optimized | 0.00553816757 | 0.00553816759 |
| Five optimized times | 0.00554898310 | 0.00554898312 |
| Entire interval | 0.00554898310 | 0.00554898312 |

For example, at **0.554%** absolute error per reading under each model, five readings guarantee separation and no four fixed readings do. The difference of the optimal tolerances is about 0.001082 percentage points of the step, or 0.195% relative to the smaller tolerance. The last two rows agree to the displayed resolution. We do not claim exact equality for this example.

### Lower bounds

The five clock readings are

$$
0,\quad 0.00096567508829,\quad 0.04888441442664,\quad 0.23789291164006,\quad 1 .
$$

At $s=h$ the first row of the [certificate table](../../projects/charging/results/uptake_five.csv) gives a fit with signs $+,-,+,-,+$ at these points. Each magnitude exceeds 0.01109796620. Continue the parameters $(o,g,r,b)$ affinely in $s$, with slopes $(11.92276,-11.61927,-8.26834,0.4)$ until $b=0$ at $s_*=0.0001822824011115$. Below that age use the continuous continuation with slopes $(16.93631,-16.63279,-8.64923,0)$. On the first piece all five signed residuals increase as $s$ decreases. On the second piece the last four increase. The derivative checks in Section 6 verify this throughout both pieces. The last four signs now suffice by Section 2 because the trial age is zero.

The four-reading lower bound uses

$$
0.00100426125555,\quad 0.04908087931227,\quad 0.23807615820640,\quad 1 .
$$

Use the second row of the table with slopes $(15.46050,-15.25724,-6.09261,0)$ from $s=h$ down to zero. All four magnitudes exceed 0.01107633514 with signs $-,+,-,+$.

### Upper bounds

The first trial at $s=h$ stays within 0.01109796624 everywhere, bounding even continuous observation. For **all possible sets of four times**, divide the clock into five bins with edges

$$
0,\quad 0.0003,\quad 0.015,\quad 0.12,\quad 0.5,\quad 1 .
$$

Include the left edge of each bin and the final right edge of the last. Four readings must miss one bin. For each possible missing bin, the corresponding “outside” row gives one admissible fit with maximum absolute error at most 0.01107633518 on the union of the **other four closed intervals**, including shared boundaries. This covers every four-point design. Divide by two for the reported tolerances. No optimization over a discretized set of schedules is needed.

## 6. Verification and limits

~~~sh
python3 projects/charging/scripts/uptake_onset.py
python3 projects/charging/scripts/uptake_five.py
python3 projects/charging/tests/test_uptake_onset.py
python3 projects/charging/tests/test_uptake_five.py
~~~

Run from the repository root with Python 3.11+ and the standard library. The scripts check the CSVs byte for byte. Use --write to rebuild. The fourth time in the onset CSV is always one. For known delay only, the two interior times in that CSV are for display. The proof uses the unconverted rational coordinates in C46's checker, regenerated by the script.

**Proposals.** In C48 a decimal Newton solve chooses alternating levels and three stationary points, starting from C46 and the small-age prediction. The slopes of the affine fits are proposed from three linear equations at the last three times. In C49 we added the initial point, solved for a fifth alternating level by varying the square root of fitted age and retained rounded trials. For each omitted bin after the first, fitting signed residuals of magnitude 0.01102 at the remaining four five-point contacts gave trial parameters. The first omitted bin uses the zero-age four-contact fit. These exploratory choices and the bisection proposals do not enter the validity of the bounds.

**Arithmetic and derivatives.** The checkers use rational arithmetic, the Machin-series enclosure of $\pi^2$ and the outward exponential and series bounds from C44–46. For unit-time argument $u\le1/64$ the derivative is

$$
F'(u)=3(\pi u)^{-1/2}\left(1+2\sum_{n\ge1}e^{-n^2/u}\right)-3 .
$$

Bound the sum above by $e^{-64}/(1-e^{-192})<2^{-90}$ and integrate from zero for the value. Square roots use integer enclosures. For an affine family, differentiate at the fixed clock time,

$$
\partial_s R=M'(t+s)-o'-g'F(r(t+b))-gF'(r(t+b))[r'(t+b)+rb'] .
$$

Endpoint enclosures from increasing uptake and decreasing derivatives give the required sign by interval arithmetic. At the hinge with $t=0$, the bracket multiplying $F'$ is positive on the right piece. A lower bound on $F'$ suffices for an upper bound on the derivative. Continuity covers the hinge itself.

For the time sweep at fixed parameters and $l\le t\le u$, an upper bound on $R'$ is $K=M'(l+s)-grF'(r(u+b))$. If the slope has one sign throughout, check endpoints. Otherwise use $R(t)\le R(l)+K(u-l)$ and $-R(t)\le-R(u)+K(u-l)$ for positive $K$, bisecting if necessary. This upper derivative stays finite at clock zero in the trials. Adaptive subdivision checks every interval, including those between the proposed contacts. [Independent tests](../../projects/charging/tests/test_uptake_five.py) evaluate the original series on all six trial curves and check the changes of sign in the age argument. [Onset tests](../../projects/charging/tests/test_uptake_onset.py) include a direct decimal sum, the small-age limit and the failed four-contact upper bound.

**Decision.** Include the onset condition whenever reporting four-reading sufficiency. In the synthetic cases, improving knowledge of the start is worth testing before increasing sample count. Appropriate next checks are a finite-duration surface step, an independent calibration range for gain and offset, and a reference material with synchronized step and readout logs. Correlated noise, sampling bandwidth, surface kinetics, irregular geometries and uncertainty in the reference distribution remain open. Independent proof review and a broader prior-work search are needed.
