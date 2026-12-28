# When the same optical signal permits two different resistances

**C73-76 · 28 December 2026 · Methods study and single-particle case**

[Plan](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-identification/PLAN.md) · [Mathematical proofs](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-identification/bounds.md) · [Source audit](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-provenance/README.md) · [Finite diffusion](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-diffusion/README.md) · [Earlier prediction](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/optical-controls/phase.md)

## Finding

Can timing tell whether a particle's resistance fell fivefold or twentyfold? Two passive circuits give **exactly the same complex response at 0.2 and 0.4 Hz** in both conditions. Each also fits all 32 published amplitudes within 5% of the corresponding observed peak. The two circuits use only two additional relaxation times each. The earlier predicted phase gap depends on the assumed loss mechanism.

There is still a constraint on the particle. Under a common finite distribution of passive relaxations, every twentyfold or larger interpretation requires the effective series capacitance in the slow limit to exceed **7.2169745 times** its fast limit. A circuit with one relaxation comes within 0.0000002 of this lower bound. Independent electrical measurements could test this prediction.

These are results about what the measurements can distinguish. No paired phases were reported for the comparison, and no particular circuit has been established for the particle.

## Experiment and model

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* **13**, 2316 (2022). See [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf) §§11-12 and [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls), Supplementary Figure19, C2:D17 and F2:G17. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transform reported amplitudes into circuit examples and inequalities.

Use all 16 frequencies from 0.01 to 10 Hz for a Prussian blue particle in the potassium study. Let $X$ indicate enhanced contact after vacuum drying and $Y$ weak contact before drying. Divide each arm by its observed maximum and allow absolute error $e$ on each normalized entry. Clip lower bounds at zero. The main allowance $e=0.05$ and three stresses are sensitivity choices. There is no measured noise distribution here. The [source audit](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-provenance/README.md) distinguishes the fitted time ratio near 3.6 from the authors' reported resistance ratio near 20.

Set $s=if$ with $f$ in Hz. Absorb $2\pi$ into the scale and normalize the coefficient of the blocking capacitor to one. Write

$$
Z_j(s)=R_j+\frac{1}{s}+\int_{(0,\infty)}\frac{d\mu(t)}{s+t},
\qquad H_j(s)=\frac{g_j}{sZ_j(s)},\qquad r=\frac{R_Y}{R_X}.
$$

Assume linear response, $R_Y\ge R_X>0$, constant positive optical gains $g_j$, and a common finite nonnegative measure $\mu$. Light tracks integrated current. A mass $w$ at rate $t$ represents a parallel resistor and capacitor in series with the other elements, with time constant $1/(2\pi t)$. The common term has no constant series resistor. The residual resistance $R_j$ is the high-frequency limit and may include charge transfer. The scale does not give ohms without calibration.

Define $W=\int d\mu$ and $J(f)=-f\,\mathrm{Im}\,Z_j(if)$. The effective series capacitance $C_s$ is proportional to $1/J$. Then

$$
J(f)=1+\int\frac{f^2}{t^2+f^2}\,d\mu(t),\qquad
\frac{C_s(0^+)}{C_s(\infty)}=1+W.
$$

The limits follow by dominated convergence. $W$ measures dispersion of inverse capacitance. It does not measure energy delivered by a battery. The two arms share storage within each explanation. The competing explanations may have different storage spectra.

\newpage

## C73 · Exact agreement at the proposed frequencies

Choose the same gains and the same resistance difference $R_Y-R_X$ in competing explanations. Lower both resistances by $\Delta$ to reach ratio 20 from the smaller ratio. Use the [alternating residues](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-identification/bounds.md) to offset that change with positive relaxations at specified frequencies. Rational arithmetic checks equality of both complex denominators and every amplitude interval.

| Frequencies matched exactly | Ratios | Modes per circuit | Largest error, % of peak | $W$ at smaller / larger ratio |
|---|---:|---:|---:|---:|
| 0.4 Hz | 5 vs 20 | 1 | 4.951 or less | 3.09 / 11.94 |
| 0.2 and 0.4 Hz | 5 vs 20 | 2 | 4.951 or less | 4.38 / 22.19 |
| All 16 | 3.6 vs 20 | 16 | 4.293 or less | 4.53 / 1,296,548 |

[Examples](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_matching_fits.csv) · [Predicted lags](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_matching_phase.csv)

In the two-frequency example the smaller-ratio circuit has $R_X=7.21410$, $R_Y=36.07050$. The larger-ratio values are $28.85640/19$ and 20 times that. Both use gains 1.044390 and 1.050494. The four rates in ascending order are 0.093188, 0.245529, 0.591043 and 2.19771 Hz. The odd positions belong to the smaller ratio. Both circuits predict the same weak minus enhanced lag, **19.74° at 0.2 Hz and 18.97° at 0.4 Hz**. Even reading the individual phases perfectly at these two frequencies would leave this pair tied.

\includegraphics[width=\linewidth]{lag.pdf}

**Figure 1.** Weak minus enhanced phase lag for the two-frequency example. Dots mark the exact matches. Curves are predictions computed from the circuit parameters.

The last example needs an extreme 100 kHz mode. It proves a possibility in the model class. It provides no evidence that such a mode is present. Convex interpolation of the two impedance models in that row preserves all complex samples and realizes every intermediate ratio. Other phase data could rule out both examples.

\newpage

## C74 · What does it cost to hide a resistance change?

At distinct frequencies $f_i$, with common gains across explanations and identical blocking coefficients, exact agreement requires

$$
W_{\rm high}\ \ge\ \Delta\left(\sum_i\sqrt{2(a+\sqrt{a^2+f_i^2})}\right)^2
$$

if all rates are at least $a\ge0$. The coefficient is sharp for interpolation alone. When $a=0$, strictly positive rates approach the infimum. With that endpoint the costs per unit shift are **0.8** at 0.4 Hz, **2.3314** for the pair and **550.1081** for all 16. For the last row's particular shift the required strength is at least 7,122.45 before imposing any amplitude data. This bound depends on the absolute shift, which a ratio alone does not determine.

