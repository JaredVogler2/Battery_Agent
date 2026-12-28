# Five readings under uncertain particle sizes and boundary histories

**C54–55 · Mathematical working paper · 28 December 2026**

[Plan](../../projects/charging/CHANNEL_PLAN.md) · [Proof checker](../../projects/charging/scripts/channel_design.py) · [Numerical bounds](../../projects/charging/results/channel_design.csv) · [Known ramp theory](../uptake-ramp/)

## Abstract

A particle-size histogram locates material within channels. A mathematical test designed at exact diameter labels can therefore overstate the accuracy attainable in a powder experiment. We construct finite sets of weighted sums of readings that separate a distribution of spherical diffusion times from any single time with free gain and offset. Each sum is certified over a range of rates. For two published NMC811 histograms with geometric channel boundaries, arbitrary within-channel distributions reduce guaranteed error tolerances by about a fifth relative to point labels. Yet five readings still outperform every fixed four-reading design. The comparison survives rounded shares and an extension to unknown monotone concentration histories and unknown blends. The response model, rate scale and hypothetical channel boundaries remain to be validated.

## 1. Question and baseline

[Li et al. (2025)](https://doi.org/10.1038/s41467-025-65068-5) report measured volume histograms for isotropic A and anisotropic core–shell B NMC811. Use the [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx) sheet Supplementary Fig. 17 as documented in [C38](../channel-order/). The shape and reaction kinetics of real particles can differ. Only size data enter this calculation.

We ask whether cumulative uptake measurements could distinguish a range of diffusion times from one time under a common linear diffusion model. The sphere has uniform initial concentration and spatially constant diffusivity $D$. Time is in units of $(5\,\mu{\rm m})^2/D$. The measurement window is $[0,1]$. A diameter $d$ in micrometres has rate $r=(10/d)^2$. For unit surface step define the uptake

$$
F(z)=1-\frac{6}{\pi^2}\sum_{n=1}^\infty n^{-2} e^{-\pi^2 n^2z}.
$$

For an elapsed age $s$ at clock zero since completion of a linear surface ramp of width $w$, the value at $t$ is

$$
G(t+s;r)=\frac1w\int_0^w F(r(t+s+v))\,dv.
$$

This is a prescribed surface concentration. Electrode potential and current would need a separate mapping to this observable. See Crank, *The Mathematics of Diffusion*, 2nd ed., ch. 6 and [C50](../uptake-ramp/) for the step solution and averaging argument.

**Primary model.** Take $w=0.00001$ and age allowance $H=0.001$. The mixture $M$ averages $G(t+s;r)$ over material, $s\in[0,H]$. Within each channel allow any probability law on the closed diameter interval between geometric midpoints, extrapolating the adjacent log spacing at the two exterior edges. Both endpoints are allowed. The publisher's precise convention remains unknown. Weight by the reported volume shares normalized by their sums. In a second comparison allow each share to differ from the displayed value by 0.005 percentage points, including printed zeros, subject to nonnegativity and a total of one.

The competing explanation is $Y(t)=o+gG(t+b;r)$ with arbitrary real offset, $g,r>0$ and $b\in[0,H]$. Each explanation chooses one age for a whole trace. For a fixed set of times $E$ define

$$
\epsilon(E)=\frac12\inf_{M,Y}\max_{t\in E}|M(t)-Y(t)|.
$$

This is the threshold for uniform absolute error per reading under each explanation. Below it the possible observations are disjoint. Above it a midpoint trace can fit both. Let $\epsilon_k$ be the supremum over fixed designs of size $k$ and $\epsilon_*$ the whole-window value. The comparison concerns worst cases over the full sets. It makes no assertion about a gain separately at each fixed distribution.

**Exploratory extension after the primary calculation.** Replace the prescribed ramp by an unknown monotone unit rise. Each particle may see any nonnegative distribution of steps whose ages at clock zero lie in $[0,H+w]$. Thus the response averages $F(r(t+s))$, allowing arbitrary correlation of size and age. The rival may choose its own step distribution but has only one rate for all steps. Also allow arbitrary convex blends of A and B. We selected one rounded five-time schedule for this larger class.

### Prior work

[Song and Bazant (2013)](https://scispace.com/papers/effects-of-nanoparticle-geometry-and-size-distribution-on-cncphsiwiu?utm_source=chatgpt&utm_medium=tool) consider geometry and size distributions in impedance. [Dugas et al. (2026)](https://scispace.com/papers/the-equivalent-diffusion-length-in-the-active-material-of-gzp5xcmotwlt?utm_source=chatgpt&utm_medium=tool) address equivalent diffusion lengths. [Skanda and Lebiedz (2013)](https://scispace.com/papers/a-robust-optimization-approach-to-experimental-design-for-25wugb0ng6?utm_source=chatgpt&utm_medium=tool) study robust design for dynamical discrimination, while [Harman et al. (2020)](https://scispace.com/papers/a-design-criterion-for-symmetric-model-discrimination-based-4o46i0dxrt?utm_source=chatgpt&utm_medium=tool) discuss symmetric discrimination using nominal sets. Our comparison uses worst absolute error, explicit size channels and certificates over all positive rival rates. These indexed abstracts are a preliminary screen. Priority and practical value remain open.

## 2. What is guaranteed?

The first two columns of numbers below are lower bounds using five readings. The next columns bound every four-reading design and the whole window from above for either share convention. All values are fractions of the full concentration change.

| Input and sample | Fixed shares | Rounded shares | Upper $\epsilon_4$ | Upper $\epsilon_*$ |
|---|---:|---:|---:|---:|
| Linear A | .0068070801 | .0067883958 | .0067415962 | .0068085353 |
| Linear B | .0066107219 | .0065915408 | .0065414058 | .0066136517 |
| Unknown A | .0067999367 | .0067778039 | .0067415962 | .0068085353 |
| Unknown B | .0066007087 | .0065791324 | .0065414058 | .0066136517 |
| Unknown blend | .0066007087 | .0065791324 | .0065414058 | .0066136517 |

For the primary fixed-share setting, four readings attain at least .0067411923 on A and .0065409981 on B. The full-window tolerances for [point labels](../uptake-ramp/) were about .00848708 and .00829886. Thus within-channel uncertainty cuts the best guarantee by approximately 20% on both. Five times help by about 1% relative to four under the primary assumptions.

**A common example.** At times $0,.002,.044,.25,1$, a per-reading error of 0.656% permits discrimination even for an unknown blend with rounded shares and unknown monotone histories. No four fixed times can guarantee that result. The margin is small. The same statement does not automatically extend to an error in the assumed $D$, the clock scale, nonlinear diffusion or uncertain baseline drift.


## 3. Proof by weighted observations

For times $t_1<\cdots<t_k$ choose coefficients $\lambda_i$ with $\sum\lambda_i=0$ and $\sum|\lambda_i|=1$. Let $V(r,s)$ be the vector of values at these times for a unit-gain sphere, using either $G$ or $F$. For each interval of rival rates construct a possibly different vector with

$$
\sup_{r\ {\rm in\ interval},\,b}\lambda^\top V(r,b)\le0 .
$$

Then $\lambda^\top Y\le0$ for every rival in that interval. In channel $j$ compute a lower bound $q_j$ for $\lambda^\top V(r,s)$ over the entire channel and age interval. Every mixture with weights $p_j$ satisfies

$$
\|M-Y\|_\infty\ge\lambda^\top(M-Y)\ge\sum_j p_j q_j .
$$

The bound is valid for arbitrary distributions because it is linear in the response. In particular we can minimize over age separately for every size even when the primary model has one common age. For rounded shares fill channels in order of increasing $q_j$ from lower to upper share limits. A pairwise exchange proves minimality. Divide by two and take the minimum over the cover. For unknown step mixtures integrate the sign inequalities over step ages. For the blend use **the same** coefficients on both powders at each rival rate, taking the lesser of their two guarantees. The B coefficients pass on A as well. The [common trial file](../../projects/charging/scripts/channel_common.json) supplies both sets of coefficients. The extra B-coefficient calculation on A is marked unknown_B_weights in the contrast records.

This also supplies a decision rule. Under the homogeneous explanation at least one contrast cannot exceed the reading error. For the mixture all contrasts exceed that error when the certified separation exceeds twice the error. This rule assumes the stated bound on every reading.

**Unbounded tails.** The first and last coefficient vectors have three nonzero entries. At the low-rate boundary the signs are $-,+,-$, and at the high boundary $+,-,+$. For every fixed age the ratio of an earlier response increment to a later one increases with rate. Indeed [C47](../uptake-onset/) gives that the ratio of faster to slower step derivatives decreases in time at equal age. This follows also from strict increase of the scaled logarithmic slope magnitude in [C41](../path-spread/). For ramps the derivative ratio is a weighted moving average of the decreasing ratio, hence decreases by the endpoint formula in [C50](../uptake-ramp/). Integrate on the two consecutive time intervals to obtain the increment assertion. With zero coefficient sum the three-term sign test is exactly a bound on that ratio. Testing the two boundary rates at all ages covers the open tails down to zero and up to infinity.

### Bounding a continuous rectangle

For rate $r\in[a,b]$ and age $s\in[l,u]$, use concavity of each $V_i$ separately in either variable. A concave function lies above its chord. At fractional position $x$ its excess is at most $x(1-x)$ times interval length times the drop in its endpoint derivatives. This follows by taking the difference of the two secant slopes on either side of the test point. Only negative coefficients therefore require an error allowance for a lower bound.

Let $P$ be the sum of the component responses with negative coefficients weighted by their **absolute** coefficients. Define

$$
\begin{aligned}
R_j&=(b-a)[P_r(a,j)-P_r(b,j)],\quad j=l,u,\\
S&=(u-l)(b/a)^2[P_s(a,l)-P_s(a,u)],\\
L(A,B,c)&=\min_{0\le x\le1}[(1-x)A+xB-cx(1-x)] .
\end{aligned}
$$

For $c\le|A-B|$, $L$ is the smaller endpoint. Otherwise subtract $(c-|A-B|)^2/(4c)$ from that endpoint. With $Z=\lambda^\top V$, the full lower bound is

$$
L\big(L(Z(a,l),Z(b,l),R_l),\,L(Z(a,u),Z(b,u),R_u),\,S\big).
$$

To see that $S$ works for all rates, write each time derivative drop as the integral of $r^2(-F'')$ in the time coordinate. The series shows $-F''$ is positive and decreasing. Replace its argument by the one at $a$ and bound the prefactor by $b^2$. Averaging over equal ramp widths preserves this bound. At a singular step origin with a negative coefficient, cover its time interpolation error by its entire variation $|\lambda_1| F(bu)$. For the remaining terms the initial slope alone bounds the slope drop. The rate derivatives at identically zero time are zero.

Apply the lower bound to $-\lambda$ to verify the rival sign, bisecting as needed. For mixture channels refine near the smallest corner values. Every accepted rectangle has a rigorously bounded floor regardless of stopping precision. The [56 contrast records](../../projects/charging/results/channel_contrasts.csv) include the number of cover pieces. All comparisons use outward rational bounds on the series and derivatives as in [C51](../uptake-ramp/). Upper and lower limits in the summary are rounded outwards.

## 4. Constructive upper bounds and replay

We searched for adverse distributions by alternating a numerical fit with a channel-by-channel search for the smallest signed contrast. For the proposed times we searched for coefficient vectors by a finite linear program with the sign and zero-sum restrictions, sampled rival constraints and one lower-value variable per channel. The [linear trial file](../../projects/charging/scripts/channel_trials.json) stores exact inputs to the checker. Numerical convergence and the sampled grids play no role in the proof.

For upper bounds use one admissible point per occupied channel and the normalized shares, which meet the rounding intervals. Use the upper rate endpoint for labels through 3.55 µm and above 9.86 µm. For intermediate labels below 9.86 use the lower rate endpoint. At 9.86 use the listed interior rate. This unusual distribution is a mathematical witness. Its placements have not been observed.

For $\epsilon_*$ cover the full time interval with one trial fit using the decreasing-slope bounds in [C51](../uptake-ramp/). For $\epsilon_4$ split the interval into five bins. Every fixed four-reading design misses one bin. A separate fit covers the complement of each omission with the cut edges included. The point distribution can differ between the four-reading and whole-window witnesses. Both use admissible linear histories with the mixture ramp ending $H$ before clock zero. All these witnesses remain available under unknown histories. A pure B sample is available in the blend class. This proves the reported upper bounds for the respective worst-case comparisons.

**Replay.** Set WORKBOOK to the original Li source file and install openpyxl. The C38 reader checks the file digest. Only aggregate model results are distributed. From the repository root run

~~~sh
python3 projects/charging/tests/test_channel_design.py
python3 projects/charging/scripts/channel_design.py "$WORKBOOK"
~~~

The offline tests verify the rival signs directly and exercise the rectangle proof on separate grids. Source replay regenerates and compares both tables. Use --write to update them.

**Decision.** Take the finite-contrast proof forward for independent review. Next quantify how much rate variation with diameter or sample-specific surface kinetics would invalidate the schedule. Direct measurements of the boundary and cumulative uptake are needed to translate the tolerance to an instrument. This study does not determine the measured high-rate capacity gap addressed in the [separate rate analysis](../facet-kinetics/).
