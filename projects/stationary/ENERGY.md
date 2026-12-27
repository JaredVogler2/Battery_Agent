# S04 · Where does the sodium efficiency difference arise?

2026-12-27 · Exploratory secondary analysis · [Original data and methods](REPRODUCE.md) · [Input table](results/reference_cells.csv)

**Decision.** Investigate charge balance before attributing the cold performance gap to internal resistance. At 10 °C the high-power CY cells returned 85.00% of electrical energy compared with 67.05% for high-energy HAKADI in the 16-pair high-load block. About 92% of this difference is associated with the ratio of output to input Ah. This descriptive attribution does not assign a chemical mechanism.

## Accounting identity

For each cell, sum positive magnitudes of charge and discharge over the full block. Let C be output Ah divided by input Ah. Let V be the ratio of the two charge-weighted mean terminal voltages, (output Wh / output Ah) divided by (input Wh / input Ah). The measured energy ratio is exactly C × V. With different start and end states, C is an apparent charge return ratio and can exceed one. V includes state of charge, current waveform, hysteresis and polarization.

For two cells, the change in their product is exactly the change in C times the mean V plus the change in V times the mean C. This shares the interaction term equally. We average the decomposition over all 4 × 4 cross-group pairings. These pairs share cells. They are neither 16 independent trials nor an estimate of the effect of an intervention.

| Comparison from first to second | Change in energy ratio | Charge term | Voltage term |
|---|---:|---:|---:|
| HAKADI to CY at 10 °C | +17.95 | +16.51 | +1.44 |
| HAKADI to LFP at 10 °C | +19.32 | +17.44 | +1.87 |
| HAKADI 10 to 25 °C | +21.28 | +16.84 | +4.44 |
| HAKADI 20 to 25 °C | +3.46 | +2.21 | +1.25 |
| HAKADI 35 to 45 °C | +0.57 | −1.19 | +1.76 |

All entries are percentage points, rounded separately. [Group means](results/energy_factors.csv) · [Contrast and sensitivity table](results/energy_contrasts.csv)

## What could change the decision?

- At 10 °C the HAKADI to CY charge term ranges from 13.93 to 18.51 points across individual pairings. Assigning the interaction entirely to one factor gives mean charge terms of 16.35 or 16.67 points. The conclusion is insensitive to this arithmetic choice.
- A hypothetical voltage ratio of one with unchanged HAKADI charge return gives only 79.97% efficiency. Increasing recorded output Ah by 1% and reducing input by 1% moves that figure to 81.58%. Crediting a further 1.8 Ah per cell for endpoint inventory moves it to 89.54%, above CY's measured 85%. This last case is a sensitivity calculation with a generous allowance. It shows why matched reference states matter. These are not sensor specifications or predictions of recoverable energy.
- Between 35 and 45 °C the higher voltage ratio masks a decline in charge return. All 16 descriptive pairings have opposite signs for the two terms. This is consistent with the need to track both metrics alongside [reference capacity](REFERENCE.md).

## Discriminating measurements

A qualified lab should verify signed current on an independent channel and establish matched initial and final charge states at a common temperature. Compare the same delivered energy and time requirements across randomized lots. Include rest measurements to separate open-circuit losses from losses under current, and simultaneous thermal measurements to test heat-balance hypotheses. If the charge term persists, investigate parasitic current and inventory change with independent electrochemical measurements. If it collapses, revisit state normalization and instrumentation before proposing material changes. No calorimetry, reaction products or independent channel measurements are present in this analysis.

The original authors measured these cells. This arithmetic analysis uses their archived step totals. Models differ in electrodes, ratings, cutoffs and assigned channels. The observations do not establish an intrinsic advantage of one chemistry, a patentable mechanism or an operating recommendation.
