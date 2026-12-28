# How much storage would a hidden twentyfold resistance change require?

C109–110 · 28 December 2026 · [Overview](../) · [Shared spectrum model](../proof.md) · [Earlier thresholds](../../../research/novelty/contact.md) · [Proof checker](envelope.py) · [Examples](examples.csv) · [Independent verifier](audit/)

**For one published optical data set the answer changes sharply with one additional electrical observation.** The amplitudes alone permit a slow-to-fast effective series capacitance ratio of about **7.217** under a twentyfold resistance change. If the electrical ratio defined below is at most four, the required capacitance ratio jumps to **over 1,519**. A circuit with two extra response times nearly attains this bound. A smaller change in resistance can still fit with no change in effective capacitance across frequency.

These are mathematical statements about what instruments would have to see on the same particle if the model and the assumed tolerances were valid. Neither the electrical ratio nor this amount of storage was measured by this project.

## What changed

[Niu et al.](https://doi.org/10.1038/s41467-022-30058-4) measured optical amplitudes in weak and enhanced contact conditions for a Prussian blue particle. Take their 16 frequencies per condition and allow an absolute error of 0.05 after dividing by each arm's maximum. A constant positive optical gain is free in each state. Assume one shared distribution of passive relaxation rates, one common blocking term and positive series resistances $R_Y\ge20R_X$. No upper or lower rate cutoff is required.

Write $J(f)=-f\,\mathrm{Im}\,Z(if)$, using Hz. Effective series capacitance is proportional to $1/J(f)$. Define

$$
 d=\frac{J(10)}{J(0.001)},\qquad
 P=\frac{J(\infty)}{J(0^+)},\qquad
 p=\frac{J(\infty)}{J(0.001)}\le P .
$$

The low-frequency period is 1,000 seconds. These ratios describe the electrical response of a particular branch. They do not describe battery charge capacity or energy density.

| Additional restriction | Necessary for every admissible spectrum | Sufficient in one circuit | Exact lower proof |
|---|---:|---:|---|
| No restriction on $d$ | $P>7.2169745$ | $P<7.2169747$ | [C75](../../contact-identification/bounds.md) |
| True $d\le5$ | $P>1005.19$ | $P<1005.201$ | [71 angle boxes](five_absolute.json) |
| Measured $d\le4$, ±2% per reading | $P>1402.57$ | $P<1402.571$ | [64 boxes](meter_absolute.json) |
| True $d\le4$ | **$P>1519.469$** | **$P<1519.46944$** | [68 boxes](four_precise.json) |
| True $d\le4$, normalized at 0.001 Hz | $p>1519$ | $p<1519.441$ | [49 boxes](four_normalized.json) |

“Sufficient” means that some circuit below the stated ceiling fits all 32 optical intervals and meets the additional restriction. The digits are for auditing a mathematical gap. The 5% allowance is a sensitivity choice and the underlying experimental errors may be correlated or larger. The bracket on the infimum under $d\le4$ is narrower than 0.00044. No exact optimizer or uniqueness result is asserted.

The meter row uses independent bounded relative errors, so $\hat d\ge(0.98/1.02)d$. A measured upper bound of four therefore requires $d\le204/49$. The matching example can give $\hat d\le4$ when the errors go in opposite directions. Observe that $p>1519$ also gives $C_s(\infty)<C_s(0.001)/1519$ at true $d\le4$. It suffices to bound the fast limit relative to that one measured frequency.

**Update to [C108](../../../research/novelty/contact.md).** The earlier inequalities remain valid. The particular illustration with $P\le250$ and $d\le4$ is now proved infeasible, even if four is only the measured upper bound with the stated errors. Its subsequent conditional predictions are superseded. The wider $P\le1520$ example is feasible. The [earlier observation](../proof.md#5-why-a-fast-response-constraint-matters) that a hidden mode can defeat every finite band without a strength cap remains essential.

## Why the large jump is possible

A very fast process acts almost like an ordinary resistor in the optical band. Moving it faster hides the frequency dependence but requires greater total strength to retain its apparent resistance. Other processes must still fit the shape at lower frequencies. A circuit with rates near 0.23236 and 277.706 Hz and strengths near 1.03558 and 1517.43386 fits under $d\le4$. Its series resistance ratio is 20. [Exact rational inputs](examples.csv) are needed to repeat the close fit. A [3.6-fold example](../proof.md#5-why-a-fast-response-constraint-matters) instead gives $d=P=1$.

This is a rejection test. A calibrated observation of $d\le4$ and an independent capacitance ceiling of, say, 100 would exclude the joint twentyfold model. The measurement would leave the smaller ratio possible as far as these two upper bounds alone are concerned. It could also mean the particle changed its storage response on drying. It would be inaccurate to identify a resistance ratio or a microscopic mechanism just from these inequalities. The electrical and optical channels have to address the same particle. First test linearity, shared reactive impedance, constant real difference and optical gain consistency. See [practical limitations](../../../research/novelty/contact.md#can-one-actually-constrain-the-fast-response).

## Proof

### Remove the unknown optical gains

Use the [notation of the earlier proof](../proof.md#1-model-and-observables). At each frequency write $F_j(f)=ifZ_j(if)=J_f+iY_{jf}$, with both components positive and $D_{jf}=|F_j(f)|$. With $X$ for enhanced and $Y$ for weak contact, let the positive measure on $[0,\infty)$ be $\nu=\delta_0+\mu$. For the finite bounds here an infinite-mass spectrum already exceeds every ceiling. For the rest, let $\phi_f(t)=f^2/(t^2+f^2)$ and $\psi_f(t)=ft/(t^2+f^2)$. Then

$$
 J_f=\int\phi_f\,d\nu,\quad Y_{jf}=fR_j+\int\psi_f\,d\nu,\quad
 P=\int d\nu,\quad R_Y=20R_X+R_{\rm extra}.
$$

Here $R_X,R_{\rm extra}\ge0$. We allow the endpoint $R_X=0$ in the exclusion. For a normalized optical amplitude interval $[l_{jf},h_{jf}]$, a common gain within each arm requires $l_{jf} D_{jf}\le a_j\le h_{jf}D_{jf}$. Take the reference $f_0=0.02$ Hz. At three enhanced frequencies 0.08, 0.2 and 0.8 Hz and one weak frequency 0.01 Hz we therefore need

$$
 D_{jf}\ge q_{jf}D_{j f_0},\qquad q_{jf}=l_{j f_0}/h_{jf}.
$$

Only these four necessary comparisons enter the proof. The three feasible examples use all 32 original amplitude intervals.

### Bound a magnitude with a linear expression

For a nonzero vector $(x,y)$ in the first quadrant define $u=y/(\sqrt{x^2+y^2}+x)$. This is the tangent of half its angle. Its direction is $n(u)=((1-u^2),2u)/(1+u^2)$ and $0\le u\le1$. For each of the four numerators $F_j(f)$ choose an interval $[a,b]$ for this unknown direction parameter. The box is the product of all four intervals. Membership gives two necessary inequalities

$$
 (1-a^2)y-2ax\ge0,\qquad 2bx-(1-b^2)y\ge0.
$$

Across this interval a linear form bounds the magnitude from above,

$$
 U(x,y)=\frac{(1-ab)x+(a+b)y}{1+ab},\qquad
 \frac{U(x,y)}{\sqrt{x^2+y^2}}-1=\frac{2(u-a)(b-u)}{(1+ab)(1+u^2)}\ge0 .
$$

For any rational $c\in[0,1]$, projection onto $n(c)$ bounds the reference magnitude from below. Thus the following linear inequality on $\nu,R_X,R_{\rm extra}$ holds in every admissible circuit in the box,

$$
 U(J_f,Y_{jf})-q_{jf}\ n(c)\cdot(J_{f_0},Y_{j f_0})\ge0 .
$$

The gains and phases were never measured. The proof enumerates intervals containing all possible phases of these four complex responses.

### Eliminate the spectrum

Let $L=0.001$ and $H=10$. For a proposed ratio upper bound $D$ and capacitance ceiling $M$, the last two admissible linear forms are

$$
 \int(D\phi_L-\phi_H)\,d\nu\ge0,\qquad
 \int(M\chi-1)\,d\nu\ge0.
$$

Use $\chi=\mathbf 1_{\{0\}}$ for the absolute limit on $P$ or $\chi=\phi_L$ for the normalized limit on $p$. The blocking atom has mass exactly one. Each [tree](four_precise.json) starts with four copies of $[0,1]$. A list of three entries instructs the checker to bisect the given zero-based axis and visit both children. Each terminal dictionary gives positive multipliers for a subset of the required linear forms. Keys “ratio” and “mass” refer to the two expressions above. A leading integer specifies one of the four numerator vectors, in the order listed above. A suffix “lower” or “upper” selects one of its two angle inequalities. A rational suffix selects a reference projection $c$.

For each box we verify a weighted sum that must be nonnegative but has nonpositive coefficients on both series variables, a strictly negative coefficient at the blocking atom, and a strictly negative coefficient at every positive rate. This is a contradiction on the entire box. For the rate check multiply by the strictly positive product of $t^2+f^2$ over the seven distinct frequencies used. For the resulting polynomial $\sum_{i=0}^n a_i t^i$, substitute $t=z/(1-z)$ and multiply by $(1-z)^n$. On $0\le z\le1$ the Bernstein coefficients are $a_i/\binom ni$. Repeated midpoint subdivision by exact addition and bit shifts gives strictly negative coefficients on every terminal interval. The separate contribution at the atom is applied only at zero.

The [search](search.py) uses trial rates and an optimization solver to find multipliers. [Verification](envelope.py) uses only the rational numbers in the trees, the optical inputs, exact identities and complete coverage of the unit intervals. The [separate implementation](audit/) checks every terminal box using polynomial interpolation and Sturm sequences. The [first absolute certificate](four_absolute.json) established $P>1519.46$ before refinement. Across the five distinct proof files there are 312 terminal angle boxes, including the earlier version.

## Prior work and scope of the contribution

[Grabovsky](https://doi.org/10.1137/21M1392279) studied passive Stieltjes response reconstruction with optimality certificates and uncertainty from approximate measurements ([abstract](https://scispace.com/papers/reconstructing-stieltjes-functions-from-their-approximate-2rpihlk3?utm_source=chatgpt&utm_medium=tool)). [Dippell, Danner and Latz](https://doi.org/10.1039/D6CP00720A) studied capacitance bounds for impedance responses approximating constant phase elements ([abstract](https://scispace.com/papers/lower-bound-of-the-capacitance-of-constant-phase-elements-x9hwke6rj9ys?utm_source=chatgpt&utm_medium=tool)). [Lu, Deng and Zhang](https://doi.org/10.1007/s10898-017-0551-8) use angular divisions in global complex optimization ([abstract](https://scispace.com/papers/argument-division-based-branch-and-bound-algorithm-for-unit-snv2nsghzt?utm_source=chatgpt&utm_medium=tool)). These are targeted comparisons from the literature search. No exhaustive review or first-use claim is implied.

The result to review is a quantitative tradeoff between finite-band dispersion and hidden total storage derived from **amplitude intervals with free gains in two states**. The four direction variables let us check continuous spectra of any order without fitting a fixed number of modes. The proof could be useful elsewhere if repeated on independent, well-calibrated experiments. The present numbers are specific to one optical comparison. They give no support for treating 5% as a confidence level or a physical upper bound on unobserved response speeds.

## Reproduce

Run here with Python 3.11 or later and its standard library. The [source and license](../#source-and-replay) apply to the [normalized optical amplitudes](../../../projects/charging/results/contact_band_amplitudes.csv). The [independent checker](audit/) can also read Niu's workbook with xlrd.

~~~sh
python3 -B envelope.py
python3 -B test_envelope.py -v
python3 -B audit/sturm.py
python3 -B audit/checks.py -v
~~~

For optional new certificate searches, use NumPy and SciPy with one BLAS thread. Save to a new file. The optimizer may choose different multipliers or fail at a numerical boundary. A successful search runs the exact checker before writing its output.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B search.py /tmp/limit.json 4 1519.469
OPENBLAS_NUM_THREADS=1 python3 -B search.py /tmp/normalized.json 4 1519 --mode normalized
OPENBLAS_NUM_THREADS=1 python3 -B search.py /tmp/meter.json 204/49 1402.57
OPENBLAS_NUM_THREADS=1 python3 -B search.py /tmp/five.json 5 1005.19
~~~
