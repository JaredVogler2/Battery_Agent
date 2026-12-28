# What is new in the ageing studies?

**Review of A01–A65, including A07S and A33b** · [Claims](../claims.csv) · [Studies](../../projects/ageing/) · [Independent checks](ageing_audit.py) · [Source clock check](ageing_clock.py)

**The strongest paper would show which apparent ageing effects survive a change of measurement convention.** Combine A49 and A60–65 with the cutoff and calibration controls in A38–45. Comparing ordinary discharge rates at the same delivered charge exposes a large voltage loss in six Samsung histories. The effect is much less consistent in 33 sodium-ion histories. The new checks below show why the reader needs both results. The evidence supports a quantitative measurement paper. It supplies no new chemistry, demonstrated extension of life or clear apparatus invention.

Three findings emerged in this review. **Two apparently separate sodium anomalies line up within about five seconds on one reconstruction of the tester clock. All six Samsung threshold leads can disappear under the independent meter errors used elsewhere in the repository. The positive pooled sodium result depends strongly on which test histories are included.** These are retrospective sensitivity checks on existing data.

## 1. Two anomalies may share a recording problem

The [forecast audit](../../manuscripts/forecast-timing/) found an extreme miss in file 9496. The [sodium rate study](../../manuscripts/sodium-rates/) found its only clear negative voltage-gap change in a different cell, file 9494. The papers flag each separately. I checked six original text exports in the [Bahrke data](https://doi.org/10.14459/2026mp1840745) against the archived hashes, including the neighboring visits. Both exceptions have the same tester prefix **1282**, a repeated sample ID, a state change from 1 to 4 and a backward step counter. These are uncommon events in the respective [arrival and reference](../../projects/ageing/results/availability_checks.csv) and [rate](../../projects/ageing/results/sodium_rate_audit.csv) audits. Those audits partly overlap.

| File and cell | Step and sample | Counter rollback | Start timestamp plus elapsed time, 7 March 2025 | Header duration minus final elapsed time |
|---|---|---:|---:|---:|
| 9494 · MJBRe021 · CH05 | C/20 discharge 56, ID 33674 | 1.828 mAh | 11:17:11.53 | +3701.91 s |
| 9496 · MJBRe077 · CH24 | Arrival discharge 11, ID 918 | 8.331 mAh | 11:17:06.61 | +3098.76 s |

These estimated event times differ by **4.93 s** despite starts nearly 43 hours apart. Header times have whole-second precision. The large discrepancies in the last column are absent from the four neighboring controls (−13.3 to +47.7 s). Anchoring to the **end** headers instead places the events at 12:18:53 and 12:08:45. There is no verified common clock. Check for a shared interruption, buffering or restart in the native instrument logs. No actual outage, simultaneity, charge loss or instrument fault is established.

**A second, independent diagnostic of 9494 uses its voltage shape.** Compare the preceding C/20 discharge, 9386, to 9494. Integrating the measured current gives 1146.212 versus 1092.304 mAh. Shift the earlier curve forward in delivered-charge coordinates by the difference, evaluating the earlier voltage at $q+53.908$ mAh against the later voltage at $q$. This aligns discharge ends without fitting the interior voltages. The repeated ID occurs near 96.7 mAh.

| Comparison to preceding curve, mean absolute voltage difference | 20–89 mAh | 120–499 mAh | 500–999 mAh |
|---|---:|---:|---:|
| Aligned at start | 0.28 mV | 78.50 mV | 105.63 mV |
| Aligned at end | 82.51 mV | 0.65 mV | 0.65 mV |

The best alignment changes across the discontinuity. In adjacent control 9339→9386 the analogous shift is only 0.772 mAh and all six errors are below 2 mV. For 9496, arrival energy integrated from current and voltage is 1.065 Wh, bracketed by 2.076 and 2.086 Wh on visits 9360 and 9552. This resembles a break in the recorded history. End alignment uses an observed outcome, so it cannot recover missing data, prove a mechanism or serve as an advance forecast. The 53.908 mAh displacement greatly exceeds the counter rollback. Keep the original records and screened comparisons. Avoid treating these as independent physical failures or assigning the only clear sodium decline to chemistry.

[Six-file measurements and controls](ageing_clock.json) · [Replay](ageing_clock.py). The comparisons use right-endpoint sampling on step time, the first voltage interval covering each integer mAh and retrospective windows away from the break. Only the six named files were reread in this check. Clock alignment and profile matching were exploratory, with no statistical significance test.

## 2. A rate-dependent lifetime lead can vanish while voltage loss remains

In [A46–50](../../manuscripts/rate-visits/) the event is the first of two consecutive retained visits strictly below 80% of **that rate's own** initial energy. Recomputing from [trace integrals](../../projects/ageing/results/rates_audit.csv) and [matched schedules](../../projects/ageing/results/rates_visits.csv) gives the following 0.5C event label minus 2C event label. A negative number means 0.5C crosses first. These labels include diagnostic cycles.

| History | Observed lead | Least lead, independent errors | Fraction of error allowance where strict lead can first fail | Guaranteed lead with constant biases |
|---|---:|---:|---:|---:|
| BCNP1s | 113 | −37 | 30.7% | 113 |
| BOOST | 112 | −75 | 48.8% | 112 |
| CC | 113 | 0 | 68.9% | 113 |
| CC2 | 113 | −37 | 52.6% | 113 |
| NEGPulse | 75 | −38 | 37.6% | 75 |
| RESTPulse | 112 | 0 | 53.0% | 112 |

**Why the assumptions matter.** For current magnitude bias $a$, voltage bias $b$, duration $h$ in hours and $Z=\int V\,dt$, the adjusted energy is

$$
W'=W+aZ+b(Q+ah).
$$

Use ±24 mA and ±2 mV on the fixed logged endpoints. All currents and voltages stay positive. To make 0.5C cross as early as possible, maximize its initial energy and minimize every later energy. Reverse both choices at 2C. These corners are jointly attainable on distinct discharges, also under independent per-sample errors. Bisect a common multiplier on both allowances to find the loss of strict order. These are possible perturbations, without any probability assigned.

For constant additive errors shared through time at each rate, each difference $W'_j-0.8W'_0$ is affine in either bias holding the other fixed. Its extrema lie at the four corners. Bounding each visit this way preserves the entire nominal lead, even allowing different constant biases at each rate. Thus the unknown **stability** of calibration matters. The [original protocol](https://borealisdata.ca/api/access/datafile/646538) specifies full-scale accuracy for four cells and gives the test order. The [updated README](https://borealisdata.ca/api/access/datafile/880402) adds two cases. Neither establishes independent drift of that size. The paper correctly presents A47 as observed. Withdraw any interpretation that its strict order is guaranteed across calibration models.

**A49 survives this challenge.** Reassembling the four 1.50 Ah [prefix bounds](../../projects/ageing/results/rates_prefix.csv) per cell gives conservative final-minus-initial growth of **95.09–159.70 mV** in the 0.5C minus 2C mean voltage gap. The [prefix proof](../../projects/ageing/scripts/charge_prefix.py) permits every possible partial last interval and exchanges uncertain charge toward the lowest or highest voltages first. This is a valid continuous knapsack argument. The contribution is its use on matched battery histories. Common delivered Ah removes a changing tail, but leaves different starting state, heating and rate order.

[A45](../../manuscripts/window-transfer/order.md) asks a different question, Wh versus Ah on a **single** 1C trace. Its joint bounds correctly reuse current in both totals. I reproduced the two feasible ties at labels 1010 and 710 from [the proposed changes](../../projects/ageing/results/duque_witness.csv). Its extra strict case CC2 depends on just 0.00105 Wh of certified margin at the first candidate. A useful contribution is distinguishing this joint comparison from independent-rate comparisons. The proof gives sufficient certificates, with no claim to solve every possible ordering.

## 3. The sodium average hides unlike populations

I recombined the [individual 0.50 Ah windows](../../projects/ageing/results/sodium_rate_windows.csv) using the [primary endpoints](../../projects/ageing/results/sodium_rate_final.csv), second C/2 repeat, ±1% gain per trace and ±2 mV. The start allowance permits independent skips on each of four traces. The subgroups below were selected after reading the results. They describe the ageing schedules, while the diagnostic rate pair stays fixed.

| Histories | Mean change | Meter bounds at fixed start | Lower bound with 10 mAh skips | Clear increases with skips |
|---|---:|---:|---:|---:|
| All 33 | +53.22 mV | +29.68 to +76.78 | −1.71 mV | 7 |
| 12 cycled over 0–100% | +125.70 mV | +100.77 to +150.70 | +66.40 mV | 7 |
| Other 21 | +11.80 mV | −10.94 to +34.53 | −40.63 mV | 0 |

The 12 full-range histories contribute about **86% of the summed nominal increase**. The [original paper](https://mediatum.ub.tum.de/doc/1861435/1861435.pdf) §§2.4 and 3.3, Table 4 and Fig. 6 already report stronger degradation under full-depth cycling and use the second capacity repeat. A new causal depth-of-discharge claim is unwarranted. Histories differ in duration, support, prior load and selection. Seven serials end before their last raw export.

The [A60–65 paper](../../manuscripts/sodium-rates/) gives an interesting transferable **reporting quantity**. How much independent movement of starting charge erases the sign? The partition into polygons at cumulative-charge knots is sound. Within each polygon the work ratio at a convex combination is a denominator-weighted mean of the vertex ratios. Feasible sets nest as the skip allowance grows on fixed pairs, justifying bisection. The [9.45 mAh bracket](../../projects/ageing/results/sodium_rate_registration.csv) is consistent with the independently recombined zero and 10 mAh results. I did not rerun the full trace-level bisection. The threshold describes a particular mixture and error model. It is neither a measured offset nor an instrument specification.

## 4. Which other claims deserve space?

| Work | Novelty assessment and corrections |
|---|---|
| [A01–03 archive audit](../../manuscripts/archive-audit/), [A04](../../projects/ageing/POLARIZATION.md) | Useful reusable inventory. [Barua et al.](https://scispace.com/papers/predictor-structure-modulates-validation-inflation-and-cell-4j0ta6dfwn2h?utm_source=chatgpt&utm_medium=tool) already compare within-cell and held-cell SOH errors. I reproduce 42.826% conditional duplicate overlap and 99.9959% serial overlap under hypothetical 80% assignment. The separate 130-record pilot gives 50.00 versus 42.86 mAh nearest-neighbor MAE. Repartitioning changes the effect. The cold ridge and added transient tests failed. These are current-capacity tests, with no proof of leakage by the source authors or prediction of lifetime. |
| [A05–06 calendar checks](../../manuscripts/calendar-checks/) | Check-up effects precede this study, e.g. [Christophersen et al.](https://doi.org/10.1149/1.2201473). The potentially new observation is how strongly two short initial rests alter the additional NoCU comparison, +2.56 to −2.24 points of available fraction. The capacity difference shrinks from −1.21 to −0.38 points on shared tester transitions. Tester and cell selection preclude causation. |
| [A07 and A07S](../../projects/ageing/VOLTAGE_LIMITS.md), [A08–15](../../manuscripts/energy-transfer/), [A11](../../projects/ageing/HISTORY.md), [A16–17](../../manuscripts/forecast-timing/) | Interpolation, persistence and prior-residual correction are routine. Worth reporting together are the six overestimates concentrated in two incomplete histories and the retrospective screen hiding a 1.037 Wh miss. Distinguish pre-recharge energy from standardized post-charge capacity. Include the clock discrepancy above. |
| [A18–23](../../manuscripts/intermittent-energy/), [A20](../../manuscripts/rate-change/), [A24–27](../../manuscripts/chemistry-transfer/) | [Steger et al.](https://doi.org/10.3390/en15217902) already model current-dependent energy. The two-rate estimate wins on four CY cells at additional temperatures but fails the [Rehm](https://doi.org/10.1016/j.jpowsour.2025.236290) HAKADI and HAIDI transfers. Useful negative benchmark. Retire any cross-chemistry recommendation. |
| [A28–30](../../manuscripts/rest-information/), [A31–32](../../manuscripts/a123-ageing/) | [Che et al.](https://scispace.com/papers/enhanced-soc-estimation-for-lfp-batteries-a-synergistic-1s6c2udh0es3?utm_source=chatgpt&utm_medium=tool) already exploit short LFP relaxation for charge estimation. Rechecking [HAIDI outcomes](../../projects/ageing/results/chemistry_inputs.csv) gives 22/24 files with indistinguishable exact final voltages forcing >0.25 Wh error. On matched targets at ±1 mV it is 0/24 at 10 s and 24/24 at rest end. The midpoint/half-range proof is elementary. Early predictions equal the position control 449/456 times and fail to transfer reliably to A123. Every physical rest remained full length. |
| A33–33b, [A34–38](../../manuscripts/capacity-energy/) | The [register](../claims.csv) records failed trend controls. Preserve their owner-review status. Withhold claims that drift correction improves practical reliability. A36 had zero eligible same-visit forecasts in the proposed direction. The reversed A37 improves on persistence but Ah alone and discharge A alone edge it out. [Rest forecast](../../manuscripts/rest-forecast/), [rounded times](../../manuscripts/rest-forecast/rounded.md) and [diffusion](../../manuscripts/rest-diffusion/) reuse A123 histories for a different voltage target. Count three LFP serials throughout. |
| [A38–45](../../manuscripts/window-transfer/), [moving cutoffs](../../manuscripts/cutoff-sensitivity/) | [Dubarry, Harris and Wittman](https://scispace.com/papers/a-mechanistic-investigation-of-the-relationship-between-b2bwciv02ccw?utm_source=chatgpt&utm_medium=tool) already address divergence of energy and capacity retention. More specific is the supported sign reversal between full and matched means. At ±1% gain and ±1 mV, 88/220 A123 traces survive a moving 2.51 V cutoff and 18 at 3 V. At 2.50 V the perturbed stops lack support. Unsupported is distinct from disproved. Fixed endpoints, moving first passage and physical control changes need separate claims. |
| [A50–53](../../manuscripts/rate-visits/thermal.md), [A54–59](../../manuscripts/shared-windows/) | [Multirate tests](https://scispace.com/papers/effects-of-temperature-and-mechanical-load-on-li-ion-battery-p1udd4sm9p63?utm_source=chatgpt&utm_medium=tool) and [loss decomposition](https://scispace.com/papers/an-efficient-and-chemistry-independent-analysis-to-quantify-4mc8d33jcq?utm_source=chatgpt&utm_medium=tool) have precedents. The local constraint and influence analysis is more distinctive. One suspect visit each drives the two unrestricted rejections. Reaggregating the projected coefficient intervals after the jump screen, 27/277 visits still exclude both signs through 10 mV/K. This bound is hypothetical and these are necessary conditions. Feasible intervals cannot verify a thermal model. |

## Decision and verification

Prioritize **one** empirical paper on alignment, calibration and discharge windows. Include the six-file timing check as a data-quality appendix. The archive split and failed transfers fit a benchmark release. Keep the frequentist unit at the cell or independently assigned history. Before a mechanism claim, obtain native tester state definitions and an independent clock, measure bias stability, counterbalance rate order, standardize top charge and compare at a prespecified common ageing horizon in independent cells. A general claim should survive both repeat choices and separately reported full and partial cycling ranges.

This review checks the Bahrke full text, the Duque [dataset](https://doi.org/10.5683/SP3/UYPYDJ) documentation and the repository methods and reductions. The linked SciSpace comparisons use abstract excerpts. Other references identify relevant work without a full-text priority search. This is a scientific assessment, with no exhaustive patent, publication or retraction search. No formal retraction is proposed. The failed or confounded interpretations identified above should stay out of abstracts and performance claims.

Run from the repository root using standard Python 3.11 or newer.

~~~sh
python3 -B research/novelty/ageing_audit.py
python3 -B research/novelty/ageing_clock.py
python3 -B research/novelty/ageing_clock.py --raw /path/to/unpacked/flat/text/files
~~~

The first checks the bundled reductions independently of the original analysis code. The second checks the saved six-file reduction. The last replays the six original exports and verifies SHA3-512 against the input manifests. Alternatively `--web` requests only those six files from the public TUM archive. [Original reproduction directions](../../projects/ageing/REPRODUCE.md) cover the larger studies.

**Attribution.** Adapted from J. Bahrke et al., [TUM](https://doi.org/10.14459/2026mp1840745), and M. Rehm et al., [TUM](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Samsung calculations and tables adapt J. da Silva Duque, P. J. Kollmeyer and M. Naguib, [Borealis v2.0](https://doi.org/10.5683/SP3/UYPYDJ). A123 summaries derive from P. G. Anselma, P. Kollmeyer, J. Lempert and Z. Zhao, [Borealis v1.1](https://doi.org/10.5683/SP3/23MFNE). The two Borealis adaptations retain [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes include new clock comparisons, integration, alignment, stratification and error bounds. No endorsement implied.
