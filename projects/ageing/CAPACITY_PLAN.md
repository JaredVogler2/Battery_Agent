# Energy versus capacity in paired A123 discharge checks

**A34–A36 · 27 December 2026.** [Borealis v1.1](https://doi.org/10.5683/SP3/23MFNE), [study](https://doi.org/10.1016/j.apenergy.2021.116440), [HPPC audit and license](A123_DATA.md). We know A31–A32 and the source protocol. An inventory shows 241 capacity CSVs, unmatched and duplicate names, steps and warnings. No 1C capacity-test energy, voltage or capacity result was scored here before defining these comparisons. The three driving histories are reused.

## A34 · Repeatability and end of life

Reconstruct all Cap_1Ca and Cap_1Cb CSV discharges. Check cell serial and measurement ID, duplicates across folders, chronology, current and cutoffs, resets, interruptions and completeness. Preserve all decisions. Use positive delivered Wh and Ah over each main discharge only. Compare counter increments with right-end step-time integration of −VI and −I. Flag discrepancies above 0.04 Wh or 0.0125 Ah. Retain these for the primary analysis if structurally complete. Repeat with integrals. Record temperatures and times. Match A before B by instrument measurement ID, serial and cycle. Do not fill gaps.

Compare B minus A energy, capacity and mean voltage. Report signed, absolute and extreme differences by cell and overall. Treat a difference above 0.04 Wh in either direction as material here. For means of each pair compare first drops below 80% of that serial's initial mean Wh and mean Ah. Also report first crossing confirmed at the next observed visit, preceding check, and A and B alone. No interpolation. Report censoring.

## A35 · Does capacity loss describe energy loss adequately?

Predict each later pair's mean Wh from its measured mean Ah using the initial ratio of Wh to Ah for that serial. This diagnostic uses complete current Ah. Compare with using the preceding ratio. Report MAE, signed bias and overestimates above 0.25 Wh. Require capacity retention within 2 percentage points of energy retention on every later pair and identical first confirmed 80% crossings on each serial. Compare with repeat variation. Repeat with integrated outcomes.

Decompose E = Q V changes from the initial visit into average V across the two endpoints times ΔQ plus average Q times ΔV. Also compare energy integrals over the common delivered-Ah interval and energy outside it for corresponding A and B discharges. Report disagreement between conventions. Neither calculation identifies a mechanism.

## A36 · Can a preceding pulse test predict full discharge energy?

Match eligible A32 HPPC and paired capacity visits by serial, measurement ID and cycle. Verify the HPPC finished before A. Scale net HPPC Wh remaining at the first complete half-hour pause by the initial ratio of 1C pair energy to this HPPC reading. Compare with analogous HPPC Ah scaling, previous observed 1C pair energy held constant and an updated Wh ratio using the most recent earlier matched pair. Use identical targets. Repeat using step-clock integrals in both procedures. This assumes a completed pulse test.

Require at least 30 later comparisons across three serials, at least 20% lower MAE than persistence, wins on at least two serials and no overestimate above 0.25 Wh for the initial Wh ratio to advance. Keep other estimators descriptive. Average visits equally within serial and then serials equally. Report raw counts separately and examine failures. Criteria have no safety interpretation.
