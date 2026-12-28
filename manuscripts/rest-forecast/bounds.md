# How many past voltages can help?

C95–96 · Deterministic optimal recovery · 28 December 2026

## Model and error criterion

Let $t=0$ start an ideal rest and let
$$
 V(t)=B_0+\int_{(0,\infty)} e^{-kt}\,d\mu(k),\qquad \|\mu\|_{\rm TV}\le M.
$$
Here $B_0$ is unrestricted and $M>0$ bounds the sum of the absolute initial mode voltages. Both signs are allowed. Each observed voltage $U(t)$ differs from $V(t)$ by at most $\epsilon$. Errors may vary arbitrarily within the bounds. Estimate the true voltage at $L+T$, where $L,T>0$. Minimize maximum absolute error over signals and errors. All observation times are fixed and exact. No current flows during the interval.

Define future and preceding drops of a unit mode by
$$
 F(k)=e^{-Lk}(1-e^{-Tk}),\quad G_s(k)=e^{-(L-s)k}-e^{-Lk},
 \qquad q=2\epsilon/M .
$$
Use the present and one earlier time $0<s<L$ seconds back. The rule $U(L)+c[U(L)-U(L-s)]$ for $c\ge0$ has exact risk
$$
 \epsilon+M\big(\|F-cG_s\|_\infty+qc\big).
$$
A signed atom at a maximal absolute residual and errors at opposite limits attain this expression. Conversely, any signed measure $\nu$ of total variation at most one with $0\le\int G_s\,d\nu\le q$ and $\int F\,d\nu\ge0$ gives a lower bound
$$
 \epsilon+M\int F\,d\nu.
$$
Use $\mu=M\nu$, shift the baseline to make $V(L)=-\epsilon$, then negate the entire signal for a second possibility. Both can give zero at both observations, with opposite targets. Every predictor, including a nonlinear one, must incur at least the stated error on one of them. For additional observations require the same inequalities on each preceding drop with the **same** measure.

## C95 · Best coefficient for a fixed lag

Let $c_0$ be the [noiseless balanced multiplier](../pulse-history/bounds.md) with residual $+E,-E$ at rates $a<b$. Put $A=G_s(a)$, $B=G_s(b)$, $k_F=\log(1+T/L)/T$. Then the following choices are minimax.

1. For $q\le A$, use $c_0$. Put mass $p=(q+B)/(A+B)$ at $a$ and mass $-(1-p)$ at $b$. The preceding drop equals $q$, so the lower and upper errors agree.
2. For $A<q<G_s(k_F)$ choose the unique $a<k<k_F$ with $G_s(k)=q$. Use $c=F'(k)/G_s'(k)$. A single unit mass at $k$ attains the lower bound.
3. For $q\ge G_s(k_F)$ just hold the present voltage. A unit mass at $k_F$ attains the bound.

To check case 2, $G_s$ increases up to $\log(L/(L-s))/s>1/L>k_F$. For $0<c<T/s$ the residual starts positive, becomes negative and returns to zero from below. Its derivative has at most two zeros, since it is a sum of three distinct exponentials. These are the positive maximum and the negative minimum. Their heights both decrease strictly with $c$. The larger absolute peak switches exactly once as $c$ increases from zero to $T/s$, where the residual is negative at every positive rate. The positive maximum occurs before $k_F$ since the derivative is negative there. Its location moves continuously leftward from $k_F$ to $a$ as $c$ increases to $c_0$, by implicit differentiation with derivative $G_s'/(F-cG_s)''<0$ at the maximum. Thus the selected rate is the controlling peak. The term $qc$ cancels $cG_s(k)$, proving equality.

## Optimal lag and the value of extra readings

At the balanced peaks define
$$
 u=a e^{-(L-s)a},\qquad v=b e^{-(L-s)b},\qquad
 q_*(s)=\frac{Av-Bu}{u+v}.
$$
Whenever $q=q_*(s)$, the lag $s$ is uniquely optimal among all interior choices. Indeed $0<q_*<A$ since $k/(1-e^{-sk})$ increases. With $p=v/(u+v)$ define
$$
 h(z)=pG_z(a)-(1-p)G_z(b).
$$
This witness has $h(0)=0$, $h(s)=q$, $h'(s)=0$. Its derivative is a difference of exponentials with the faster growing term negative. It has a unique maximum of $h$ at $s$. Integrating any residual $F-cG_z$ against the two signed masses gives
$$
 \|F-cG_z\|_\infty+qc\ \ge\ E+c_0 q+c[q-h(z)] .
