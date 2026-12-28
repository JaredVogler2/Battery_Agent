# Finite-frequency inequalities from interval amplitudes

[Results](README.md) · [Normalized input](../../projects/charging/results/contact_band_amplitudes.csv) · [Integer proofs](../../projects/charging/scripts/contact_band.py) · [Verification cases](../../projects/charging/results/contact_band.csv)

## 1. Model and observables

Use the [same conventions as C73–76](../contact-identification/). Let $f$ be in Hz, $s=if$ and $\nu=\delta_0+\mu$ on $[0,\infty)$, where $\mu$ is a nonnegative measure on $(0,\infty)$ with $\int (1+t)^{-1}\,d\mu(t)<\infty$. The blocking coefficient has been normalized to one. The high-frequency real resistances satisfy $0<R_X\le R_Y/20$. Write

$$
 Z_j(s)=R_j+\int\frac{d\nu(t)}{t+s},\qquad
 F_j(f)=if Z_j(if)=ifR_j+\int K_f(t)\,d\nu(t),
 \qquad K_f(t)=\phi_f(t)+i\psi_f(t)=\frac{f^2+ift}{t^2+f^2}.
$$

Both states have common $J(f)=-f\,\operatorname{Im}Z_j(if)=\int\phi_f\,d\nu$ and $G(f)=\operatorname{Re}Z_j(if)-R_j=\int t/(t^2+f^2)\,d\nu$. The real contribution $G(f)$ tends to zero at high frequency by dominated convergence. A common rescaling of both impedances is immaterial.

Independently in each state let $a_j>0$ be constant. Require $l_{jf}\le a_j/|F_j(f)|\le h_{jf}$ at all tabulated frequencies, using the normalized value plus or minus 0.05 with lower bound clipped to zero. The following eight rows each imply

$$
 J(H)+\alpha G(H)>(1+m)J(L),\qquad H=10\ {\rm Hz}.
$$

$T$ denotes an assumed upper bound on the support of $\mu$. All frequencies, upper rates and $\alpha$ are in Hz. The two $\beta$ values are proof parameters. Decimals denote exact rationals.

| $L$ | $T$ | $\alpha$ | $m$ | $\beta_0$ | $\beta_{1/20}$ |
|---:|---:|---:|---:|---:|---:|
| .01 | 10 | 0 | 4.4 | .13 | .184 |
| .005 | 10 | 0 | 5.7 | .03 | .04 |
| .001 | 10 | 0 | 6.15 | .002 | .002 |
| .001 | 100 | 0 | 2.6 | .002 | .002 |
| .01 | $\infty$ | 5 | 4.3 | .13 | .18165 |
| .001 | $\infty$ | 3 | 6.25 | .002 | .002 |
| .001 | $\infty$ | 4 | 6.3 | .002 | .002 |
| .001 | $\infty$ | 2.5 | 6.125 | .002 | .002 |

## 2. Eliminate gains and series resistance

