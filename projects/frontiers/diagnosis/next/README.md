# How closely must two battery rests match to reveal a hidden loss?

**F06 · 28 December 2026 · Synthetic identifiability study**

[Question and plan](PLAN.md) · [Earlier single-trace data](../) · [Amplitude results](thresholds.csv) · [Rate result](rates.csv) · [Exact checks](certificate.py) · [Tests](test_next.py)

In [F01](../), 229 of 248 recorded battery rests could accommodate both ordinary post-charge relaxation and the same model with a persistent 1 mV/hour decline. Could a second rest after polarization in the opposite direction separate the two? An ideal reversal cancels the relaxation. Here we calculate how imperfect that reversal can be before voltage measurements lose a worst-case guarantee.

**Matching the initial relaxation amplitude is insufficient.** With 200 mV available per trace and ±0.1 mV allowed per reading, a **0.87818%** difference in matched decay rates can hide an entire 1 mV decline, even with both curves recorded continuously. A separate model with rate spectra compared by total variation gives a threshold of **0.747685 mV**. The two models restrict different properties of the relaxation spectra.

These are analytical and synthetic results. The earlier archive supplies motivation and example scales only. It did not supply paired, independently characterized opposite histories or microscopic damage labels. This study does not estimate how often the ambiguities arise.

## The measurement question

Normalize the observed interval to $0\le t\le1$ and use mV throughout. A unit total decline corresponds to 1 mV/hour over an hour. Consider two otherwise matched preparations with opposite polarization,

$$
V_+(t)=b_+-d t+R_+(t),\qquad V_-(t)=b_--d t-R_-(t),
\qquad R_j(t)=\int_{k>0}e^{-kt}\,d\mu_j(k).
$$

Each positive measure has mass at most $M=200$. Rates are inverse times multiplied by the interval length. Offsets are free, $d$ is common within a pair and the errors obey $|e_j(t)|\le\delta$ at every reading. No stochastic averaging benefit is assumed. Compare $d=0$ with $d=D>0$ allowing different spectra and offsets under the two hypotheses. If the two predictions differ by at most $2\delta$ pointwise their midpoint is admissible under either.

This is a local surrogate. A persistent decline can arise from charge loss on a sloping equilibrium curve, temperature drift or another contribution. Opposite polarization need not imply identical charge state, kinetics, hysteresis or temperature. The common decline and sign restrictions need separate validation.

## First criterion · distance between the spectra

Require $\|\mu_+-\mu_-\|_{TV}\le A$ in each pair. The norm sums absolute masses with no factor of one half. For discrete rates combine weights at identical rates first. This is stronger than matching total starting voltages. Rates displaced even slightly count as distinct, motivating the separate rate calculation below.

**Reduction.** In the examples where $A\le M$, the two hypotheses can give identical observations exactly when some signed measure $w$ of total variation at most $A$ satisfies

$$
\operatorname{range}_{t}\left[D t+\int e^{-kt}\,dw(k)\right]\le4\delta .
$$

Here range means maximum minus minimum over the observed times, or supremum minus infimum. For necessity subtract the two hypotheses and average the two polarities. The residual spectrum is half the difference of their spectral mismatches, hence has norm at most $A$. A free offset and two error boxes absorb a range of at most $4\delta$. For sufficiency split $w=w^+-w^-$. Use $(w^+,w^-)$ in the zero-decline pair and $(w^-,w^+)$ in the decline pair. Each individual difference equals the displayed function plus a constant. Center the range and use midpoint observations. This construction works even with a shared offset within each pair. It allows the offset to differ between hypotheses.

**Separation.** For any finite observation times $t_i$ and weights $c_i$ with $\sum c_i=0$, put

$$
S=\sum c_i t_i>0,\qquad G=\sup_{k>0}\left|\sum c_i e^{-kt_i}\right|.
$$

Applying the contrast to the average of the two traces shows that overlap requires

$$
 A\ge (D S-2\delta\sum|c_i|)/G.
$$

In fact the negative weighted average divided by $S$, i.e. $-\sum c_i(V_{+,i}+V_{-,i})/(2S)$ using measured values, estimates $d$ with worst error at most $(A G/2+\delta\sum |c_i|)/S$. If this is less than $D/2$, a midpoint threshold distinguishes the two fixed hypotheses. With exact reversal $A=0$, the endpoints suffice precisely for $D>4\delta$.

### When do extra samples help?

