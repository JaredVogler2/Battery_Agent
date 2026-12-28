# Was the bypass connected for part of the run?

F16 · 28 December 2026 · [Prior questions](plan.md) · [Proof and uncertainty](proof.md) · [Original discharge study](../contrast/) · [Sources](../SOURCES.md)

**A weaker steady load fits one anomalous record much better than a single connection or disconnection of the specified resistor.** In cell 53 of [Cui et al.](https://doi.org/10.1016/j.patter.2023.100732), cycle 24 is assigned 30 Ω. A continuous bypass at this resistance would draw **293.05 mAh** between 4.00 and 3.50 V. Compared with the preceding ordinary discharge, the measured upstream charge fell by **155.73 mAh**. Did someone connect the resistor halfway through?

A single switch would put nearly all the change in one part of the curve. The difference builds up throughout the discharge. A fixed 17.99 mS load (about 56 Ω) fits all eleven markers within **2.97 mAh** after allowing a common starting offset. One switch at 30 Ω needs **33.31 mAh**. These are errors on the difference in cumulative charge per marker. The qualitative question arose after inspecting the records. **We cannot infer a 56 Ω resistor, switching or a defect.** Temperature, polarization, accessible charge, ageing, recording, assignment and wiring are all plausible contributors.

![Eleven points follow a nearly straight line. A one-switch curve has a large elbow. Error falls as the allowed switch count rises.](switches.svg)

## What the observation can and cannot exclude

* **Central readings.** Allow ±5% on resistance, an unknown offset in charge and an arbitrary nonnegative amplitude for a voltage displacement at conducting markers. At one switch the minimum stays **33.3062 mAh**. With at most nine switches the exact minimum is **3.1042 mAh**. Ten switches suffice for zero error. Thus fitting as closely as a smaller steady load takes ten or more transitions *under these assumptions*. The margin over the steady fit at nine is just **0.138 mAh**. Replacing the current integrals by nominal current times elapsed hours gives 32.7370, 3.2835 and 0 mAh, versus 3.0869 for a steady load. These use the same waveform. [Exact calculations](audit.py) · [Independent numerical optimization](milp.csv)
* **Measurement error.** The earlier assumed ±3 mV threshold error and widened current and quadrature allowances reduce the one-switch bound to **7.44 mAh** if allowed independently at every cumulative marker. Keeping track of increments raises the lower bound to **10.22 mAh**. If the entire threshold uncertainty is one shared bias on both discharges, this bound rises to **30.57 mAh**. A common bias up to 2.6 mV plus independent errors up to 0.4 mV still gives **28.28 mAh**. At 2.5 plus 0.5 the proof gives **27.59**. These last two values are sufficient lower bounds at two settings, with a fixed total 3 mV. They do not identify a sharp sensor specification. [Resolution study](resolution.csv)
* **How large are errors elsewhere?** Fit continuous nominal loads with just a free charge offset. For the other 18 cells at the same nominal 30 Ω, the maximum error per marker ranges from 9.41 to **27.72 mAh**. None reaches 33.31, and 16 exceed 10.22. In the other 511 dynamic comparisons after removing both unusual records, the median is 4.73 and the maximum is **50.74**. Four exceed 33.31 and 100 exceed 10.22. Varying rates, correlated errors and retrospective selection preclude a calibrated confidence statement. [Comparison data](constraints.csv)
* **Model dependence.** A signed voltage displacement present even at off markers can lower the one-switch error to **20.08 mAh** at nominal resistance. Neither this alternative nor the instantaneous active model captures general polarization or memory. In the other direction, a binary circuit switching fast enough can approximate a continuous weaker load arbitrarily closely. [Fits and reconstructed events](paths.csv)
* **Cell 46** at the 50 Ω assignment is different. The measured difference is only 1.62 mAh against 169.50 mAh nominal. An always-off model with a starting offset fits within 2.95 mAh. Continuous nominal conduction with only an offset needs 83.94 mAh. The stronger [earlier audit](../contrast/#a-failed-20-ms-positive-control-under-a-stated-error-budget) tested alternative displacements and intermittent exposure. Here, even with ±5% on resistance and the widening that preserves increments, a continuous load with a nonnegative active shift needs at least 47.90 mAh.

## Can charging resolve the issue?

For each test compare with the latest preceding nominally ordinary run of the same cell. The additions of at least 10 mS account for 75 of 405 dynamic comparisons on NCM811 and 20 of 108 on NCM523. The table shows the mean absolute error in mS **on those additions**, without clipping or using the label to set the estimate. A smaller value is better.

| What enters the estimate | NCM811 | NCM523 |
|---|---:|---:|
| Charge remaining at 3.90 V | 25.34 | 53.56 |
| Same, allowing a longer charge taper | 14.90 | 42.26 |
| Charge from 3.90 V through the return to 3.50 V | 4.90 | 16.80 |
| Discharge start to 3.50 V | 3.60 | 3.46 |
| Same, correct for taper and end voltage displacement | 2.66 | 3.22 |
| Metered discharge between 4.00 and 3.50 V | 1.28 | 2.35 |
| Time between the two discharge states | **1.25** | **2.32** |

[All estimates](cases.csv) · [Scores and coverage](scores.csv) · [First reference](fixed.csv) · [Entry sweep](entry.csv) · [Pulse corrections](corrections.csv) · [Residuals](shifts.csv) · [Other cells](checks.csv)

The charge-through-return model should cancel a mismatch at the top of charge. But the two outer voltage states depend on load and history. The choice of entry point matters. Starting at 4.05 V gives 3.10 and 9.91 mS. None of the ten tested entry voltages beats the two-discharge-marker estimates on either group. Whole-cycle net charge per voltage exposure, without reference subtraction, gives 3.14 and 3.50 mS. On the **constant-current** NCM811 and NCM523 tests the whole-cycle method gives 2.92 and 1.70 mS, while the plain return loop gives 23.30 and 31.48. Some straight crossings are missing. A different random profile on one cell gives a maximum error above 10,000 mS for direct discharge crossings. Repeated load alignment matters.

At the two unusual episodes, including both first-order corrections, **7 of 18** other same-dose charge residuals match or exceed cell 46's magnitude and **4 of 18** match or exceed cell 53's. On the discharge segment **zero of 18** do so in each comparison. Using charge and discharge together leaves three and one. The charging check is too noisy to resolve either case. An extra sensor in a separate circuit is essential for attribution.

## Next physical test

Run an instrumented comparison on a suitable laboratory cycler with protected independent electronic load and a separate calibrated branch-current channel. Use normal approved operating limits for the cells. Match waveform phase, initial state and thermal history. Randomize verified ordinary, steady, one-transition, rapidly toggled and continuously weaker controls at matched integrated branch charge. Keep the true current, switch log, measured load and condition hidden from the analyst. Record repeated unchanged controls and measure both common and differential voltage errors. Set a per-marker error allowance on separate cells before testing. On new cells score the fraction of true event counts wrongly excluded, the strength of the lower bound, and abstentions by condition. A false exclusion on a verified in-budget control defeats the model or its implementation. An uninformative bound across most tests defeats its practical value. These comparisons do not qualify a short-circuit alarm.

## Replay

Use Python 3.11+ in this folder. The offline test reconstructs all core tables and the figure from derived data. For an independent mixed-integer check install SciPy with HiGHS and run the second command.

~~~sh
python3 -B test_loop.py -v
python3 -B oracle.py
~~~

To re-extract from [Cui et al. V1.0](https://doi.org/10.5281/zenodo.7703318), set `CUI_SOURCE` to the root described in [the manifest instructions](../SOURCES.md) and install NumPy and openpyxl. Run the tests here and the parent [contrast extraction](../contrast/SOURCES.md). We use [source hashes](../source.csv) and [random-profile hashes](../random_source.csv). No raw time series are redistributed. The pulse summaries and integrated charge tables are derived measurements. [Related patent claims](../contrast/SOURCES.md#prior-work) already cover capacity alignment, timing and older profile comparisons. The conditional switch-count calculation is a research result. Priority and patentability are unestablished.