[Rate dependence](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_matching_limits.csv) · [Noise checks](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_matching_noise.csv). Exact matching is sensitive to noise. Suppose the complex impedance difference is at most 1% of the resistance shift at every frequency. Applying a bound to eight well-separated readings still forces $W_{\rm high}/\Delta\ge114.706939$. Using all 16 at once in the same inequality gives only zero. This is a weakness of that particular inequality. Keeping extra data never enlarges the feasible set. The 1% here refers to impedance disagreement between models, distinct from the 5% optical allowance.

## C75 · What do the amplitudes alone require?

Allow every positive finite spectrum and free gains. Minimize $W$ subject to $r\ge20$ and the measured amplitude intervals. The first column of bounds excludes **every** spectrum up to that value. The next gives one feasible spectrum at $r=20$.

| Peak allowance | Excluded through $W$ | Feasible $W$ | Modes in example |
|---|---:|---:|---:|
| 3% | 9.4 | 14.73342381 | 2 |
| 5% | 6.2169745 | 6.216974677665 | 1 |
| 7.5% | 3.7719943 | 3.771994411352 | 1 |
| 10% | 1.7807820 | 1.780782135951 | 1 |

[Bounds](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_storage_cost.csv) · [Proof parameters](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_storage_proof.csv) · [Example phases](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_storage_lags.csv)

At 5% the example has $R_X=2.783720254132$, rate 0.628830119021 Hz and gains 0.985767625355 and 1.256906363871. The 0.4 Hz lag difference is 29.04°. The proof uses only four frequencies for the exclusion and all 16 for feasibility. The extra digits quantify the mathematical bracket on the exported decimals. They do not represent experimental precision. The wider 3% interval remains unresolved.

\newpage

## C76 · A way to challenge the twentyfold interpretation

Obtain independent bounds $0<a\le t\le b$ on the relevant rates and measure reactive impedance on that particle. At $f_L\le a/k$ and $f_H\ge kb$ with $k>1$, each kernel in $J$ is at most $1/(1+k^2)$ at the low end and at least $k^2/(1+k^2)$ at the high end. Under relative error at most $\eta$ in each reading,

$$
\frac{\widehat J(f_H)}{\widehat J(f_L)}
\ge\frac{1-\eta}{1+\eta}
\frac{1+W k^2/(1+k^2)}{1+W/(1+k^2)}.
$$

The right side increases with $W$. With $k=5$, $\eta=0.02$ and the 5% optical allowance, **a measured ratio below 5.41049 would exclude every $r\ge20$** under these assumptions. For $k=10$ the threshold is 6.47617. Multiply each negative imaginary impedance by its own frequency before taking the ratio. A larger result alone cannot confirm a resistance ratio.

\includegraphics[width=\linewidth]{window.pdf}

**Figure 2.** Lower bounds on the measured high-to-low ratio of $J$, with the 5% amplitude allowance and independently bounded rates. Lines connect selected settings.

[Measurement scenarios](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_storage_window.csv). Check phase calibration, blocking behavior, background and whether both conditions have the same $J$. A common multiplicative instrument scale cancels. A whole cell can include unrelated impedances. This test needs a particle-specific measurement or a validated separation. Without independent rate limits a very fast mode can mimic a resistor over a finite band. The [homogeneous diffusion models](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-diffusion/README.md) have infinite total spectral strength and require their own analysis. If drying changes capacity, optical dynamics or diffusion, revisit all shared-response assumptions.

### Interpreting the measurement

A value below the threshold would leave several possibilities. The change could be smaller than twentyfold. The common-storage assumption could fail. The assumed amplitude error, electrical error or rate limits could also be too tight. A useful control is a repeat on an unchanged particle with the same phase reference.

## Reproduce

See the [proof and verification instructions](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-identification/bounds.md) and [prior-work assessment](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/research/prior-work.md). The sharp constant may have precedents in rational approximation with prescribed poles. The main applied result pairs exact agreement with a separately checkable lower bound on dispersion. These are retrospective model tests. The proposed electrical comparison has not been performed.


\clearpage

# Proofs for the contact comparison

**C73-76 · 28 December 2026** · [Study and definitions](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-identification/README.md) · [Interpolation code](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/scripts/contact_matching.py) · [Dispersion certificate](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/scripts/contact_storage.py)

## Exact matching with finite positive spectra

Consider a smaller-ratio model with $R_X=x,R_Y=y$. To change the ratio to 20 while preserving the difference, use $R_X'=(y-x)/19$, $R_Y'=20R_X'$ and $\Delta=x-R_X'>0$. Let $\nu=\mu_{\rm high}-\mu_{\rm low}$. With the same gains in both explanations, the two complex responses agree at distinct positive frequencies $f_1,\ldots,f_n$ exactly when

$$
\int \frac{d\nu(t)}{t+if_i}=\Delta,\qquad i=1,\ldots,n.
$$

Put $Q(t)=\prod_i(t^2+f_i^2)$. Choose any $2n$ distinct positive rates in increasing order and define

$$
v_j=\frac{\Delta Q(t_j)}{\prod_{k\ne j}(t_j-t_k)},\qquad
\sum_j\frac{v_j}{s+t_j}
=\Delta\left(1-\frac{Q(s)}{\prod_j(s+t_j)}\right).
$$

Both sides have the same residues and vanish at infinity. The identity gives the required values at $s=if_i$ and $\sum_j v_j=\Delta\sum_jt_j$ by expansion at infinity. The signs alternate from negative to positive. Assign $-v_j$ at odd positions to the smaller-ratio spectrum and $v_j$ at even positions to the larger-ratio one. This needs no negative physical element.

If the union of both discrete supports had $m<2n$ rates, clearing the denominators in the difference from $\Delta$ would give a degree-$m$ polynomial with leading coefficient $-\Delta$ and $2n$ distinct zeros at $\pm if_i$. Thus $2n$ is minimal in the union under fixed gains and blocking scale. The count pertains to this form of exact matching.

