# C108 · What would a hidden twentyfold resistance change look like at 100 and 500 Hz?

**[Update after a stronger test](../../manuscripts/contact-band/dispersion/)** · The first illustration below, with $P\le250$ and $d\le4$, is now proved impossible. Even a measured upper bound of four and ±2% errors require $P>1402.57$. The bounds on the contribution above 40 Hz remain valid, as does the example at a ceiling of 1,520.

**Conditional prediction for an experiment.** [Niu et al.](https://doi.org/10.1038/s41467-022-30058-4) reported optical measurements including one Prussian blue particle before and after drying. Suppose its weak-state particle resistance was at least 20 times its enhanced-state resistance. Under the shared passive model with absolute optical errors up to 5% of each measured peak, **a modest change in the imaginary response through 10 Hz forces a large contribution from faster processes**. With a separate upper bound on their strength, we can predict a measurable rise in the magnitude of imaginary impedance from 10 to 100 Hz. No such electrical measurement or strength bound has been established for this particle.

[Independent verification](contact_check.py) · [Underlying study and notation](../../manuscripts/contact-band/) · [Proof under review](../../manuscripts/contact-band/proof.md) · [Earlier ambiguity](../../manuscripts/contact-identification/) · [Priority assessment](materials.md)

## What an experiment could reject

At frequency $f$ in Hz write $J(f)=-f\operatorname{Im} Z(if)$ and $d_f=J(f)/J(0.001)$. Put $d=d_{10}$. When the limiting series capacitances exist, let $P=C_s(0^+)/C_s(\infty)$ and $p=J(\infty)/J(0.001)\le P$. The inequalities below require a shared storage spectrum and constant optical gain within each condition. The gains can differ between conditions.

For illustration suppose **$d\le4$ and independently $P\le250$**. The second value is a stress budget, chosen just above the previous necessary threshold. Neither is a measured input. **The later proof rules out any twentyfold fit with both restrictions.** The table preserves the earlier calculation for comparison. No particle satisfying all of these assumptions could exhibit these responses. A less restrictive scenario with a feasible example follows.

| Quantity | Required at true $d\le4$ | Required measured value when measured $d\le4$ and each $J$ has ±2% relative error |
|---|---:|---:|
| $d_{100}$ | >117.625 | >93.56 |
| $d_{500}$ | >222.875 | >201.21 |
| $\lvert\operatorname{Im} Z(100)\rvert / \lvert\operatorname{Im} Z(10)\rvert$ | >2.9406 | >2.339 |
| $\lvert\operatorname{Im} Z(500)\rvert / \lvert\operatorname{Im} Z(10)\rvert$ | >1.1143 | >1.006 |

A flat or falling imaginary magnitude would reject the joint assumptions in that scenario. The 100 Hz test has the larger margin. An independent bound $P\le1000$ would still require $d_{500}>129.125$ for true $d\le4$. At **$P\le1520$ the bound becomes $d_{500}>64.125$** and the [two-mode example](#constructive-challenge) satisfies these premises. Even knowing just $C_s(\infty)\ge0.01C_s(500)$ gives $d_{500}>18.824$ for true $d\le4$, or a measured floor above 17.12 under the same error scenario. In each case the independent bound must already include its own uncertainty. Passing any of these checks is inconclusive.

## Four inequalities

Use the normalization in [the model](../../manuscripts/contact-band/proof.md#1-model-and-observables), so the blocking coefficient is 1 and $J(0^+)=1$. Let $L=0.001$, $H=10$, and let $\mu$ denote the additional positive relaxation measure, whose rate variable $t$ is in Hz. Define two quantities using only modes faster than **40 Hz** (time constants shorter than about 4 ms using $1/(2\pi t)$ for the time constant).

$$
 B_{40}=\int_{t>40}\frac{t-40}{t^2+100}\,d\mu(t),\qquad
 W_{40}=\int_{t>40} d\mu(t).
$$

1. **Weighted real contribution.** With no upper rate or total mass limit,

   $$d+2.5\,B_{40}/J(L)>7.15.$$

   The coefficient has units Hz. Since $B_{40}$ is bounded above by the real contribution of modes above 40 Hz at the 10 Hz probe, $d\le4$ requires more than **1.26 seconds** of this real contribution divided by $J(L)$. Compare the [C104](../../manuscripts/contact-band/) lower bound of 1.0833 seconds on the contribution from **all** rates. With no modes above 40 Hz the 7.15 floor on $d$ applies directly. This extends the earlier sufficient 10 Hz support range. No optimal rate threshold is claimed.

2. **Strength above 40 Hz.** For finite mass,

   $$d+0.0125\,W_{40}/J(L)>7.$$

   At $d\le4$ this requires $W_{40}/J(L)>240$ and therefore $P=1+\int d\mu>241$. [C107](../../manuscripts/contact-band/proof.md#6-trade-a-finite-strength-budget-against-dispersion) required $P>236$ without locating the strength. At measured $d\le4$ with ±2% per reading the true tail bound weakens to $W_{40}/J(L)>226.93$.

3. **Measured response at 100 Hz.** For finite mass,

   $$d+0.008(d_{100}-d)+0.009(p-1)>7.15.$$

4. **Measured response at 500 Hz.** For finite mass,

   $$d+0.012(d_{500}-d)+0.0015(p-1)>7.$$

The last two take the form $(1-\gamma)d+\gamma d_F+\lambda(p-1)>b$. For an observation error multiplier $r=0.98/1.02$, measured $d\le4$ gives true $d\le4/r$. With $p\le250$, a necessary measured floor for $d_F$ is $r[b-(1-\gamma)4/r-249\lambda]/\gamma$. This propagates the shared denominator conservatively. To obtain the imaginary ratios divide by 4 and multiply by $10/F$. For the 1% example use $p\le100d_{500}$, since $C_s(f)$ is proportional to $1/J(f)$. The inequalities say nothing directly about capacity delivered by a battery.

## Can one actually constrain the fast response?

**A finite sweep alone cannot do it uniformly.** [C105](../../manuscripts/contact-band/proof.md#5-why-a-fast-response-constraint-matters) can move strength above any chosen band while changing complex impedances arbitrarily little. The following are possible controls, with explicit failure conditions.

* **Check the circuit first.** Use calibrated, particle-specific complex electrical measurements in both states. Require $Z_Y-Z_X$ to be a real constant across frequency within errors. With contemporaneous optical readings, require a common gain in each arm by intersecting $[l_{jf} f|Z_j|,h_{jf} f|Z_j|]$ across readings after propagating metrology errors. Failure invalidates the shared interpretation before testing the ratio. The [supplement, §§6–7 and 11–12](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf) describes frequency-dependent drive amplitudes and optical voltage normalization. Repeat at multiple amplitudes to test linearity. An optically silent substrate can still contribute electrical current. De-embed fixtures, measure particle-free backgrounds and bracket drift during the 1,000 s low-frequency period. At a real-to-imaginary magnitude ratio of 40, a phase error of 0.03° alone can exceed a 2% imaginary-component allowance.
* **Strength or capacitance bound.** The required quantities are effective series capacitances of this same branch. A calibrated lower bound on the fast limit and upper bound on the slow limit give $P_{\max}$ directly. A bound referred to 500 Hz instead avoids estimating the slow limit. A plateau inside a finite band, an estimate of geometric area, or electrical response from a different particle cannot supply these bounds unaided.
* **Independent transient check.** For a small ideal current step, write $u=2\pi$ times elapsed seconds and normalize the step voltage by current and the common impedance scale. In this model the response is $R_j+u+\int(1-e^{-tu})/t\,d\mu(t)$. Its initial slope is $P$. Suppose independent physical characterization bounds the first spectral moment $\int t\,d\mu\le M_1$. Then the measured secant slope $S$ between positive times $u_0,u_1$ gives $P\le S+M_1(u_0+u_1)/2$ before adding error. Integrate $e^{-tu}\ge1-tu$ to see this. A finite-time slope by itself supplies only a **lower** bound. A bound on first moment could follow from separately certified capacitance and time-constant ranges of every fast branch. If detector rise time, residual modes or bandwidth are unbounded, withhold this inference.
* **Stronger tail check from the same calibration.** The slope drop from zero to $u$ is $\int(1-e^{-tu})\,d\mu\ge(1-e^{-40u})W_{40}$. A secant wholly after $u$ works in place of the later slope. Thus a calibrated upper bound on the initial slope minus a lower bound on a later secant, divided by $1-e^{-40u}$, bounds $W_{40}$. At $u=0.075$ (11.94 ms), true $d\le4$ would require a slope drop exceeding $228.05 J(L)$. Missing the initial part of the transient without an external bound defeats this test.
* **Alternative for the real term.** If an independent lower bound on the limiting series resistance is available, subtract it from the 10 Hz real impedance to bound $B_{40}$ above. Purely ohmic components measured separately are useful only if proven in series and retained across the same experiment. First compare that bound with the simpler necessary $R_X\le(\operatorname{Re}Z_Y-\operatorname{Re}Z_X)/19$. This can already exclude the ratio. No such separation was available here.

## Constructive challenge

A search over two positive modes found a feasible twentyfold explanation with **$d=3.9999132$**. Use $R_X=2.78136828$, $R_Y=20R_X$, gains 0.987047230 and 1.25710248, and mode pairs (Hz, mass) of (0.232360274, 1.03556391) and (277.722930, 1517.55835). I minimized the log of total mode mass numerically subject to optical intervals and $J(10)<4$, then verified these rounded parameters by rational substitution into all 32 intervals. The largest absolute error is under 0.04999901 of peak. This gives $P=1519.59391391$, $d_{100}=176.204$ and $d_{500}=1161.765$ approximately. Neither this circuit nor the much faster [C105 example](../../projects/charging/results/contact_band_examples.csv) is evidence that the corresponding modes exist. The [later proof](../../manuscripts/contact-band/dispersion/) closes the total-strength gap to under 0.00044. The earlier tail inequalities constrain which rates contribute.

## Proof of C108 and independent check of C75, C103–105 and C107

**Referee assessment.** I found no failed algebraic step or sign in these claims under the stated model. The optical reduction requires only four frequencies to exclude a family. Checking feasibility requires all sixteen pairs. The extension of the integral proof to infinite total mass works for C103–104 and the first C108 inequality because the relevant factors decay at least as $1/t$. Terms approaching a nonzero constant require finite mass. The earlier [finite-band ambiguity](../../manuscripts/contact-identification/bounds.md#allowing-complex-disagreement) already has the mechanism behind C105.

Use the [published-amplitude contrasts and kernel definitions](../../manuscripts/contact-band/proof.md#2-eliminate-gains-and-series-resistance). The common gain must lie above each lower amplitude times its denominator and below every upper amplitude times its denominator. Thus the three squared contrasts have nonnegative sum $S$ with the given positive weights. The coefficient of $R_X^2$ is positive, so at least one endpoint $z=R_X/R_Y$ of $[0,1/20]$ gives $S\ge0$. Neither endpoint needs to fit individual observations. At each endpoint, project the imaginary vectors off the series-resistance direction $v$ with the signed diagonal form $\langle a,b\rangle=\sum_i d_i a_i b_i$. Since $\langle v,v\rangle<0$, this maximizes over the remaining real resistance parameter. The resulting quadratic integral has kernel $M$.

For C108 use $b=1+m$ and define

$$
 \sigma(t)=\frac{\phi_H(t)-b\phi_L(t)+h(t)}{m},\quad
 g(t)=-C(t)-\tfrac12 C_0\sigma(t)
       -0.002\frac{H+3\lambda t/(2m)}{t+H}.
$$

| Test | $b$ | $\lambda$ | $h(t)$ |
|---|---:|---:|---|
| Weighted real | 7.15 | 0 | $2.5(t-40)_+/(t^2+100)$ |
| Strength above 40 | 7 | .0125 | $\lambda\mathbf 1_{t>40}$ |
| 100 Hz | 7.15 | .009 | $.008(\phi_{100}-\phi_H)+\lambda(1-\phi_L)$ |
| 500 Hz | 7 | .0015 | $.012(\phi_{500}-\phi_H)+\lambda(1-\phi_L)$ |

As in the earlier proof, any violation gives $\int\sigma\,d\nu\le0$ for $\nu=\delta_0+\mu$. Exact verification gives $g>0$ and $N(t,u)=M(t,u)-\sigma(t)g(u)-g(t)\sigma(u)<0$ on the whole domain. Hence $\iint M\,d\nu d\nu<0$, contradicting $S\ge0$. For both split tests verify low–low, high–low and high–high rectangles and use symmetry for the fourth. At 40 Hz both one-sided versions pass. An atom at the split takes the low-side value.

**Different verification method.** The [standalone script](contact_check.py) merges repeated coefficients and checks the projection exactly. It reads the [normalized fractions](../../projects/charging/results/contact_band_amplitudes.csv). Its optional source replay checks the original [Niu workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls), Supplementary Figure19 C2:D17 and F2:G17, hash and normalization. Niu et al. supplied the data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I reused the contrast and proof parameters. No program from the original calculation is imported.

Write $t=s/r$ with $s=x$, $r=10(1-x)+x/T$ on $0\le x\le1$, using $1/T=0$ for no upper limit. On the upper tail use $s=40$, $r=1-x$. For the distinct relevant frequencies $f$, use the positive polynomial denominator $(t+H)\prod_f(t^2+f^2)$ on each axis. After clearing it the maximum degree per axis is twice the number of frequencies plus one if $\lambda>0$, or just twice the count for the decaying cases. Homogenize to that degree in $(s,r)$, including limits at infinity. For C75 instead use the four optical poles with no linear factor, pad the probability at infinity as in [the original argument](../../manuscripts/contact-identification/bounds.md#certificate-from-the-amplitudes), and check the degree-eight projected kernel with the blocking term included.

At degree $n$, evaluate the cleared expressions exactly on the tensor product of $n+1$ equally spaced nodes per axis. Invert the Bernstein evaluation matrices with rational elimination to recover every coefficient. Since these polynomials have known degree bounds, interpolation is exact. Subdivide with de Casteljau at one half until all coefficients in a rectangle have strict common sign. This determines a **continuous** sign because Bernstein basis functions are nonnegative and sum to one. A negative control with positive nodal values but an interior sign change must fail.

| Check | Negative-kernel rectangles at $z=0$ | At $z=1/20$ |
|---|---:|---:|
| C75, 5% tolerance | 10 | 43 |
| C103, floor 7.15 | 307 | 560 |
| C104, floor 7.25 | 310 | 558 |
| C107, floor 7.265 | 269 | 1,012 |
| C107, floor 6.35 | 294 | 571 |
| C108, weighted real | 307 + 4 + 1 | 563 + 196 + 1 |
| C108, strength above 40 | 239 + 4 + 1 | 466 + 192 + 8 |
| C108, 100 Hz | 287 | 505 |
| C108, 500 Hz | 576 | 1,198 |

Use Python 3.11+ from the repository root. The second command additionally needs xlrd and the source workbook.

~~~sh
python3 -B research/novelty/contact_check.py
python3 -B research/novelty/contact_check.py --niu /path/to/niu.xls
~~~

The thresholds, split and multipliers were selected after seeing the data and numerical trials. This verifies specific inequalities. It leaves optimality, priority and performance on independent particles open. Established [Stieltjes interpolation and circuit theory](https://arxiv.org/pdf/2101.02775) and [rational derivative inequalities](../../manuscripts/contact-identification/bounds.md#relation-to-a-classical-derivative-inequality) limit broad novelty claims. No claim here assigns the particle resistance uniquely to contact.
