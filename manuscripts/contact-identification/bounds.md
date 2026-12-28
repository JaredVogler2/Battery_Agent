# Proofs for the contact comparison

**C73–76 · 28 December 2026** · [Study and definitions](README.md) · [Interpolation code](../../projects/charging/scripts/contact_matching.py) · [Dispersion certificate](../../projects/charging/scripts/contact_storage.py)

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

**Finite bandwidth.** Conversely, if $F$ is the highest frequency, add just one mode at $t=F/\rho$ of weight $t\Delta$ to the higher-ratio explanation. After decreasing both resistances by $\Delta$, the absolute impedance difference is $\Delta f/\sqrt{t^2+f^2}\le\rho\Delta$ throughout $(0,F]$. Taking $x=15,y=54$ with no initial modes, gains 1.012 and 1.135 and $F=10$ Hz gives the [verified examples](../../projects/charging/results/contact_matching_noise.csv). This explains the need for rate limits in C76. Measurements approaching infinite frequency can identify the resistance directly for a fixed finite spectrum, even though no fixed finite bandwidth suffices uniformly over all such spectra.

## Certificate from the amplitudes

Let $D_{ji}=|if_i Z_j(if_i)|$. Membership in the normalized amplitude intervals $[l_{ji},h_{ji}]$ requires $l_{ji}D_{ji}\le g_j\le h_{ji}D_{ji}$. Use the 0.02 Hz reference $p$, the 0.01 Hz reading $q$, and selected higher readings $i$. Necessary contrasts are

$$
D_{Xi}^2-(l_{Xp}/h_{Xi})^2D_{Xp}^2\ge0,\qquad
(h_{Yq}/l_{Yp})^2D_{Yq}^2-D_{Yp}^2\ge0.
$$

Use a positive linear combination $S=\sum_i d_i D_i^2$ over arm-frequency pairs. At 5% use enhanced frequencies 0.8 and 1.99566085069691 Hz with weights 0.07367971050745 and 0.02378362836856 and weak weight 2.291319689643. The [certificate table](../../projects/charging/results/contact_storage_proof.csv) gives the other choices, with zero-based indices. Searches over finite spectra and active constraints suggested the choices. The proof uses only the tabulated numbers.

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

The scripts check eight tables. Add the write flag to regenerate them. The [interpolation tests](../../projects/charging/tests/test_contact_matching.py) and [certificate tests](../../projects/charging/tests/test_contact_storage.py) also run without the workbook, skipping the raw replay.

## Relation to a classical derivative inequality

**Priority update · 28 December 2026.** The extremal polynomial coefficient in C74 follows from the Borwein–Erdélyi inequality. See [Borwein and Erdélyi, Mathematika 43, 413–423](https://doi.org/10.1112/S0025579300011876). We checked the statement in [Kalmykov, Nagy and Totik, Acta Mathematica 219, Proposition 3.4, p. 31](https://www.intlpress.com/site/pub/files/_fulltext/journals/acta/2017/0219/0001/ACTA-2017-0219-0001-a003.pdf) ([open manuscript](https://arxiv.org/pdf/1610.06706), §3.3).

For any polynomial in the coefficient identity with $0\le P/Q\le1$ on $[a,\infty)$ put

$$
D(x)=\prod_j(1+(a-if_j)x^2),\qquad
|p(x)|^2=x^{4n}P(a+x^{-2}),\quad x\in\mathbb R.
$$

The latter is a nonnegative real polynomial of degree at most $4n$. Factor it by splitting real roots of even multiplicity equally and assigning one of each conjugate pair to $p$. The zero polynomial is trivial. Then $p(0)=0$, $|p/D|\le1$ and $|(p/D)'(0)|^2=[t^{2n-1}]P(t)$.

Map the real axis to the circle by $v=(x-i)/(x+i)$. The numerator degree is at most the denominator degree $2n$ after clearing factors, and each root $z$ of $D$ maps to $\beta=(z-i)/(z+i)$. There is no root at $-i$ for positive frequencies. At $x=0$ the map has derivative of magnitude two and $v=-1$. The circle inequality bounds the real-line derivative by the larger of the upper and lower half-plane pole sums. Each pole contributes

$$
2\frac{\left|1-|\beta|^2\right|}{|\beta+1|^2}
=\frac{2|\mathrm{Im}\,z|}{|z|^2}.
$$

Each quadratic gives opposite roots. One in each half-plane contributes exactly $\sqrt{2(a+\sqrt{a^2+f_j^2})}$. Squaring the resulting bound gives the coefficient in C74 and the construction above attains it. Thus we credit the classical inequality for this extremal constant. The reduction to positive spectral mass, noisy comparisons and application to the optical data require their own prior-work checks.