## Sharp spectral cost with a lower rate limit

Suppose the support is in $[a,\infty)$, $a\ge0$. Using the conjugate sample equations, partial fractions of $P/Q$ give, for every real polynomial of degree at most $2n-1$,

$$
\int \frac{P(t)}{Q(t)}\,d\nu(t)=\Delta\,[t^{2n-1}]P(t).
$$

The sum of the residues is the coefficient of $1/t$ in the expansion at infinity. The square brackets extract a coefficient. Choose $t=a+z^2$ and set

$$
b_i=\sqrt{a^2+f_i^2},\qquad c_i=\sqrt{2(a+b_i)},\qquad
B(z)=\prod_i(z^2-b_i+i c_i z).
$$

For real $z$, $|B(z)|^2=Q(t)$ by direct multiplication. The imaginary part is an odd polynomial with leading coefficient $\sum c_i$. Its square defines $P(t)$ of degree $2n-1$, with leading coefficient $(\sum c_i)^2$. Since $0\le P/Q\le1$,

$$
W_{\rm high}\ge\int(P/Q)\,d\nu=\Delta\left(\sum_i c_i\right)^2.
$$

\newpage

**Sharpness.** Follow the continuous argument of $B$ for $z\ge0$. Each factor's argument decreases from $\pi$ to zero, with derivative

$$
\frac{-c_i(z^2+b_i)}{(z^2-b_i)^2+c_i^2 z^2}<0.
$$

Take the $2n$ nodes where the total argument equals $n\pi,n\pi-\pi/2,\ldots,\pi/2$. Their $t$ values start at $a$ and increase. The values of $P/Q$ alternate between 0 and 1. The residue construction above then gives equality. When $a=0$ a zero-rate mass would change the blocking coefficient. For an open lower endpoint move the first rate slightly to the right. The weights converge by continuity. Equality would force all masses to the remaining at most $2n-1$ nodes. A monic polynomial of degree $2n-1$ vanishing on them contradicts the coefficient identity. Hence the bound is a strict infimum in the open case.

Even imposing equal total masses leaves this infimum unchanged if arbitrarily fast modes are allowed. Append $L>t_{2n}$, put $T=\sum t_j$, and replace $v_j$ by $v_j(1+T/(L-t_j))$. Use $v_L=-\Delta TQ(L)/\prod_j(L-t_j)$. The new transform is the old one plus

$$
\frac{T}{s+L}\left(\sum_j\frac{v_j}{s+t_j}-\Delta\right).
$$

It has the same samples and zero $1/s$ coefficient. Positive mass converges to the old value as $L$ grows. This extension concerns interpolation alone. It need not preserve a fit whose amplitude errors sit on the boundary.

## Allowing complex disagreement

Take $a=0$. Let the absolute impedance mismatch be at most $\rho\Delta$ at each complex sample. For the polynomial above the coefficient identity acquires an error at most $2\rho\Delta\sum_i |P(-if_i)/Q'(-if_i)|$. For any nonempty subset $I$ rebuild the polynomials on that subset and obtain

$$
\frac{W_{\rm high}}{\Delta}\ge 2\left[
\left(\sum_{i\in I}\sqrt{f_i}\right)^2
-\rho\sum_{i\in I} f_i
\prod_{j\in I,\ j\ne i}
\frac{\sqrt{f_i}+\sqrt{f_j}}{|\sqrt{f_i}-\sqrt{f_j}|}\right].
$$

To see the residue magnitude, write $P=-(B-\bar B)^2/4$ where the bar conjugates coefficients only. At $z=(1-i)\sqrt{f_i/2}$, $B=0$ and the squared modulus of factor $j$ of $\bar B$ is $(\sqrt{f_j}+\sqrt{f_i})^2(f_j+f_i)$. Divide by $4|Q'(-if_i)|$ and cancel. Closely spaced frequencies amplify the error term. The code takes subsets suggested by a numerical search, encloses square roots to $10^{-32}$ by integer arithmetic and rounds lower bounds down. It makes no optimality claim at nonzero tolerance.

**Finite bandwidth.** Conversely, if $F$ is the highest frequency, add just one mode at $t=F/\rho$ of weight $t\Delta$ to the higher-ratio explanation. After decreasing both resistances by $\Delta$, the absolute impedance difference is $\Delta f/\sqrt{t^2+f^2}\le\rho\Delta$ throughout $(0,F]$. Taking $x=15,y=54$ with no initial modes, gains 1.012 and 1.135 and $F=10$ Hz gives the [verified examples](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_matching_noise.csv). This explains the need for rate limits in C76. Measurements approaching infinite frequency can identify the resistance directly for a fixed finite spectrum, even though no fixed finite bandwidth suffices uniformly over all such spectra.

\newpage

## Certificate from the amplitudes

Let $D_{ji}=|if_i Z_j(if_i)|$. Membership in the normalized amplitude intervals $[l_{ji},h_{ji}]$ requires $l_{ji}D_{ji}\le g_j\le h_{ji}D_{ji}$. Use the 0.02 Hz reference $p$, the 0.01 Hz reading $q$, and selected higher readings $i$. Necessary contrasts are

$$
D_{Xi}^2-(l_{Xp}/h_{Xi})^2D_{Xp}^2\ge0,\qquad
(h_{Yq}/l_{Yp})^2D_{Yq}^2-D_{Yp}^2\ge0.
$$

Use a positive linear combination $S=\sum_i d_i D_i^2$ over arm-frequency pairs. At 5% use enhanced frequencies 0.8 and 1.99566085069691 Hz with weights 0.07367971050745 and 0.02378362836856 and weak weight 2.291319689643. The [certificate table](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_storage_proof.csv) gives the other choices, with zero-based indices. Searches over finite spectra and active constraints suggested the choices. The proof uses only the tabulated numbers.

