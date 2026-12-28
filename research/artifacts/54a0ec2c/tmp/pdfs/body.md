# When can five measurements distinguish diffusion models better than any four?

**C47-C49 · Mathematical working paper · 28 December 2026**

[Onset calculations](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/charging/scripts/uptake_onset.py) · [Four versus five](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/charging/scripts/uptake_five.py) · [Known start](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/manuscripts/uptake-delay/README.md) · [Reproduce](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/manuscripts/uptake-onset/README.md#6-verification-and-limits)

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

These comparisons use indexed abstracts and constitute a preliminary literature screen. Earlier work in this series gives the [kernel order](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/manuscripts/path-spread/README.md), [calibration argument](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/manuscripts/uptake-amplitude/README.md), [finite window](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/manuscripts/uptake-horizon/README.md) and [known delay](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/manuscripts/uptake-delay/README.md). Scientific priority remains open.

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

**Local construction.** C45-46 give the zero-age optimum with contacts $0,x_0,y_0,T$, exactly two interior stationary points, both simple, and positive endpoint slope at $T$. For the fit with $s=h,b=0$ put $q=\sqrt h,\ p=hL$. Solve for the four alternating levels and derivative zeros at $p,x,y$ in the seven variables $o,g,\log r,d,L,x,y$. Multiply the derivative equation at $p$ by $q$. The Poisson expansion gives, near fixed positive $L$,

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

Values are approximate. The [numerical intervals](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/charging/results/uptake_onset.csv) bracket each loss of guaranteed discrimination within $2.1\cdot10^{-10}$ time units. The tolerated error is nonincreasing in $h$ because feasible parameter sets are nested. Thus a certified passing and failing endpoint suffice even without global strict monotonicity. The reported precision is numerical. Both target errors lie near the respective zero-uncertainty limits (0.62211% and 2.01526%), so these ratios should not be generalized.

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

At $s=h$ the first row of the [certificate table](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/charging/results/uptake_five.csv) gives a fit with signs $+,-,+,-,+$ at these points. Each magnitude exceeds 0.01109796620. Continue the parameters $(o,g,r,b)$ affinely in $s$, with slopes $(11.92276,-11.61927,-8.26834,0.4)$ until $b=0$ at $s_*=0.0001822824011115$. Below that age use the continuous continuation with slopes $(16.93631,-16.63279,-8.64923,0)$. On the first piece all five signed residuals increase as $s$ decreases. On the second piece the last four increase. The derivative checks in Section 6 verify this throughout both pieces. The last four signs now suffice by Section 2 because the trial age is zero.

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

**Arithmetic and derivatives.** The checkers use rational arithmetic, the Machin-series enclosure of $\pi^2$ and the outward exponential and series bounds from C44-46. For unit-time argument $u\le1/64$ the derivative is

$$
F'(u)=3(\pi u)^{-1/2}\left(1+2\sum_{n\ge1}e^{-n^2/u}\right)-3 .
$$

Bound the sum above by $e^{-64}/(1-e^{-192})<2^{-90}$ and integrate from zero for the value. Square roots use integer enclosures. For an affine family, differentiate at the fixed clock time,

$$
\partial_s R=M'(t+s)-o'-g'F(r(t+b))-gF'(r(t+b))[r'(t+b)+rb'] .
$$

Endpoint enclosures from increasing uptake and decreasing derivatives give the required sign by interval arithmetic. At the hinge with $t=0$, the bracket multiplying $F'$ is positive on the right piece. A lower bound on $F'$ suffices for an upper bound on the derivative. Continuity covers the hinge itself.

For the time sweep at fixed parameters and $l\le t\le u$, an upper bound on $R'$ is $K=M'(l+s)-grF'(r(u+b))$. If the slope has one sign throughout, check endpoints. Otherwise use $R(t)\le R(l)+K(u-l)$ and $-R(t)\le-R(u)+K(u-l)$ for positive $K$, bisecting if necessary. This upper derivative stays finite at clock zero in the trials. Adaptive subdivision checks every interval, including those between the proposed contacts. [Independent tests](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/charging/tests/test_uptake_five.py) evaluate the original series on all six trial curves and check the changes of sign in the age argument. [Onset tests](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/charging/tests/test_uptake_onset.py) include a direct decimal sum, the small-age limit and the failed four-contact upper bound.

**Decision.** Include the onset condition whenever reporting four-reading sufficiency. In the synthetic cases, improving knowledge of the start is worth testing before increasing sample count. Appropriate next checks are a finite-duration surface step, an independent calibration range for gain and offset, and a reference material with synchronized step and readout logs. Correlated noise, sampling bandwidth, surface kinetics, irregular geometries and uncertainty in the reference distribution remain open. Independent proof review and a broader prior-work search are needed.


\clearpage

# Does the efficiency comparison survive matching delivered energy?

**S09 · 28 December 2026 · Exploratory secondary analysis**

[Calculation](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/scripts/output_match.py) · [Continuous bounds](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/results/output_match.csv) · [Cell comparisons](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/results/output_match_cells.csv) · [Examples](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/results/output_match_witnesses.csv) · [Duration gaps](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/results/output_match_gaps.csv) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/scripts/test_output_match.py)

