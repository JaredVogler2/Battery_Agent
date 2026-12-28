# A voltage clock for battery bypass changes

**F16 intervention · 28 December 2026 · Offline instrument and resolution limits**

[Initial plan](PLAN.md) · [Voltage follow-up](VOLTAGE.md) · [Drift controls](FOLLOWUP.md) · [Equations and proofs](METHODS.md) · [Sources, patents and replay](SOURCES.md)

**A discharge-only clock can estimate a change from a known ordinary reference on a repeated duty cycle.** On 15 NCM811 cells with alternating external resistors, stopping the clock at a pulse-defined voltage landmark reduced mean absolute error for the five larger loads on **every cell** compared with timing the complete discharge. The errors averaged **2.75 vs 4.67 mS**. A current meter aligned to the same landmark did slightly better at **2.70 mS**.

**Recovering a hidden starting load by changing the load failed.** When the known increment was 10 mS, the paired estimate made 25 classification errors in 30 cases. One discharge plus an ordinary duration calibration from other cells made one. We derive how small the variation in accessible charge must be for dose changes alone to guarantee separation. Within that model, **only the two extreme effective rates determine worst-case resolution**, even if every intermediate rate can be measured.

![On each of 15 cells an earlier voltage marker reduces mean timing error. Time-ratio distortion exceeds a theoretical separation limit on 2 of 30 large increments and 26 of 30 small increments.](comparison.svg)

## Measuring an intervention with time and voltage