For fixed $R_Y=R$, the quadratic in $R_X$ is convex because $\sum_X d_i f_i^2>0$. Its maximum over $[0,R/20]$ occurs at an endpoint. For each endpoint set $v_i=f_i$ on the weak arm and $v_i=0$ or $f_i/20$ on the enhanced arm. Assume $W\le M$ for the proposed excluded value $M$. Make $\mu/M$ a probability by assigning unused mass to infinity. Define

$$
U_i(t)=1+M\frac{if_i}{t+if_i},\qquad U_i(\infty)=1.
$$

Then $D_i=|E U_i+i v_i R|$. For independent draws $t,u$ of that probability, set

$$
A=\sum_i d_i v_i^2,\quad b(t)=\sum_i d_i v_i\,\mathrm{Im}\,U_i(t),\quad
c(t,u)=\sum_i d_i\,\mathrm{Re}\big(U_i(t)\overline{U_i(u)}\big).
$$

The script checks $A<0$. Maximizing over all real $R$ gives

$$
S=A R^2+2R\,E b(t)+E c(t,u)
\ \le\ E\left[c(t,u)-b(t)b(u)/A\right].
$$

Clear the positive denominator $\prod_f(t^2+f^2)(u^2+f^2)$ over distinct frequencies and scale to integers. To prove negativity, recursively apply $t=z/(2+z)$ and $t=1+2z$ on the two halves, clearing $(2+z)^d$ for degree $d$ on the first. Do the same in $u$. These substitutions cover both nonnegative axes including limiting directions. Every terminal rectangle has exclusively negative coefficients. At 5% there are 16 leaves for $R_X=0$ and 76 for $R_X=R/20$. This contradicts $S\ge0$ for any admissible distribution, including continuous ones. Strict negativity extends uniformly by compactness. For the opposite direction, square the original amplitude inequalities at the stated positive gains and spectra and check them as fractions.

## Verification

Use the [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls) and Python 3.11 with xlrd 2.0.1. The shared reader checks its SHA-256. The scripts use rational values from the shortest decimal representations of decoded numbers. Angles and displayed errors are rounded.

~~~sh
export NIU_WORKBOOK=/tmp/niu.xls
python3 projects/charging/scripts/contact_matching.py "$NIU_WORKBOOK"
python3 projects/charging/scripts/contact_storage.py "$NIU_WORKBOOK"
python3 projects/charging/tests/test_contact_matching.py
python3 projects/charging/tests/test_contact_storage.py
~~~

The scripts check eight tables. Add the write flag to regenerate them. The [interpolation tests](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/tests/test_contact_matching.py) and [certificate tests](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/tests/test_contact_storage.py) also run without the workbook, skipping the raw replay.


\clearpage

# Can finite diffusion conceal a twentyfold change in particle resistance?

**C77-78 · 28 December 2026 · Exploratory single-particle reanalysis**

[Plan](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-diffusion/PLAN.md) · [Code](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/scripts/contact_diffusion.py) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/tests/test_contact_diffusion.py)

**The answer depends on the geometry and amplitude uncertainty.** Under common finite diffusion before and after drying, a twentyfold resistance ratio needs just over **5.138% of peak** amplitude error in a slab and **7.177%** in a sphere. The two thresholds are each bracketed to 0.001 percentage point. At 7.5%, the slab even allows arbitrarily high ratios while the sphere excludes all ratios from 23 upward. These results test models of one particle. The experiment provides no calibrated error budget for choosing between the scenarios.

## Measurement and comparison

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* **13**, 2316 (2022). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9051208/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf) §§11-12 and [source data](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls). The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This study transforms the published amplitudes into new model comparisons and bounds. Only aggregates and model parameters appear here.

Supplementary Figure19, C2:D17 and F2:G17, gives 16 paired frequencies from 0.01 to 10 Hz for the same Prussian blue particle in the potassium study. Use all exported frequencies, including 1.99566085069691 Hz. Enhanced contact $X$ follows vacuum drying, weak contact $Y$ precedes it. The authors report about a twentyfold drop in the particle resistor, which can combine contact and charge transfer. The figure labels amplitudes normalized despite intensity-unit headers. Divide each condition by its own observed peak and allow separate positive gains. The score is the largest absolute residual across both normalized arms. Each row can move separately. These are internal fits to a selected comparison.

[C69-70](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/optical-controls/README.md) found that an arbitrary common real capacitance at each frequency admitted any sufficiently large ratio at 5% error. [C71-72](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/optical-controls/phase.md) found a maximum of 4.851 under constant capacitance. We impose the amplitude **and** dissipation implied by a common diffusion equation. A real, frequency-dependent capacitance alone omits the dissipative part, so that comparison has different constraints.

## C77 · Two blocking diffusion models

Assume linear response, constant diffusivity $D$, uniform surface flux, no leakage at the back of a slab or the center of a sphere, and optical modulation proportional to integrated current. Let $T=L^2/D$ with slab thickness or sphere radius $L$, chemical capacitance $C$, $\omega=2\pi f$, $u=i\omega T$ and $z=\sqrt u$ with positive real part. The diffusion impedance is $Z=B(u)/(i\omega C)$. With $C$ absorbed into the gains the charge transfer functions become

$$
H_j=\frac{g_j}{B(u)+i\omega\tau_j},\qquad
\tau_j=R_jC,\qquad r=\tau_Y/\tau_X .
$$

Here $T$ and both $\tau_j$ are in seconds. Use a common $T,C$ and geometry. The ratio equals the resistance ratio only under that assumption. A change in $C$ invalidates that equality, and changing the diffusion kernel violates the shared-response assumption. With dimensionless distance $\xi$ from the blocking plane or center, the diffusion solutions are proportional to $\cosh(z\xi)$ and $\sinh(z\xi)/(z\xi)$ respectively. Dividing surface concentration by volume average gives

$$
B_1=z\coth z,\qquad B_3=\frac{u}{3(z\coth z-1)}.
$$