$$
This is strict relative to the optimum for $z\ne s$ and $c>0$. Holding is strictly worse too, since the witness integrates $F$ to strictly less than its maximum. The fixed-lag result covers arbitrary predictors. Hence $q_*$ is injective. It is continuous by the unique balancing and simple extrema and tends to zero as $s$ decreases to zero since $q_*<A$ and $a<1/L$. It is therefore increasing. The [numerical solver](../../projects/charging/scripts/rest_design.py) brackets interior solutions for the [60 reported scenarios](../../projects/charging/results/rest_forecast_design.csv).

Now allow **all** lags $0\le z\le H$ with $s\le H<L$. If $h(H)\ge0$ then $0\le h(z)\le q$ throughout. The same pair of hidden signals proves that observing the full interval cannot improve on two readings.

If $h(H)<0$, set $r=[G_H(a)+G_H(b)]/(A+B)$. Use coefficients $c_0+\theta r$ and $-\theta$ on the differences at $s$ and $H$, respectively. For small positive $\theta$ the coefficient on the present remains positive. The error in excess of $\epsilon$, divided by $M$, is
$$
 \|F-(c_0+\theta r)G_s+\theta G_H\|_\infty+q(c_0+\theta r).
$$
At zero the two active signed residuals have equal directional derivatives by choice of $r$. The derivative of the norm is that common value. Indeed the rate domain compactifies by adding zero and infinity, and every limit point of maximizing rates as $\theta$ decreases to zero is active at zero. Weighting the derivatives by $p,1-p$ and adding $qr$ gives $h(H)<0$. Thus an extra reading strictly helps. In the example below the cutoff is about 0.66287743 s back and the optimum pair uses about 0.34595326 s back.

## C96 · A certified two-second history example

Set $L=4$ s, $T=1$ s, $M=1000$ mV, $\epsilon=0.5$ mV. Let $R_2$ denote optimal risk using the present plus one past time, and $R_{\rm all}$ the optimum using the entire interval from 2 to 4 s. In millivolts,
$$
 11.3306114667<R_2<11.3306114668,
 \qquad 5.9695947178<R_{\rm all}<5.9695947179 .
$$

The upper bound for the full interval needs just **three** readings. Write $\Delta_z=U(4)-U(4-z)$ and predict $U(4)+C\Delta_X-D\Delta_Y$. Approximately,
$$
 (X,Y)=(0.65180984661,1.66448001894),\quad (C,D)=(2.40520710034,0.39371045744).
$$
Use the full rationals in the [standalone verifier](../../projects/charging/scripts/rest_certificate.py). The upper bound is $1000\|F-CG_X+DG_Y\|_\infty+0.5+C$. The lower witness places signed weights $P,-R,1-P-R$ at rates near 0.083968, 0.457158 and 1.338772 per second, with $P$ near 0.371096 and $R$ near 0.289686.

To find candidates, equate the alternating residuals to $E,-E,E$ with zero rate derivatives at those three rates. Set the weighted drops at $X,Y$ to $q,0$ with zero lag derivatives. These ten equations determine candidate values of the three rates, two independent masses, two lags, two coefficients and $E$. The proof only requires the checks below.

## Checking both sides on continuous domains

A sum of $n$ nonzero terms with distinct real exponential rates has at most $n-1$ zeros. Divide by one exponential, differentiate and use Rolle's theorem inductively. The residual derivative therefore has at most three zeros. The weighted voltage derivative as a function of time has at most two. For each, the verifier isolates that many sign changes in disjoint intervals of radius $10^{-20}$. It encloses values throughout those intervals using monotonicity term by term and includes endpoints. At zero and infinite rate the residual vanishes. For the time domain both derivative brackets are inside $[2,4]$. All exponential arguments $-x$ used in this verification satisfy $0\le x\le8$. The rational Taylor sums through orders 101 and 100 bound $e^{-x}$ from below and above because the remaining terms alternate and decrease.

With $\eta=10^{-17}$ the computed normalized past increments lie within $[-\eta,q+\eta]$. Scale the measure by $\alpha=q/(q+2\eta)$ and set the present voltage to $-\epsilon+M\alpha\eta$. This places every observed true voltage in $[-\epsilon,\epsilon]$. The verifier conservatively subtracts $M\eta$ in the lower bound. Thus even continuous access to noisy history leaves two admissible opposite targets. The gap below $10^{-10}$ mV certifies near equality. No exact three-reading identity is required.

For the pair certificate repeat with two rates and one lag. The unscaled witness has past increment at most $q+\eta$ over $[0,4]$. Scale by $q/(q+\eta)$. If the increment at the single selected lag is negative, reduce the negative mass until that increment is zero. This can only increase the future drop and decrease total absolute mass. Set the present to $-\epsilon$. The two-signal argument now covers every choice of one earlier time.

These digits describe a mathematical model. They carry no claim about instrument precision. [Archive tests](README.md) include rounded sample times, recorded targets and possible residual currents.