The table gives the **least mismatch allowing ambiguity** for $D=1$. Larger numbers indicate stronger discrimination. Endpoint and best two-time entries are infima. The continuous bounds enclose the infimum within $10^{-10}$ mV in [the table](thresholds.csv). The last column gives sufficient readings on *each* trace to attain that guarantee to the stated precision. It does not establish a minimum count.

| Error per reading (mV) | Endpoints (mV) | Best two common times (mV) | Continuous (mV) | Sufficient per trace |
|---:|---:|---:|---:|---:|
| 0.200 | 0.200 | 0.20129 | 0.20129 | 2 |
| 0.100 | 0.600 | 0.74768 | 0.74768 | 2 |
| 0.050 | 0.800 | 1.22827 | 1.22827 | 2 |
| 0.040 | 0.840 | 1.36369 | 1.36948 | 3 |
| 0.025 | 0.900 | 1.61681 | 1.73661 | 3 |
| 0.010 | 0.960 | 1.99497 | 2.40613 | 4 |
| 0.005 | 0.980 | 2.19736 | 2.92818 | 4 |
| 0.001 | 0.996 | 2.47969 | 4.13937 | 5 |

For two readings per trace at the same times, write $a$ for the earlier time divided by the later. At fixed $a$ the later reading is best at 1 because scaling both times rescales unrestricted rates while a longer interval increases the signal. For $0<a<1$ the largest unit-mode change is

$$
K(a)=\max_k(e^{-ka}-e^{-k})=(1-a)e^{-ka},\qquad k=-\log(a)/(1-a).
$$

Thus the threshold is $(D(1-a)-4\delta)_+/K(a)$, attained for a positive numerator by a single mode. For $a=0$ use $K=1$ as a limit. Differentiating yields the unique interior optimum when $0<4\delta<D$,

$$
(1-a)(1-1/k)=4\delta/D .
$$

The left side decreases from one to zero. For $D=1$, $\delta=0.1$ the optimal times are about 0.201895 and 1. Importantly, even noiseless observations at any two common times give a threshold at most $eD$, since $ka<1$. At 0.005 mV four readings exceed this ceiling, so timing alone cannot replace extra observations. Timing precision itself is not modeled.

**An exact regime where two times suffice.** At the optimal $a$ above set $m=D e^{ka}/k$. The two-time lower bound is exactly $m$. Take $h(t)=Dt+m e^{-kt}$. This convex residual has its minimum at $a$, with $h(1)-h(a)=4\delta$. If $m(1-e^{-k})\le D$, then $h(1)\ge h(0)$, so its range is exactly $4\delta$ over the entire continuum. Provided $m\le M$, the lower bound is attained. This applies at errors 0.2, 0.1 and 0.05 mV in the table. The multi-mode certificates cover cases where this simple witness no longer works.

## Second criterion · how much can a mode's rate change?

Instead of the distance above, require matching amplitudes within each pair. Each piece of positive mass at rate $k$ has a counterpart at rate $l$ with $1/r\le l/k\le r$. Different pieces may shift in different directions. Total mass per arm is at most 200. This comparison permits continuous distributions coupled by equal masses.

For $D=1$ and $\delta=0.1$ the infimum rate ratio allowing ambiguity on the *whole interval* lies in

$$
\boxed{1.0087817700 < r_* \le 1.0087817711}.
$$

**Lower bound.** Take times $(0,a,1)$ and weights $(b-1,-b,1)$ with $a\approx0.18156442$, $b\approx0.75657167$. Define $g(x)=e^{-x}-b e^{-ax}+b-1$. Then overlap requires

$$
 1-ab\le0.4+200\sup_{x>0}|g(rx)-g(x)|.
$$

Indeed the pair-average argument replaces the variation bound with a weighted difference of matched mode responses. The worst choice over $x\le y\le rx$ occurs on $y=rx$. To see this, the limits at zero and infinity vanish for the difference. A nonzero interior extremum would require two distinct stationary points of $g$, whose derivative has just one zero. The other boundary $x=y$ has zero difference. At the stated lower ratio this necessary inequality fails strictly. The supremum is continuous locally in $r$ by the uniform bound $|\partial_{\log r}\exp(-rx)|\le1/e$, so strict separation persists in a neighborhood.

**Upper bound.** Use two matched masses about 192.28116 and 7.71884, with base rates about 0.773738 and 6.523224. In the zero-decline hypothesis take rates $(rk,l)$ for the positive arm and $(k,rl)$ for the negative arm. Exchange the arms for the competing hypothesis. Both differences, before offset adjustment, are

