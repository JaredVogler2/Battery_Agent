# Testing how discharge rate changes ageing diagnostics

**A46–A50 · 28 December 2026.** [Duque, Kollmeyer and Naguib, Borealis v2.0](https://doi.org/10.5683/SP3/UYPYDJ) · [Test sequence](https://borealisdata.ca/api/access/datafile/646538) · [Known 1C findings](../../manuscripts/window-transfer/). We reviewed ZIP inventories, test labels and 1C results. This specifies comparisons before scoring the other rates. All rate comparisons are observational and within case. Cells were not assigned to age at these three constant discharge currents.

## A46 · Reconstruct the visits

Audit every author-extracted nominal 0.5C, 1C and 2C discharge in all nine archives. Compare names, measured intervals, descriptions, start and end timestamps, current direction, elapsed clocks, temperature, discharge coverage, counters and duplicate electrical content. Account for every unmatched file. Group by case and schedule folder. Use the last distinct half-rate discharge labeled a before the 1C measurement (prefer a2), then the 1C measurement, then 2C in chronological order. Do not count duplicated exports as repeats. Keep the b checks following drive cycles separate. The source text mentions two 2C checks but Table I and our directory inventory show one per complete schedule.

Require full, contiguous intervals ending near 2.50 V, monotone elapsed time and unique histories. Integrate current magnitude and instantaneous power by right endpoints on elapsed time as in A42. Flag differences from offset-adjusted counters above 0.015 Ah or 0.054 Wh, counter resets, intervals above 2 s, current deviations over 24 mA, terminal voltage more than 2 mV from cutoff, and missing or outside 5–50 °C temperatures. Retain interpretable electrical tests with questionable temperatures for primary analysis. Show the effects of exclusions. Preserve all decisions and any departures from this plan.

## A47 · Life thresholds at three rates

Compare Ah and Wh relative to each rate's own first matched measurement. Report the first two successive retained visits strictly below 80%, previous and confirmation visits, unconfirmed cases and censoring. Use the same visit axis across rates with 1C filename labels for spacing. Compare the lead of Wh over Ah at each rate and whether 2C energy crosses earlier than 0.5C in every case. Repeat with second reference, the first half-rate measurement in place of the last, counters, trapezoids and excluding temperature flags. Recheck with mandatory adjacency across the original schedule grid.

## A48 · Rate penalty and endpoint loss

At each later visit subtract the 2C energy retention from 0.5C energy retention in percentage points. Test for a positive final difference in each case and compare with the analogous Ah difference. Report intermediate visits and equal-case summaries. Use conservative bounds allowing independent ±24 mA and ±2 mV per reading at fixed endpoints, as in A45. Report whether each final sign survives. Split the instantaneous difference in Wh into energy difference over equal delivered charge and energy beyond that common window on the longer trace. Compare each part with its baseline value. Do not equate the tail with irreversible capacity loss.

## A49 · Equal-charge voltage

Use a fixed prefix of 1.50 Ah (half nominal charge) where supported, with 0.75 and 1.00 Ah sensitivities. Interpolate accumulated work linearly within an interval. Compare the change since baseline in mean 0.5C minus 2C voltage at the same delivered charge. Require positive growth in all six cases at the last complete visit to support a common direction there. Bound the sign under the same reading errors, explicitly accounting for a moving charge endpoint. Show unsupported cases, the first-versus-last half-rate repeat difference, and sensitivity to matching start temperatures within 2 °C.

## A50 · Test a straight line in nominal current

At the same prefixes the affine interpolation baseline predicts the 1C mean from 0.5C and 2C with weights two thirds and one third. Record signed errors, nominal accuracy, failures under the measurement bounds and repeat dependence. Reject uniform agreement for these histories if a supported visit excludes zero under the full error allowance. Report case counts and initial versus later results. This tests interpolation across recorded nominal procedures. Voltage versus true current at fixed electrochemical state would require more controls.

All decisions concern the recorded sample paths, with fixed cutoff data. The schedule fixes test order. Initial state, recovery, charging history, temperatures, unmeasured transitions and unequal follow-up could matter. No ranking of charging protocols or causal degradation claim follows.
