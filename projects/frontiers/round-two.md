# Five battery studies · second round

28 December 2026 · [Previous round](README.md) · [Methods manuscript](adaptive/next/) · [Publication assessment](../../research/publication-review.md) · [Claim register](../../research/claims.csv)

[Six-page visual summary](../../research/artifacts/3bee18b6/Testing-five-battery-ideas.pdf) · [Finite-window measurement proposal](../../research/artifacts/3bee18b6/measurement.md) · [Reproduction package](../../research/artifacts/3bee18b6/)

## Decisions from this round

| Study | What changed | Experiment worth doing |
|---|---|---|
| [F10 · Adaptive electrolyte](adaptive/next/) | Two explanations that fit six published ratios can agree through the entire first hour. At minute 81 all allowed predictions separate by over 4.13 percentage points in the reference scenario. | Verify the original clock and reference capacities first. Reserve an independent observation around minute 81 if the assumptions survive. |
| [F06 · Hidden damage](diagnosis/next/) | In a paired voltage model, a mismatch of less than 0.88% in relaxation rates can conceal a 1 mV decline even with continuous monitoring at ±0.1 mV. | Independently measure charge loss and characterize how well the two histories match. |
| [F07 · Repairing silicon](healing/next/) | When the original test rate returns, the ordinary PVDF binder rebounds more than the self-healing formulation. The latter still holds more charge. | Measure capacity from the non-silicon ingredients, fast utilization and the same physical contacts through time. |
| [F08 · Magnesium and calcium](multivalent/next/) | Two forms of vanadium pentoxide reverse the predicted ranking of the ion-barrier difference. On seven similar hops every increasing or flat recalibration misses by at least 544 meV somewhere. | Recompute both ions in both structures with common methods, then check accessible phases and transport. |
| [F09 · Oxygen storage](oxygen/next/) | A drop in the oxygen share alone cannot explain the mean voltage loss in the tested accounting model. At least one assigned mean falls by about 212 mV or more on Fig. 2. | Independently measure oxygen and metal contributions. [A second plot](oxygen/next/crosscheck.md) gives about 207 mV on the same experiment. |

These are new analyses and testable hypotheses. All experimental data and reference calculations come from earlier publications. There is no demonstrated new cell chemistry, established priority, patentability determination or proposed operational restart rule.

## Engineering proposals for review

**Thermal recovery measurement.** Compare two readouts on independently timed, matched specimens. Use an optical or bulk transport channel to bound the latest possible onset and a capacity channel to test recovery. Use a common temperature reference and a blank to estimate timing offsets. Calculate the prediction intervals again for the actual readout duration. If a validated bound cannot exclude starts at minute 70 or later, the 81-minute discrimination loses its guarantee. Neither channel should enable a safety interlock to reset based on this result.

**Silicon contact test.** Extend the [earlier proposal](../../research/artifacts/8eb7f62c/PRIVATE-REVIEW.md) with a known-connected reference and a blank containing only the other solids. Use them to estimate a lower bound on fast-rate utilization and an upper bound on parasitic capacity. Require an access-loss-and-return bound above zero before calling a rebound a candidate for contact imaging. Compare the same sites against an electrode without reversible bonds. A negative result still permits slow kinetics or prevention of damage.

**Diagnostic and materials screens.** Use opposite polarization histories only after estimating rate mismatch on known-stable cells. Label a diagnosis unresolved when a plausible mismatch can explain the record. For materials screening, require a blind comparison against a constant difference learned from other sources. For oxygen accounting, carry signed reaction and signal-calibration uncertainty into the result.

These ideas require comparison with existing equipment, published methods and patent families. They are public working proposals. No inventorship or legal priority is inferred from this record.

## Reproduction

Run `python3 -B projects/frontiers/verify.py` from the repository root. The same ten suites run in the [full repository check](../../tools/README.md). See the [source instructions](README.md#reproduce-the-analyses) and each study's README for the optional original-file comparisons. Each study contains its inputs or extraction instructions, implementation, results, numerical checks, assumptions and source notices. Use the individual manuscripts for the precise units and scope of each claim.
