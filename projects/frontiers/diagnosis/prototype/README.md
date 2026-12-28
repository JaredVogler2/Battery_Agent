# When does pairing opposite battery rests give a misleading voltage decline?

**F11 · 28 December 2026 · Retrospective software prototype, exploratory**

[Plan and follow-up](PLAN.md) · [Inputs](paired.csv) · [Individual results](scores.csv) · [Group results](summary.csv) · [Sensitivity](controls.csv) · [Pulse triples](triples.csv) · [Tests](test_prototype.py)

**On 881 recorded pairs, a simple decline threshold produced 622 alerts using the post-charge rest alone and 22 after averaging the two polarities.** All 22 paired alerts came from the coldest included condition, 10 °C. In 20 of them different parts of the records contradict the assumed matched-relaxation model, even allowing *any* common steady decline or rise. The other two straddle the threshold. No pair produced a conclusive positive result under the primary screen.

The strongest anomaly is a **voltage drop that accelerates** during rest after charging. It recurs in all three HAKADI sodium-ion cells in the highest-current position at 60% and 75% nominal charge at 10 °C. An arbitrary constant loss slope cannot explain the curvature. We found this pattern after inspecting alerts. There are no independent leakage or damage labels. These are counts of model failures and changes of decision, with no estimate of false-positive rate.

## What was built and tested

[F01](../) found ambiguity between relaxation and a persistent decline in lithium-ion records. [F06](../next/) calculated how closely opposite relaxations need to match for worst-case discrimination. Here [a small implementation](prototype.py) accepts two timestamped voltage arrays, puts bounds on their common linear decline and declines to classify when conditions fail. It uses no fitted parameters. This tests transfer of the *assumptions* to another archive and other chemistries. The nominal error and mismatch limits are hypothetical engineering tolerances.

Rehm et al. recorded short discharge and recharge pulses, with the two pulses separated by approximately ten minutes. We compare rests immediately following each pulse. The pulse magnitudes match to within 0.22% in the included pairs. The two rests **start after different charge transfers and histories**, so the states of charge need not agree. Similar currents alone do not establish matched polarization or a common drift. The electrodes, operating point, temperature and open-circuit slopes may change. The earlier [pulse history](../../../../manuscripts/pulse-history/) and [rest diffusion](../../../../manuscripts/rest-diffusion/) studies address other portions or features of these records.

Use a threshold of 0.5 mV per 550 s, halfway between zero and an illustrative 1 mV decline per 550 s. The target is **6.55 mV/hour**, much larger than the 1 mV/hour decline considered in F01. The unguarded estimates use nominal 130 and 550 s readings with observed time differences, scaling the voltage drop to 550 s. For the pair sum the two drops and divide by the sum of the elapsed intervals before scaling.

| Product | Pairs | Paired alerts | Guarded below | Undecided | Rise only | Conflicting |
|---|---:|---:|---:|---:|---:|---:|
| CY sodium-ion | 272 | 0 | 185 | 69 | 18 | 0 |
| HAKADI sodium-ion | 306 | 20 | 188 | 63 | 23 | 32 |
| HAIDI lithium iron phosphate | 303 | 2 | 194 | 62 | 41 | 6 |
| All | 881 | 22 | 567 | 194 | 82 | 38 |

Paired estimates have median 0.050 mV per 550 s and 54 reverse alerts below −0.5. Charge alone has median 0.900 and three reverse alerts. One HAIDI paired result is only 0.000042 mV above threshold, within numerical input rounding sensitivity. All 20 HAKADI paired alerts have incompatible intervals. The two HAIDI alerts are undecided.

## Necessary interval for a common decline

For seconds $t$ since the last active sample and $x=t-0.1$ assume, in mV,

$$
V_c(t)=b_c-dt/550+R_c(x),\quad
V_d(t)=b_d-dt/550-R_d(x),\qquad
R_j(x)=\int_0^\infty e^{-kx}\,d\mu_j(k).
$$

Each spectrum is nonnegative with mass at most $M=200$ mV at $x=0$. The total variation of $\mu_c-\mu_d$ is at most $A=0.5$ mV, summing absolute masses after grouping identical rates. Even slightly displaced rates count separately. The uniform allowance per observed voltage is $\delta=0.1$ mV including rounding. No independence or averaging benefit is assumed. An arbitrary offset per trace cancels in differences.

Take the nine readings near 70, 130, …, 550 s. Write $T_i$ and $Y_i$ for the mean of the two elapsed times and the mean voltage at index $i$. To transport each relaxation to $T_i$ allow

$$
B_i=\frac{0.37 M|t_{ci}-t_{di}|}{2(\min(t_{ci},t_{di})-0.1)}.
$$

This uses $\max_{k>0} k e^{-kx}=1/(ex)$ and $1/e<0.37$. Linear drift already averages exactly at $T_i$. With $r=(T_i-0.1)/(T_j-0.1)$, for each $i<j$,

