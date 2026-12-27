# A12 · Does an earlier error help after cycling?

27 December 2026 · Before reviewing the opening discharge energies in the cycling series. A02 reference results and A07–A11 are known. We have checked the manifest, a cycling header, pause rows, raw file integrity and previously published start times. The [A09–A10 plan](CYCLING_ENERGY_PLAN.md) defines the primary evaluation and remains unchanged.

On exactly the A10 primary records apply the A11 unscaled correction to the A09 estimate. With fixed calendar lookup f and last earlier eligible opening discharge p, predict Wp + f(V) − f(Vp). Compare Wp alone, f(V), and A10's previous-reference scaling. Use one calibration, with endpoint clamping as in A07. Use only sampled prior visits ending before the target begins.

Require at least 20 cells and 45 paired records, cell-balanced mean absolute error below 0.10 Wh, at least 20% improvement over both Wp and f(V), and maximum overestimate at most 0.25 Wh. Additionally reject an advantage if omitting one serial from scoring reverses either comparison. Report small and large absolute voltage changes split at 50 mV, a round descriptive threshold chosen before seeing these changes. Repeat with the A10 temperature filter. Do not tune to target outcomes.

Use the last first-visit calibration file's end as the primary date boundary in both scenarios. Check voltage coverage before clamping. Use other eligible cells in each date cohort for the retrospective protocol comparator. Report missing comparisons and counts of errors above +0.25 Wh and absolute errors above 0.25 Wh. Fit A10 normalized values separately. Filter training, prior and test records in the temperature sensitivity. Retain original selection if retrieval is incomplete. No independent lot or safety guarantee follows.

## Completed comparison · 27 December 2026

Correction averaged 0.06099 Wh error on 84 paired checks. Three overestimates above 0.25 Wh failed the screen. [Results and limits](../../manuscripts/energy-transfer/) · [Reproduce](REPRODUCE.md#transfer-and-follow-up)