Both approach 1 at zero frequency. These are classical finite diffusion solutions. See J. Crank, *The Mathematics of Diffusion*, 2nd ed. (1975), chapters 4 and 6, and Song & Bazant (2013), *Effects of Nanoparticle Geometry and Size Distribution on Diffusion Impedance of Battery Electrodes*. Neither geometry establishes the actual access routes of a cuboid crystal.

\newpage

[Search results](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_diffusion_fits.csv), in percent of peak. The entries are achievable numerical fits. Optimization over $T$ is exploratory.

| Weak / enhanced ratio | Constant capacitance | Slab | Sphere |
|---|---:|---:|---:|
| 1 | 14.848 | 14.051 | 14.051 |
| 3 | 3.538 | 3.539 | 3.538 |
| 5 | 5.247 | 2.687 | 2.714 |
| 10 | 10.455 | 3.513 | 4.731 |
| 20 | 15.158 | 5.1383 | 7.1775 |
| 100 | 20.236 | 6.783 | 10.044 |
| Free | 2.686 | 2.680 | 2.680 |

\includegraphics[width=\linewidth]{diffusion.pdf}

**Figure 3.** Worst amplitude deviation as a percentage of each observed peak. Lines connect numerical fits at selected ratios. The dotted line marks the 5% allowance.

For amplitudes $a_i$ and denominator magnitudes $d_i$ within an arm, a gain exists at allowance $e$ iff all $(a_i-e)d_i\le(a_j+e)d_j$. Thus the exact cost is $\max_{i,j}(a_i d_i-a_jd_j)/(d_i+d_j)$. Search the resistance time using a crossing of opposing ordered-pair costs, then refine the best of 181 log-spaced diffusion times from $10^{-4}$ to $10^4$ s. For a free ratio search the arms separately at common $T$ and check the ordering. The proofs below do not rely on the search locating a minimum. For example the slab fit at 20 has $T=6.574$ s, $\tau_X=0.415$ s and $\tau_Y=8.303$ s. Only their combinations enter the response, so the fit supplies neither an absolute resistance nor a diffusion coefficient.

## C78 · What is forced and what is attainable?

[Exact exclusion checks](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_diffusion_certificates.csv) · [Finite parameter examples](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_diffusion_witnesses.csv)

| Condition | Slab | Sphere |
|---|---:|---:|
| Necessary at 5% | $2.50<r<18.7$ | $2.50<r<10.8$ |
| Verified examples at 5% | 2.52, 5, 18.5 | 2.52, 5, 10.6 |
| Excluded for every $r\ge20$ through | 5.138% | 7.177% |
| Verified at $r=20$ by | 5.139% | 7.178% |
| At 7.5% | Every $r\ge1000$ passes | Every $r\ge23$ fails |

The examples do not assert connected feasible sets. For the slab's unbounded family, hold $\tau_Y,T$ and the gains fixed. Reducing $\tau_X$ from $\tau_Y/1000$ toward zero increases every enhanced amplitude monotonically because $\Im B\ge0$. Both endpoints pass even at 7.3%. Every finite ratio along that path uses strictly positive resistances.

\newpage

**Phase consequence.** At 7.5% both geometries admit ratios 5 and 20. For either geometry, on the previously studied 0.4 Hz point, the predicted weak minus enhanced lag $\Delta$ satisfies

* $1\le r\le5$ implies $\tan\Delta<0.375$, hence $\Delta<20.557^\circ$.
* $r\ge20$ implies $\tan\Delta>0.45$, hence $\Delta>24.227^\circ$.

The gap exceeds 3.67°. The 20-fold examples predict about 29.24° and 31.04° for slab and sphere. Common clock and phase shifts cancel in the difference. The source supplies no paired S19 phase, and a change in delay between acquisitions could overwhelm the gap. These are predictions under diffusion, separate from the real-capacitance predictions of C72.

[Frequency sensitivity](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_diffusion_sensitivity.csv). Recompute peaks after trimming. Keeping frequencies through 1 Hz still excludes $r\ge20$ at 5% for both models. Through 0.5 Hz the slab reaches 3.67% at 20 while the sphere still excludes it. Deleting one frequency pair at a time, the slab search finds 5% fits at 20 in two of 16 cases, removing 0.01 or 0.8 Hz. None is found for the sphere. Only the indicated exclusions have continuous certificates. The particular tighter thresholds, unbounded family and phase separation were investigated after the initial fits.

## How to check the continuum bounds

Put $\beta=2\pi T$, $t_j=2\pi\tau_j$, so $d=|B(i f\beta)+ift|$. For $m=1,3$ we use

$$
B_m(u)=1+\frac2m\sum_{n\ge1}\frac{u}{u+p_n}.
$$

For the slab $p_n=n^2\pi^2$ follows from the product for $\sinh z/z$. For the sphere $p_n$ are the squares of the positive roots of $\tan x=x$. The normalized entire function $3(z\cosh z-\sinh z)/z^3$ has the product $\prod_n(1+u/p_n)$. Indeed its zeros are the nonzero radial Neumann eigenvalues with reversed sign in $u$, by the regular radial solution above. The function has order $1/2$ in $u$ and value one at zero, giving the genus-zero product. Logarithmic differentiation gives the stated expansion.

Consequently $\Re B\ge1$, $\Im B\ge0$ and for $x=f\beta>0$,

$$
|\partial_{\log x} B(ix)|\le\Im B(ix)\le d,\qquad
|\partial_x B(ix)|\le B'_m(0)=1/[m(m+2)] .
$$

The first follows by taking each derivative's modulus. The second uses the sum of the zero-frequency derivative bounds. On a box $[l,h]$ with midpoint $c>0$ and $l>0$, the ratio of $d$ at any point to its central value, in either direction, is at most

$$
q_i=\min\{\max(c/l,h/c),\,1+f_i(h-c)/[m(m+2)]\}.
$$

Use only the second bound on the initial box $[0,2^{-14}]$, centered at zero. Integrating the same bounds on $B$ itself gives $|B-B_c|\le(q_i-1)|B_c|$.