$$
\left|Y_i-Y_j-d(T_j-T_i)/550\right|
\le 2\delta+B_i+B_j+\tfrac A2 (1-r)r^{r/(1-r)}.
$$

The final factor is the largest possible change of a unit exponential, by differentiation in $k$. Also the discharge voltage drop minus $2\delta$ is a lower bound on the drift contribution over that arm's elapsed interval. The charge drop plus $2\delta$ is an upper bound on the corresponding charge-arm contribution. Intersect all bounds, widening differences by another $10^{-8}$ mV for floating arithmetic. The implementation treats saved timestamps as fixed. Unknown switching delays are a separate limitation.

Empty intervals flag conflict. Entirely negative intervals permit only a rise. For other intervals, compare both ends with the threshold, requiring strict separation. **Nonempty intervals are necessary conditions only.** Different windows might demand different spectra. Neither an interval containing zero nor a below-threshold decision establishes a healthy cell.

As an example, MRe032 at 60%, 10 °C, third pulse gives an unguarded paired estimate of 0.813 mV per 550 s. The mean voltage falls 10.9221 mV between 70 and 130 s alone. Across all windows the largest lower bound is 97.605 and the smallest upper bound is 0.441 mV per 550 s. Treat the reversed bounds as a reason to stop interpreting the estimate. To reproduce that decision from the saved changes, run here.

```python
import csv
from evaluate import parsed, sample
from prototype import estimate

with open("paired.csv") as f:
    row = next(r for r in csv.DictReader(f)
               if (r["cell"], r["temp_C"], r["soc"], r["rank"])
               == ("MRe032", "10", "60", "3"))
interval = estimate(sample(parsed(row, "d")), sample(parsed(row, "c")))
print(interval, interval.state())
```

## Sensitivity and negative controls

* Add a known linear decline of 1 mV per 550 s to both measured traces in software. Every interval must translate upward by exactly 1, confirmed by recomputing. 721 pairs then score above, but only **518** change from below to above, of which 512 initially allow zero. The added slope cannot repair a conflict. This checks algebra and sensitivity on realistic background variation. A physical leakage path could also change the background itself.
* At 1 mV/hour the target is 0.153 mV per 550 s. **Zero** pairs move from below to above. Even perfect matching cannot guarantee discrimination over this span. Two free-offset linear signals differing by less than $4\delta$ across the span can be centered to lie within $2\delta$ everywhere.
* At ±0.25 mV per reading the larger target also yields zero below-to-above changes. Starting at 190 s leaves seven conflicts and 392 changes. Starting at 10 s yields 212 conflicts. Restricting sampled rest current to ≤2 mA keeps 699 pairs and **all 38** primary conflicts.
* Among 183 complete triples at the same serial, temperature and charge label, with both polarities near 1:2:3 current ratios (±2%), 133 allow a nonnegative value in every pair separately. All 133 also have a common such value. This extra cross-current check finds no additional contradictions.
* With $A=400$ mV the matching requirement is vacuous given the two 200 mV caps. Three intervals still conflict and another 24 permit only a rise. These diagnostics do not require close spectral matching.
* Increase the primary $A$ to 0.8 mV. **All 20** HAKADI paired alerts still conflict. Yet this allowance already destroys worst-case identification. For $u=(t-0.1)/551$ over $[0,1]$, put a single 0.77 mV mode with decay $e^{-2u}$ on the charge arm under zero drift and on the discharge arm under unit drift, leaving the opposite arms empty. On either arm the difference up to an offset is $(551/550)u+0.77e^{-2u}$. Its range is 0.389744 mV by checking endpoints and its stationary point. Center and take midpoint observations to hide the difference within ±0.1 mV continuously. This synthetic counterexample concerns a class guarantee, not the measured pairs themselves.

## Follow-up finding · a model failure independent of the drift and mismatch

A positive exponential mixture plus any affine term must be convex. A negative one must be concave. Test the post-charge curve as recorded and the post-discharge curve after reversing its sign. For values $y_i$ in this orientation, the exact smallest uniform voltage error admitting *convexity alone* is

$$
\epsilon_* = \frac12\max_{i<j<k}\left(y_j-
\frac{(t_k-t_j)y_i+(t_j-t_i)y_k}{t_k-t_i}\right)_+ .
$$

Necessity follows from any chord and the three error boxes. For sufficiency take the lower convex hull of all upper box endpoints. At each sample its value is either the upper endpoint or an interpolated chord. The inequalities put it above the lower endpoints. The calculation uses integer time and voltage differences, with exact cross-products. This separate shape diagnostic includes the additional 10 s reading. It was not used to select the primary decisions.

