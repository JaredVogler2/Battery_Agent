# Bounds on a voltage change after partial rest

**C91 and C93 · Mathematical appendix**

[Study](README.md) · [Implementation](../../projects/charging/scripts/pulse_history.py) · [Independent checks](../../projects/charging/tests/test_pulse_history.py)

## C91 · How much memory can survive a rest?

Take discharge current as positive and let a voltage loss be positive. The observed dip is terminal voltage immediately before the pulse minus terminal voltage at readout. Assume a fixed linear circuit with nonnegative series resistance, independent parallel RC elements in series, optional ideal blocking storage and no inductive or unrelated voltage changes. Treat constant open-circuit voltage as an offset, or a linear local charge effect as part of blocking storage. Allow different starting voltages. The arguments extend to positive mixtures with finite response and summable absolute initial voltage.

An RC element of resistance $R$ and rate $k>0$ satisfies $\dot v=k(Ri-v)$. Suppose its voltage is $v_0$ at time $-L$, with baseline at zero and readout at $T>0$. Its contribution to the dip is

$$
R\int_0^T k e^{-kx}\{i(T-x)-b_k\}\,dx-v_0 F(k),
\qquad b_k=\int_{-L}^0 k e^{ku}i(u)\,du,
\qquad F(k)=e^{-kL}(1-e^{-kT}).
$$

The unknown voltage can have either sign. If $\sum |v_0|\le M$, the absolute free response is at most $M A(L,T)$, where

$$
A(L,T)=\frac{T}{L+T}(1+T/L)^{-L/T}.
$$

Differentiating gives the unique maximum at $k=\log(1+T/L)/T$. One mode attains it. This is a bound on hidden **absolute mode voltages**, which can cancel at the terminals. A terminal reading of 1 V would not establish $M=1$ V.

## Comparing two measured currents

Write $l\le0\le h$ for bounds including zero and all rest currents. Then $l\le b_k\le h$. Use the upper active current minus $l$ for the smaller pulse, and the lower active current minus $h$ for the larger. These bounds also include the ideal blocking term, whose kernel is constant and whose starting value cancels. Treat the instantaneous resistance separately using the change from the measured baseline current.

In backward time let $u$ be this upper profile for pulse 1 and $v$ the lower profile for pulse 2. Extend each by zero after its own duration. Use corresponding upper and lower bounds $u_e,v_e$ for the instantaneous current changes. Assume $u_e>0$, $u>0$ on its duration and a positive multiplier

$$
q=\min\left(\frac{v_e}{u_e},
\inf_{x>0}\frac{\int_0^x v(z)\,dz}{\int_0^x u(z)\,dz}\right).
$$

For every nonnegative nonincreasing memory kernel $w$, $\int w(v-qu)\ge0$ because each prefix integral is nonnegative. Integrate by parts or express $w$ as a positive mixture of indicators of initial intervals. Thus it holds for all RC modes and blocking storage. The ratio is sharp over the larger class of nonincreasing kernels with the specified envelopes because an interval indicator can test any prefix. It can be conservative for exponential modes. For piecewise constant profiles the ratio is fractional linear between successive breakpoints, so scanning both sets of endpoints, including the last, suffices. This comparison allows different lengths, gaps and rise shapes. It does not use a fitted spectrum.

Let $d_j$ denote the measured dips and $A_j=A(L_j,T_j)$. For a common allowance $e$ on each dip, a necessary condition is

$$
q(d_1-e-M A_1)\le d_2+e+M A_2.
$$

The reported signed margin is $[q d_1-d_2-M(q A_1+A_2)]/(1+q)$. A margin **above** the allowance excludes the model in the downward direction. Swap pulses and recompute all envelopes to test the other direction. A nonpositive margin is inconclusive. Satisfying both inequalities does not establish that one common circuit fits.

## C93 · One earlier voltage reading

Take a further sample at time $-s$, with $0<s<L$, and form the earlier dip $y$ from $-s$ to zero. Its free term is $-v_0 G(k)$, where

$$
G(k)=e^{-k(L-s)}-e^{-kL}.
$$

Correct $d$ by subtracting $c y$. The worst initial-state error becomes $M\|F-cG\|_\infty$. We first solve the ideal estimation problem with an exact observation of the earlier **free** change. We then account separately for current during rest and measurement error.

**Result.** For $M>0$, a unique $0<c<T/s$ equalizes the positive and negative peaks of $F-cG$. Its worst error is optimal over all estimators of this one free increment, including nonlinear functions of that increment.

**Proof.** The ratio $F/G=(1-e^{-kT})/(e^{ks}-1)$ strictly decreases from $T/s$ to zero. This follows by dividing numerator and denominator by $k$ and integrating their respective decaying and growing exponentials. In the interior range of $c$, both signs occur. The positive peak decreases strictly and the magnitude of the negative peak increases strictly by positivity of $G$ at their interior maximizers. The peaks vary continuously and the dominant sign switches between the endpoints. Outside this range a multiplier cannot improve the maximum.

To compute both peaks without a rate grid, multiply the derivative of $F-cG$ by $e^{k(L-s)}$. Its sign is that of

$$
c(L-s)-(1+c)L e^{-ks}+(L+T)e^{-k(s+T)}.
$$

This expression starts positive and tends to a positive limit. It has a unique minimum at $\log((L+T)(s+T)/((1+c)Ls))/T$ and its value there is negative because the residual changes from positive to negative. Bracket the two roots on either side and solve for equal absolute peaks. For the slope choice $c=T/s$ only the later root is needed.

Let $a,b$ be the positive and negative peak locations at the optimum, with absolute height $E$. Assign signed initial amplitudes $M p$ and $-M(1-p)$ at the two rates, with $p=G(b)/(G(a)+G(b))$. Their earlier free changes cancel exactly. Their future free change has magnitude $M E$. Reversing the signs leaves the input unchanged and reverses the target. No estimate based on this observation alone can have smaller worst error. The multiplier attains it. This construction uses independent signs, which particular histories might restrict.

## Returning to measured data

For the earlier dip the forced RC contribution is bounded in magnitude by $(h-l)R(1-e^{-ks})$. The same reasoning applies to blocking storage. Since $1-e^{-kt}$ is concave in $t$, enlarge the main current envelopes by

$$
c\max(1,s/T)(h-l)
$$

on the corrected side only. For the resistor use $i(T)-(1+c)i(0)+c i(-s)$ with a worst-case current error of $2(1+c)$ times the sample allowance. The corrected voltage-difference error is at most $(1+c)e$. This does not require independent random noise. For pulse 1 corrected and pulse 2 unchanged, replace $d_1$ by $d_1-cy$, $A_1$ by $E$, and the denominator $1+q$ by $1+q(1+c)$. Use the appropriate side for the reverse inequality.

For $L=4$ s, $T=0.1$ s, $s=0.25$ s and $M=1000$ mV, uncorrected free decay can change the dip by 9.08 mV to rounding. Slope extrapolation uses $c=0.4$ and leaves 0.608 mV. The minimax coefficient is 0.377086 and leaves 0.275 mV. This optimality concerns the free term only. The best total test with noise, known currents or additional samples is a different problem.
