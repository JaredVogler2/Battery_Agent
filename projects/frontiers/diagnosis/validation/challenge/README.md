# When a known resistor disappears from the battery estimate

**F16 challenge · 28 December 2026 · Discharge-only transfer in NCM811 cells**

[Initial plan](PLAN.md) · [Measurement plan and amendment](MEASURE.md) · [Later capacity question](FOLLOWUP.md) · [Proofs, sources and replay](METHODS.md) · [Scores](scores.csv) · [Code](study.py)

**A history estimator that allowed accessible capacity to change with age assigned zero bypass to every held-out cell.** Eleven of the twelve cells had an assigned external resistor. Even on the strongest nominal bypass, 10 Ω, all 400 discharges individually fit zero at least as well as their nominal conductance under this particular error criterion. The failure can be checked with a single pair of voltage intervals for each history.

A simpler three-window regression did pick up the strongest loads early. Its error grew with age. For the only ordinary cell its estimate rose from zero in the first 20 discharges to **33.48 mS** in the last 20. That would cross a 10 mS threshold with no deliberate resistor. **Neither method passes the transfer test.** The data do support a quantitative requirement on an independent capacity measurement.

![Window regression initially beats free capacity scaling but loses that advantage over the full history. The retrospective common charge requirement can separate all four larger loads with central readings and only the largest with a broad measurement envelope.](challenge.svg)

## What changed in the test

[Cui et al., Patterns, 2023](https://doi.org/10.1016/j.patter.2023.100732) include a separate set of long-life cells with a fixed resistor assignment per cell. Our [earlier analysis](../) used their alternating experiments, with both charge and discharge histories. We set aside cell 66 (400 Ω) to identify the new data layout. Its file contains **discharges only**. Unrecorded recharging precludes applying a charge–discharge balance across those gaps. We locked a discharge-only comparison before opening the other twelve files. This is an internal holdout within a published study. We knew the labels and had no independent preregistration or blind operator.

We used 420 earlier discharges from 15 different cells for calibration. The new evaluation comprises **4,700 discharges from 12 cells**, one cell per nominal load. Scores weight cells equally. We located three voltage landmarks at the same stage of a repeated dynamic stress test, then measured terminal charge delivered and integrated voltage up to each landmark. The three windows end at 3.90, 3.60 and 3.50 V. With the last marker, the first estimate requires **1.99–3.19 hours** of recorded discharge. Reaching the twentieth requires 46.6–72.4 recorded hours plus unknown recharge and gap times. [Timing](timing.csv)

## What the estimates got wrong

Mean absolute error in mS against the nominal assignment, through 3.50 V. The second number in each column gives the largest absolute error. The full history uses all observations reaching the marker. Errors at 10 mS use an inclusive point threshold. Five cells were at or above it and seven below.

| Estimator | First 20 | Full history | Cells above threshold incorrectly, first 20 |
|---|---:|---:|---:|
| Constant training median | 18.58 / 99.50 | 18.58 / 99.50 | 0 |
| Duration deficit | 9.99 / 16.64 | 28.98 / 65.61 | 6 |
| Charge deficit, 3.7 V | 9.81 / 16.71 | 28.68 / 64.23 | 6 |
| Charge deficit, fitted voltage | 9.67 / 16.56 | 28.31 / 63.70 | 6 |
| Charge deficit, integrated voltage | 9.61 / 16.43 | 27.87 / 63.12 | 6 |
| Recalibrated integrated estimate | 9.88 / 16.81 | 28.31 / 63.61 | 6 |
| Three-window regression | 8.69 / 15.97 | 27.31 / 60.44 | 6 |
| Final window alone | 6.97 / 24.07 | 36.31 / 66.99 | 2 |
| Worst error fit, fixed scale | 12.58 / 21.32 | 30.64 / 82.54 | 6 |
| Worst error fit, free scale | 19.00 / 100 | 19.00 / 100 | 0 |

The two methods with zero false crossings missed all five larger labels. The six false crossings of the regression were on weak assigned bypasses. The middle window alone gave a first-discharge mean error of 5.05 mS at the earlier 3.60 V marker, rising to 33.59 over all available discharges. The excluded pilot's three-window predictions were 8.88 and 11.88 mS against 2.50. [All predictions](predictions.csv) · [Alternate integration](sensitivity.csv)

The free-scale test requires the three corrected charge quantities to agree up to one scale per discharge. The largest disagreement at zero increases with any positive conductance on **all twelve histories**. Thus every tolerance large enough to keep the nominal assignment also keeps zero. This finding applies to these markers, references and worst-error objective. [Proof and limitations](METHODS.md) · [One witness per cell](witness.csv)

An independent [inventory upper bound](inventory.csv) using a 3,240 mAh storage cap excluded a sustained 100 mS on eight cells. It excluded 10 mS on none. Endpoints alone produced the same limits as testing all intervals. The extra checkpoints supplied no gain under these conditions.

## What independent measurement would change the decision?

This is **exploratory**, after seeing the errors. Suppose a separate assay could guarantee a common lower limit $L$ on charge delivered to the 3.50 V marker, counting observed output and bypass together. This requirement has to absorb cell variation, starting state, endpoint polarization, hidden consumption and aging. Rated capacity cannot provide it.

* In the first 20 discharges, a floor **above 1,922.64 and no greater than 1,943.30 mAh** would force all four loads strictly above 10 mS to cross that threshold while preserving all nominal labels under central measurements. The exact interval is about 20.67 mAh wide. An additional independent symmetric error of **10.34 mAh** per reading already closes it. The 50 Ω cell provides the last crossing on discharge two with $L=1{,}943.30$ mAh and on discharge 19 with $L=1{,}922.65$ mAh.
* With the broad current and voltage uncertainty envelope, the largest universally compatible floor falls to **1,809.38 mAh**. Only the 10 Ω cell retains a positive margin. A common choice of left, right or trapezoidal current integration alone leaves all four margins positive.
* Directly using the calibration minimum of 2,017.96 mAh conflicts with **seven of twelve** assignments by discharge 20. An illustrative 90% of the training median keeps every central assignment then, but fails on two cells by discharge 100. Over all usable discharges even the most favorable common floor cannot force a single crossing.

[Floor sensitivity](floors.csv) · [Cell-specific requirements](requirements.csv). These numbers were calculated using evaluation labels to establish the best possible retrospective separation. They are **not validated thresholds**. A useful next test would measure accessible charge independently on matched cells and verify transfer of its lower bound with time-resolved branch currents, randomized assignments, multiple ordinary controls and repeated loads per cell. The present data cannot distinguish a given resistor from aging, order, polarization or cell-specific effects in general. No cell safety or internal-short decision follows from the comparison.

## Reproduce

Run `python3 -B test_challenge.py` here. It verifies the saved tables and figure offline, checks independent mathematical examples and optionally replays original sources. [Source URLs, versions and commands](METHODS.md#replay)
