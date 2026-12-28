# A weak shunt can hide behind a negative current

**F16 · Independent physical interventions · 28 December 2026**

[Plan before digitizing](PLAN.md) · [Derivations and limits](METHODS.md) · [Evidence, earlier claims and replay](SOURCES.md) · [Exact certificate](separation.py) · [Tests](test_reference.py)

**Two current readings are worth testing when the starting conditions vary.** In [Sazhin, Dufek & Gering](https://doi.org/10.1149/2.0431701jes), an external 3227 Ω resistor should draw about **1.30 mA** at 4.190 V. Yet after ten minutes at that voltage, the median current measured by the instrument was still negative. The cell was also relaxing. Using the shape of the recovery and a known 990 Ω run gave **0.328 mS** versus **0.310 mS** nominal. The unshunted run gave **0.044 mS**. Simply subtracting the reference also separated those runs.

This is a reanalysis of published curves on **one** cell, independent of the [earlier discharge studies](../). The load assignments were visible. No independent shunt-current recorder, repeated trials, microscopic short labels or new physical experiments are available. A second intervention report in a patent and a separate pouch-cell archive challenge transfer. They use different conditions.

![Four voltage-hold current traces and a separate mathematical stress test. A single current window can confuse two histories. Two weighted windows separate the assumed histories nearly as well as the best possible rule.](reference.svg)

## What the measurements support

The authors added three known resistors in separate runs on one Sanyo 18650SA and also tested it unshunted. Their subsequent voltage hold began **2.0 mV below** the prior terminal voltage in loaded runs and **4.3 mV below** it in the unshunted run. Relative to the start of the preceding relaxation, those holds began after approximately 691, 1070, 3011 and 3600 s respectively. Preparation time already carries information about the label. **600 s refers only to the hold.**

Each reading is the median of the preceding 60 s, estimated from PDF centerlines. Positive current flows into the cell and its parallel load. The targets are nominal external conductances. For the 600 s comparison, the 990 Ω trace is the designated reference and the other three are scored.

| Estimate in mS | 555 Ω | 3227 Ω | Unshunted | Largest absolute error |
|---|---:|---:|---:|---:|
| Nominal | 1.802 | 0.310 | 0 | |
| Direct current / voltage, clipped at zero | 1.111 | 0 | 0 | 0.690 |
| Reference subtraction | 1.764 | 0.393 | −0.284 | 0.284 |
| Reference subtraction, clipped | 1.764 | 0.393 | 0 | 0.083 |
| Reference shape at 300 and 600 s | 1.838 | 0.328 | 0.044 | 0.044 |
| Half the rise added to the second read, exploratory | 1.780 | 0.281 | −0.034 | 0.034 |
| Weighted reference difference at 240 and 600 s, exploratory | 1.826 | 0.336 | 0.005 | 0.026 |
| Direct at **4200 s** | 1.826 | 0.320 | 0.009 | 0.024 |

[All timings and signed errors](current_rows.csv) · [Weight and reference changes](swaps.csv) · [Two-standard rotations](dual.csv) · [Shape residuals](transfer.csv)

The paper already demonstrates detection by current reversal, stabilization and modeling. Here the reconstructed first positive vertices occur at about 300, 439, 767 and 2271 s in order of decreasing conductance. Even at **300 s**, simple reference subtraction correctly separates both loaded tests and the control at a retrospective 0.155 mS threshold. Our improvement concerns early **sizing** on these curves. We have no basis to claim faster detection than the original method.

## A precise question about the starting conditions

Could the *same weak load* still be distinguished if it occurred against a different current history? Subtract each nominal shunt current. Treat the four residual curves and their weighted averages as possible backgrounds. Compare no addition with an added 1.298 mA against **any** such background. This is a deliberately demanding mathematical test. The corresponding crossed experiments have never been observed here.

* Any one of 361 median windows ending from 240 to 600 s admits overlap. Even the best single window leaves 0.220 mA of overlap.
* The exact largest tolerable error radius over **all decision rules** on these windows is **0.361 mA per reported median**. At that boundary two cases can give identical reports. A weighted sum of only three medians achieves separation below the boundary.
* The simpler score $P=(4I_{600}-I_{240})/3$ reaches **0.357 mA**, nearly 99% of that limit, using a midpoint calibrated on the four histories. For sizing with only the 990 Ω reference use $1000/990+(P_{\rm test}-P_{990})/4.190$ in mS with currents in mA. This is the exploratory last 600 s row above. Its calibration and error tolerance differ from the four-history calculation.
* Remove the differently prepared unshunted history and a **single** window already allows 0.425 mA. This narrower set has **no measured unshunted control**. An experiment matching both initial voltage steps is more important than refining the weights.

[Exact bounds](hull.csv) · [Proof, assumptions and a separate slow-relaxation counterexample](METHODS.md)

## Where it fails

**The simpler comparator is more robust on the actual assignments.** Allowing independent errors on the current medians, relative clock offsets up to three seconds, ±1% reference resistance and ±0.1 mV divisor error, the original three threshold decisions survive to about **54 µA** per read with the shape method, **151 µA** with the rounded weights and **461 µA** with subtraction. At a half-stroke reading allowance of 241 µA only subtraction resolves all three. These are perturbation exercises, with fixed archived histories. The real measurement uncertainty is unknown. [Stress](stress.csv) · [Illustrative meter tradeoff](burden.csv)

**The weights do not transfer reliably.** Applying the rounded reference difference to the paper's separately aged cell gives **740 µA** against a reported **432 µA** total. It exceeds the 649 µA decision level. The authors' own partial-trace estimate was 456 µA. A half-rise shortcut happens to give 429 µA, but it misses the weak shunt at 240/480 s and flags the control at 450/900 s. [Age challenge](aged.csv)

**Other measurements favor ordinary readings.** In [McCoy's Fig. 2](https://patents.justia.com/patent/10295606), a reported 100 Ω load on one cell of five was tested after minimizing initial current. The ten-minute raw current separates the loaded trace from all four control traces by at least about **13 mA** under our image allowances. Weighting earlier readings reduces this margin. In [Sturm et al.](https://doi.org/10.4121/14060678.v1), even the apparent terminal resistance of a known 5 mΩ test varies from **2.54 to 5.01 mΩ** between windows beginning at 0.1 and 2 s. A nominal resistance alone cannot verify the instantaneous branch current. [Patent figure](grant.csv) · [Pouch measurements](extreme.csv)

## Decisive follow-up

Test the two-window score alongside subtraction and the original late-current read in a **blinded, crossed** archive. Require both voltage steps and comparable relaxation histories for every assigned load including open, with separate measured branch current, cell temperature and voltage. Keep whole cells and days out of calibration. Fix the 240/600 s weights and the 990 Ω reference before scoring. Count unresolved readings as failures. Abandon the extra window if, at equal total observation time, it fails to lower worst absolute sizing error across held-out histories without increasing missed additions or false alerts. Test transfer to aged cells separately. A successful external-load result still leaves the origin of internal self-discharge unknown.

**Disposition.** A reproducible challenge and a conditional bound worth independent testing. The cutoff, weights and uncertainty budgets are exploratory. The same artificial shorts already appear in a [2015 patent filing](https://patents.justia.com/patent/10036779). No safety decision, patentability, hardware performance or general fault detection rate follows.

~~~sh
python3 -B test_reference.py
python3 -B separation.py
~~~
