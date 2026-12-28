# F18 · A spatial inventory bound for an electrode with two edge connections

[Decision](README.md) · [Measurements and related work](SOURCES.md) · [Plan](PLAN.md) · [Follow-up](DIFFERENCE.md)

## 1. What the electrode must do

Use the [previous inventory convention](../METHODS.md). The study concerns a single stripping-first electrode against a reservoir. Normalize the nonnegative stripping and deposition profiles $D_i,P_i$ to spatial mean one. The stock needed at point $s$ just after draw $h$ is

$$
q\left[D_h(s)+\sum_{i=1}^{h-1}(D_i(s)-\eta_i(s)P_i(s))\right].
$$

Take the maximum over $s$ and $h=1,\ldots,500$, with $q=0.9$ mAh/cm². Each pass has the same integrated charge. Deposition is monotone locally. $\eta$ is the fraction of the transferred profile available there for later stripping. Uncertainty in total return charge can be included only if the resulting *pointwise* credit still satisfies the assumed interval. We assume no lateral inventory transport, no idle loss and no upper limit on local storage during a return. Counterelectrode limitations are excluded. In particular, a relaxed or reversing symmetric Mg pair may behave differently.

**Boundary model.** The uniform sheet has resistance $R$ per square and physical length $2\ell$. The coordinate $s\in[-1,1]$ is distance from the midpoint in half-lengths. Take the sign along each pass as positive. A spatially uniform electrolyte and equilibrium potential let us use a sheet overpotential $\phi$. Assume local current density $j_{\rm phys}=(V_T/\rho)\sinh(\phi/V_T)$ with $V_T=RT_{\rm abs}/F$ using the **gas constant** here, symmetric transfer coefficient and two-electron conversion. The area-specific resistance $\rho$ is a small-signal parameter. Current conservation gives $\phi_{ss}=R\ell^2 j_{\rm phys}$. No transient, mass limitation, change of accessible area or spatial heterogeneity enters this model.

Reference scales are $\ell=0.02$ m, $R=0.4516299362$ Ω/□, $J=9$ A/m², $V_T=25.69258$ mV, $\rho=0.0013863385$ Ω m². Thus $X=R\ell^2/\rho=0.1303087$ and $K=R\ell^2J/V_T=0.0632816$. For the nominal proof use $X=0.1303$, $K=0.06328$ **exactly**. The stripping pair uses $(x,k)=(X,K)$. Deposition uses $(cX,rK)$ with conductance ratio $c$ and current magnitude ratio $r$. Both orientations of a pass share its parameters. The differential bound also allows separate values of $K$ for the two passes. The clock permits one reference hour per draw and up to 1.25 per return, with zero-cost idle when appropriate. Numerical diagnostic runs of the hidden counterexample omit idle.

**Why a splitter alone can fail.** With linear kinetics the solution is a sum of even and odd parts. Current conservation fixes the normalized even part to $\sqrt{x}\cosh(\sqrt{x}s)/\sinh(\sqrt{x})$. Edge split or additive difference voltage can change the odd part. Neither the split nor the total current changes this even profile. Persistent edge-versus-center demand cannot then be removed by any edge schedule. This is the motivation to test the nonlinear response. Even with nonlinear kinetics a perfectly mirrored pair eliminates the odd component. It does not flatten the even profile.

## 2. Nonlinear solution and voltage signals

Write $t\in[0,1]$ from a zero-flux boundary toward the collecting end. A tied-edge half has length $m\ell$ with $m=1$. A single active edge and an open opposite edge have $m=2$. Let $j=j_{\rm phys}/(rJ)$ with $r=1$ on stripping, and $v'=j$, $v(0)=0$, $v(1)=1$. Then $\phi'=m^2 k V_T v$ and

