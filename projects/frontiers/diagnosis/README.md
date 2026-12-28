# Can a falling rest voltage identify microscopic battery damage?

[Read the F06 follow-up](next/) · [All five follow-ups](../round-two.md)

**Frontiers track 1 · 28 December 2026 · Exploratory diagnostic study**

[Plan](PLAN.md) · [Analysis](diagnosis.py) · [Follow-up](followup.py) · [Counts](counts.csv) · [Individual decisions](cases.csv) · [Continuous drift checks](alternatives.csv)

**A diagnostic should first pass a simpler test. Can it distinguish a persistent voltage decline from ordinary recovery after charging?** On 229 of 248 archived rests, the same readings admit both zero persistent drift and 1 mV/hour of decline, with ±0.1 mV per reading. Both explanations include relaxation. The result uses every available two-minute reading through one hour. More frequent sampling alone cannot always solve this problem, even under a simplified temperature-independent model.

The historical records have no matched microscopy or independently measured parasitic current. This analysis tests distinguishability, without estimating damage prevalence, identifying specific defects or evaluating a trained detector.

## What terminal voltage can identify

Suppose a cell at rest has equilibrium voltage $U(z)$ at fractional charge $z$. Assume a constant parasitic current $I_p$ in mA and an accessible capacity $Q$ in mAh. Time $t$ is in hours. The equilibrium contribution is $U(z_0-I_p t/Q)$. Scaling $I_p$ and $Q$ by the same positive factor preserves the entire trace, even if $U$ is known and nonlinear. A synthetic 1000 mAh cell losing 1 mA and an 800 mAh cell losing 0.8 mA have identical normalized depletion. Reduced accessible capacity could have many causes.

For locally linear $U$ with slope $S$ in mV per unit charge fraction, model the post-charge voltage in mV by

$$
V(t)=b-dt+\sum_j a_j e^{-k_jt},\quad
d=S I_p/Q,\quad a_j\ge0,\quad k_j>0,\quad \sum_j a_j\le M.
$$

Fit $b$ freely. The rates can differ between competing explanations. A fall of 1 mV/hour would correspond to 1 mA only for particular parameters such as $S=1000$ and $Q=1000$. On a plateau $S$ can be small. Hysteresis, temperature, varying side-reaction rates, mixed-sign polarization and meter drift can all break this interpretation. Loss of active material, lithium inventory loss, microcracks and internal electronic leakage are distinct phenomena. A drift term alone cannot distinguish them.

## A sharp synthetic obstruction even with continuous observation

Compare a **pure line** dropping $D$ mV over a complete interval of length $T$ with a **pure relaxation** having at most $M$ mV at its start. Each has a free offset. For $0<D/M\le1-e^{-1}$ the smallest possible uniform distance is $B/2$, with

$$
m=D/M,\quad K=-\log(1-m),\quad u_* = \log(K/m)/K,\qquad
B=M(1-e^{-Ku_*}-m u_*).
$$

A single exponential of amplitude $M$ and rate $K/T$ attains this. Thus a common set of readings is possible exactly when the per-reading tolerance $\delta\ge B/4$ in this continuous comparison. The two factors of two come from centering by the free offset and from splitting the remaining discrepancy across the two error allowances. Discrete readings may hide larger differences. With nuisance relaxation on both sides this obstruction remains sufficient for ambiguity, without claiming sharpness for that larger problem.

**Proof.** Use $u=t/T$ and write $z$ for the relaxation's total drop divided by $M$. Each unit mode dropping fraction $x$ over the interval has dropped $h_u(x)=1-(1-x)^u$ at $u$. Add unused mass as $x=0$. Jensen's inequality for convex $h_u$ gives a drop at least $M h_u(z)$, attained by a single mode. The drop less the line's drop is concave in time, so its minimum is an endpoint, $M\min(0,z-m)$. For $z\ge m$ its range is minimized at $m$ by monotonicity of $h_u$. For $z\le m$, $h_u(z)-z$ is nonincreasing because $u(1-z)^{u-1}\le u e^{1-u}\le1$. Therefore the smallest range also occurs at $z=m$. Differentiate in $u$ to obtain $u_*$. Shifting the baseline centers this range.

