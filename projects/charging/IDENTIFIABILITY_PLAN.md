# C09–C10 · Transfer to aged records and limits on early voltage forecasts

27 December 2026 · Plan before evaluating April voltage or charge outcomes. We know the [January results](../../manuscripts/pulse-accounting/) and the April filenames, metadata, script and step times. Both April files contain 36 scheduled rests with all six required times and first returns of approximately 667 and 696 seconds. Partial charge imbalance is plausible.

## C09 · January models frozen

Use the [publication repository](https://github.com/chueh-ermon/battery-fast-charging-optimization/tree/0068fd0136bcd65884f5cd94b2b967c1ba73a668/figures/SI/cell_char) April 19, 2019 GITT files labeled aged. CH34 is primary. CH33 in unused is a separate sensitivity with unknown reason for exclusion. Do not infer an aging effect or individual capacity. Repeat the [C07–C08 audit](PARTICLE_PLAN.md) from the first pulse, allowing for a file starting at step 2. Preserve current integrals, registers, timing, temperature coverage if available, five-point flags, 19–21 point offsets and smaller systematic discrepancies.

Keep January decay times at 420 s for the single-pulse sphere, 510 s for the sphere with history and 300 s for exponential. Use C07 median shifts by label with no refit. Include planar, log, inverse-root and last-reading controls. Score signed error, mean absolute error (MAE), maximum absolute error and fraction within 1 mV at one hour using five observations near 120, 240, 360, 480 and 600 s. Use C07 tolerances. Require single-pulse sphere MAE at most 1 mV, maximum at most 3 mV and 20% lower MAE than the strongest main comparator per channel. Include block, first versus later positions and omission of each rate.

Secondary test using only January fast records. For each block and rate apply the median ten-to-sixty-minute change for that exact position from eligible January records to April’s ten-minute reading. Compare to the four block medians on shared positions. Keep same-day agreement between April channels separate since the other channel’s endpoints would be unavailable for a live forecast.

## C10 · Is the one-hour voltage identifiable?

Consider a constant plus nonnegative decaying exponential terms. Seek two curves matching the same early observations but differing by over 2 mV at one hour. Such a pair precludes guaranteed 1 mV accuracy in the assumed class for that input. Try an exact mathematical example on the nominal time grid, and test bounded reading error at actual sample times on all eligible January and April rests.

For the empirical check allow at most two exponentials with times from 60, 120, 180, 240, 360, 480, 600, 900, 1200, 1800, 3600, 7200 and 14400 seconds. Limit summed initial amplitudes to 200 mV. Use per-reading tolerance 0.1 mV with sensitivities 0.05, 0.25 and 0.5 mV. These are hypothetical tolerances. Select witnesses using only early observations, then check agreement with the hour endpoint separately. Count verified pairs over 2 mV apart, fits without such witnesses and no fit found. Report by file and separately for the upper January charge group. Failure to find pairs cannot establish identifiability. Timing, bias, initial gradients, temperature and nonlinear electrochemistry limit interpretation.

This retrospective analysis does not prescribe charging, shortened rest periods or hardware changes.
