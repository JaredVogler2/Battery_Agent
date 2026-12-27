# Does the discharge window result transfer to sodium ion?

**A39–A41 · 27 December 2026.** [Bahrke et al. measurements](https://doi.org/10.14459/2026mp1840745) · [Article](https://doi.org/10.1039/D6EB00020G) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This is a retrospective contrast to the [A123 LFP findings](../../manuscripts/capacity-energy/). Earlier work used the same sodium files for capacity prediction, reference energy and meter checks. We have inspected step structure and examples. We have not scored these window comparisons. No inference of intrinsic chemistry differences between datasets.

## Population and measurements

Use all 818 A16–17 cycling check-ups from 33 serials. Verify raw source checksums and the two reference discharge sequences, checking step clocks, current, cutoff and consistency between integrated Ah and Wh and step counters. Use the second reference for primary analysis. Repeat with the first, pairing A to A and B to B. Order by recorded dates. Retain the earliest acceptable check for each serial as its reference. Do not assume that check describes a new cell. Do not combine serials across cycling protocols.

Require complete paired reference discharges and at most 0.5% absolute discrepancy in Ah and Wh relative to their full reference, separately for each contributing step, following A16. Check invalid current direction, interruptions, nonmonotone clocks and identity conflicts. Keep all exclusions visible. Test sensitivity to the earlier A16 whole-record filter, temperature at reference start within ±2 °C of the baseline, and excluding visits recorded on a different instrument channel. Do not require that an earlier partial discharge or its initial pause satisfy the original forecast criteria for the primary reference comparison.

## A39 · Matched delivered charge

Primary comparison uses step 17, the nominal 0.625 A discharge before taper. Integrate on the step clock by right endpoints and interpolate cumulative Wh linearly over Ah. Compare each later mean voltage to the earliest mean, once over each complete step and once over the same absolute delivered charge (the shorter of the two). Count later tests that are shorter, have a higher full mean, and have a lower common-window mean. Report opposite cases, ties, per-serial fractions, results in both repeats and raw counts. Use equal serial weighting for means. Challenge the direction under independent per-trace ±1% current gain and ±1 mV bounded voltage error on fixed samples as in A38. Report ±5 mV as well. Require at least half the serials to show the primary reversal on at least two visits under ±1% and ±1 mV, and at least 20% of later visits under equal serial weighting, to call this pattern frequent on this archive.

## A40 · Changing the endpoint

Within the same histories compare the primary window against adding the following step 18 voltage hold. Also compare earlier cutoffs at the first recorded step-17 voltage at or below 2.0 and 2.5 V, including that sample. Use identical dates and baselines for each variant. Report missing crossings. Compare sign changes and reversal counts across endpoints, relative changes in Ah and Wh, and sensitivity to endpoint convention. The archive did not physically stop early. A post-hoc early cutoff cannot model recovery or future ageing under a changed procedure.

## A41 · Retention and first crossing

For both the step-17 and extended endpoints compare normalized Wh and Ah retention in each arm. Report the largest absolute difference in percentage points, and first visits below 80% of the corresponding baseline confirmed by the next observed check. Include previous check and time of confirmation. Retain right-censored series and report unmatched events separately. Evaluate the A35 criterion of agreement within two percentage points everywhere and identical first confirmed visits where observed. Neither censored cases nor irregular observations establish exact lifetime agreement. Compare integrated and step-counter endpoints and record which conclusions change.
