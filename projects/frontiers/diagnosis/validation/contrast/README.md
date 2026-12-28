# Two voltage landmarks reveal a change in load, and a missing response

**F16 · 28 December 2026 · Offline reanalysis of recorded dynamic discharges**

[Plan](PLAN.md) · [Exploration log](FOLLOWUP.md) · [Equations and proofs](METHODS.md) · [Sources, prior claims and replay](SOURCES.md) · [Instrument](instrument.py) · [Signed measurements](changes.csv)

**Timing the discharge between two matched voltage states reduced the mean error on every one of 19 cells.** Compared with timing from the start, the error fell from **3.70 to 1.78 mS** across 171 nominal changes of at least 10 mS in either direction. The largest error fell from 28.19 to 20.32 mS. Both methods missed the same 20 mS addition. A separate charge-balance check questions whether that episode is a usable positive control.

These are *nominal changes in an external parallel resistor* in [Cui et al.](https://doi.org/10.1016/j.patter.2023.100732). No independent branch-current trace, concealed assignment or new physical test is available. We had seen the earlier results on these same cells and knew the anomalous episode. The two-state idea preceded this reanalysis. The chosen endpoints, signed estimator, uncertainty analyses and thresholds below are exploratory.

![Each of 19 cells shows a smaller paired mean error on large changes. On cell 46 the charge difference at 3.50 V reaches only 1.6 mAh against an expected 169.5 mAh.](comparison.svg)

## What to measure

Take two adjacent discharges with the same repeated load pattern. At the same point after each large pulse, read the voltage just before the next load step. Interpolate to find two comparable states, **4.00 and 3.50 V**. Starting the clock at 4.00 V cancels a constant initial charge mismatch. Recovery, ageing, polarization and profile mismatch can still move the states.

For each discharge obtain the intervening hours $H$ and integrated terminal voltage $J$ in V h. Form $d=I_*(H_\mathrm{before}-H_\mathrm{after})$ with the supplied mean current in mA. Use $d/J_\mathrm{after}$ for positive $d$, or $d/J_\mathrm{before}$ for negative $d$. The result in mS changes sign when the files are reversed. A slower discharge is treated as the ordinary comparison using only these measurements. The exact derivation assumes one ordinary leg, equal accessible charge across the two states and a repeated effective current. For two already loaded legs the estimate can attenuate the change.

The [offline program](instrument.py) accepts isolated CSVs with header `seconds,volts` in original sample order. It receives no charge history, ordinal, assigned resistance, chemistry label or current trace. It needs a known waveform, an externally specified current scale (here 720 mA for NCM811 or 640 mA for NCM523) and comparable records. A missing landmark gives no estimate.

~~~sh
python3 -B instrument.py earlier.csv later.csv --ma 720 --mode signed
python3 -B instrument.py ordinary.csv test.csv --ma 720 --mode segment
python3 -B instrument.py ordinary.csv test.csv --ma 720 --mode pulse
~~~

`segment` uses a verified ordinary first leg even for a negative estimate. `pulse` gives a separate nine-state comparison ending at 3.60 V. [Availability](episode.csv) of the 3.50 V estimate on test records ranges from 6,859 to 11,172 s after discharge start, median 10,772 s. The earlier 3.60 V estimate saves a median 35.8 min on NCM811 and 47.7 min on NCM523.

## Test both directions without clipping

The 532 records give **513 adjacent changes**. There are 95 large increases, 76 large decreases and 342 smaller changes. Each cell has five large additions and four large removals. The series ends after adding the largest load. All errors here use *signed* estimates. A miss includes the wrong sign or insufficient magnitude, a false crossing is either sign on a smaller change. Compare the same decision threshold within each column. The true large-change boundary stays at 10 mS. A second threshold at 7.5 mS lies midway between the largest small dose and the smallest large dose.

| Signal, same adjacent pairs | MAE, large | MAE, all | Worst | False / missed at 10 | False / missed at 7.5 |
|---|---:|---:|---:|---:|---:|
| Time from start, symmetric 3.7 V clock | 3.697 | 2.158 | 28.19 | 0 / 34 | 3 / 13 |
| 4.00–3.50 V time alone, assume 3.7 V | 1.814 | 1.095 | 20.32 | 0 / 30 | 1 / 4 |
| **4.00–3.50 V time and integrated voltage** | **1.776** | **1.085** | **20.32** | **0 / 29** | **1 / 4** |
| Same, round raw voltage to 10 mV first | 2.616 | 1.867 | 22.84 | 0 / 33 | 1 / 7 |
| Same states, also integrate upstream current | 1.808 | 1.114 | 19.81 | 0 / 28 | 1 / 5 |
| Stop at 3.60 V, time and integrated voltage | 4.100 | 2.003 | 20.36 | 4 / 10 | 5 / 5 |

[By chemistry and direction](direction.csv) · [Paired cell means](paired.csv) · [Held-cell controls](fitted.csv). The gain comes mainly from **where timing starts**. Integrating voltage adds little over a constant 3.7 V. The current channel does slightly better on the worst case and on misses at 10 mS. The earlier two-point stop raises false crossings and mean error. Estimating the change as if the first leg were always ordinary increases large-change MAE to 3.207 mS. A nearest-level classifier trained on other cells of the same chemistry with the complete signed dose list achieves 0.760 mS and a worst error of 21 mS. The same classifier using just two-state time also reaches 0.760. Unseen strengths require a different test.

* **By chemistry.** On 15 NCM811 cells the large-change error falls from 3.855 to 1.669 mS and misses at 10 from 30 to 24. On four NCM523 cells it falls from 3.103 to 2.178, but misses rise from four to five. Removing cell 46 from the pooled comparison reverses the small remaining worst-error difference, 16.10 vs 16.13 mS. Paired means favor the two-state signal on all 19 cells. Fixed order, shared adjacent records and post hoc selection prevent treating these as independent validation.
* **By direction.** The large additions improve from 3.273 to 1.473 mS, removals from 4.226 to 2.155. Against the nominal assignments the new signed estimate misses 15 additions and 14 removals at 10. At 7.5 the four misses are cell 46 episodes 22 and 23 and cells 49 and 52 episode 21. The false crossing is cell 53 episode 18. If the threshold is optimized *on these answers* for zero false crossings, at least four changes are missed versus 15 for the symmetric start clock.
* **Verified ordinary.** Compare every record with its last earlier ordinary, including ordinary-to-ordinary negatives. This requires external baseline verification. Using the [earlier first-reference clock](../intervention/), refreshing that clock, and refreshing the two-state signal gives 3.255, 3.266 and 1.470 mS on 95 larger additions after flooring estimates at zero. At 10 mS the respective false/miss counts are 1/9, 0/17 and 0/15. **The original clock misses fewer additions than either refreshed estimate.** At 7.5 they give 15/3, 5/3 and 2/1. The clipped worst remains 20 mS. The [verified-reference scores](verified.csv) also show why blindly comparing with the preceding loaded leg can flatter a classifier that floors negative results.
* **Drift and background.** On 247 nonadjacent comparisons with both legs assigned loads, large-change MAE reaches 5.167 mS. On 247 ordinary pairs the largest apparent change is 8.290 mS. [Thirteen fixed-assignment histories](fixed.csv) supply 5,041 comparable neighbors at **3.90–3.50 V**, using archived current-defined markers. At ±10 mS the start clock gives 10 crossings, the two-state clock **11** and measured charge **one**. Keeping the first reference for the two-state clock gives 3,828 crossings of 5,049. Reference refresh can hide a persistent background. Absolute leakage remains unidentified.

### Which sensor should the comparison trust?

[Cell 67](departures.csv) accounts for ten of the eleven two-state drift crossings. From episodes 257 to 258 mean upstream current in the interval fell from 721.33 to 614.33 mA. Timing indicated −35.40 mS, measured charge −0.91. A check on when the pulses occurred missed many such cases.

We explored one [hybrid comparison](guard.csv) after inspecting this failure. Keep the two-state time estimate unless the absolute change in measured mean current divided by the protocol scale exceeds the largest change seen in the alternating NCM811 pairs, 1.307%. Then use the charge integral. At 3.90–3.50 V this changes no estimates on either alternating chemistry. It changes 28 of 5,041 fixed comparisons and lowers false crossings from 11 to **one**. Mean absolute change is 0.280 mS versus 0.338 by timing alone and 0.454 using measured charge throughout. Using the meter throughout still has the smaller worst error, 10.18 vs 10.50 mS. The hybrid requires a meter and the fixed arm has no known interventions. The apparent gain comes largely from a single cell.

## A failed 20 mS positive control under a stated error budget

Cell 46 episode 22 is labelled 50 Ω. The estimates on addition and removal are **−0.32 and −0.13 mS**. Comparing the preceding assigned 10 mS directly to this record suggests −9.93 mS despite the nominal increase. All comparisons reuse the suspect waveform. Across the two states, 20 mS continuously applied to the recorded voltage implies **169.505 mAh** of bypass. The aligned upstream meter difference is just **1.618 mAh**. The underlying marker lists for episodes 21 and 22 have the same 33 entries. Corresponding marker times differ by at most 1 s and voltages by at most 2.79 mV. A [bounded-error collision](METHODS.md#an-observation-collision) can make the full timing summaries indistinguishable.

We allowed arbitrary starting charge offset and a static displacement of the recorded voltage proportional to voltage, with **unrestricted signed amplitude** on the resulting first-order charge template. This even permits an unphysical correction favorable to the challenger. Full 20 mS requires **69.61 mAh** maximum remaining error at an individual landmark. Just the three states **4.00, 3.60 and 3.50 V** prove this lower limit. Zero needs 2.10 mAh. The largest minimum error for full nominal load among all assignments on the other 14 NCM811 cells is 27.35 mAh. With that retrospective allowance, [constant loads](shift.csv) fit only **0–7.98 mS**.

Allow the branch to vary anywhere between zero and 20 mS instead. The [sharp trajectory bounds](duty.csv) allow **0–42.54%** of full integrated bypass charge with that same static nuisance and fixed template. The coarser argument based on the three-state inconsistency alone allows up to 50.13%. Timing in place of the current integral gives 0–33.25% using its own allowance. These fractions describe voltage exposure. Switch times are unknown. The calculation cannot identify contact loss, resistor tolerance, record mismatch, state misalignment or a battery mechanism.

**How fragile is that limit?** Independent template errors of ±5%, ±10% and ±20% move the meter upper limit to 56.48%, 81.32% and 100%. With widened electrical measurements it is 83.99% even at the central template. Combining that widening with ±5% template error gives an uninformative 100% under unrestricted amplitude. A separate no-template [sensitivity](envelope.csv) also loses exclusion when its allowance rises to 60 mAh with the widened readings. These allowances have no prospective calibration.

The central free-shift audit admits full nominal exposure on 265 of 266 additions. **It also admits zero on 209**, including 38 of 95 larger additions. The cell-excluded maximum becomes much larger whenever cell 46 enters calibration. In particular, for cell 53 episode 24, the meter gives 155.73 vs 293.05 mAh implied. A same-dose comparison with NCM811 excludes continuous 33.33 mS, but the all-dose allowance admits 0–100% duty. The narrower allowance has many failures elsewhere. The study provides a consistency check and a reason to seek independent current records.

## What would change the decision

Keep the signed two-state measurement as a **laboratory comparison and data-quality check**. A credible next test would lock 4.00–3.50 V and both decision thresholds, conceal order and nominal strengths, record independent branch current, and include randomized ordinary, intermittent and sustained changes and repeated unchanged loads across ages. Include unknown starting loads and non-grid strengths. Calibrate the landmark and template error limits on separate cells. Score both directions, the current comparator and the same simple two-state clock. Reject a claimed practical advantage if the simpler clock matches the errors and misses, or if independently verified continuous controls violate the proposed bounds. The current evidence cannot support internal-short diagnosis, a safety claim or a broad patent claim.

Run `python3 -B test_contrast.py` for the offline suite. [Reproduction and claim comparison](SOURCES.md)