For $M=200$ mV and a 1 mV drop, the two continuous traces can share observations with only **0.157 µV** error per reading. At ±0.1 mV the ambiguity extends to a 24.497 mV drop. These ideal examples start at the beginning of the observation window. The archive below omits the first two minutes while still enforcing the cap at the *start of rest*. Extrapolating the local model to day-long rests would need independent justification. Without a finite cap the exponential can approach a line arbitrarily closely on any finite window by increasing its amplitude and decreasing its rate.

## Actual post-charge voltage records

Reused the seven January and April channel files underlying [C14–16](../../../manuscripts/voltage-compatibility/), previously examined with $d=0$. The 248 rests contain 7,438 available readings near minutes 2, 4, …, 60. Use actual timestamps and leave the two missing interior readings absent. Each comparison uses the same observations and $M=200$ mV at rest onset. A shared reference subtraction is absorbed into $b$. Tolerances apply to the original readings individually. These are scenarios, without archived calibration evidence for the assumed precision or the amplitude cap.

| Allowed error per reading | Alternative drift (mV/h) | Both fit | Only zero | Only alternative | Neither |
|---|---:|---:|---:|---:|---:|
| 0.05 mV | 1 | 91 | 43 | 2 | 112 |
| 0.1 mV | 0.1 | 234 | 0 | 0 | 14 |
| 0.1 mV | 0.5 | 234 | 0 | 1 | 13 |
| **0.1 mV** | **1** | **229** | **5** | **1** | **13** |
| 0.1 mV | 2 | 83 | 151 | 2 | 12 |
| 0.1 mV | 5 | 34 | 200 | 2 | 12 |
| 0.25 mV | 1 | 240 | 0 | 0 | 8 |

The primary ambiguity includes 62/69 January fast, 100/107 January slow and 67/72 April observations. Within the model, convex combinations of two admissible curves fit every intermediate drift with the same tolerance. Hence each of these 229 rests admits the **full interval from 0 to 1 mV/h**. The five zero-only rests exclude every drift at least 1 mV/h. Both statements allow unknown spectra. The 34 fitting both zero and 5 mV/h are a control against treating every large decline as evidence of leakage.

### Follow-up on the 14 zero-drift exceptions

