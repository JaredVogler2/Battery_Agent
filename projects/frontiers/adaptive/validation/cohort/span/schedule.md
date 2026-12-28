# Moving the decision time when the upper limit changes

[Summary](README.md) · [Exact schedule](span_upper.py) · [Calculated plans](policies.csv)

## Scaled quantities

A wall time or age in hours is multiplied by $L=0.5$ Ah/h. For measurements use the difference from the trial's age of interest $T=5.5$ h. Thus one unit is 120 minutes, $K=LT=2.75$, and a nominal start age $h$ has lead $x=L(T-h)$. Use

$$
 A=1250/1683=L/r_-,\quad B=1250/1717=L/r_+,\quad
 D=.020,\quad \rho=60/7200,\quad \eta=30/7200 .
$$

Here $D$ is twice the charge error. The last two quantities are lag and stamp allowances. In this schedule take $j=60.5/7200$ to cover physical start error plus nearest-second rounding. Use unrounded nominal ages in the update. The deadline $-x-j$ relative to the target is no later than the issued age less 60 s.

If the reference interval is $[l_0,y_0]$, trim it to $[l,y]=[l_0+u,y_0-u]$ for $u=.032$. The [specimen reduction](../../variation/theory.md) gives the initial and required quantities

$$
 [a,b]=[3809773/8500000,\ .968788],\qquad d=.100-2u=.036.
$$

If $y-l\le d$ the goal has been met, including the case of an inverted trim. Otherwise $y\in[a+d,b]$. Future updates keep the original error allowances.

## Information in a received packet

Let $q$ be delivered Ah and $s$ actual scaled stop offset. A report gives a box of possible $q,s$. Intersect it with

$$
 -x-j+Bq\le s\le -x+j+Aq,\qquad 0\le q\le3.4 .
$$

Compute the minimum of $q-s_+$ as an additional lower limit on the trim and the maximum of $q+(-s)_+$ as an upper limit. These follow from monotonicity, the slope bound, and cancellation of the two specimen offsets against the trim. They are safe outer bounds. The extrema occur respectively at the least charge with its latest feasible stop and greatest charge with its earliest feasible stop because $A,B<1$. The implementation omits extra information in the arrival instant.

To pass a continuation requiring $l\ge M(y)$ at an active upper endpoint $y$, put

$$
 X_M(y)=y-(1-B)(M(y)+D)-j,\qquad
 Y_M(y)=M(y)-(1-A)(y-D)+j .
$$

Assume $M(y)\le y-d$. If a report returns and $Y_M(y)\le x\le X_M(y)$, every updated trim with upper endpoint $y$ satisfies $l\ge M(y)$. Here is a direct check for the outer bounds above. Suppose $l<M(y)$ and take the lower and upper optimizing readings $(q_1,s_1),(q_2,s_2)$ of that same report. They satisfy

$$
 q_1\le l+(s_1)_+,\quad q_2\ge y-(-s_2)_+,\quad
 |q_2-q_1|\le D,\quad |s_2-s_1|\le 2\eta.
$$

If $s_1\le0$, then $q_2\le l+D<y$, forcing $s_2<0$ and $y\le x+j+(1-B)(l+D)$, inconsistent with $x\le X_M(y)$. If $s_2\ge0$, then $q_1\ge y-D>l$, forcing $s_1>0$ and $l\ge x-j+(1-A)(y-D)$, inconsistent with $x\ge Y_M(y)$. The remaining order $s_1>0>s_2$ forces $y-l\le D+2\eta<d$. This proves the claim even if the bounding extrema do not jointly respect earlier reports.

## Silence and a self-consistent deadline

Index the four groups by $i=0,1,2,3$. Each has its own origin. Let $P_i$ be the scaled gap to the next origin. Suppose that group's earliest necessary commitment is $-Q_{i+1}(y)-j$ on its clock, with $Q_{i+1}$ increasing in the upper endpoint. Wait until the current group's time $s_i(y)+\rho$ relative to its target, where

$$
 s_i(y)=P_i-Q_{i+1}(y)-j-\rho.