Let $D_{jf}=|F_j(f)|$. Use the [three earlier contrasts](../contact-identification/bounds.md#certificate-from-the-amplitudes) at $p=.02$, $q=.01$, $f_1=.8$ and $f_2=1.99566085069691$. The same gain must fit two readings. Therefore

$$
 S=\sum_{n=1}^2 w_n\left[D_{Xf_n}^2-
 (l_{Xp}/h_{Xf_n})^2D_{Xp}^2\right]+w_3\left[(h_{Yq}/l_{Yp})^2D_{Yq}^2-D_{Yp}^2\right]\ge0
$$

with $(w_1,w_2,w_3)=(.07367971050745,.02378362836856,2.291319689643)$. Denote the resulting six coefficients by $d_i$, the paired frequencies by $f_i$ and the states by $j_i$. This discards some data for a necessary test. Feasible examples are checked against **all** readings.

Fix $R_Y=R$. The coefficient of $R_X^2$ in $S$ is positive (about 0.13961). Hence $S\ge0$ at one of the endpoints $R_X=zR$, $z\in\{0,1/20\}$. Only the combined contrast is required to survive this substitution. Set $v_i=zf_i$ on $X$ and $v_i=f_i$ on $Y$. Define

$$
 A=\sum_i d_i v_i^2,\qquad B(t)=\sum_i d_i v_i\psi_{f_i}(t),\qquad
 C(t)=\sum_i d_i\phi_{f_i}(t),\qquad C_0=\sum_i d_i.
$$

Both endpoint values of $A$ are negative (about $-0.000480$ and $-0.000131$). Maximizing the quadratic in $R$ over all reals gives

$$
 0\le S\le\iint M(t,u)\,d\nu(t)\,d\nu(u),\qquad
 M(t,u)=\sum_i d_i\operatorname{Re}[K_{f_i}(t)\overline{K_{f_i}(u)}]-B(t)B(u)/A .
$$

## 3. Impose the electrical measurement

Suppose the proposed inequality fails. Then $\int \sigma\,d\nu\le0$ for

$$
 \sigma(t)=\frac1m\left(\frac{H^2+\alpha t}{t^2+H^2}-(1+m)\frac{L^2}{t^2+L^2}\right).
$$

For each endpoint define

$$
 g(t)=-C(t)-\tfrac12 C_0\sigma(t)-\frac{\beta_z H}{t+H},\qquad
 N(t,u)=M(t,u)-\sigma(t)g(u)-g(t)\sigma(u).
$$

The choice exploits $M(0,u)=C(u)$ and $\sigma(0)=-1$, giving $N(0,0)=-2\beta_z$. Its validity requires two **global** signs, $g(t)>0$ and $N(t,u)<0$ throughout the permitted rates. Section 4 verifies them. Then

$$
 \iint M\,d\nu\,d\nu=\iint N\,d\nu\,d\nu+
 2\left(\int\sigma\,d\nu\right)\left(\int g\,d\nu\right)<0 ,
$$

a contradiction. All single factors are $O((1+t)^{-1})$ and the kernels are bounded by a constant times $(1+t)^{-1}(1+u)^{-1}$. Thus absolute integrability holds even for infinite total mass. The atom at zero alone gives a strictly negative contribution.

## 4. Verify the signs without sampling a frequency grid

Use the positive denominator

$$
 D(t)=(t+H)\prod_{f\in\{p,q,f_1,f_2,L,H\}}(t^2+f^2)
$$

with distinct frequencies counted once. Multiply $-g$ by $D$ and $N$ by $D(t)D(u)$. The resulting numerators have degree at most $\deg D-1$ in each variable separately. Scale by a common positive integer to clear fractions. For finite $T$ substitute $t=Tz/(50T+z)$ and clear the positive power of $50T+z$. For an unbounded rate substitute $t=z/50$. Do the same for $u$.

A polynomial with exclusively negative coefficients is strictly negative on the nonnegative orthant. When that test fails, subdivide one axis by $z=w/(2+w)$ and $z=1+2w$, clearing $(2+w)^d$ in the first child for degree bound $d$. The two maps cover $[0,1]$ and $[1,\infty)$ including limits. Alternate the axes for a two-variable polynomial. Strictly negative leading coefficients handle finite endpoints mapped to infinity. All terminal nodes pass. For the 7.15 row, the two bivariate proofs take 188 and 293 terminal rectangles. For 7.25 they take 200 and 292. The linear multiplier check in each case takes only one interval.

The first two verification rows also recheck [C75](../contact-identification/bounds.md) under the original finite-mass assumption. For $W=\int d\mu\le W_*=6.2169745$, make $\mu/W_*$ a probability by putting the balance at infinity, where $K_f$ vanishes. The average of

$$
 M(t,u)+[C(t)+C(u)]/W_*+C_0/W_*^2
$$

under two independent draws equals the upper bound for $S$ divided by $W_*^2$. Check negativity by the same method, using only the four contrast frequencies and no linear factor in the denominator.

## 5. Why a fast-response constraint matters

The [one-mode witness](../../projects/charging/results/contact_band_examples.csv) from C75 gives $J(10)/J(.001)=7.1923748094$ and $(J(10)+3G(10))/J(.001)=7.3091936597$, to the shown precision. It satisfies every applicable inequality. It bounds the scope for improving the two principal constants.

More generally, start with **any** such circuit with $1<r=R_Y/R_X<r_*$, and any finite frequency band. Subtract $\Delta=R_X-(R_Y-R_X)/(r_*-1)>0$ from both resistances and add a common mass $\Delta U$ at rate $U$. The new resistances are strictly positive in ratio $r_*$. The perturbation in either impedance is

$$
 -\Delta+\frac{\Delta U}{U+if}=-\frac{if\Delta}{U+if},\qquad
 |\Delta Z|\le \Delta f/U.
$$

Consequently $|\Delta F|\le\Delta f^2/U$, and since $\operatorname{Re}F=J\ge1$ in both circuits the change in the complex optical transfer $a_j/F$ is at most $a_j\Delta f^2/U$. Uniform convergence on every bounded band preserves any finite list of strict measurement margins. This construction raises the ratio in the **closure** of the finite-band model. It does not preserve exact equalities or independent bounds on total strength, rate or series resistance.

In particular, take no extra modes, $R_X=15$, $R_Y=54$ and gains 1.02 and 1.14. The peak-normalized errors all fall below 0.05. Taking $r_*=20$ gives $\Delta=15-39/19$. At $U=10^6$ Hz the new circuit gives $J(10)/J(.001)<1.0013$. This ratio tends to one as $U$ grows, although $G(10)$ tends to $\Delta$. Squared rational inequalities check the examples directly. This construction explains why the unrestricted bound retains $G$. It makes no assertion that a particle actually contains such a mode.

## 6. Trade a finite strength budget against dispersion

Suppose $W=\int d\mu$ is finite, so $P=1+W=J(\infty)$ and $J(L)\ge1$ with the normalized blocking coefficient. The proofs extend to an inequality with an explicit penalty on total strength. Keep $L=.001$, $H=10$, no support bound and $\alpha=0$. Make two replacements in Section 3,

$$
 \sigma(t)=\frac{\phi_H(t)-(1+m)\phi_L(t)+\lambda(1-\phi_L(t))}{m},\qquad
 g(t)=-C(t)-\tfrac12 C_0\sigma(t)
 -\beta_z\frac{H+3\lambda t/(2m)}{t+H}.
$$

| $\lambda$ | $m$ | $\beta_0$ | $\beta_{1/20}$ |
|---:|---:|---:|---:|
| .015 | 6.265 | .002 | .0015 |
| .01 | 5.35 | .002 | .002 |

Both functions can now stay nonzero at infinity. Finite mass ensures integrability. Keep the highest power $\deg D$ in each numerator. The [integer verification](../../projects/charging/results/contact_band_strength.csv) proves $g>0$ and $N<0$ everywhere by the same substitutions. If the integral of $\sigma$ were nonpositive the contradiction in Section 3 would again follow. Therefore

$$
 \frac{J(H)}{J(L)}+\lambda(P-1)
 \ \ge\ \frac{J(H)}{J(L)}+\lambda\left(\frac{P}{J(L)}-1\right)>1+m.
$$

For instance $d=J(H)/J(L)\le4$ implies $P>1+(6.35-4)/0.01=236$. When only a measured upper ratio is available, inflate it to account for worst relative error before using this statement. A 2% error per measurement could let a measured 4 correspond to a true ratio of $4(1.02/0.98)$. The conclusion then weakens to $P>219.67$ (rounded down). Neither of these examples is an observed particle value.