After scoring, allow any $d\ge0$ under the primary assumptions. Ten of the 14 cannot be rescued by **any** constant decline. The other four are consecutive observations from a single January slow channel, CH14, in the highest reconstructed charge bin. The certified minimum feasible drifts in mV/h lie in $(7.2,7.3]$, $(5.2,5.3]$, $(1.2,1.3]$ and $(0.1,0.2]$ for IDs 98 through 101 respectively. With $M=302$ mV [C14's zero-drift checks](../../charging/results/compatibility_cases.csv) already fit all four at the same tolerance. The apparent need for persistent loss therefore depends on an independent bound on initial polarization. This grouping is retrospective. See the [charge-history anomaly](../../../manuscripts/pulse-accounting/) before interpreting the high bin. Repeated observations share histories and do not supply independent cell-level replication.

## How to check the decisions

Time is represented in 0.0001 s ticks $n_i$ and the adjusted response is $z_i=y_i+d t_i$. For each proposed drift the numerical search minimizes uniform residual over a grid of positive modes, refining near the decision boundary. It proposes witnesses only.

* **Fit.** Each mode is stored as an integer survival numerator over $10^{18}$ per tick and an integer amplitude over $10^{10}$ mV units. Enclose each power by outward integer rounding at each multiplication. Check the cap and that the range of $z_i$ minus the mode sums is at most $2\delta$. Any point in the resulting intersection of baseline intervals works.
* **Exclusion.** For any contrast with $\sum c_i=0$ a necessary condition is
$$
c^T z\le\delta\sum_i|c_i|+M\max\left(0,\sup_{0\le x\le1}\sum_i c_i x^{n_i}\right).
$$
  A continuous distribution also satisfies it by integration. Subdivide $[0,1]$ and bound each signed term by its favorable endpoint. A second bound on $[l,r]$ is the larger endpoint value of the sum plus $(r-l)^2\sum_{c_i<0}|c_i|n_i(n_i-1)r^{n_i-2}/8$, by the linear interpolation error bound. Endpoint values use the same outward rounding. Only a strict violation across the complete interval permits exclusion. A contrast excluding zero with $c^Tt\ge0$ excludes all $d\ge0$.
* **Minimum drift.** For each reported bracket the left endpoint is excluded and the right has a fit. Feasibility is convex in $d$, so a fit below the left endpoint would contradict its exclusion. The closed rate interval with limits included and the free offset give the same feasible set here because constant and zero columns are redundant at positive observation times.

[Witnesses](witnesses.jsonl) contain one row per rest and drift with ID, drift in tenths of mV/hour, mode pairs and integer contrast. [Follow-up witnesses](alternatives.json) use ID, upper endpoint in tenths or null for all-drift exclusion, mode pairs and contrast. Every one of the 4,464 fixed-drift decisions resolved. All 744 zero-drift decisions match C14's independently implemented checks.

From this directory, the first three commands use only Python 3.10+ standard-library code. The optional last two replace the numerical proposals using NumPy and SciPy HiGHS and check the same saved conclusions. Candidate supports may vary across solver versions.

```sh
python3 -B diagnosis.py
python3 -B followup.py
python3 -B test_diagnosis.py
OPENBLAS_NUM_THREADS=1 python3 -B diagnosis.py --search
OPENBLAS_NUM_THREADS=1 python3 -B followup.py --search
```

## Decision and independent tests

Reject a microscopic attribution from this voltage feature alone. A decisive test would use held-out cells with independently calibrated polarization limits, measured temperature, charge-loss accounting and blinded damage labels from microscopy or tomography. Include intact controls and compare equal histories at matched charge fraction. Direct microstructural labels are needed to distinguish causes of reduced accessible capacity.

An idealized second measurement illustrates the information required. If independent charge accounting bounds lost charge over $T$ by $[0,H]$ and separately establishes $S/Q\le g$, a proposed constant loss drift must satisfy $dT\le gH$. A lower bound exceeding this product rules out that interpretation even if voltage fits. The charge bound must capture internal depletion. A zero terminal current reading during rest is insufficient. In a separate matched-state linear experiment, exact slopes under two known currents would satisfy $d_j=g(I_j+I_p)$. Their difference identifies $g$ if currents differ and then $I_p$ if $g\ne0$. This assumes isolation of the equilibrium contribution and equal reaction conditions. It still does not separate $S$ from $Q$ or identify a microscopic mechanism.

## Provenance and related work

* Dubarry, Truchot and Liaw, [Synthesize battery degradation modes via a diagnostic and prognostic model](https://doi.org/10.1016/j.jpowsour.2012.07.016), and Edge et al., [Lithium ion battery degradation: what you need to know](https://doi.org/10.1039/D1CP00359C), provide diagnostic and mechanistic context. The model here deliberately reduces those mechanisms to a scalar drift and an uncertain relaxation spectrum. No priority claim.
* Attia et al., [Closed-loop optimization of fast-charging protocols for batteries with machine learning](https://doi.org/10.1038/s41586-020-1994-5). Source [January archive](https://github.com/petermattia/battery-parameter-spaces/tree/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/Validation/Overpotential%20analysis) and [April archive](https://github.com/chueh-ermon/battery-fast-charging-optimization/tree/0068fd0136bcd65884f5cd94b2b967c1ba73a668/figures/SI/cell_char). April CH33 is under unused. Earlier archive and publication repository differ. No general redistribution permission is assumed.
* [Source notes](../../charging/SOURCES.md) and [raw replay](../../charging/REPRODUCE.md#aged-cells-and-forecast-limits). This directory reads the existing hash-checked centered changes and timing deviations in [C10](../../charging/results/ambiguity_samples.csv) and [C12](../../charging/results/timing_samples.csv), and stores new model results only. [C17–19](../../../manuscripts/voltage-mechanisms/) studied temperature and current history separately.
