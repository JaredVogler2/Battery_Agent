# Can earlier activity explain a smaller voltage dip per ampere?

**C91–94 · 28 December 2026 · Exploratory methods study**

[Analysis sequence](PLAN.md) · [Proof](bounds.md) · [Code](../../projects/charging/scripts/pulse_history.py) · [Tests](../../projects/charging/tests/test_pulse_history.py)

## Abstract

We compare two current histories without fitting a battery's relaxation spectrum. Backward charge integrals give a response inequality for passive linear circuits. A separate term bounds residual polarization from before the observed rest. One earlier voltage change yields a minimax correction of that free response. Applying the test to data from Rehm et al., we observe smaller voltage loss per ampere at the larger of two nominal currents in 20 of 20 comparisons on five sodium-ion cells at 10 °C. After excluding one interrupted record, 17 of 19 violate the passive model even allowing 5 mV per dip, 5 mA per current reading and 5 V of summed absolute mode voltages at each rest start. The result is sensitive to waveform assumptions and cannot identify a particular reaction. A different comparison after short rests is markedly more sensitive to history and current error.

## C92 · Two long discharges

Take a CY cell at 30% charge and 10 °C, serial PJ002. After roughly 100 ms a 0.571 A load produced a 115.8 mV dip. The 1.714 A load produced a 292.7 mV dip. The larger current drew about three times as much, but the voltage dip grew by a factor of 2.53. Using the measured current envelopes gives a lower multiplier of 2.964 under the linear model. This yields a signed error margin of 12.72 mV. Allowing the larger current and history uncertainties below leaves 10.84 mV.

The same result in a group does not make the settings independent observations. CY contributes two cells with four charge levels each. HAKADI contributes three cells with four levels each. Absolute dips grew in all 20 sodium comparisons. For description we divide each dip by that pulse's median discharge current. The median relative reduction in this ratio was 17.6% for CY and 20.3% for HAKADI. The test uses current over time, including the starting gap.

| At 10 °C, nominal 100 ms | Cells | Settings | Median change, mΩ | Excluded at 1 mV | Excluded under stress |
|---|---:|---:|---:|---:|---:|
| CY sodium-ion | 2 | 8 | −35.84 | 8 | 8 |
| HAKADI sodium-ion | 3 | 12 | −45.70 | 10 | 10 |
| HAIDI lithium iron phosphate | 3 | 12 | −0.64 | 0 | 0 |

**Reading the counts.** Unless specified, allow 1 mV per voltage change, a 1000 mV absolute initial mode voltage budget per pulse, and the recorded current envelopes without added error. Stress means 5 mV, 5000 mV and an extra 5 mA per current reading together. The budgets are hypothetical. A failure concerns the joint circuit and measurement assumptions. A pass is inconclusive. The two HAKADI cases that did not separate had gaps of about 43 and 36 ms before the smaller load. No reverse exclusion occurred at the main allowance.

## Coverage and the temperature comparison

[All settings](../../projects/charging/results/pulse_history_coverage.csv) · [Individual comparisons](../../projects/charging/results/pulse_history_primary.csv) · [Temperature matches](../../projects/charging/results/pulse_history_matched.csv)

At the five planned charge labels, 184 of 270 records have three long discharges. The other 86 have one. Triples occur only at 30, 45, 60 and 75%. CY PJ005 has no triple and neither do the other CY cells at 25 °C. Six pairs have no accepted primary time, leaving 178. In PJ008, 60% and 10 °C, one 7762 s timestamp gap interrupts the rest. We keep the original count above and report a second analysis below that excludes rest sampling gaps above 61 s. The remaining 177 settings have no such gap. Sparse rest sampling cannot establish continuous inactivity.

| Screened long rests, 100 ms | Sodium settings | Excluded at 1 mV | Excluded under stress | HAIDI excluded at 1 mV |
|---|---:|---:|---:|---:|
| 10 °C | 19 | 17 | 17 | 0 of 12 |
| 20 °C | 19 | 14 | 0 | 0 of 11 |
| 25 °C | 12 | 2 | 0 | 0 of 11 |
| 30 °C | 19 | 0 | 0 | 0 of 12 |
| 35 °C | 20 | 0 | 0 | 0 of 11 |
| 45 °C | 19 | 0 | 0 | 0 of 12 |

At 10 and 20 °C, **18** screened sodium settings share a cell and charge label. Under stress the corresponding counts are **16 versus zero**. The matched table retains the interrupted case to show the original comparison, with 19 shared sodium settings and 17 versus zero at 5 mV under the default current and history assumptions. The 20 °C result at 1 mV differs from the [earlier small-pulse test](../pulse-kinetics/). The new comparison uses larger absolute current changes and different rests.

