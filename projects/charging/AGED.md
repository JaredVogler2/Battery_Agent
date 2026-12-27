# A test on two April records labeled aged

**C09 · 27 December 2026** · [Frozen plan](IDENTIFIABILITY_PLAN.md) · [Reproduction](REPRODUCE.md#aged-cells-and-forecast-limits) · [Earlier model](PARTICLES.md)

The finite-particle voltage forecast failed on both April records with the January parameters held fixed. The full 220 mAh charge offset seen on January 18 did not recur. A smaller offset of 27–35 mAh after the first discharge agrees with the same register explanation.

**Safety finding.** The final block reached recorded pulse voltages of 4.579 V and 4.475 V. On both channels every pulse in that block ended above 4 V. These are historical observations, unsuitable as operating instructions. The five-point charge label check raised no flags. That check cannot establish voltage safety, remaining capacity or the condition of a cell.

## Scope and timing

The [publication repository](https://github.com/chueh-ermon/battery-fast-charging-optimization/tree/0068fd0136bcd65884f5cd94b2b967c1ba73a668/figures/SI/cell_char) for [Attia et al.](https://doi.org/10.1038/s41586-020-1994-5) contains two April 19, 2019 galvanostatic intermittent titration files. The figure script selects CH34 through a nonrecursive glob. CH33 is under [unused](https://github.com/chueh-ermon/battery-fast-charging-optimization/tree/0068fd0136bcd65884f5cd94b2b967c1ba73a668/figures/SI/cell_char/unused). We treat CH34 as primary and CH33 as a sensitivity. The reason for exclusion is unknown. Both filenames say aged. Neither the cycle history nor a measured state of health is established here. Differences from January cannot be attributed to aging.

The metadata list different item identifiers, the same test number and instrument, an identical start time, schedule 2018-11-20_GITT_loop.sdu and zero resumptions. The last data rows occur 86,275–86,276 seconds after the metadata end times if interpreted on the same numeric scale. Within each measurement file the difference between DateTime and Test_Time varies by less than one microsecond at recorded precision. Those clocks may be derived from one another. We use Step_Time for durations. CH34 contains 18,996 temperature readings spanning 23.69–32.44 °C and CH33 contains 19,072 spanning 23.92–32.04 °C. We have no independent calibration. [Clock and temperature audit](results/aged_timing.csv)

## Cumulative charge check

Both files start at step 2. We set input to zero at the start of the first charge pulse, use 1.1 Ah as the nominal denominator and follow the [earlier audit](../../manuscripts/pulse-accounting/). Step duration, the sign of current and the measured charge increment were checked. Neither channel missed an early or hour reading under the 0.1 s tolerance.

| Channel | Discharge count at first rest | Removed at first return | Subsequent offset over label | Max counter disagreement |
|---|---:|---:|---:|---:|
| 34 | 34.859 mAh | 185.147 mAh | 3.170–3.207 points | 0.131 mAh |
| 33 | 26.676 mAh | 193.355 mAh | 2.421–2.460 points | 0.177 mAh |

Neither record met the 19–21 point criterion. All net positions round to the original 20-point bins. At the nominal 80% block the two channels reached about 83.2 and 82.5 points relative to the first charge start. Unknown initial inventory, actual capacity and charge loss preclude reading these as absolute percentages of charge.

**Exploratory check after scoring.** On all seven January and April records, subtracting the initial discharge count from 220 mAh and clipping below zero predicted the first amount removed within 0.031 mAh. This is consistent with a register already containing an earlier discharge when the first return begins. The register and integrated current can share a sensor. Causation requires the schedule and controller logs. Even a discrepancy under five points can matter on a steep voltage curve.

[All positions](results/aged_positions.csv) · [Register audit](results/aged_counts.csv) · [First returns](results/aged_returns.csv) · [Recorded voltage ranges](results/aged_voltage.csv)

## One-hour prediction with the first ten minutes

The three decay times selected in January were 420 s for a sphere, 510 s with previous current steps and 300 s for an exponential. We carried forward the January fast-file median changes and fit only the target rest's intercept and amplitude for the curve models. The [earlier methods](PARTICLES.md) define each model. The table shows absolute prediction errors in mV. Both channels have 36 rests.

| Model | CH34 mean | CH34 worst | CH33 mean | CH33 worst |
|---|---:|---:|---:|---:|
| Single-pulse sphere | 4.076 | 52.190 | 3.614 | 40.892 |
| Sphere with history | 3.639 | 37.390 | 3.198 | 27.325 |
| Exponential | 4.181 | 52.687 | 3.707 | 41.399 |
| Planar pulse | 6.739 | 18.004 | 6.957 | 18.002 |
| Inverse square root | 5.056 | 25.391 | 4.789 | 16.246 |
| Log time | 17.160 | 75.265 | 17.013 | 76.037 |
| Last reading | 8.166 | 94.279 | 7.378 | 80.018 |
| January block median | 6.306 | 92.179 | 5.558 | 77.918 |

The primary sphere missed every criterion in each file. We required at most 1 mV mean error and 3 mV worst error and at least 20% lower mean error than the best main control. Only five and four predictions fell within 1 mV. The worst errors were at the first pulse of the final block. Removing a single nominal rate never brought the mean below 2.56 mV. With history the average improved but the largest misses still exceeded 27 mV.

In a secondary comparison 35 positions had a matching January fast rate and block. Using the specific position's median change reduced CH34 mean error from 6.482 to 6.222 mV, and CH33 from 5.709 to 5.433 mV. The two April channels' observed changes differed by 0.931 mV on average and by as much as 14.261 mV. The same-day comparison uses both endpoints and does not measure predictive accuracy.

[Errors](results/aged_errors.csv) · [Results and subgroups](results/aged_results.csv) · [Decision](results/aged_gates.csv) · [Omitted rates](results/aged_omissions.csv) · [Same-day differences](results/aged_paired.csv)

**Decision.** Reject direct transfer of the sphere fit. Retain the first-return pattern as a test-data quality check. Verify register behavior against a controller log and independently measured current. See [C10](../../manuscripts/voltage-recovery/) for an assessment of what five readings can determine even when the assumed relaxation class is correct.