**Rational check.** Use $\widehat B_i$ at the center accurate to $\eta=10^{-7}$ in complex modulus. Since $d\ge1$, every feasible gain requires, for all ordered pairs,

$$
(a_i-e)_+^2|\widehat B_i+if_i t|^2
\le
\left[(a_j+e)q_iq_j(1+\eta)/(1-\eta)\right]^2
|\widehat B_j+if_j t|^2 .
$$

The difference is quadratic in $t$. Floating point proposes a pair violated on $[0,c_*]$ and another on $[c_*,\infty)$, possibly a single contradiction for all $t$. Rational endpoint and vertex tests verify strict positivity. To exclude $r\ge r_0$ it also suffices to force $t_X>c_*$ and $t_Y<r_0c_*$. Interchange arms and invert $r_0$ for the low group. Otherwise bisect the box. Failure to cover a box stops verification.

\newpage

For phase, when amplitude alone gives no contradiction, similarly enclose $t_Y$. At fixed $y=0.4t_Y$, $B=U+iV$, the tangent is

$$
\frac{(1-1/r)y U}{U^2+(V+y/r)(V+y)}.
$$

It increases with $r$ since the enhanced lag decreases. Evaluate the ratio boundary, vary $U,V$ within $(q_i-1)(|\Re\widehat B|+|\Im\widehat B|)+q_i\eta$ of their estimates, retaining nonnegativity. Use favorable endpoints independently in numerator and denominator. Cross multiplication leaves a quadratic sign test on the bounded $y$ interval.

**Numerical enclosures.** For $x\le400$ evaluate $C_0=\cosh z$, $S=\sinh z/z$, $V_0=3(C_0-S)/u$ by 61 terms, then use $C_0/S$ or $S/V_0$. The coefficients relative to the $C_0$ series are $1/(2n+1)$ and $3/[(2n+1)(2n+3)]$. The tail is below $6\times10^{-45}$ by the factorial ratio. Each downward step at scale $10^{44}$ loses less than $10^{-44}$, propagated through subsequent terms by at most $\cosh(20)$ per step. Thus each series error is below $10^{-30}$. The script checks denominator modulus at least 0.5 and numerator modulus at most $10^{10}$ before rational division.

For $400<x\le655360$, use $\coth z=1$ with error bounded by $2/(e^{2\Re z}-1)<2\times10^{-12}$. Here $20<|z|<810$, so even after multiplication by $z$, or division in the sphere formula with $|z-1|\ge |z|-1$, the kernel error stays below $\eta$. The real and imaginary parts of $z$ use integer square root at the same scale. Rational witnesses bound each predicted magnitude between $g(1\pm\eta)/|\widehat B+ift|$.

For $\beta\ge65536$, even the lowest frequency has $|z|>25$. The same hyperbolic cotangent bound and $1/|z|<0.04$ place either kernel within 5% of $z/m$ in relative modulus of the complex error. Adding $ift$ preserves that bound. The ideal denominator grows by at least $\sqrt2$ between the first two frequencies. Thus their predicted second-to-first amplitude ratio is at most $(1.05/0.95)/\sqrt2$, too small for the enhanced data even at 7.5%. This closes the infinite tail.

## Decision and verification

Keep the dependence on geometry and the paired phase test. Prioritize measured noise and independent phase and contact data on the same particles before interpreting a fitted resistance. Drying could also change accessible volume, interfacial kinetics or diffusion. Nothing here distinguishes those changes or establishes a battery-level improvement.

The script reuses the [S19 extraction](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/scripts/optical_controls.py) and pins SHA-256 \newline{\small\texttt{65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b}}. Certificates use the shortest decimal strings of decoded workbook numbers. Offline tests use Python 3.10+, NumPy and SciPy, including independent modified Bessel functions and gain linear programming. Source replay adds xlrd 2.0.1. Run from repository root with the linked workbook stored outside the repository. Add the write flag only to regenerate CSVs.

~~~sh
export NIU_WORKBOOK=/path/to/41467_2022_30058_MOESM3_ESM.xls
python3 -B projects/charging/scripts/contact_diffusion.py --workbook "$NIU_WORKBOOK"
python3 -B projects/charging/tests/test_contact_diffusion.py
~~~


\clearpage

# Which contact ratio can be read from the published curves?

**C79-80 · 28 December 2026 · Exploratory audit of an optical impedance control**

[Plan and extension](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/contact-provenance/PLAN.md) · [Analysis](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/scripts/contact_provenance.py) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/tests/test_contact_provenance.py) · [Image alignment](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_provenance_alignment.csv) · [Fit parameters](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_provenance_fits.csv) · [Pixel sensitivity](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_provenance_bounds.csv) · [Capacitance bounds](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/projects/charging/results/contact_provenance_retention.csv)

## Decision

The public measurements reproduce the displayed fits closely. The ratio visible in the fitted lines is about **3.6 in characteristic times**. Niu et al. report about **20 in particle resistance** for the same before/after comparison. The distinction matters. Equal, frequency-independent capacitances would make those ratios equal. Other capacitance assumptions can yield the same plotted magnitudes at a resistance ratio of 20.

There is a quantitative way to test one such explanation. Allow a common real capacitance to vary freely with frequency and permit independent optical gains. At 5% of each observed peak, a resistance ratio of at least 20 requires **at most 16.3%** of the 0.01 Hz capacitance to remain at 1 Hz. Independent evidence of at least half remaining would cap the resistance ratio at **9.82**. Both limits are sharp within this amplitude model. They need no digitization or fitted curves.

Keep the source estimate as an attributed result. For independent use of a numerical resistance ratio, seek the original fit parameters, amplitudes before normalization, calibration and information about storage versus frequency. Additional dissipative components can change the inference. No claim about an error by the authors or an electrode-scale benefit follows.