$$
 t+m(e^{-rkt}-e^{-kt})+(200-m)(e^{-lt}-e^{-rlt}).
$$

The exact rounded example in [rate_bounds.py](rate_bounds.py) has range less than 0.4. Both traces have identical total relaxation amplitude at zero. This is a worst-case construction with almost cancelling terms. It does not show that any specific temperature change or defect produces these rate shifts.

## Why the numerical checks cover continuous times and rates

[Proposed witnesses](witnesses.json) store times, rates, signed amplitudes and contrast weights as decimal strings. [certificate.py](certificate.py) adjusts the first contrast weight to make its sum exactly zero. It certifies both the lower contrast bound and an upper ambiguity example. For each exponential sum, the checker encloses the extrema by rational evaluations at endpoints and in small intervals with opposite derivative signs at their ends. For $n$ distinct real exponentials at most $n-1$ zeros are possible, by dividing out one exponential, differentiating and using Rolle's theorem inductively. The derivative of the residual includes a constant. The derivative of the contrast omits any zero-time term. All available roots are accounted for.

Rounding could push the upper example slightly over tolerance. In that case mix its residual with $t+e^{-Kt}/K$, $K=4\delta$, whose range is at most $K/2$ by the second-order exponential bound. The code includes the added mass in the certificate. The two-time optimization uses floating point independently of these proofs.

The [rate check](rate_bounds.py) uses the sign refinement of the same zero-count argument. Written in $x=e^{-t}$ or $x=e^{-k}$, both derivatives have two coefficient sign changes in increasing exponent order. Generalized Descartes' rule bounds their positive zeros by two. To see the refinement, divide by the lowest power and differentiate. If the first two signs differed, Rolle costs at most one zero. If they agreed, the divided function initially moves away from zero and its derivative must have an extra zero before the first crossing. Induction gives the sign bound. Both roots are bracketed. The checks reuse the [C96 Taylor enclosures](../../../charging/scripts/rest_certificate.py). All certified comparisons use rational arithmetic.

## Decision and limits

Use paired voltage as an identifiability check only after independent calibration of the mismatch. The total-variation and rate constraints cannot be inferred just from a common initial amplitude. More sampling cannot overcome the continuous witnesses. Common temperature drift, machine offsets that vary over time, imperfect charge matching and changing voltage slopes need separate controls. For example, if an unknown extra linear decline can vary independently in $[-B,B]$ across hypotheses, the relevant signal shrinks to $(D-2B)_+$. In the unit-drop tables scale all voltage quantities, including the tolerance and cap, by the same factor before reusing results.

Independent charge accounting could break the ambiguity. If the equilibrium slope per lost charge is known to be positive and at most $g$ mV/mAh and the entire decline is assigned to lost charge, a $D$ mV loss requires at least $D/g$ mAh. A separate lost-charge measurement accurate to $\pm\xi$ mAh separates that hypothesis from zero whenever $D/g>2\xi$. If equality or less holds, choosing slope $g$ allows charge overlap, so this condition is sharp when the charge and polarization constraints are independent. Terminal current alone misses internal depletion. To attribute microscopic damage would still require independent physical labels and controls on held-out cells.

## Reproduction and sources

From this directory, Python 3.10+ with the standard library suffices for all checks.

~~~sh
python3 -B test_next.py
python3 -B certificate.py
python3 -B rate_bounds.py
~~~

[propose.py](propose.py) optionally regenerates the numerical witnesses using mpmath, starting from coarse finite-grid estimates. It solves simultaneous stationarity and equal-height constraints for the residual and contrast. [ratesearch.py](ratesearch.py) prints the matched-rate candidate. Neither numerical search establishes feasibility or exclusion by itself.

[Dubarry, Truchot and Liaw](https://doi.org/10.1016/j.jpowsour.2012.07.016) discuss diagnostic models of degradation. [Edge et al.](https://doi.org/10.1039/D1CP00359C) review degradation mechanisms. [Attia et al.](https://doi.org/10.1038/s41586-020-1994-5) and the [F01 source account](../README.md#provenance-and-related-work) document the background data. The mathematical approach builds on established optimal recovery, signed measures and exponential zero counting, with the earlier [C95–101 recovery study](../../../../manuscripts/rest-forecast/) as a direct comparison. The extension concerns imperfectly reversed spectra and drift classification. Priority and physical transfer remain open.