$$

Use every visible report. If the endpoint decreases, the next commitment can move later. Recompute and repeat until the endpoint no longer changes, or the goal is met. At the extended time recheck all pending channels. Only new reports can reduce the upper endpoint, so this terminates after at most one extension per trial. The policy never needs to know a future arrival time. A later arrival from a closed group can be forgotten.

At the final decision, any pending channel has true end beyond $s_i(y)$ since lag is at most $\rho$. All used horizons here are positive. The slowest applicable demand at that horizon yields

$$
 l\ge (x+s_i(y)-j)/A-s_i(y).
$$

Thus $x\ge S_i(y)=A M(y)+j-(1-A)s_i(y)$ suffices in the pending case. The reference may still be above its age-$T$ value by at most $s_i(y)$ in the scaled units. For the last group collect complete reports.

## Backward certificate

Let $M_i(y)$ be the required lower endpoint **after** group $i$. Set $M_3(y)=y-d$. In reverse order $i=3,2,1$ define

$$
 Q_i(y)=Y_{M_i}(y),\qquad
 W_i(y)=X_{M_i}^{-1}(Q_i(y)),\qquad
 M_{i-1}(y)=M_i(W_i(y)).
$$

For each of these single-trial groups with input upper endpoint $U$, choose $x=Q_i(U)$. Under the proposed gaps the functions $X_{M_i},Q_i,M_i$ increase and $S_i(y)\le Q_i(y)\le X_{M_i}(y)$ wherever needed. Each function is affine. The code checks inequalities at both ends of the domain, including $M_i(y)\le y-d$. If the updated upper endpoint $y$ remains at or above $W_i(U)$ then $Q_i(y)\le x\le X_{M_i}(y)$ and the report or silence rule applies. If it falls below $W_i(U)$ then the old lower endpoint already exceeds $M_i(y)$. The affine formula may evaluate below the active domain for this last comparison, which requires only monotonicity.

For group 0 take

$$
 Q_0(y)=\max(Y_{M_0}(y),S_0(y)),\qquad W_0=X_{M_0}^{-1}\circ Q_0 .
$$

Both arms increase, and the upper lead dominates each. Choose $Q_0(b)$ and $Q_0(W_0(b))$ together. Their coverage ranges join at $W_0(b)$. Below $W_0(W_0(b))$ the original lower endpoint suffices since $M_0(W_0(W_0(b)))\le a$. That last comparison passes by 0.056909 mAh for the integer-second gaps. This is a reach margin in the assumed input endpoint, with no implication of tolerance to extra instrument error.

For these leads the first decision can initially use reports through **336.508 min** on the first clock. If a received packet has brought the upper limit to the junction $W_0(b)=.842625$ Ah, the decision can wait through **348.923 min**. At that junction the smaller lead would fail the silence inequality at the initial deadline. Merely substituting shorter fixed gaps into the previous certificate misses this effect.

## Restricted minimum

This particular certificate insists that single-trial stages use the report-only $Q_i$ and that silence be no worse over the entire domain. That requires $s_i(y)\ge y-M_i(y)-D$ for $i=1,2$. Both gap maxima occur at $b$ because $1-M_i'+Q_{i+1}'>0$. To minimize the first gap let $t=M_0^{-1}(a)$ and $z=Y_{M_0}^{-1}(X_{M_0}(t))$. Success requires $W_0(b)\le z$ since $Q_0$ dominates its report arm. Hence

$$
 P_0\ge Q_1(b)+j+\rho+
 \frac{A M_0(b)+j-X_{M_0}(z)}{1-A}.
$$

At equality the report arm is active for the second lead and the whole certificate passes. The simultaneous coordinate minima are 5,312.440008, 5,370.704428 and 5,295.798934 s, shown rounded up to microseconds. Rounding each up to an integer second gives **266 min 20 s**. Reducing any one of those gaps by a second breaks the stipulated inequalities. This is a property of a restricted proof and policy family. It is no impossibility result for other policies, even with the same group sizes.
