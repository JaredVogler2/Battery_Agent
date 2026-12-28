# Can real Li–S cells satisfy the scheduling assumptions?

28 December 2026 · Written after reading the metadata and ReadMe for [Capkova 2025](https://doi.org/10.5281/zenodo.16527416), before inspecting numerical files. The archive contains reference tests and cycling, with no stated replication of the target recovery assay.

## Gate 1. How similar are cells before different treatments?

Use every distinct fresh specimen or condition with an initial common reference test. Verify that the protocol is shared and whether entries are cell averages. Take the earliest common test and report the observed total discharge range. Distinguish measured, plotted and normalized capacities. If matching on total capacity, examine both plateau contributions wherever available and measure the largest compatible subset. Preserve duplicate-looking observations until provenance can be checked. Subsequent tests after different aging are a stress control.

The target reference is hidden **accessible** charge at a fixed age after a cutoff. The schedule allows ±32 mAh deviation from that reference for each specimen, so two such inventories can differ by at most 64 mAh. At the same independently observed stop age, two ±10 mAh readings can differ by at most 84 mAh. For different ages account for the slope bound of 0.5 Ah/h. A raw full-discharge capacity or a plateau width is a proxy only. Large discrepancies there would challenge unscreened matching. A small discrepancy cannot establish recovery repeatability.

## Gate 2. When can cells begin resting?

If the archive includes individual first-discharge times, compute the spread under the same protocol, separate cells from sequential cycles, and compare to the [wall-clock margins](../span/). Otherwise calculate the timing difference implied by the discharge spread at the stated constant current. State when this calculation is hypothetical. Do not silently transfer that current to Zhang. Seek additional public time records if necessary.

## Gate 3. Direct checks

Look for independent paired post-rest measurements. At equal stop ages test the close-specimen assumption. At differing ages test the slope and monotonicity constraints allowing instrument uncertainty. Preserve current and prehistory labels. If these records are absent, specify a blinded measurement protocol, calibration and control checks, an offline implementation on synthetic data marked as such, and explicit criteria for setting aside the five-cell claim in the lab. Log departures after reading the data.
