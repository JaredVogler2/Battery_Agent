# F19 · Should we wash the tungsten-treated cathode?

**Fund one matched comparison before scaling the wash.** The complete Ying treatment gives appreciably more discharge energy than untreated oxide in the plotted pellet cells. Its apparent **7.9%** lead over a separate co-fired tungstate process can disappear when counted per incoming batch. And the published comparison isolating the last wash covers only an initial discharge. Nobody in these two studies reports the combination of dry recovery and matched long-term voltage histories needed to choose the better process.

[Evidence and replay](evidence.md) · [Mass limits](mass.md) · [Full-cell test](pouch.md) · [Study plan](PLAN.md) · [Previous wash chemistry](../wash.md)

## Energy is not power

Both [Ying et al.](https://doi.org/10.1126/sciadv.aei9538) and [Kong et al.](https://doi.org/10.1021/jacs.4c08115) already made W-modified Li-rich oxides and reported better cycling. We integrated the published discharge profiles at 0.5C, nominally 100 mA/g finished active powder, 25 °C, positive potential vs Li. These pellet results exclude the counterelectrode, solid electrolytes, fixtures, heating and process costs.

| Process and figure | Sum of selected discharges, kWh/kg | Estimated cycles 40–200, kWh/kg | Charge over those cycles, Ah/g | Average power during discharge, W/kg |
|---|---:|---:|---:|---:|
| Ying pristine YB, 3C–D | 1.960 over 5 | 63.58 | 18.26 | 348 |
| Ying 6 wt% precursor, reheat and wash YW, 3C/E | 2.726 over 5 | 87.53 | 24.80 | 353 |
| Kong pristine KB, 4g/S27 | 0.707 over 2 | 54.07 | 15.82 | 342 |
| Kong Li₂WO₄ co-fired KW, 4g/S27 | 0.990 over 2 | 81.10 | 25.07 | 324 |

The first numeric column integrates only the shown cycles in this interval. Compare sums only within each paper. For 161 cycles we multiply the cycling capacity trace by mean voltages interpolated from the profiles. These are reconstructions. Raw every-cycle voltage records were unavailable. Assuming mean voltages stay within the neighboring profiles' reading ranges gives **84.18–90.98** for YW and **77.04–85.47** for KW. With only the voltage window between profiles this widens to 54.28–115.85 and 53.67–118.60. [Calculations](throughput.csv) · [critical ratios](ratios.csv)

* YW beats YB mainly by running longer, about 248 versus 183 discharge hours. From cycle 40 to 200, YW retains 91.7% of energy and 98.1% of mean power. YB retains 78.2% and 97.5%. Average voltage declines by 0.432 and 0.543 mV/cycle. Compare both ends at the **last cycle's capacity**, and the declines become **0.862 and 1.556**. Losing the low-voltage tail flatters the usual voltage statistic. Over a fixed first 80 mAh/g the slopes are 0.366 and 1.078. [Decomposition](fade.csv)
* YW passes slightly **less** charge than KW. Its nominal edge comes from 3.530 versus 3.235 V. The comparison mixes precursors, processing, cells, pressure and possibly conditioning. Kong gives ~20 MPa for stabilization, Ying 50 MPa maintained. A relative change of just 3.23% in Ying's reconstructed work erases its lead if YW yields 0.9574 and KW 1.00 per oxide equivalent. A +108 mV change for KW alone does the same at fixed charge. No pressure correction is known. [Sensitivity](cases.csv)
* Some comparisons fail internally. Kong pristine ends at ~84 mAh/g in S27 but ~69 in 4g at cycle 500. Stopping at 3.5 V gives 104 Wh/kg KW versus 116 KB in S27. Scaling each capacity axis to 4g gives 106 versus 96. The sign reverses. Raw curves with common cell identifiers matter. [Checks](service.csv)

## How yield can change the decision

Let Y be grams of usable dry product per gram of dry input on the declared basis. At the reported current per finished gram multiply both integrated work and mean discharge power by Y. This compares all the usable product from equal input masses, allowing electrode area and total current to scale with recovery.

* YW needs **Y > 0.726** to beat YB on central cumulative work per gram of pristine oxide and **Y > 0.987** to win on power. The nominal serial assays admit at most **0.9574** with no added host cations, two oxygens per normalized unit and exact composition ratios. At that ceiling work increases 31.8% while power falls 3.0%. A ±2% change in the reported ratios already allows Y above one because W enters. No observed recovery follows from these assays.
* For the two W routes the break-even relative yield is **0.9265**. Use equal upstream transition-metal budgets and literal assay ratios as a stress. If both began with the nominal 0.54 Mn, 0.13 Co, 0.13 Ni recipe, the YW ceiling becomes **0.9267** per nominal oxide equivalent. Even that ceiling only ties KW at unit yield within rounding. Using Ying's actual stated 4:1:1 carbonate proportions gives **0.9505**, at most a 2.6% lead against that benchmark. KW recovery, extra Li₂WO₄ dose basis and true upstream losses are unknown. [Proof and contrary cases](mass.md)
* Even the reference electrode can matter at small margins. As an accounting stress, compare YW at 0.9574 per pristine input with KW at 1.05 per nominal oxide equivalent, ignoring upstream losses. The nominal YW/KW work ratio is **0.984** on the positive potential axis but **1.004** after a constant 0.62 V subtraction for both In–Li cells. These are different accounting boundaries, neither a measured terminal comparison.
* At the same reported 50 MPa, Ying's 4, 6 and 8 wt% arms average **125, 154 and 131 mAh/g**. At equal recoveries 8% would need a mean of 4.15 V to tie 6%. Differences in recovery, initial conditioning and voltage can still overturn the choice. [Dose stress](evidence.md#dose-stress)
* For just the final wash, 98% recovery would leave an initial 0.2C gain of 72 Wh/kg of coated powder with a reading range of **−13 to +157**. On the separate 0.5C reconstruction the unwashed coated control would tie the wash at **85.78 kWh/kg** over cycles 40–200, about **152.2 mAh/g** at a 3.5 V mean. That control history is missing. [Thresholds](wash_gate.csv)

## Minimum decisive measurements

1. Pilot on three independent precursor lots, then size replication from the paired variance. Pair a single co-fire with the two-fire route on the same host feed. Report total W input and retained W separately. Include a W-free pH and heat blank. Split each reheated lot before the last wash, then match handling and drying. Reproduce the published doses separately from any equal-W comparison. Measure dry mass in and accepted dry mass out, rejected fines, vessel hold-up, residual moisture and absolute transition metals, Li and W. Retain the [fraction controls](../fractions/README.md).
2. At 25 °C compare the same 7.64 mg/cm² finished active loading, electrolyte, pressure history and 0.5C on all arms. Block by measured operating pressure, including matched 20 and 50 MPa conditions, with paired replicate cells per split. Integrate actual terminal and positive-reference V dQ on every cycle. Include failed cells in average work, assigning zero subsequent output. Use paired lot-level uncertainty. Repeat at fixed incoming area budget and fixed current per area. A 0.9574 yield leaves only 7.31 mg/cm² from 7.64, so 0.764 mA/cm² now asks **104.45 mA/g**. The reported curves cannot predict that outcome.
3. Require a positive lower bound on the paired extra work per input before adopting the extra process. A 2.58% lead can be erased by only **0.64%** independent adverse error on each of the four factors, two dry yields and two specific energies. This excludes unquantified lot scatter. If no lead survives, keep the simpler comparator. No economic margin has been established.
4. Verify the winner against the same preloaded Si in low-pressure full cells. Ying's own 60 °C pouch falls from ~95 to ~57 mAh over 100 cycles at 0.333C. Conditional on its separate initial voltage shape, even discarding only the lowest-voltage capacity leaves **about 68%** of initial energy. At least **70 mAh** would be needed for 80% with that favorable shape and no voltage improvement. [Pouch calculation, alternatives and falsifier](pouch.md)

These are secondary analyses, work thresholds and proposed tests. They establish neither a new material nor a causal wash advantage or a patent position.

## Run locally

From this directory, `python3 -B test_yield.py` checks the numerical work offline with the standard library. `python3 -B study.py` compares all derived tables, and `--write` regenerates them. [Optional source and LP checks](evidence.md#replay)