[All clocks, current pairs and durations](../../projects/charging/results/pulse_history_conditions.csv). The timing check using an earlier small reading and later large reading separates 15 of 15 eligible cold sodium comparisons at 100 ms before the interruption screen, losing five. In the primary clock at 1 s, 17 of 17 eligible cold sodium settings separate at 1 mV and zero of 11 HAIDI settings do. At 5 s, 19 of 19 sodium settings and **9 of 9 HAIDI settings** separate. The contrast with HAIDI at 100 ms does not hold throughout the pulse.

## C94 · What changes after a short rest?

The [earlier analysis](../pulse-kinetics/) compared discharges differing by roughly a factor of ten and assumed relaxed starts. Small discharges followed short charge pulses by about 5 s. The large discharges followed far longer pauses. We revisit the same 44 cold sodium settings with the small repeat closest to the earlier median. This test uses individual baseline and target samples, a new current comparison and a rest window of about 4.05 s before the small pulse. The readout differs from the earlier five-sample medians.

[Correction tests](../../projects/charging/results/pulse_history_adjustment.csv). In the new calculation, removing all unknown initial polarization gives 44 exclusions at 1 mV. Allowing 1 V of summed absolute mode voltages costs up to 8.21 mV in the comparison, and **none** remain. That loss of information motivated a further measurement. Use the baseline and voltage about 250 ms earlier to estimate the free drift of the small pulse, with a coefficient determined solely by time. Account for the current during that interval and the additional voltage uncertainty.

| Short-rest test at 1 mV, 1 V initial budget | No added current error | 1 mA extra | 5 mA extra |
|---|---:|---:|---:|
| No drift correction | 0 | 0 | 0 |
| Extend the previous slope | 38 | 25 | 0 |
| Minimize worst free-decay error | 42 | 29 | 0 |

With the minimax correction the corresponding first-column counts for earlier readings at 100, 500 and 1000 ms were 37, 43 and 41. The planned additional check used 250 ms. The timing choice followed inspection of the uncorrected failure. This comparison is less robust than the long-rest finding.

## Extraction and error model

Mathias Rehm, Marco Fischer, Manuel Rubio Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, [*Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries*](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025, [TUM archive](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transformed the GEIS_RDC current and voltage series into the five tables linked here. The published 0.5, 1 and 1.5 C labels refer to rates scaled by measured capacity. Their actual currents differ by product and temperature. Our table labels 1, 2 and 3 refer to positions in the sequence.

Select contiguous discharges above 0.3 A lasting 8–12 s. Require exactly three at the planned labels and medians within 2% of 1:2:3 relative to the middle current. Use the last recorded resting sample as baseline. Take the shortest recorded pre-window spanning at least 3000 s before it for long rests or 4 s for short rests. Require absolute resting samples at most 0.03 A. Time is measured from the first active sample. Take the nearest sample within 10 ms of the target. For the alternate clock, take the last smaller-pulse sample by the target time after baseline and the first larger-pulse sample at or beyond the target time after its first active sample, each within 10 ms on its own clock. The tolerance includes a 10 ns rounding guard.

Assume rest current remains inside the recorded range including zero. Assume active current between samples stays between adjacent readings. In the onset gap allow current from the lesser of zero and the last resting current up to the largest discharge observed through readout, including the baseline. Widen these bounds by the stated current error. The instantaneous resistor uses endpoint differences. We treat timestamps as accurate. Each voltage **change** gets a separate error allowance. A uniform bound of half that size per voltage reading would suffice.

## Interpretation and next test

The [original paper](https://d-nb.info/1370379285/34) describes the ascending amplitudes in section 2.2. Its resistance figures compare positive and negative 1 C pulses over duration. [Ludwig et al.](https://doi.org/10.1016/j.jpowsour.2021.229523) already observed smaller resistance at higher current at 1 s in lithium-ion cells. The candidate contribution is the quantitative comparison under uncertain prior polarization, including an optimal recovery calculation for one free-decay observation. [Prior work and scope](../../research/prior-work.md) · [Replay](../../projects/charging/REPRODUCE.md).

Ascending current order is confounded with elapsed time. Temperature, state of charge, open-circuit voltage, hysteresis, instrument behavior and the relaxation spectrum can change between pulses. Rejecting one fixed passive model does not establish a chemical mechanism. Repeat on new serials with randomized order, synchronized channels, matched charge and temperature, an independent current monitor, a passive reference and calibrated error bounds. Test both rest durations. The present study reuses a single public archive.