## Public record

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* (2022). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9051208/), Eqs. 1-4. Article license [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This audit converts amplitudes and raster positions into new aggregate results. No source images, review text or raw data are reproduced. No author endorsement is implied.

* [Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf) section 11, printed p. 16, Figure 19, and [peer review file](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM2_ESM.pdf) PDF pp. 27-28, response to question 5, Figure R15, describe the same individual Prussian blue particle before and after vacuum drying. Both report an approximately twentyfold decrease in $R_{\rm NP}$ and label the responses normalized. The review response refers to supplementary section 11. These are two presentations of one comparison. The particle resistance may include interfacial contact and charge transfer.
* [Workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls), sheet `Supplementary Figure19`, rows 2-17, columns C/D for enhanced contact $X$ and F/G for weak contact $Y$. Retain the exact exported frequencies including 1.99566085069691 Hz. The sheet labels amplitudes in intensity units. Their values agree with the normalized display. No unnormalized pair of amplitude scales, two resistance values or fitted curves are given in these columns.
* Supplement sections 12 and 14 give the circuit and an optical calibration based on the Fig. 1c particle and an assumed complete conversion. That calculation cannot by itself restore the two S19 normalizing divisors. We found no pair of division factors or resistance-fit records in the S19 or R15 descriptions. We do not assume that the Fig. 1c particle is the S19 particle.

\newpage

## C79 · Reconstructing the plotted fits

Use the magnitude of a single pole, motivated by Eq. 4 with constant positive capacitance $C$ and frequency-independent positive optical gain $g$. Write the divisor used to plot each series as $N$. Then

$$
A(f)=\frac{H}{\sqrt{1+(f/f_c)^2}},\qquad
H=\frac{gC}{N},\quad \tau=RC=\frac{1}{2\pi f_c}.
$$

Fit each arm by unweighted least squares in displayed amplitude. At each trial frequency eliminate $H$ by projection onto the unit-height curve. Bracket sampled derivative crossings on a 0.05-decade grid from $10^{-4}$ through $10^2$ Hz and refine by bisection. Repeat at fixed $H=1$. This is a reconstruction. The authors' exact fitting weights, normalization process and parameter constraints are unknown. $f_c$ here denotes the half-power frequency of this pole, distinct from an intersection of asymptotic regimes.

| Data fitted | $H_X,H_Y$ | $f_X,f_Y$ in Hz | $\tau_Y/\tau_X=f_X/f_Y$ | Ratio with unit heights |
|---|---:|---:|---:|---:|
| Workbook | 1.000, 1.001 | 0.0669, 0.0187 | 3.57 | 3.56 |
| S19 central trace | 1.000, 1.001 | 0.0668, 0.0187 | 3.56 | 3.56 |
| R15 central trace | 1.000, 1.001 | 0.0666, 0.0187 | 3.56 | 3.56 |

The workbook fit gives 2.38 and 8.49 s. Its largest absolute residuals are 0.032 and 0.024 in normalized amplitude. Conversely the S19 line fits predict the 16 measurements in each arm with root mean square errors of 0.017 and 0.015. Fitting the workbook directly predicts the S19 line centres within 0.7 pixel at every retained column and R15 within 1.8 pixels. A different scalar normalization can change $H$ without changing a free-height time estimate.

### Raster check and precision

Extract native RGB and apply the separate PDF soft mask. Use zero-based pixel centres from the upper left. S19 is PDF page 18, object 125, 693 × 483 pixels. R15 is page 28, object 78, 708 × 490. Approximate 0.01 and 10 Hz tick centres are 147 and 665.5 for S19, 149 and 673.5 for R15. Unit and zero amplitude are rows 18.5 and 393.5 for S19, 19.5 and 399.5 for R15. Interpolate log frequency and linear amplitude.

Use blue minus red for enhanced and the opposite for weak. Require a difference of at least 90 on the 0-255 scale after masking. All 32 projected workbook positions in S19 and 30 in R15 have ink of the expected colour within four pixels in each coordinate. The two exceptions are weak-contact R15 at 4 and 8 Hz in the compressed tail. Overlapping points, lines and JPEG colours limit this check. Proximity cannot authenticate individual dots.

Scan from 47 pixels left of the 0.01 Hz tick up to 1 Hz, excluding columns within six pixels of a workbook frequency and masking the legend. Use the midpoint of the top and bottom coloured pixels of each stroke. This leaves 266 columns per arm for S19 and 270 for R15. Smooth adjacent pixels are not independent replicates.

Give each column a horizontal tolerance of one pixel and the midpoint a vertical tolerance of 1.5 pixels. For each resulting box $[f_-,f_+]\times[y_-,y_+]$, set $z=1/f_c^2$. Require

$$
y_-^2(1+z f_-^2)\le H^2\le y_+^2(1+z f_+^2).
$$

Comparing every lower with every upper projects to an interval of admissible $z$. Divide the weak and enhanced intervals and take square roots. These are deterministic sensitivities to chosen extraction rules. The bounds permit independent displacements at each column. They do not estimate measurement uncertainty.

* The free-height central S19 interval is **3.37-3.77** and R15 gives **3.42-3.70**. Using the entire stroke plus one pixel on each axis gives S19 **3.15-4.03**. Lowering the threshold to 55, excluding nine pixels around markers and expanding the stroke by two pixels gives **2.96-4.29**. The CSV also raises the threshold to 130 with eight pixels excluded.
* Without a pole, bound the frequency where the displayed amplitude crosses 0.5 by the latest definitely higher and earliest definitely lower boxes, assuming a decreasing trace. The central S19 ratio of crossing frequencies is **3.32-3.79**. This is a statement about the display level alone.

\newpage

## C80 · What would a resistance ratio of 20 require?

Write $r=R_Y/R_X$ and $\rho=f_X/f_Y$. For separately constant capacitances, $C_X/C_Y=r/\rho$. Thus $r=20$ would require about **5.6 times** as much capacitance after drying. With equal optical sensitivity and drive it also requires $N_X/N_Y=(r/\rho)(H_Y/H_X)\approx5.6$. Neither change is measured here. These amplitude data alone cannot decide between gains, scales and capacitance.

Alternatively, take the *same* positive real $C(f)$ in both arms. For every $r\ge\rho>1$ the following pointwise construction gives the two fitted pole magnitudes exactly at all positive frequencies. With arbitrary $C_0>0$, use

$$
C(f)=\frac{C_0}{\sqrt{1+(f/f_X)^2(r^2-\rho^2)/(r^2-1)}},\qquad
2\pi R_X C_0=\frac{1}{f_X}\sqrt{\frac{\rho^2-1}{r^2-1}} .
$$

Take $R_Y=rR_X$ and effective gains $H_i/C_0$. Substitution into $A=g_{\rm eff}C(f)/\sqrt{1+(2\pi fRC(f))^2}$ gives the stated poles. At $r=20$ the workbook pole fit implies $C(1)/C(0.01)\approx0.068$ in this construction. A real, frequency-dependent pointwise parameter does not establish a causal material response. This example matches magnitudes only.

### Sharp test using the workbook alone

Following [C70](https://github.com/JaredVogler2/Battery_Agent/blob/7313611501c91c67b12dc3d8d155385449bfe47b/manuscripts/optical-controls/README.md), rescale each observed arm by its own measured peak. Allow every entry to move independently by an absolute $\epsilon$ in these units, retaining positive fitted amplitudes. Require a common real $C_i$ at frequency $f_i$, two constant positive gains, two constant resistances and no extra series element. For adjusted amplitudes define

$$
p_i=(f_i X_i)^{-2},\quad q_i=(f_i Y_i)^{-2},\quad
q_i=a(p_i+B),\quad B=(r^2-1)c,
$$

where $a=(g_X/g_Y)^2$, $c=(2\pi R_X/g_X)^2$ and $p_i-c=(f_i g_X C_i)^{-2}$. Gains include rescaling. Superscripts $-,+$ indicate inverse-square interval endpoints, allowing infinity when the amplitude interval reaches zero.

Let $L=0.01$ Hz, $H=1$ Hz, $P=p_L^+$, $S=p_H^-$ and $d=(L/H)^2$. Subtract the constraints at $L$ and any companion $j$ with $P>p_j^-$ and $q_L^->q_j^+$. Then

$$
a\ge a_*=\max_j\frac{q_L^- - q_j^+}{P-p_j^-},\qquad
B\le B_*=\frac{q_{j_*}^+}{a_*}-p_{j_*}^- .
$$

The maximizing companion is 0.08 Hz at 3% and 5%, then 0.05 Hz at the larger allowances. For $r\ge20$ set $c_*=B_*/399$. When $c_*<S<P$, the last fraction increases with $c$ and

$$
\left(\frac{C_H}{C_L}\right)^2
=d\frac{p_L-c}{p_H-c}\le d\frac{P-c}{S-c}
\le d\frac{P-c_*}{S-c_*}.
$$

Conversely $C_H/C_L\ge1/2$ requires $c\ge c_{50}=(S-4dP)/(1-4d)$, hence $r\le\sqrt{1+B_*/c_{50}}$. This implication follows by cross-multiplying the exact ratio with $p_H>c$, including when $c\ge S$.

| Per-arm allowance | Maximum $C_H/C_L$ at $r\ge20$ | Maximum $r$ if $C_H/C_L\ge0.5$ |
|---:|---:|---:|
| 3% | 0.127 | 6.89 |
| 5% | 0.163 | 9.82 |
| 7.5% | 0.250 | 15.20 |
| 10% | Unbounded | 22.91 |

The code verifies attainability with rational arithmetic on decimal renderings of the exported numbers. Use $a_*,B_*$ and either $c_*$ or $c_{50}$. At every frequency intersect the $p_i$ band with $[q_i^-/a_*-B_*,q_i^+/a_*-B_*]$ and $(c,\infty)$. All are nonempty and allow $p_L=P$ and $p_H=S$ for the finite optima. At 10% and $r=20$, $p_H$ can approach $c$ from above. The unbounded case allows a large nonmonotone capacitance. No smoothness, causality or passivity beyond positive real parameters is enforced. The 5% budget is illustrative. Hidden series dissipation, condition-dependent storage and phase shifts merit separate tests.

\newpage

## Sensitivity of the extracted time ratio

\includegraphics[width=\linewidth]{pixels.pdf}

**Figure 4.** The dotted line gives the direct workbook time ratio. Bars are the intervals under four digitization rules for each display. Both images describe the same comparison. The intervals quantify the effect of reading a graph. They do not describe variability between particles.

## Replay

Save the three linked files outside the repository. SHA-256 checks enforce these versions.

**Source file digests**

S19 workbook\quad {\small \texttt{65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b}}


Supplement\quad {\small \texttt{3e7e2d6f43422fc21c422223a7dfa51451eeca46771835ef411a354e5db5a968}}


Peer review\quad {\small \texttt{ad2f4cc38e83c0442e23a0d38c0aa10482b0398dde37abf9eb5846e626871090}}


Use Python 3, xlrd 2.0.1 and PyMuPDF 1.26.6. Native JPEG decoding can vary by library. The optional full-source tests also use SciPy 1.17.0 to check the fit independently and solve primal linear programs on both sides of finite capacitance thresholds.

```sh
export NIU_WORKBOOK=/path/to/41467_2022_30058_MOESM3_ESM.xls
export NIU_SUPPLEMENT=/path/to/41467_2022_30058_MOESM1_ESM.pdf
export NIU_REVIEW=/path/to/41467_2022_30058_MOESM2_ESM.pdf
script=projects/charging/scripts/contact_provenance.py
python3 -B "$script" "$NIU_WORKBOOK" "$NIU_SUPPLEMENT" "$NIU_REVIEW"
python3 -B projects/charging/tests/test_contact_provenance.py -v
```

The script verifies the four aggregate CSVs byte for byte. Add `--write` to regenerate. Without `NIU_REVIEW` the tests use only the standard library. The fit CSV retains guard digits for replay. Experimental precision and digitization precision are both much lower.