[Cui et al.](https://doi.org/10.1016/j.patter.2023.100732) alternated ordinary cycles and deliberate external parallel resistors. The target here is nominal $1000/R$ mS, zero when ordinary. A 100 Ω resistor is 10 mS, about 37 mA at 3.7 V. The actual branch currents are unavailable. These are previously studied records from one laboratory with a fixed intervention order, known labels and no new physical experiments. The two new analysis plans followed an earlier [discharge-only failure](../challenge/). There was no independent blinding or external registration.

The [readout](voltage.py) accepts elapsed time and voltage from an isolated discharge. A large downward voltage step followed by a rebound locates a repeated stress pulse. The next small downward step after recovery marks the end of a rest. The clock interpolates between successive pre-step voltages to find 3.50 V. If the first ordinary discharge took $H_0$ hours to reach that landmark and the test took $H$,

$$\widehat g = \frac{I_*}{3.7}\left(\frac{H_0}{H}-1\right).$$

$I_*$ is an externally supplied mean terminal current, 720 mA on NCM811 and 640 mA on NCM523. This removes the current channel during replay. It requires a known profile, scale and start signal. The rest voltage is a repeatable landmark here, without an equilibrium assumption. On NCM811 the clock confirmed the crossing in 2.00–3.09 h, a median 27.45 minutes before the discharge file ended.

| NCM811, first ordinary reference | Mean error magnitude, 75 stronger loads | Largest error | False crossings / 330 below 10 mS | Missed / 75 at least 10 mS |
|---|---:|---:|---:|---:|
| Elapsed time to discharge end | 4.67 | 14.21 | 26 | 4 |
| **Time to 3.50 V by voltage edges** | **2.75** | 20.00 | **1** | 8 |
| Same clock, 10 mV rounding | 2.95 | 20.00 | 2 | 11 |
| Same edges, current and voltage integrals | 2.70 | 20.00 | 1 | 10 |
| Both complete legs, without endpoint guard | 3.14 | 18.86 | 129 | 6 |

Errors in mS use estimates floored at zero. [Signed results](readout.csv) · [Scores](readout_scores.csv) · [Cell differences](gains.csv). The complete-leg comparison is deliberately unguarded. All NCM811 dynamic files failed the [original endpoint check](../). The end clock missed fewer large loads, and it had a better worst case. **Cell 46** at nominal 20 mS returned −0.25 mS on the voltage clock, −0.81 by the aligned meter and 2.51 by both legs. Neither the assignment nor an alternative mechanism can be independently verified. Seven other voltage-clock misses were exactly at the nominal 10 mS boundary. The one ordinary crossing was cell 41, cycle 21.

* **Transfer.** On three further NCM523 cells the clock gave 4.75 mS versus 5.29 by end timing and 4.43 by aligned integration, with zero threshold mistakes across 81 episodes. On those 81 together, end timing actually had lower average error, 2.86 vs 3.02. On the separate layout pilot, cell 53, the clock missed one of five stronger labels and averaged 6.33 mS on them. Four cells cannot establish transfer. On constant-current NCM811, even the first ordinary reference with measured discharge charge and voltage to cutoff erred by 24.01 mS across 159 stronger episodes. [Other references and profiles](reference_scores.csv)
* **Recording details.** All 420 NCM811 stops matched the earlier current-based event times. On NCM523, 23 of 112 differed. Voltage and current can step on different rows with the same timestamp. Retaining the first voltage per timestamp and interpolating to 1 Hz lost **all four NCM523 references**, whereas keeping the last gave all stops. A sensor with different sampling may fail. [Markers](markers.csv)
* **Calibration.** On the 75 NCM811 stronger cases, leave-one-cell-out linear fitting cut the two timing errors to 2.68 vs 4.16. A nearest-label classifier knowing the five nominal levels achieved 0.71 vs 1.47. A monotone mapping of end times given the answers could reach 1.16. The advantage depends on the comparator and information supplied. These exploratory checks cannot establish superiority to learned voltage forecasting. [Calibration](calibration.csv)

### Offline readout

For two **already recorded, segmented** dynamic profiles in CSVs with header `seconds,volts` and the original sample order, an example sensitivity check is

~~~sh
python3 -B voltage.py ordinary.csv candidate.csv --ma 720 --error 0.02
~~~

The 2% is an assumed multiplicative error on the time ratio, including differences in accessible charge, current, voltage and timing. A missing stop or incompatible model is reported separately. **This example allowance failed on 50 of 405 NCM811 comparisons.** The smallest common retrospective allowance covering every nominal label was 9.44%. At that width only 45 of 60 loads strictly above 10 mS had a lower limit above 10. No tested width is calibrated for deployment. [Interval results](clock_bounds.csv)

## Why a known increment is harder

With an unknown starting load $g$, two discharges can only reveal it through the **difference** in voltage exposure if they deliver the same effective charge. All pairs use one of two possible starts for the *same* known increment, so the increment alone cannot encode the answer. For +50 mS we compared 0→50 and 50→100 on each cell. The middle recording is shared. For +30 and +16.67 neither episode is ordinary and the two comparisons use disjoint records within each increment.

| Increment (mS) | Possible starts (mS) | Paired MAE | First alone, other-cell ordinary timing MAE | Midpoint errors, pair vs first |
|---|---|---:|---:|---:|
| 50 | 0 or 50 | 15.67 | 2.50 | 2 vs 0 |
| 10 | 0 or 10 | 23.51 | 1.86 | 25 vs 1 |
| 30 | 3.33 or 20 | 28.39 | 3.47 | 3 vs 1 |
| 16.67 | 3.33 or 33.33 | 34.38 | 2.67 | 1 vs 0 |

Each row uses 30 paired NCM811 comparisons to the current-defined 3.50 V marker. One method assumes equal accessible charge within a pair. The other relies on an ordinary calibration across cells. These assumptions differ. The authors changed resistors between cycles. The experiment did not superimpose a calibrated second branch on a pre-existing defect. [Individual predictions](pairs.csv) · [All controls and windows](scores.csv)

At +10 mS, even in a constant effective-current model with exact intervention, the two predicted time ratios separate uniformly only below **0.120%** ratio error. The median absolute distortion was **0.587%**. A 5% independent increment uncertainty by itself erases the guarantee. See the [general limit and constructive counterexample](METHODS.md), [observed residuals](budget_scores.csv) and [multi-rate tests](span_scores.csv).

## Two controls against overinterpreting the clock

1. **Ageing.** On 13 [fixed-load histories](../challenge/) the nominal change is zero. The original first-discharge reference crossed +10 mS in 2,403 of 4,968 eligible windows. A rolling fourth-smallest time among the last five reduced that to three. The immediately preceding discharge alone gave two. These checks use archived current-defined landmark times. A full voltage-only replay on cell 66 matched all 400. A rolling reference eventually absorbs a real persistent change. On the alternating records after five observations, the three approaches missed 9, 12 and 17 of 95 stronger interventions, respectively. [Fixed](fixed.csv) · [Alternating](change_scores.csv)
2. **Rate effects.** On 57 complete current sweeps from two CALCE cells with no reported added load, eliminating a linear capacity dependence using the fastest three currents gave **44 apparent ≥10 mS crossings**. The slowest three gave zero. The fastest pair alone gave a median **−268.44 mS**. Clipping to zero conceals that failure. [Every combination](rate_scores.csv)

**Decision.** Keep the voltage clock as an offline comparison instrument for a known, repeatable duty with verified ordinary references. Reject the proposed two-dose absolute diagnosis in these data. A decisive follow-up would score concealed, randomized known-current changes across matched cell ages and instrument channels, with independent branch-current logs, ordinary controls, and sustained and intermittent loads. Lock the reference-refresh rule, blind the analyst to the dose list, and include cells receiving no known ordinary start. Require improvement in largest errors and missed interventions as well as mean error. No internal-short or safety decision follows here.

Run `python3 -B test_intervention.py` for the standard-library replay. [Optional raw checks and claim comparison](SOURCES.md)