$$
v''=m^2 v\sqrt{x^2+k^2v'^2}.
$$

Differentiating the radical gives a first integral $ \sqrt{x^2+k^2v'^2}=\sqrt{x^2+k^2u^2}+m^2k^2v^2/2$ where $u=v'(0)$. With $v=u y$ this gives

$$
y''=a y+b y^3,\qquad a=m^2\sqrt{x^2+k^2u^2},\qquad b=m^4k^2u^2/2,\qquad y(0)=0,\quad y'(0)=1.
$$

Normalize by $u y(1)=1$. For $y=\sum_{n\ge0}q_n t^{2n+1}$, $q_0=1$ and

$$
(2n+2)(2n+3)q_{n+1}=a q_n+b\sum_{i+j+k=n-1} q_i q_j q_k.
$$

All coefficients are nonnegative and increasing in $a,b$, giving a unique normalizer by monotonicity. The proof uses $0\le a\le0.7$, $0\le b\le0.06$. These follow even with $u=1$ over the stated design interval. By induction $q_n\le8^{-n}$, since $a/8+b n(n+1)/2\le(2n+2)(2n+3)/64$. At order 12 the omitted value is at most $8^{-13}(8/7)<2.1\times10^{-12}$ and its derivative at most $5.68\times10^{-11}$. Thus $u\ge7/8$ and $0.875\le j\le1+2(1/8)/(1-1/8)^2<1.33$.

For a single active outlet followed by its mirror, equally weighted by passed charge, let

$$
P(s)=\frac{y'((1+s)/2)+y'((1-s)/2)}{2y(1)}.
$$

This has nonnegative coefficients in $z=s^2$ and mean one. Its peak $g=P(1)$ is the mean of the two endpoint currents. The tied-edge profile is $y'(|s|)/y(1)$. A convex polynomial in $z$ with this positivity has $P(0)\le1$ and $P(s)\le1+(g-1)z$.

**Two signals.** Observe differential sheet potentials between the two outer ends and between the quarter points. Reverse the assignment of the *force* contact without reversing the direction of the reaction. The open force port must draw negligible current. For each voltage use half the difference between mirrored signed readings so the two physical contributions add. This cancels constant additive offsets. With $H=\int_0^1 y$, $U=H/2-\int_{1/4}^{3/4} y$,

$$
V_o=4k V_T uH,\qquad \mu=1/2-V_i/V_o=U/H,\qquad p=(V_o/V_T)^2=2bH^2.
$$

The last identity uses $m=2$. The [simulator](path_model.py) evaluates both moments and the extra terminal polarization $V_T[\operatorname{asinh}(kj(1)/x)-\operatorname{asinh}(k/x)]$ relative to uniform reaction at the same mean rate.

A tempting shortcut fails at this precision. For infinitesimal antisymmetric changes in the split at a balanced state, the odd potential derivative in the split and $\phi'(s)$ satisfy the same linearized autonomous second-order equation. Both vanish at zero. The normalized differential response at $s$ relative to the edge then equals $\phi'(s)/\phi'(1)=\int_0^s j(\xi)d\xi$. Replacing derivatives by the two extreme orientations has no such guarantee. The nominal full excursion gives $V_i/V_o=0.49107519$ versus $\int_0^{1/2}P=0.49084884$, a **226 ppm** difference. Comparing those two magnitudes with 223 ppm illustrates the scale only. An error in this cumulative proxy need not become a persistent inventory deficit.

## 3. Continuous inverse certificate

This part reconstructs the full shape to prove the simpler differential rule below. It need not run on an instrument. Use

$$
\widehat P(s)=1+\sum_{j=1}^3 w_j(z^j-1/(2j+1)),\qquad
w=10^{-6} C(\mu,p,\mu^2,\mu p,p^2)^T.
$$

~~~
C =   8000048   101505   -8084852   -1529985   -2621
         1204    31352   10597624    1700399   -3867
        -1591      -31     231729     295743    4281
~~~

[fit.py](fit.py) used 21 × 13 uniform points in $(a,b)$, series order 14, least squares for powers $z^1$ through $z^9$, then projection of those mean-centered polynomials onto the first three at 201 equally spaced $z$ values. Maximum training errors for degrees 2–5 were 7.56, 0.82, 0.77 and 0.72 ppm. Rounding is included in the independent proof.

[inverse_proof.py](inverse_proof.py) computes the exact rational polynomial $(P-\widehat P)y(1)H^2$ for the order-12 series in $(z,a/0.7,b/0.06)$. Monomials of weighted degree $\deg_a+2\deg_b>16$ contribute at most the sum of their absolute coefficients, $7.08\times10^{-17}$. Convert the remainder to tensor Bernstein form of degrees $(12,16,8)$ using the coefficient $\binom{k}{i}/\binom{d}{i}$ at index $k\ge i$ for a monomial of degree $i$ on $[0,1]$ with basis degree $d$. The largest absolute coefficient is below $2.586\times10^{-7}$. Divide by $y(1)H^2\ge1/4$.

The order-12 truncation changes $y(1),H,U$ by under $3\times10^{-12}$ each. $1/2\le H\le4/7$, $0\le U\le0.046875/8+1/672$, $|\mu|<0.02$, $p<0.04$, $y'\le1.47$. Throughout $|\mu|\le0.02$, $0\le p\le0.041$, summing absolute derivative terms times $2j/(2j+1)$ bounds $|\partial_\mu\widehat P|<6.2$, $|\partial_p\widehat P|<0.15$. These bounds and the derivative tail above give less than $10^{-8}$ extra profile error, included in [the total](inverse.json) **1.04419 ppm**. Use 1.1 ppm in subsequent bounds. The certificate covers mathematical compositions, without a floating-point acquisition error allowance beyond the explicit metrology budgets.

## 4. A rule that works over an interval

Only two terms are needed at run time in the model. Define $F=5.4\mu+0.098p$ from each pass. Start with $L=0$. Use the fast return $r=1.2$ when $L\ge0$, the slow $r=0.8$ otherwise. Then add the observed $W=F_D-F_P$ to $L$. The design is deliberately causal even when the contrast changes at every pair. The coefficients were explored after examining seven nominal contrast examples. The absolute estimator supplies the proof of what this relative signal controls.

**Envelope.** For every pair independently require $X\in[0.125,0.135]$, $c\in[0.97,1.03]$ and each reference $K\in[0.0628,0.0638]$. The two interior taps can each have a fixed displacement up to $\sigma=1/2000$ of the whole length. The outer potentials are at the boundaries. The ratio scale can have a fixed multiplicative error up to 0.001 and an additional arbitrary ±5 ppm *absolute* error per pass. $V_o/V_T$ has an independent ±0.0005 *relative* error. The two orientation fractions of charge in each pass can be $(1\pm20\times10^{-6})/2$ with either sign. Readings average the orientations equally even if their durations differ. The fraction available on return lies pointwise between 0.99999 and 1.

**Proof of the differential measurement bound.** [differential.py](differential.py) partitions $X$ and $c$ into ten equal bins each, keeping the entire $K$ interval, for each of the two return rates. In each box the series coefficients use monotone positive interval arithmetic. The normalization root decreases with $x,k$. Bracket it at the two corners by checking $u y(1)$ with integer arithmetic at scale $10^{15}$, rounding outwards including the tail. A float only proposes trial endpoints. The quotient for $\mu$ uses the positive $U$ coefficients. The squared sensor uses $(4kuH)^2$.

Moving one quarter tap changes the mirrored ratio with derivative, up to sign,

$$
\frac{y(t)+y(1-t)}{2H},\qquad 3/4-\sigma\le t\le3/4+\sigma.
$$

The same tap positions apply to both passes. Bound the difference of these derivatives by expanding their numerators after subtracting $2H$. Each coefficient $t^{2n+1}+(1-t)^{2n+1}-1/(n+1)$ increases with $t$. Multiply the interval bound on the difference by $2\sigma$ for both taps. The resulting **difference** error is below 1 ppm even though an absolute estimate fails at far smaller placement errors. The common ratio factor acts on $|\Delta\mu|$ plus this displacement error. The independent errors add.

For the clean quadratic estimate $\widehat g=\widehat P(1)$, the exact difference between passes equals the gradient at the feature midpoint $(\bar\mu,\bar p)$ dotted with $(\Delta\mu,\Delta p)$. Subtract $(5.4,0.098)$ from that gradient before interval evaluation. The [box results](differential.json) give 7 ppm for linearization, 65 ppm for measurement, **71 ppm jointly** after rounding within each box. Observed $W$ has the opposite sign to $L$ or is permitted at $L=0$, and $308\le10^6 |W|\le4376$. Inductively $|L|\le0.005$ at every prefix. These are conditional bounds. A sign reversal, excessive step or out-of-domain measurement invalidates the certificate. Passing this test does not verify the domain.

**All positions and all prefixes.** Define the centered polynomials

$$
C_2=(3z-1)/2,\quad H_4=z^2-1/5-(4/5)C_2,\quad H_6=z^3-1/7-(6/7)C_2,\quad B=C_2+0.11H_4+0.006H_6.
$$

The difference in reconstructed profiles is exactly $B\Delta\widehat g+H_4 e_4+H_6 e_6$ where $e_4=\Delta w_2-0.11\Delta\widehat g$ and $e_6=\Delta w_3-0.006\Delta\widehat g$. The box bounds on the two residuals are 291 and 18 ppm, rounded up to 300 and 20 ppm. The true strip peak is at most 1.051. Thus with $n=499$ all earlier prefixes before inverse, dose and availability corrections are covered by

$$
1+0.051z+(0.005+71n\,10^{-6})|B|+ n\,10^{-6}(300|H_4|+20|H_6|).
$$

For each of the eight sign choices convert the cubic to Bernstein form over 128 equal subintervals of $z$. The upper bound is 1.09207925 draws. Each asymmetric orientation fraction adds at most $0.23\times20$ ppm because $j$ lies in $[0.875,1.33]$. Each available return loses at most 13.3 ppm worth of mean dose locally. Add $[n(2.2+2\times4.6+13.3)+4.6]10^{-6}$ for all effects including the 1.1 ppm inverse twice per intervening pair. Multiplying by 0.9 yields **0.99396823 mAh/cm²** sufficient.

**Earlier absolute rule.** [guarantee.py](guarantee.py) tracks $\Delta\widehat g$ directly using inverse coefficients directly from measured signals. It uses peak thresholds 1.053 and 1.060 less 20 ppm, $|W|\le0.005$ of opposing sign, residual gates 400 and 25 ppm and the same cubic argument. Exact tap positions, independent ratio errors ≤2 ppm and relative magnitude error ≤500 ppm cost at most $1.1+6.2(2)+0.15(0.041)(1001)=19.65615$ ppm per pass including inversion. The terminal $D_h$ peak uses this guard and its own orientation allowance. [reach.py](reach.py) verifies the gates over 30 bins of $c$ at exact nominal $X,K$. This gives a separate 0.99388 bound, with fewer tolerances.

## 5. Why an unobserved split cannot match the result

A blind schedule chooses current magnitudes, weights, contact laws and timings without information about $c$. A boundary law at a particular return may be any common monotone load relation between signed current split $h$ and signed sheet drop $V$. For any two points on this relation, $(h_1-h_2)(V_1-V_2)\le0$. Our sign convention takes higher electrode potential on the side with higher outward share for a *given electrode*. Series resistance reduces the share as that electrode drop increases. This includes ideal fixed splits, prescribed difference voltage, common passive resistances and offsets. Conditional choice based on measured compliance, memory in the load, uncontrolled rate changes across worlds, and circulation through the inactive terminal are outside the result.

Allow both outlets to carry nonnegative fractions. A single zero-flux point partitions the sheet. Let $d\in[0,1]$ be its distance from the center, in half-lengths, reflected so the larger share is positive. Use $m=2$ in the earlier series, with $t_\pm=(1\pm d)/2$ and

$$
u[y(t_+)+y(t_-)]=1,\quad h=u[y(t_+)-y(t_-)],\quad V/(2kV_T)=2u\int_{t_-}^{t_+} y(t)\,dt.
$$

The two worlds have the same orientation of $h$ because the drop and split have the same sign and the boundary relation is nonincreasing. $d\le h\le15d/14$ follows from $h-d=2u t_+t_-[y(t_+)/t_+-y(t_-)/t_-]$ and $t_+^{2n}-t_-^{2n}\le d$ for $n\ge1$. Convexity gives $V/(2kV_T)\le d$. For the lower bound, compare the numerator $2\int y/d$ with $y(t_+)+y(t_-)$. Their constant terms coincide. For $q_1$ the difference is $d^2/2$ in favor of the denominator. Higher terms cost at most $\sum_{n\ge2}8^{-n}=1/56$. Since $q_1\le0.7/6$, the ratio is at least $1-0.7/12-1/56>12/13$. Thus the two worlds $c_-=0.97$ and $c_+=1.03$ obey $d_+\ge(12/13)d_-$. Otherwise the minus world has both a strictly larger split and a strictly larger drop.

For any normalized profile let $E$ be the mean at the two edges and $C_0$ its center value. Define $A_n=4^{-n}\sum_{j=0}^n\binom{2n+1}{2j}d^{2j}$. The normalization is $u\sum q_n A_n=1$. Then

* $E-1=u\sum q_n D_n$ where $D_n$ multiplies each term of $A_n$ by $2(n-j)$.
* $1-C_0=u\sum q_n B_n$ where $B_n$ deletes the term $j=n$ of $A_n$.

Consequently $E+2C_0\ge3$ for any such strip. For a return we need the *opposite kind of bound across worlds*. [passive.py](passive.py) partitions $r\in[0.8,1.2]$ and each $d$ into 100 bins at the exact nominal parameters. For each minus bin $j$ it includes all plus bins starting at $\lfloor12j/13\rfloor$. All polynomial coefficients above are nonnegative, $u$ decreases with $d,k$ and $q_n$ increases with $ku$. Use the maximum $u$, maximum $k$ and largest $d$ separately to upper-bound $E-1$. Use the minima to lower-bound $1-C_0$. Root brackets and interval operations use the same outward integer arithmetic as above. The $D_n$ tail is bounded by the derivative tail. This gives $E_-+2C_{0,+}\le3-\gamma$, with $\gamma\ge0.0008698953$. The inequality survives arbitrary common charge-weighted mixtures.

For a uniform stock $M$ sufficient in both worlds, combine the average edge deficit in the minus world and twice the center deficit in the plus world. With 500 identical cross-world strip programs and 499 returns, $3M/q\ge 3+499\gamma$. Hence **$M\ge1.03022$**. Allowing unreturned charge only raises the requirement. For the restricted classes of tied edges or full side switching [guarantee.py](guarantee.py) directly encloses the two profiles in each rate bin, yielding the stronger bounds there. These lower bounds depend on the specified continuous sheet geometry and admissible current range. The active controller learns from prior measurements, so it need not obey a common schedule across worlds.

**A separate outlet-offset bound.** Take $c=r=1$, with both force paths connected, and a small constant external difference $\delta$ of sheet-end potentials in fixed laboratory polarity. In reaction coordinates the higher stripping endpoint becomes the lower deposition endpoint. The symmetric solutions are reflections. The normalized difference between endpoint reactions is at least $\delta/(\rho J)$ by the mean value theorem for $\sinh$. The mean endpoint current satisfies $E\ge1+u q_1/2\ge1+7X/24$ by the $n=1$ term of $D_n$. Hence the adverse end requires at least

$$
q\left[1+7X/24+(499+1/2)\delta/(\rho J)\right].
$$

At the nominal point the floor exceeds one above 1.827 µV, and is 1.29449 mAh/cm² at 10 µV. These differences lie well inside the outward-current range given by the drop at $d=1$. A static offset outside the Kelvin points on the open path cannot circulate in the ideal switched design. A series resistance producing a drop that reverses with current is different. It can give the same normalized reaction on each pass, in which case there is no accumulated difference. An internal equilibrium shift also has a distinct effect, as follows.

## 6. Indistinguishable electrodes

Take the nominal $c=1$ example with a single, fixed signed local current law $j=f(\phi)$ in physical units. Allow an unknown, spatially varying change to that law. For $\epsilon=10^{-4}$ and $\omega=4\pi$ put

$$
\delta\phi(s)=R\ell^2J\epsilon(1-\cos(\omega s))/\omega^2,\qquad \delta j(s)=J\epsilon\cos(\omega s).
$$

Define a second time-independent constitutive law $f_s^*(a)=f(a-\delta\phi(s))+\delta j(s)$. It is strictly increasing. For every boundary drive the new field $\phi+\delta\phi$ solves the sheet equation exactly with current $j+\delta j$. The boundary derivatives, total current and potentials at $s=-1,-1/2,1/2,1$ are unchanged. This works for **every** admissible excitation, including feedback, until a stock constraint binds. The change to the equilibrium potential is bounded by $2R\ell^2J\epsilon/\omega^2+V_T\operatorname{asinh}(K\epsilon/X)$, under 1.25 µV. No Mg measurement establishes this alternative law. It is outside the spatially uniform inverse family. A smooth bump entirely between any two taps likewise gives an invisible perturbation by taking its second derivative. More voltage precision alone cannot eliminate this ambiguity.

The bias has fixed *laboratory sign*. Where it raises stripping it reduces the magnitude of deposition. With no idle, after $h$ draws it adds to the local demand

$$
q\epsilon\cos(\omega s)\left(h+\sum_{i<h}1/r_i\right).
$$

In [bench.py](bench.py) this adds 0.09255 mAh/cm² at the edge by draw 500 with the differential rule. The changed stock requirement exceeds one at the final edge for any amplitude above 63.25 ppm of $J$. The perturbed reaction law may also drive currents at rest. The witness requires no assumption about unobserved idle behavior because it uses contiguous passes.

**A diagnostic with an independent observable.** At draw 200 form the contrast between mean depleted stocks where $\cos(4\pi s)$ is positive and where it is negative. These zones have equal area. The normalized functional $\mathcal D$ is twice the spatial average weighted by the sign. It annihilates odd imbalance, and $\mathcal D[\cos(4\pi s)]=4/\pi$. For $h=2i+1$,

$$
\mathcal D[z^i]=\frac{2}{h}\left[1+2\big((1/8)^h-(3/8)^h+(5/8)^h-(7/8)^h\big)\right].
$$

For the unmatched strip, multiply 0.051 by the maximum ratio $|\mathcal D[z^i]|/(1-1/(2i+1))$. Check $i=1,\ldots,9$ exactly, then use $1/i$ for higher orders. In the prefix inequality replace $B,H_4,H_6$ by their contrasts and $n$ by 199. Each inverse error costs at most twice its sup norm. The unavailable charge is nonnegative so the contrast is bounded by its maximum. This yields [0.01044371 mAh/cm²](assay.json) as a conservative absolute limit. The nominal hidden-current example has contrast 0.04916542. A numerical prefix check using polynomial interpolation and the full additive peak error puts it below 0.982 mAh/cm² required through draw 200. The comparison tests that particular mode. Passing it does not certify the absence of other invisible spatial errors.

## 7. Numerical comparisons

[replay.py](replay.py) sums normalized profiles before checking stock. It uses the monotonicity test $|p_1|\ge\sum_{j\ge2}j|p_j|$ or interpolates in $z$ with 128 intervals and a chord error bound $\sum j(j-1)|p_j|/(8\cdot128^2)$. These numerical table brackets refer to the truncated floating polynomials. The continuous proofs above are independent. Once a patch empties, later values describe only the stock needed to realize the prescribed sequence. The first failing gate is reported separately. The simple gate for `outer` and `differential` checks only the edge step, and `uncorrected` uses the full estimator's diagnostic with its own running total.

The labels `balanced`, `flips` and `alternating` denote tied edges at fixed rate, mirrored outlets at fixed rate and mirrored outlets with alternating return rates. `oracle` matches the true edge by bisection or ends at the allowed limit. `uncorrected` uses $(16/3)\Delta\mu$, `feedback` the absolute polynomial and `differential` the two-term rule. `outer` inverts the outer drop alone by bisection over $x\in[0.005,0.17]$ given exact $k$. It saturates at the endpoints. In signed stresses the strip and return magnitude errors oppose each other. The absolute estimator also takes opposing 2 ppm ratio errors. The differential rule takes opposing 5 ppm ratio errors, a fixed 1,000 ppm ratio scale error and opposite 20 µm position errors on the interior taps. Stress rows set the available return to 0.99999. Their imbalance is zero. [grid.csv](grid.csv) additionally checks the absolute estimator at 972 sampled combinations including drift. Out-of-domain results are illustrations only.

For interior lines take $n$ equally spaced, ideal equi-potential contacts centered in their own equal intervals, hence $X,K$ divided by $n^2$. For foil and thicker Cu scale both numbers proportionally to resistance. [matched.csv](matched.csv) uses the unrounded reference geometry, while the three constant histories of [schedules.csv](schedules.csv) use the nominal rounded parameters. Reported voltage costs are additional contact polarization versus a uniform reaction at that same instantaneous current. They do not price changing the intrinsic mean rate or installed electrodes.
