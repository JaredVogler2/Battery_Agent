# A recovering battery changes while you measure it

F15 · Conditional observation model and two-current test · [Six source readings](../markers.csv) · [Previous result](../next/) · [Proof code](readout.py) · [Results](certificate.csv)

**A capacity measurement may take longer than the period we want to resolve.** At a rate delivering 50 percentage points of reference charge per hour, the plotted 41.67% at two hours takes another 50 minutes to deliver. If charge keeps becoming accessible during discharge, the earlier 81-minute result can lose its physical interpretation. With one explicit model of that process, the same six readings now exclude an entire family of delayed exponential recoveries at 50 points per hour. At 90, that family fits.

## What is measured?

We reuse Fig. S11 of [Lan et al.](https://doi.org/10.1002/advs.202400953), 1–24 h. [F05](../README.md#source-and-clock-audit) found a normalization question between the article and supplement. The caption to main Fig. 5e says 0.5C. It does not establish that the supplemental graph uses a clock starting at discharge onset, the same rate or a particular denominator. If the absolute current is $I$ and the reference capacity is $Q_0$, $r=100I/Q_0$ in percentage points per hour, using A and Ah. Nominal 0.5C means $r=50$ only for the matching reference.

Let $F(t)$ be the maximum cumulative inventory available by elapsed hour $t$ on an initially undischarged specimen, in percent of reference capacity. Assume discharging does not affect this recovery, with all available charge immediately deliverable up to the set current, no other cutoff and no charge replenishment beyond $F$. Start at hour $h$ with positive inventory. Stop the first time consumption catches up,

$$q=F(h+q/r).$$

These are deliberately strong assumptions. A voltage cutoff, polarization, slow transport, self-discharge, prior consumption, hysteresis, heating or different reference capacities could break the model. A measurement timed by its **end** has a different equation. The start and end clocks must be saved separately.

## All-rate results

Both families in [F10](../next/) allow a constant baseline plus arbitrarily many positive components, total at most 100. P allows first-order recovery starting at any time through hour one. E allows immediate paths of up to five independent exponential waits. The error is an assumed absolute tolerance on **each reported capacity**, in percentage points.

| Delivery rate | Tolerance | Family | Result for the six observations |
|---|---:|---|---|
| 50 ± 0.25 or 60 ± 0.25 | 1 | P | Excluded even with rate varying within each band across cells |
| 75 ± 0.05 or 85 ± 0.05 | 1 | P | Excluded in each band |
| 90 or 100 | 1 | P | Explicit feasible models |
| 50 | 1.3 | P | Explicit feasible model |
| 50 or 60 | 0.5 | E | Explicit feasible models |

Only listed rates and bands are certified. We have not proved a single transition threshold. The P examples exploit a tiny starting inventory at hour one. This is allowed in the mathematical family and may fail in a real cell. Excluding P under these assumptions does not identify E or a chemical mechanism.

## Why the proof covers every P rate

For $L=y-e$, $H=y+e$, concavity of P after hour one and a positive initial inventory make $F(h+q/r)/q$ strictly decreasing for $q>0$. An observation in the band requires

$$F(h+L/r)\ge L,\qquad F(h+H/r)\le H.$$

For $t\ge1$ any earlier exponential start $d$ is exactly a mixture of a constant and a start at one, with weight $\exp[-k(1-d)]$ on the latter. Assign signed weights $w_i$ from [inputs](inputs.csv) to upper (+) and lower (−) constraints. Their indices start at zero in increasing hour order. Denote their respective charge endpoints by $q_i$, and set $t_i=h_i-1+q_i/r_i$. Positive terms use the fastest allowed rate and negative terms the slowest, relaxing the requirements. Add a nonnegative multiple $c$ of the mass cap. In a feasible model the weighted sum is at most $\sum_i w_i q_i+100c$. Choose $c$ to make this equal to the negative of the recorded positive residual floor. Yet every unit of mass contributes a nonnegative amount, since the baseline contributes $c+\sum w_i$ and a rate $k$ contributes

$$g(k)=c+\sum_i w_i(1-e^{-kt_i})\ge0.$$

[readout.py](readout.py) checks the last inequality with rational exponential enclosures. On each interval $[a,b]$ it bounds $g''$ above by $\sum_{w_i<0}|w_i|t_i^2 e^{-at_i}$. Subtract this bound times $(b-a)^2/8$ from the smaller endpoint value to obtain a lower bound throughout. Bisect as needed through 128 per hour, then bound the entire tail by discarding favorable exponential terms. Thus the weighted inequality is impossible even for continuous mixtures. The residual floor is a weighted contradiction in points, **not** a minimum reading error.

## Checking the counterexamples

In path rows a rate of zero denotes baseline. Other rows give a rate in inverse hours and mass in percentage points. E examples use the order-five Erlang CDF $G(x)=1-e^{-x}\sum_{i=0}^4 x^i/i!$ at $x=kt$. To ensure the band encloses the **first** crossing, note $xG'(x)\le5G(x)$ by bounding the exponential in its integral below by its endpoint value. At hour one, $4H<rh$ makes $F(h+q/r)/q$ decreasing through $H$. For later starts $tF'(t)\le100\cdot5^5 e^{-5}/24<88$ so $F'(t)<r$. Thus the signs at the band edges suffice. For feasible rows the residual floor is the smaller signed safety margin in the two inequalities over all hours.

## Build and reject a two-current assay

Use independently clocked, matched single-use specimens in a qualified laboratory with external safety interlocks. Record temperature, actual current, voltage cutoff, rest history, and each reference capacity. Randomize current and include unheated and fully recovered controls at both rates to estimate ordinary rate effects. Use independent optical phase and impedance readings to check whether the electrolyte is still changing. Do not use these calculations to authorize heating or restarting a battery.

1. First test the observation law. For the same $F$, slower discharge cannot give a smaller $q$ because it allows more recovery at every consumed amount. Record the transformed endpoints $(h+q/r,q)$ and test for one monotone curve across both currents, propagating clock and capacity errors together. A significant inversion rejects the inventory-only explanation. Passing is necessary and insufficient.
2. Fit only the low-current series. Reserve higher-current replicates for a blinded prediction. [Two examples](paired.csv) fitted at 50 give very different first-hour predictions at 100, about 0.00003% for P and 8.48% for E. At hour two both give about 35%. The near-zero result would amount to roughly 1 ms of discharge. Treat this as effectively zero unless switching and integration are validated on that timescale. The near-zero result is caused by a tiny baseline and the initial recovery speed falling below demand. These are examples with **different fit tolerances**, not a guaranteed separation between families.
3. If the model fails, retain the current dependence as an experimental result. Distinguish temporary inventory release from ordinary polarization before designing any device around it. If confirmed, the candidate instrument couples per-cell charge integration and time stamps with a second independent current channel and a rejection test. [Earlier thermal protection claims](../../../../research/patents/) matter for any implementation.

## Replay

Run in this folder with Python 3.11+. The proof reads fixed decimal inputs using the standard library. NumPy and SciPy are needed for tests and candidate search. [design.py](design.py) generates trial rates on a finite grid via linear programming and trims each fitted mass by a small rounding allowance. The proof is independent of that grid. Use a separate checkout to regenerate candidate inputs since solver versions may choose different feasible paths.

~~~sh
python3 -B readout.py
python3 -B paired.py
python3 -B test_prototype.py -v
~~~

[Extraction instructions](../README.md#data-and-reproduction) · Y. Lan et al., Advanced Science (2024), [article and SI](https://pmc.ncbi.nlm.nih.gov/articles/PMC11337062/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adapted graph coordinates, timing analysis and simulations. No endorsement implied.