## Abstract

For four samples of commercial cells we compare apparent terminal efficiency of constant-power (CP) and constant-current (CC) pairs at a common discharge energy per cell. Under the specified interpolation restrictions, three of four samples admit a target guaranteeing a positive CP margin on the second pair. Only HAIDI at 10 °C reaches 0.5 percentage points. For CY at 10 °C **each cell has some favorable target, yet there is no common output guaranteeing even a positive pooled CP margin**.

Repeat selection can reverse the sign. At 3.365 Wh per CY cell at 25 °C, every admissible interpolation favors CC on the first pair and CP on the second, on all four cells. Matching discharge energy also leaves duration differences. This evidence does not isolate a causal effect of control mode.

## Question and provenance

[S08](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/manuscripts/storage-control/README.md) found a positive guaranteed CP margin somewhere at equal discharge duration for each sample. We ask whether any common **output** allows a positive CP margin, a CP margin of at least 0.5 percentage points (pp), or a positive reverse margin. These questions, the use of the second pair as primary, and first-pair and mean-pair sensitivities were set before scoring S09. Earlier results were known. The fixed-output examples, individual-cell comparisons and duration-gap checks below are exploratory follow-ups.

Rehm, Fischer, Rubio-Gomez, Schütte, Sauer and Jossen published the [measurements](https://doi.org/10.14459/2024mp1762675) and [comparison](https://doi.org/10.1016/j.jpowsour.2025.236290). The [10 °C](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/results/cold_cycles.csv) and [25 °C](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/results/cycles.csv) extracts and derived comparisons use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [source replay and definitions](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/REPRODUCE.md). Changes here include filtering, pairing, interpolation bounds, pooling and sensitivity calculations. The source authors have not endorsed this analysis.

HAIDI denotes LFP and CY denotes high-power sodium-ion (Na_HP). Use four cells per model and chamber, the same identifiers for both modes, five settings per mode and two consecutive pairs per setting. This gives 320 selected pairs. The CY identifiers recur across temperatures. HAIDI uses different samples across temperatures. Mode describes both charge and discharge. The time coordinate is discharge hours. Let $I,O$ be the input and output Wh of the entire pair and $D=I-O$. The mean sensitivity averages discharge time, input and output separately across repeats at each setting before fitting.

## Primary results

All eight curves per comparison must support a single target $o$ without extrapolation. The pooled efficiency in percent is $100o/(o+\bar D)$ for the mean loss per cell. For each direction we maximize the guaranteed difference over the entire common output interval. Each cell and mode may have its own admissible interpolation. Negative maxima mean every target allows a counterexample to the proposed advantage. The completions may change with the target.

| Model and chamber | Common Wh per cell | Best guaranteed CP minus CC, pp | Target Wh for that margin | Best guaranteed CC minus CP, pp |
|---|---:|---:|---:|---:|
| HAIDI 10 °C | 4.74625-5.87374 | 0.77885 | 4.90260 | -0.44261 |
| HAIDI 25 °C | 5.76397-5.96864 | 0.13701 | 5.83363 | -0.26195 |
| CY 10 °C | 2.94051-3.27732 | -0.00656 | 3.01788 | -0.43766 |
| CY 25 °C | 3.25762-3.41198 | 0.14853 | 3.29633 | -0.62447 |

All entries are rounded for display. The [summary](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/results/output_match.csv) retains the candidate outputs and outward-rounded bounds. The small negative CY result at 10 °C excludes a guaranteed sign within this model. It cannot establish a practical difference between modes. At equal duration S08's best guaranteed CP margin there was about 0.16552 pp.

### Must the same four cells benefit?

The primary answers also hold if each individual cell has to meet the margin at the same output. Among the [tested knots](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/results/output_match_cells.csv), HAIDI at 10 °C admits an output near 4.89780 Wh where every cell has a CP lower margin above 0.7158 pp. The corresponding positive witnesses at 25 °C are above 0.0952 pp near 5.83363 Wh for HAIDI and above 0.0919 pp near 3.36573 Wh for CY. At 10 °C the four CY cells individually have lower margins exceeding 0.109, 0.185, 0.243 and 0.150 pp at separately selected outputs for MJBRe012, MJBRe036, PJ001 and PJ003 respectively.

At equal output the pooled efficiency is the harmonic mean of cell efficiencies. If all four lower margins exceed a common nonnegative threshold, so does the pooled lower margin. Indeed adding $c\ge0$ to each entry raises the harmonic mean by at least $c$, since its derivative along that shift is the mean squared reciprocal divided by the squared mean reciprocal, at least one. Thus the pooled impossibility results apply also to simultaneous cellwise claims. The separate cell witnesses do not require an assumption that the four cells are statistically independent.

## Repeat sensitivity and examples selected after scoring

| Model and chamber | First pair best CP / best CC, pp | Mean pair best CP / best CC, pp |
|---|---:|---:|
| HAIDI 10 °C | Shape failure | Shape failure |
| HAIDI 25 °C | Shape failure | 0.09551 / -0.19226 |
| CY 10 °C | -0.73432 / 1.40389 | -0.44956 / 0.48547 |
| CY 25 °C | -0.75275 / 0.96548 | -0.39198 / 0.15663 |

The four cold HAIDI first-pair CC curves fail loss and input ordering and loss convexity. Averaging the pairs still fails loss convexity on all four. At 25 °C the first-pair HAIDI CC input decreases on cell 064. We skip each affected comparison entirely. The summary lists all failed checks with one-based segment or triple indices in order of increasing duration.

**CY at 25 °C, 3.365 Wh per cell.** The chord comparator interpolates input and output linearly in discharge hours. The bracket allows all admissible completions.

| Pair | Chord CP minus CC, pp | Sharp pooled interval, pp | With ±0.001 Wh per cell and mode, pp |
|---|---:|---:|---:|
| First | -0.73088 | [-0.94179, -0.43987] | [-0.96303, -0.40674] |
| Second | 0.34862 | [0.14406, 0.69470] | [0.12270, 0.73433] |
| Mean | -0.19242 | [-0.39953, 0.13137] | [-0.42174, 0.17232] |

Even with the output allowance, every cell favors CC by at least 0.03343 pp on the first pair and CP by at least 0.05685 pp on the second. This allowance concerns target mismatch. The recorded energy knots remain fixed.

**HAIDI at 10 °C, 5.23 Wh per cell.** On the second pair the pooled CP margin is 0.58395-0.84851 pp. All admissible CP durations lie between approximately 2.7211 and 2.8715 h, while CC spans 2.4898-2.7032 h. The durations do not overlap, even across different cells. The ±0.001 Wh sensitivity preserves both this separation and a lower margin above 0.5 pp on every cell.

\newpage

### Can output and duration both match?

For each output, allow every cell and mode to choose any feasible duration. First minimize the largest within-cell absolute CP versus CC duration mismatch. Separately minimize the range of duration across all eight curves. Each column permits the output target to vary and each minimum may occur at a different target.

| Second pair | Smallest worst within-cell mismatch, min | Smallest range across all eight, min |
|---|---:|---:|
| HAIDI 10 °C | 0 | 0 |
| HAIDI 25 °C | 0 | 38.3994 |
| CY 10 °C | 0 | 35.4761 |
| CY 25 °C | 0.5325 | 72.2015 |

A zero indicates compatibility for at least one output and choice of interpolants. It says nothing about whether the efficiency-maximizing target also allows matching. A positive number excludes exact matching under the stated assumptions across the whole common output domain.

## Derivation

Follow [S06](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/stationary/AUXILIARY.md). Between measured points require nondecreasing $O,I$, nonincreasing $D,O/t$, positive loss, concave $O$ and convex $D$. Check strictly increasing output and strictly decreasing loss at the measured knots before taking inverse secants. Interpolants obey weak inequalities. The conditions are restrictions on possible completions, with no claim that physical cells necessarily obey them.

### Inverting the shape bounds

Take adjacent measured points $a,b$ bracketing target output $o$. Let $L_{ij}(X)$ be the affine function of duration through values of $X$ at $i,j$. Use $J$ for the two neighboring pairs immediately left and right of $ab$, omitting missing neighbors. The possible times form an interval with endpoints

$$
t_+=L_{ab}(O)^{-1}(o),\qquad
t_-=\max\left\{\frac{t_a o}{O_a},
\max_{ij\in J}L_{ij}(O)^{-1}(o),
\max_{ij\in J}L_{ij}(D)^{-1}(I_b-o)\right\}.
$$

Concavity forces $O$ above its chord and below adjacent extended secants. Decreasing power supplies the first lower bound. The upper bound from power at $b$ follows from the chord. Convexity puts $D$ above its neighboring secants. These have negative slopes, so compatibility with $D\le I_b-o$ supplies the last lower bounds on time. At any such time the allowed losses are bounded by

$$
\max\{D_b,I_a-o,\max_{ij\in J}L_{ij}(D)(t)\}
\le D\le \min\{I_b-o,L_{ab}(D)(t)\}.
$$

These intervals are nonempty. The ordinary chord pair is feasible at $t_+$. At any earlier allowed time, the loss chord increases and still dominates the extended neighboring loss lines. All lower terms are bounded by $I_b-o$ by construction. Inserting any allowed point and connecting consecutively by straight lines respects every shape restriction. The smallest loss is attained at $t_+$ and the largest at $t_-$. If an output plateau occurs at the terminal knot, the nondecreasing input and nonincreasing loss force loss to be constant there. The code also handles the first recorded point separately.

Both loss extrema are nonincreasing in output. At independent output allowances, the lowest pooled efficiency chooses the lower endpoint on every cell and its highest allowed loss. The highest efficiency chooses the opposite endpoints. These choices are sharp since the pooled ratio increases with total output and decreases with total loss.

### Certifying all outputs

Between successive points of the union of measured output knots, minimum loss is a maximum of affine functions of output. Maximum loss is a minimum of affine functions, since the loss chord has negative slope and earliest time is a maximum of affine functions. These formulas agree at the measured endpoints. For mode $A$ against $B$, let $P$ be mean maximum loss of $A$, $Q$ mean minimum loss of $B$, and $R=Q-P$. The guaranteed margin is

$$
H(o)=\frac{100\,o R(o)}{(o+P(o))(o+Q(o))}.
$$

Convexity of $R$ places its maximum on the knot union. This decides the sign question exactly. On each knot interval $[l,h]$, an upper bound for the positive part of $H$ is

$$
\frac{100h\max(0,R(l),R(h))}{(l+P(h))(l+Q(h))}.
$$

For a tighter certificate replace $P,Q$ by the chords through their own endpoint values. Concavity lowers $P$ under this replacement, while convexity raises $Q$. Both changes increase the margin weakly. Clearing positive denominators against the largest observed knot margin gives a quadratic nonnegativity test. Check its endpoints and any interior minimum. All 18 eligible directional maxima pass on the original intervals without subdivision. This proves the displayed maxima for these data, including the negative ones. Convexity of $R$ alone would not establish the maximizing location for a ratio.

For the duration comparison, the shortest possible range of intervals $[l_i,h_i]$ is $\max(0,\max_i l_i-\min_j h_j)$. Apply this separately to each within-cell pair and take the maximum, or apply it once across all eight. Over a knot interval each expression is the maximum of affine functions of output. Minimize by intersecting consecutive lines of the upper envelope. The implementation checks the signs of the active slopes at each minimizer and re-evaluates the resulting interval gap.

## Verification and decision

~~~sh
python3 projects/stationary/scripts/output_match.py
python3 projects/stationary/scripts/test_output_match.py
~~~

Python standard library only. Both extract hashes are pinned by S08. The first command checks the saved CSV files byte for byte. Use --write to regenerate. Calculations use exact fractions of the source decimals with outward rounding of reported bounds. The tests include independent enumeration of feasible time-loss polygon vertices at 128 segment midpoints, a synthetic terminal plateau, shape failures, repeat reversals and duration checks. Display precision does not quantify instrument accuracy.

**Decision.** Retain the sign reversal as a reason to examine repeat order and starting inventory before attributing a difference to control mode. Changes in charge stored between pair boundaries can change apparent efficiency. Taking the mean across repeats does not by itself account for that mechanism. The pairs are sequential, measurements within cells are dependent, chamber labels do not fix cell temperatures, and the mode changes both charge and discharge. Results concern these samples and assumed interpolants. Pack-level gains and population or chemistry rankings remain untested. A useful independent comparison would counterbalance mode order and reconcile initial and final stored energy while recording both duration and delivered output.


\clearpage

# How much discharge energy survives the sodium additive's mass penalty?

**M07 and M08 · 28 December 2026 · Exploratory reanalysis of three hard-carbon full-cell comparisons**

[Analysis](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/materials/scripts/sodium_energy.py) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/materials/tests/test_sodium_energy.py) · [Earlier charge balance](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/manuscripts/sodium-comparison/README.md)

