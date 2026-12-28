# What can missing charge tell us about a known battery bypass?

[Test complete histories against 65 CALCE workbooks and programmed bypasses](extension/) · [4,700 discharge-only holdouts](challenge/)

**F16 · 28 December 2026 · Retrospective validation with external resistors**

[Before scoring](PLAN.md) · [Secondary plan](EXTENSION_PLAN.md) · [Methods and proofs](METHODS.md) · [Sources, prior claims and replay](SOURCES.md) · [Anonymous readout](readout.py) · [Tests](test_validation.py)

**Similar missing fractions can mean very different leakage currents.** On ten held-out NCM811 cells, net charge divided by integrated voltage estimated the conductance of a known external bypass with **2.59 mS mean absolute error** over 50 cycles at 10–100 Ω. Even the best single nondecreasing conversion of lost fraction, granted all 50 answers in advance, could only reach **3.67 mS**. Elapsed time explains much of the advantage. Omitting the slowest cell reverses the comparison.

**Screening a cell of unknown status is a separate problem.** A simpler calibrated loss fraction matched the combined screen on the stronger bypasses with fewer false alerts. On four NCM523 cells the combined screen flagged 25 of 52 ordinary cycles. Neither the low-conductance results nor the cross-profile results support using these thresholds for safety.

![Fifty cycles with nominal bypasses. The 0.5C cell loses a larger fraction at 50 mS than the 2C cell at 100 mS. Dividing net charge by integrated voltage estimates 49.5 and 104.1 mS respectively.](measurement.svg)

## What happens when the resistor stays in place?

A [separate challenge](challenge/) studies 12 further cells with one discharge profile and fixed load assignments. No charge traces were available for these runs, ruling out a complete balance. Allowing a separate capacity scale made **zero leakage** the best fit to all 12 histories, including 11 with assigned loads. On the only ordinary cell a three-window regression rose from zero to 33.48 mS. An independent measurement of accessible capacity may be necessary to distinguish cell variation or ageing from a sustained load.

## What changed from the earlier voltage studies

[F01](../) found that multiple physical explanations could fit a declining rest voltage. [F06](../next/) quantified how closely two opposite histories must match. [F11](../prototype/) saw 22 paired alerts in the cold, without independent loss labels. Here we ask a narrower question with an external label. Can terminal current and voltage during a complete charge–discharge cycle quantify a known additional electrical load?

