# A uniform approximation to pulse resistance

**C81 · 28 December 2026** · [Study](README.md) · [Code](../../projects/charging/scripts/impedance_step.py) · [Coefficient tests](../../projects/charging/tests/test_impedance_pulses.py)

## Physical model

Let $s=i\omega$ with $\omega=2\pi f$ and write the series impedance as

$$
Z(s)=R+Ls+\frac{D}{s}+\int_0^\infty\frac{d\mu(\lambda)}{\lambda+s}.
$$

All coefficients and the measure are nonnegative. Assume the step response is finite. For a unit current step from zero at time zero, at $t>0$ the voltage per ampere is

$$
P(t)=R+Dt+\int_0^\infty\frac{1-e^{-\lambda t}}{\lambda}\,d\mu(\lambda).
$$

The series inductance contributes only an impulse at onset. For a nonideal input its voltage may persist. The integral permits continuous positive distributions. Material properties need not be inferred separately.

## Six readings

For $x=\lambda t$ and $u_j=\omega_j t$, let

$$
K(x)=\sum_j\frac{a_j x+b_j u_j}{x^2+u_j^2},\qquad
F(x)=\frac{1-e^{-x}}{x},\quad F(0)=1.
$$

The single-mode contribution in $\widehat P=\sum(a_j\Re Z_j-b_j\Im Z_j)$ is $tK(x)$. Enforce

$$
\sum a_j=1,\quad\sum b_j/u_j=1,\quad\sum b_j u_j=0,
\qquad\sum(|a_j|+|b_j|)\le2.5.
$$

The equalities handle $R,D,L$ exactly. If $|K-F|\le\delta F$ everywhere, positivity gives $|\widehat P-P|\le\delta P$, uniformly over all such mixtures. A single mode shows why uniform control of the kernel matters. Measurement errors are separate. With absolute error at most $\eta$ in each real and imaginary component, the last constraint limits additional error to $2.5\eta$.

The candidate rule minimizes maximum relative discrepancy over 1,200 geometrically spaced points from $10^{-5}$ to $10^5$. Solve a linear program with positive and negative coefficient parts and budget 2.49999. Frequencies were selected by comparing ideal kernels before pulse scoring. No global optimality is claimed. Round free weights to ten decimals and solve for the last real weight and first and last imaginary weights as fractions. Test a tolerance one to two increments of 0.00005 above the gridded discrepancy. An independent rational calculation then checks every rate.

## Proof between the grid points

Put $N/D_0=xK(x)$, clearing the positive product $D_0=\prod(x^2+u_j^2)$. For $m=56$ use $E=\sum_{k=0}^m x^k/k!$. Taylor's inequality gives $E\le e^x\le E+x^{m+1}e^x/(m+1)!$. Consequently

$$
\frac{E-1}{E}\le 1-e^{-x}\le
\min\left(1,\frac{E-1+x^{m+1}/(m+1)!}{E}\right).
$$

For the upper bound on $NE$ use $(1+\delta)D_0(E-1)$ everywhere. For the lower use $(1-\delta)D_0(E-1+x^{m+1}/(m+1)!)$ through 16 and $(1-\delta)D_0 E$ above 16. At zero use continuity. The check rescales each polynomial difference to integer coefficients, substitutes $x=16z/(1+z)$ or $16+z$ for the split, then recursively covers $[0,\infty)$ by $z=w/(2+w)$ and $1+2w$. Clear positive denominators. Nonnegative coefficients on every final interval prove the signs. The [table](../../projects/charging/results/impedance_pulses_rules.csv) gives all rational weights and terminal counts.

The computation uses the decimal 6.283185307179586 for $2\pi$ and decimal representations of the stored frequencies. This amounts to evaluating at a slightly rescaled time. The step response is nonnegative, increasing and concave, so its fractional change is bounded by the fractional time change. Use an extra $10^{-14}$ on the relative error for that conversion. Individual impedance readings, observed cell behavior and generator timing are outside this numerical argument.

[Checks on the measured records](README.md) show why approximation error alone is insufficient to describe practical accuracy.