A sodium donor can raise capacity and add weight. Two comparisons published by Wu and colleagues use the same dose of 10 parts per 100 parts of base cathode. We infer different shares of the combined electrode mass, near 6.54% and 6.46%. A third comparison uses 15 parts and implies about 8.2%.

Counting this weight, the estimated cumulative discharge energy gain over cycles 4-100 ranges from **10.22-12.87% for NVP** to **26.48-28.73% for NFM** under a specified constraint on unreported voltages. NVP is especially sensitive. A 5.08% departure beyond neighboring energy-to-capacity ratios, applied adversely to both arms, suffices to erase the guaranteed gain. The measurements alone leave 93 cycles of energy per arm unresolved.

## Evidence and baseline

Di Wu, Yan Wu and colleagues, [*Discovering high-efficiency cathode presodiation additives for Na-ion batteries via high-throughput screening*](https://doi.org/10.1126/sciadv.aed4045), *Science Advances* 12, eaed4045 (2026). We inspected the [full article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13178537/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13178537.1/sciadv.aed4045_sm.pdf) and [Data S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13178537.1/sciadv.aed4045_data_s1.zip). Credit for the cells, measurements and two energy normalizations belongs to the authors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We extracted numerical columns, compared the mass conventions and calculated interval bounds.

Figure 4E-H (p. 7) compares hard carbon against O3 nickel iron manganese oxide (NFM), sodium vanadium phosphate (NVP) and P2 nickel manganese titanium oxide (NMT), each with and without sodium ferrate ($\mathrm{Na_4FeO_4}$, NFO). The untreated cells are the baselines. The authors distinguish energy computed using both electrodes with the additive from energy omitting its mass. Supplementary Text 4 (p. 55, experimental calculation) assigns 85, 10 and 5 parts to cathode active material, carbon and binder, then adds $x$ parts of NFO. The theoretical calculations for Figure 5 have a different recipe.

Data S1, sheet `Fig4`, gives five discharge energy checkpoints in rows 4-8. The initial 0.1 C comparison precedes the cycle 4, 20, 50 and 100 comparisons. We align the first with series index 1 for a capacity check only. The [checkpoint audit](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/materials/results/comparison_energy_anchors.csv) preserves discrepancies between the bar and cycling capacities.

| Host | Energy columns, control / excluding / including NFO | Cycle and capacity columns, control / treated | Max absolute capacity discrepancy, mAh/g |
|---|---|---|---:|
| NFM | W / Z / AA | AB-AC / AE-AF | 0.0043 |
| NVP | AJ / AM / AN | AO-AP / AQ-AR | 0.0400 |
| NMT | AU / AX / AY | AZ-BA / BB-BC | 0.0200 |

For NVP the prose on p. 8 gives an initial change from 140.7 to 165.5 Wh/kg. Workbook row 4 gives 149.52 for control and 159.89 counting NFO, or 171.07 omitting it. We use the workbook consistently and leave the difference unresolved. Neither the common labels nor the capacity agreement establishes identical individual cells. The separate Figure 4D curves used in M05 are excluded.

## M07 · Can one fixed additive mass explain all five energy pairs?

Let $M$ be the mass of both electrodes excluding additive and $A$ the mass added. If a pair uses the same absolute discharge energy, the value $X$ omitting additive mass and $Y$ counting it must obey $X/Y=1+r$ with $r=A/M$. Treat each entry as uncertain by a common allowance $b$ in Wh/kg. For positive lower energies the feasible set is the intersection of the five intervals

$$
\left[\frac{X_i-b}{Y_i+b}-1,\ \frac{X_i+b}{Y_i-b}-1\right] \cap [0,\infty).
$$

Each lower endpoint must be at most every upper endpoint. Cross multiplication cancels the quadratic terms, so the smallest allowance here is

$$
b_*=\max_{i,j}\frac{X_iY_j-X_jY_i}{X_i+Y_i+X_j+Y_j}.
$$

All three hosts need a positive allowance. Each admits one common ratio within half a cent of Wh/kg per entry. This tests compatibility with rounding to hundredths. The allowance is a sensitivity assumption and gives no instrument accuracy.

| Host | $x$ | Minimum $b$, Wh/kg | $100 A/(M+A)$ at $b=0.005$, % | Conditional anode / base cathode mass |
|---|---:|---:|---:|---:|
| NFM | 15 | 0.002536 | 8.2022-8.2075 | 0.67761-0.67878 |
| NVP | 10 | 0.003538 | 6.5344-6.5385 | 0.42940-0.43036 |
| NMT | 10 | 0.002922 | 6.4560-6.4627 | 0.44734-0.44894 |

[Mass intervals](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/materials/results/comparison_energy_mass.csv). If the counted base cathode mass is precisely the 100 recipe parts, the implied anode-to-base-cathode ratio is $(x/100)/r-1$. Uncounted components or a different cathode basis change this translation. NVP and NMT have disjoint mass-share intervals despite their common nominal dose. These are inferred normalization factors. Their agreement over cycles cannot establish physical retention of reaction products, measured anode weights or a negative-to-positive capacity ratio.

## M08 · What can sparse energy observations tell us about total delivered energy?

Use the common 0.33 C cycling comparison from cycle 4 through 100 inclusive. This avoids startup and the additional 100 NFM cycles. In each arm, $D_i$ is the reported cycling discharge capacity in mAh/g and $E_i$ is discharge energy in Wh/kg of the specified electrode pair. With fixed reference masses and aligned traces,

$$
k_i = E_i/D_i = \bar V_i\,m_{\rm capacity\ basis}/m_{\rm energy\ basis}.
$$

The numeric equality uses 1 mAh/g = 1 Ah/kg. The factor tracks mean discharge voltage within an arm, but comparing its level across mass conventions as a terminal voltage would be incorrect. Only four $E_i$ are available per arm in this window.

For each unreported cycle $n$ between successive energy observations $a,b$, impose an independent bound

$$
(1-\epsilon)\min(k_a,k_b)\le k_n\le (1+\epsilon)\max(k_a,k_b),\qquad 0\le\epsilon<1.
$$

At zero excursion this permits any path between the neighboring factors. A limited internal check is possible. Hiding cycle 20 or 50 one at a time leaves its observed factor inside the neighboring bracket in all 12 checks for control and NFO-inclusive arms. The four observed factors decrease within each arm. This does not verify the missing cycles.

Write $B$ for the sum of the four observed energies. Let $L,U$ be the sums of the 93 missing capacities multiplied by their respective lower and upper neighboring factors at zero excursion. The cumulative energy range is $[B+(1-\epsilon)L,B+(1+\epsilon)U]$. The smallest treated-minus-control difference equals

$$
p-\epsilon s,\quad
p=B_t+L_t-B_c-U_c,\quad s=L_t+U_c .
$$

The extremes are attainable in this model by choosing every missing treated factor at its lower bound and every missing control factor at its upper bound. Thus $p/s$ is the smallest common excursion permitting a tie here. Percentage gains use opposite endpoints of the two cumulative ranges. The bounds are sharp for the stated independent choices. A physical model coupling successive cycles could narrow them.

\newpage

| Host | Cumulative gain counting NFO | Gain omitting NFO | Excursion permitting tie, counting NFO | Tie with input allowances | Worst margin at 10% excursion with allowances, Wh/kg |
|---|---:|---:|---:|---:|---:|
| NFM | 26.48-28.73% | 37.79-40.23% | 12.203% | 12.106% | +578.63 |
| NVP | 10.22-12.87% | 17.93-20.76% | 5.077% | 4.923% | -1073.84 |
| NMT | 22.70-25.15% | 31.18-33.79% | 10.648% | 10.471% | +90.50 |

[All cumulative ranges and tie calculations](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/materials/results/comparison_energy_totals.csv). The first two gain columns use zero excursion and nominal inputs. Omitting the NFO weight raises even the lower gain above the upper gain obtained when counting it in every comparison. At 10% excursion the NVP interval permits a reversal as well as a gain.

The last two columns stress each capacity by ±0.05 mAh/g and each checkpoint energy by ±0.005 Wh/kg independently. The capacity allowance covers the observed bar-to-series discrepancies. To minimize a total, lower every energy, increase every checkpoint capacity in the denominators of $k$, and lower the other capacities. Reverse all choices to maximize it. The same choice optimizes all adjacent intervals sharing an endpoint. This sensitivity treats the two mass conventions separately, without imposing M07's simultaneous ratio constraint or estimating error probabilities.

## Decision and limits

The mass penalty matters throughout these records. Before treating the cumulative gains as empirical totals, obtain same-cell discharge Wh and weighed electrode masses, prioritizing NVP. Check the cycle labels and initial-energy discrepancy, then test the actual factors against their brackets and sum the measured energies directly. Different initial balancing, voltage windows and cell selection remain possible explanations for differences between arms. These calculations cannot isolate sodium compensation, estimate round-trip efficiency or predict lifetime energy per finished cell. There are no independent replicate statistics here.

## Reproduction

Python 3.10+ with the standard library. From the repository root, run the offline tests and optionally retrieve the primary data for byte-for-byte result verification.

```sh
python3 -B -m unittest discover -s projects/materials/tests -p 'test_sodium_energy.py'
host=https://pmc-oa-opendata.s3.amazonaws.com
curl -fL $host/PMC13178537.1/sciadv.aed4045_data_s1.zip -o /tmp/wu-data-s1.zip
python3 -B projects/materials/scripts/sodium_energy.py --source /tmp/wu-data-s1.zip
```

The [shared reader](https://github.com/JaredVogler2/Battery_Agent/blob/54a0ec2c5cb21f70d6f9eb68b9550824e9b18c08/projects/materials/scripts/sodium_comparison.py) checks SHA-256 for both the ZIP (`9e27a643ed50ed4d7b19076c53eef91251c21e61fe2149a8e927ab417f348af4`) and `aed4045_data_s1.xlsx` (`ae91ee1829ce442b90b6ed4c02cb1fb922864249b2412f443a0be8cd26d2ffaf`). Add `--write` to regenerate the derived CSVs. Decimal precision and output digits support verification only.