[Cui et al.](https://doi.org/10.1016/j.patter.2023.100732) alternated ordinary cycles with cycles using a physical parallel resistor in a 25 °C chamber. We use their [V1.0 measurements](https://doi.org/10.5281/zenodo.7703318). The target is the **nominal external conductance**, $1000/R$ in millisiemens for $R$ in ohms, and zero on ordinary cycles. At 3.7 V a 100 Ω bypass draws about 37 mA. Neither the actual branch current nor evidence of microscopic damage is supplied. This experiment cannot explain the F11 sodium-cell anomaly, establish an internal short, measure leakage in open circuit or validate a safety device.

Our software replays measured currents and voltages. No hardware was built. The original method forecasts voltage under load. Our primary measurement needs both complete legs, so a comparison to their early detection accuracy would be misleading.

## Study design

We explored alternatives on 22 NCM811 constant-current discharge policies and locked two questions before scoring the remaining cells. The primary ten cells follow Cui's published validation split within that group. All four NCM523 constant-current cells, 20 dynamic stress test (DST) cells and one later random-profile cell were excluded from development. The final cell had a separate [before-scoring plan](EXTENSION_PLAN.md). All come from the same laboratory. Filenames expose the labels and the split was visible. This is a held-out replay with local plan records, without independent blinding or external preregistration.

Each of the 57 cells has 14 ordinary and 14 bypass slots. Three files duplicate other files byte for byte. We analyzed **1,593 distinct records** and retained the exclusions in the manifests. We require final charge and discharge readings of 4.20 ± 0.03 V and 2.75 ± 0.05 V respectively. Every primary cell passed on all 28 cycles. The same terminal voltage at finite current need not mean the same stored inventory. Some NCM523 DST files end as far as 0.95 V below nominal discharge cutoff. Neither timestamp accuracy nor the intended final sample can be independently verified.

**A shortcut would appear perfect.** Among the primary files, all 140 external-bypass charge clocks begin at zero. None of the 140 ordinary clocks does. Thirteen ordinary cycles also contain a half-hour inter-phase gap, compared with zero bypass cycles. [Audit](audit.csv) · [Anonymous replay](readout.py). We exclude absolute time origins, gaps, file identifiers, cycle order, resistor labels and charge counters from the main measurements. This removes a direct signal of file construction. It cannot undo differences in the actual preparation of the cells. We have no evidence that Cui et al. used this shortcut.

## 1 · Estimating the size of a known bypass

Let $Q_c$ and $Q_d$ be positive input and net recovered charge in mAh. Integrate signed current with the measured timestamps. Set $z=Q_c-Q_d$, let $H$ be elapsed hours in the two recorded legs, and let $J$ be the integral of terminal voltage in V h over those same legs. Skip the gap. The missing fraction is $C=100z/Q_c$ in percent. The measured equivalent conductance is $B=z/J$ in mS. With a constant parallel conductance $g$, the bypass alone consumes $gJ$ mAh. Any change in stored charge and any additional losses also enter $z$. We keep negative readings.

| 10–100 Ω cycles | Cells | Cycles | Mean absolute error of $B$ | Best monotone fit to $C$ | Using $z/(3.7H)$ | Median absolute error of $B$ | Mean signed error of $B$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| NCM811 development | 22 | 110 | 3.08 | 3.94 | 3.30 | 1.80 | −0.45 |
| **NCM811 held out** | **10** | **50** | **2.59** | **3.67** | **2.95** | **1.48** | **−0.18** |
| NCM523 transfer | 4 | 20 | 1.70 | 6.17 | 1.66 | 1.17 | −1.20 |

All errors in mS, with sign given by estimate minus label. The monotone comparison is fit separately to each row using the test labels. We allow any common nondecreasing function of $C$ alone. An unrestricted lookup, a rate-aware estimator or a separate curve per policy has more information. [Scores](sizing.csv) · [Per cell](cells.csv) · [Per slot](slots.csv)

* **The scale matters.** Cell 1 with a 20 Ω bypass lost 23.48% over 4.02 hours. Cell 32 with a 10 Ω bypass lost 19.82% over 1.60 hours. $B$ placed them in the correct order at 49.52 and 104.09 mS. At 30 Ω on cell 16 the reading was only 11.72 mS against a nominal 33.33 mS.
* **The rate range matters.** Leave out cell 1, the 0.5C/0.5C policy, and errors become 2.81 mS for $B$ versus 2.07 for the refitted monotone comparison. The analogous omission of cell 33 on NCM523 gives 1.82 versus 1.11. These are the only single-cell omissions that erase the observed advantage in each group. Cell identity and policy cannot be separated. [Omissions](omit_one.csv)
* **Time carries most of the information.** A single effective voltage fitted on development cycles, 3.800 V, gives 2.74 mS on the primary test. Grant a monotone fit to $z/H$ the test labels and it reaches 0.47 mS, exactly the same optimum as a monotone fit to $B$. There is little evidence here for a special voltage sensor. [Comparisons](exposure.csv)
* **Small signals fail.** At 200–1,000 Ω the mean absolute error of $B$ is 2.44 mS on 90 primary cycles. On the 140 ordinary cycles it is **4.81 mS**, and 67 readings are negative. The weaker targets are only 1–5 mS. The corresponding errors on NCM523 are 1.23 and 3.03 mS.

### How robust is the advantage?

A secondary [threshold-integral bound](METHODS.md) gives the monotone comparator favorable errors and the meter unfavorable errors. Allow ±0.1% independent charge gain per leg, ±3 mV and any interpolation between adjacent sample values at fixed timestamps. On the recorded nominal labels the primary meter MAE is at most **3.427** mS and the monotone MAE at least **3.666** mS. On NCM523 the limits are 2.459 and 6.166 mS. These conditional bounds cover the processed measurements only. With ±5% resistance uncertainty, even dropping the interpolation stress, the NCM811 comparison becomes inconclusive at 5.47 versus 3.01 mS. [Sensitivity](layers.csv)

A second check subtracts the ordinary from the bypass **second difference** across the last three slots. This cancels separate constant and linear drifts in the measured conductance. The nominal contrast is 33.33 mS. Medians were 35.21 mS on the ten primary cells and 33.67 mS on the four transfer cells. All 14 signs survive the gain, voltage and interpolation stress. The smallest lower bounds were 6.27 and 25.96 mS respectively. Order still matters. Nonlinear carry-over, heating and abrupt changes can mimic the contrast. [Results](contrast.csv)

## 2 · Can a charge taper improve a screen?

Use the initial ordinary cycle of each cell as reference. Drop both first slots, leaving 13 ordinary, five stronger and eight weaker cycles per complete cell. Let $D$ be the time from about 1.20 to 0.60 A in the high-voltage taper divided by the logarithm of the measured current ratio, with current levels scaled for NCM523. The combined score adds one eighth of the percentage change in $D$ to $C$. We fixed its weight after development. Each score uses its own upper percentile from 284 eligible ordinary development cycles. [All thresholds and areas under ROC curves](screens.csv)

| Screen | Primary ordinary alerts /130 | Strong /50 | Weak /80 | NCM523 ordinary alerts /52 | Strong /20 | Weak /32 |
|---|---:|---:|---:|---:|---:|---:|
| Loaded voltage drop change | 1 | 0 | 0 | 0 | 0 | 0 |
| $B$ | 2 | 33 | 1 | 0 | 13 | 0 |
| Taper change | 2 | 32 | 8 | 26 | 15 | 15 |
| $C$ | 2 | 40 | 2 | 0 | 16 | 0 |
| Combined | 1 | 45 | 5 | 25 | 20 | 14 |
| **$C$ minus initial $C$** | **0** | **45** | **13** | **6** | **19** | **9** |

The combined rule passed the planned comparison against raw lost fraction. Reference subtraction alone matched its strong detections on the primary challenge and did better on both remaining counts. At stricter thresholds equal to the maximum ordinary development score, combined, raw and reference-subtracted loss caught 44, 40 and 42 of 50 respectively, each with zero primary ordinary alerts. Perturbing selected readings without moving the threshold gives 43–48 combined detections and 0–6 ordinary alerts. [Stress](stress.csv)

All 25 ordinary combined alerts on NCM523 come from cells 35 and 36. Their first $D$ readings are 313 and 412 seconds against later ordinary medians of 530 and 572 seconds. On cell 36 using **any** later ordinary reference removes all alerts on the other twelve ordinary cycles. This uses future labels and only diagnoses reference sensitivity. [Reference check](references.csv)

### Why two apparently natural corrections fail

1. A common charge and discharge capacity multiplier would cancel by dividing each leg by its first ordinary counterpart. In a retrospective [paired audit](pair_audit.csv), even allowing every possible split of $J$ between the two legs, the resulting primary strong-cycle MAE is **at least 4.48 mS**. Its ordinary-cycle error does fall to about 1.75–1.78 mS on the 130 post-reference cycles. Even after adding the above measurement stresses and ±5% resistor uncertainty, **23/50** strong cycles conflict with a common multiplier. Eleven require a difference above one percentage point between effective leg scales. This tests full recorded cycles. Interior voltage landmarks could behave differently.
2. An ideal positive mixture of exponential charge currents has a log-convex taper. After subtracting the labelled resistor current, three measured points rule this out on **11/50** primary strong cycles, **15/90** weak cycles and **5/140** ordinary cycles despite the stated sensor and resistor allowances. None of the 112 NCM523 CC cycles rejects this way. A separate two-point test of a shared shape across cycles rejects unchanged or slower decay on 7/50 primary strong cycles. [Model tests](mechanism.csv) · [Assumptions and proofs](METHODS.md). Charge control, heating, different initial states and sample selection are viable alternatives to changes in material kinetics.

## 3 · Transfer failures and decision

The predeclared voltage limits rejected **446/446 NCM811 DST**, **93/112 NCM523 DST** and **26/28 random-profile** cycles. NCM811 DST discharge endpoints span approximately 2.953–3.100 V. The DST discharge counters also reset, so signed integration matters. Dropping the voltage checks produced 196 ordinary combined alerts in 207 post-reference NCM811 DST cycles. Omitting cell 45 still leaves 184 in 195. Ordinary mean apparent conductance of 11.31 mS dwarfs the median 0.22 mS current-interpolation half-width. The timing model cannot cover unobserved pulses or recovery.

On the separately reserved random-profile cell, no strong case passed the voltage check. With that check deliberately removed, MAE was 2.45 mS across five strong cycles, below the secondary 5 mS target. The combined rule caught 4/5 and flagged **5/13** ordinary cycles, failing the ≤1 target. The final-slot contrast was −0.59 mS because the ordinary second difference was almost as large as the bypass second difference. [Coverage](random_audit.csv) · [Endpoint sensitivity](all_endpoints.csv) · [Alerts without the check](without_guard.csv)

**Decision.** Retain the signed balance per unit exposure as a laboratory comparator for known large external loads across different rates. Reject general use of the taper rule or first-cycle capacity scaling. Before moving beyond this dataset, require an independent, randomized, blinded archive with measured branch current, separate timestamps for switching and rests, temperature histories and verified comparable initial and final inventories. Compare against time normalization and same-cell reference subtraction with locked thresholds. The 50 primary measurements are repeated interventions on ten cells. They cannot establish a field false-alarm rate or the presence of a microscopic defect.

Run `python3 -B test_validation.py` in this directory for the offline checks. [Raw replay, source fingerprints, related work and limitations](SOURCES.md).
