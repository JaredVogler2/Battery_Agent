# Cold discharge in commercial cells

## Assessment

Develop C89–C90 as an exploratory methods paper. The useful question is how much can be learned from two different current pulses when the current rises gradually, timing is imperfect, and the number of reaction processes is unknown. The proof, its examples and the prior-work leads are in the archived revision b8c32439. Independent validation and a comparison to earlier mathematical results are outstanding. No patent opinion, new battery composition or operating advice is offered.

## Three different statements

1. **Observation.** In Rehm and colleagues' published data, all 44 retained comparisons at 10 °C on two sodium-ion models showed a smaller voltage dip per ampere under a larger discharge at nominal 100 ms. The 44 settings share five cells. Multiple charge levels or small-pulse repeats do not provide independent batteries. The result says nothing by itself about total voltage loss, power available, cycle life or safety.
2. **Electrical test.** Using measured current envelopes, 43 of those comparisons rule out the specified passive linear background alone at a hypothetical 1 mV per dip, 36 at 2 mV and none at 5 mV. The thresholds are sharp for the one-sided inequalities. A zero result leaves the full waveform question open. Each voltage difference uses a baseline. An error of 0.5 mV in each voltage sample could already cost up to 1 mV in the difference. This does not cover errors in the current or its clock.
3. **Chemical interpretation.** Under the stated symmetric, one-electron reaction model, a separate ±5 mΩ sensitivity gives median lower bounds of 26.6% and 36.7% on the smaller ideal reference step's reaction share for CY and HAKADI. These refer to a model property. They are not direct measurements of either electrode. The voltage and resistance allowances are two separate scenarios. They should never be added or treated as independent evidence.

## Does the temperature comparison survive matching?

In an extra check after seeing the full results, we kept only the same model, physical cell and nominal charge level at 10 °C and a warmer temperature. With a fixed allowance of 1 mV per dip, all 34 comparisons available at both 10 °C and 20 °C excluded the linear background at 10 °C. None did at 20 °C. This includes 22 CY and 12 HAKADI matches across all five cells. The check reduces the possibility that different cells or charge levels alone explain the contrast. Temperature, rest history and instrument effects may still be intertwined.

| Warmer condition | Shared settings | Excluded at 10 °C | Excluded at warmer temperature |
|---|---:|---:|---:|
| 20 °C | 34 | 34 | 0 |
| 25 °C | 22 | 22 | 0 |
| 30 °C | 27 | 27 | 0 |
| 35 °C | 27 | 27 | 0 |
| 45 °C | 32 | 32 | 0 |

Each row reuses part of the original cold set. Do not sum the rows as independent evidence. Missing settings differ between rows. A zero count says only that this test could not detect a departure at that error allowance. The script verify-voltage.py and its log give the counts by model.

## What makes the test vulnerable?

The waveform refinement followed an earlier test that left no positive bounds for CY. There is no independent discovery and validation split for this effect. Pulse selection could favor particular load shapes. Residual charge from earlier pulses, a missed current excursion, drift in the resting voltage, temperature changes or electronics outside the assumed circuit can change the result. A model that fails at high frequency need not fail at the lower frequencies used for the pulse estimate.

The six-reading predictor illustrates why a strong comparison matters. On held cells for small pulses at 10 ms it beat the trained single frequency by mean absolute error, 0.630 versus 1.771 mΩ. At 100 ms the trained single frequency won, 1.328 versus 2.223 mΩ. No general advantage follows. The uniform mathematical approximation applies within the ideal circuit only.

## Recommended independent test

Before viewing new data, fix the cell batches, temperature and charge levels, pulse filters, averaging windows and primary comparison. Use independently sourced cells of both sodium-ion models and a lithium iron phosphate control. Include 10 °C and a warmer condition for each cell. Randomize the order of the two currents across matched starts, verify relaxation, monitor temperature and record current and voltage on the same clock. Check the waveform bounds with independent instrumentation and verify the analysis on a known passive electrical reference.

Calibrate the combined error in each dip from the baseline and target windows. Record current and timing uncertainty separately. Report the error threshold at each retained pair, all exclusions and their reasons, and the number of independent cells that show the effect. Compare each cell with itself across temperatures. Use cell-level replication for uncertainty estimates. Failure on a passive reference would require revisiting the measurement model before a chemical interpretation. A successful result would support current dependence in the new data. Separating reactions from other mechanisms would still require independent electrochemical evidence.

## Source and scope

Mathias Rehm, Marco Fischer, Manuel Rubio-Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, *Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries* (2025), [paper](https://doi.org/10.1016/j.jpowsour.2025.236290) and [author data](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The archive here contains derived tables and original analysis. The full source traces remain with the authors.

The established reaction law, current dependence of impedance and use of spectra for pulse prediction have prior literature. The candidate contributions are the finite-time bound, the way it handles uneven pulses and its quantitative evaluation. See research/prior-work.md and research/publication-review.md. The earlier C74 mathematical constant is credited to an established rational-function inequality following a full-text check. No claim of priority follows from these records.