Over all ten readings **six** charge curves require more than 1 mV per reading, versus zero discharge curves. Their decisive times are 10, 70 and 130 s. The same six cases occur on all three HAKADI serials at two nominal states, after the third recharge at 10 °C. Numbers are mV.

| Serial | Charge label | Drop 10–70 s | Drop 70–130 s | Minimum error | Floor with ±1 s |
|---|---:|---:|---:|---:|---:|
| MRe032 | 60% | 13.958 | 23.104 | 2.287 | 1.978 |
| MRe047 | 60% | 14.660 | 21.150 | 1.623 | 1.324 |
| MRe057 | 60% | 13.984 | 22.370 | 2.097 | 1.794 |
| MRe032 | 75% | 10.884 | 17.280 | 1.599 | 1.364 |
| MRe047 | 75% | 11.281 | 17.657 | 1.594 | 1.353 |
| MRe057 | 75% | 10.793 | 16.276 | 1.374 | 1.145 |

Allow each time independently within 1 s of nominal. The middle interpolation fraction ranges from $58/120$ to $62/120$, attained by moving both outer times together and the middle oppositely. Minimizing over those endpoints yields the final column. In the same product at the same charge labels the second drop is smaller in **all 102 other comparisons**, including the first two currents at 10 °C and all three current positions at the other five temperatures. The last pulse is also the highest, so order and magnitude remain confounded. Observed recharge currents at these two charge labels are actually larger in the warm third positions.

**Could the preceding discharge explain the bend?** Allow an arbitrary additional *negative* exponential spectrum already present 600 s before this rest, with summed absolute amplitude $H$ mV at that earlier time. Positive new modes and affine drift remain free. Each surviving mode has absolute second derivative at most $(2/(600e))^2$ per unit mass. Linear interpolation on adjacent intervals of lengths $l,r$ deviates by at most $lr/2$ times that derivative bound. Since $l,r\le62$ s the contribution to the half-chord statistic is at most $H(62\times0.37/600)^2$. Even taking the final column and ±0.1 mV voltage error, the six records require **at least 714 mV** of earlier summed negative amplitude each, up to a required lower bound of 1,285 mV rounded. This is conditional on freely decaying modes since that earlier time. It cannot exclude newly excited negative modes, temperature variation, changing rates or a measurement artifact. The archive does not bound that hidden amplitude directly.

## Decision

Use the implementation as a **consistency check** for recorded rests. Reject an autonomous voltage-only self-discharge or microscopic damage diagnosis on this evidence. Replicate the three-time curvature contrast on independent serials, matching charge state, measuring temperature through the transient, and separating pulse order from current. Test the decline screen with blinded, independently quantified depletion and intact controls. A zero reading of external current cannot supply that label. Neither this cold anomaly nor a persistent decline establishes plating or another specific mechanism.

## Inputs, provenance and replay

Mathias Rehm, Marco Fischer, Manuel Rubio Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, [Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025, [TUM data](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived elapsed times, voltage changes, current summaries and model tests from the three GEIS_RDC MATLAB tables. [Reader and source SHA-256 hashes](../../../charging/scripts/rehm_impedance.py). See also Dubarry, Truchot and Liaw on [degradation-mode diagnosis](https://doi.org/10.1016/j.jpowsour.2012.07.016) and Edge et al. on [mechanistic ambiguity in lithium-ion degradation](https://doi.org/10.1039/D1CP00359C).

Use six documented temperatures 10–45 °C, omitting two extra CY labels, and nine serials. [Extraction](extract.py) finds contiguous active runs above 0.3 A magnitude lasting 9.9–10.1 s. Match each discharge with the next qualifying pulse if positive, within 2% median magnitude, starting 600±1 s after discharge. In each rest require sampled magnitude ≤30 mA from 0.1 s through the final selected reading, first such sample by 0.25 s, gaps ≤61 s and nearest observations within 0.2 s of each nominal time. Unobserved intervals can contain disturbances. Of 958 candidate discharges, 75 lacked a following qualifying recharge, one failed spacing and one failed the charge clock. Because extraction required the added 10 s reading, we checked coverage remained identical to the original nine-reading selection. Rank counts successive qualifying discharges, not absolute C-rate.

In [paired.csv](paired.csv) d and c refer to discharge and charge. Ten integer times are in µs, drops relative to 10 s in units of 100 nV. [Scores](scores.csv) have drift bounds and slopes in mV per 550 s, shape tolerances and individual drops in mV. In [controls](controls.csv) added columns refer to the synthetic injection. Strict means at most 2 mA sampled in both rests. Repeated observations from the same serial do not constitute independent replication.

Run here with Python 3.11+, standard library for offline verification. Raw replay additionally needs NumPy, h5py and the three unmodified MAT files in one directory. Both scripts verify by default. Append `--write` only to regenerate tables.

```sh
python3 -B test_prototype.py
python3 -B evaluate.py
python3 -B extract.py /path/to/GEIS_RDC
```
