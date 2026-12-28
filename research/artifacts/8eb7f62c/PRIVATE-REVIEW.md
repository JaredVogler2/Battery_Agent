# Restricted research review · 28 December 2026

**Record BA-F-01, v1** · Technical hypotheses for the repository owner. Keep this document apart from publication materials. Related analytical work is in Battery_Agent revision 8eb7f62cde6f58eccc3a7e562fd5df930edf380e, projects/frontiers and research/claims.csv. The analyses and proposed general tests are intended for a public repository. Public availability can affect future patent options. The specific concepts below are provisional. No rights, novelty or exclusive access are assumed.

## Decision for this review

Develop the adaptive electrolyte timing method as a publication candidate. Investigate a combined assay for detecting actual reconnection in silicon as a possible engineering project. Hold off on material substitution until comparable multivalent structures are confirmed stable. The scientific cases below are independent. A result in one chemistry does not validate a second chemistry.

All designs here are unbuilt suggestions generated with AI assistance. No active-cell procedures, safety certification, calibrated instrument data or independent device validation accompany this record. Physical testing would need an appropriately equipped battery research facility and safety review.

## 1 · Tell preserved contacts from repaired ones (F01, F02)

**Constraint.** Yuca et al., DOI 10.1021/acsomega.5c04052, already show a healing polymer, external reconnection and silicon composite cycling. Attia et al., DOI 10.1038/s41586-020-1994-5, supply the separate battery rest data used in F01. Neither our capacity calculation nor a voltage trace can distinguish survival of old contacts from recovery of lost ones. The voltage study used different cells and chemistry.

**Instrument concept to investigate.** Use a paired, optically registered test coupon carrying separately addressable silicon bridges and a neighboring background track containing the same binder and carbon, with no silicon. Index the contacts with inert fiducial marks. Reserve an intact bridge and a permanently interrupted gap as references for drift and conduction through the surrounding film. Use independent current and voltage leads for each bridge. Synchronize imaging, conductance and an independent displacement measurement. Evaluate the measurement first on inert, unpowered test structures. A high-resolution alternative is cross-sectional tracking of a labeled subset if optical access perturbs the film.

**Question to protect, if any.** Can spatial registration plus the two reference tracks distinguish actual restoration of an individual contact from a conductive detour through a changing background? Existing crack-monitoring coupons, four-terminal measurements, self-healing conductors and operando imaging are direct prior-art risks. The combination could already be conventional. Search patent families and non-patent work on each element and their combination before circulating a design.

**Prospective comparison.** Randomize independent coupons between reversible and blocked-bond controls with matched thickness, silicon loading, initial conductance, porosity and modulus as far as feasible. Treat coupon and batch as replication units. Keep fields and failed tracks. Freeze signal uncertainty and minimum persistence from references before unblinding. A candidate event requires simultaneous loss of visible contact and local conductance, then restored contact at the same location and electrical recovery beyond the interrupted-track uncertainty. Require persistence after removal of the imposed test deformation. Score frequencies blinded to formulation and report all eligible contacts and all lost contacts separately. Conditional recovery alone can be misleading when loss rates differ.

**Failure and cost.** If interrupted gaps recover the same conductance, the background path defeats attribution. If damage is prevented but reconnecting contacts are absent, change the project to preservation. Reject a practical gain if matching total areal loading and thickness erases the advantage. Leads and imaging windows can change stress and invalidate transfer to production electrodes.

## 2 · Separate bulk clearing from interface recovery (F05)

**Constraint.** Lan et al., DOI 10.1002/advs.202400953, already describe a thermoresponsive electrolyte. Its plotted ratio and the listed capacities do not support a verified common normalization. Determine the time origin, individual capacities and specimen identities before building anything. The 50-minute contrast belongs to two fixed examples and has no value as a safe operating rule.

**Instrument concept to investigate.** Compare synchronized channels filled from one electrolyte batch. Pair a transmission window and blocking-electrode bulk conductivity measurement with an electrode-bearing interface measurement. Give each channel independent thermometry and a shared time reference. A geometrically matched nonswitching electrolyte provides a control for thermal equilibration. Vary gap thickness in a separate set so that the path-length dependent resistance can be separated from a residual interface term. Record optical, bulk and interface changes separately even when their order disagrees. Thin optical windows may change heat flow and particle settling. Control those effects before interpreting a time lag.

**What would distinguish this from a standard assay?** Search thermal shutdown electrolyte diagnostics, optical turbidity coupled to impedance, multi-gap conductivity cells and operando reference-cell arrays. Determine whether comparing independent onset intervals conditional on temperature coincidence adds information beyond established synchronized measurements. No search to date establishes that it does.

**Decision rule.** Derive matching tolerances from independent blanks. Use unheated matched specimens and independent cells for capacity endpoints. Freeze the time origin and recovery definition. Compare early readings against both stored example curves, including clock error and the time spent measuring capacity. If optical and bulk response return before the interface does, test an interface explanation separately. If the lag disappears on temperature alignment or changes with window geometry, reject the material interpretation. No automated permission to restart is proposed.

## 3 · Check an ion ranking over a usable operating range (F03)

**Constraint.** Devi et al., DOI 10.1038/s41597-025-06196-x, and Canepa et al., DOI 10.1021/acs.chemrev.6b00614, already describe transport data and multivalent candidates. The matched cobalt comparison is computational. It compares different materials containing different ions. It gives no evidence that mixing magnesium and calcium in the same cell would help.

**Screening idea.** For each single-ion material, first remove unstable states, then rank the remaining contiguous filling windows by their worst transport bottleneck and reversible energy within that window. Compare to a dilute-ion ranking at matched energy. Check structural ordering and prefactors independently and repeat the screen under a second electronic-structure method. Reserve independent host families before calibration. Test the missing rich calcium–nickel structure only if comparable. A barrier above 567 meV challenges the current optimum for pairwise fitting at zero gain. A lower value alone proves no transport advantage.

**Failure and prior work.** Stop if the necessary phase or connectivity is lost, or an identified bottleneck is bypassed through a lower-energy pathway. Search composition-resolved kinetic screening, percolation, bottleneck optimization and restricted state-of-charge operation. Require a practical difference in usable energy at matched current and cycling conditions before considering a device claim. No new synthesis or composition is proposed.

## 4 · Identify when an oxygen signal loses its calibration (F04)

**Constraint.** Marie et al., DOI 10.1038/s41563-024-01833-z, already study trapped oxygen. The apparent inconsistency is smaller than the published uncertainty. A fixed oxygen share inferred from the same signal is a weak external calibration.

**Measurement idea.** Record a specimen-level charge ledger linking scattering measurements to matched gas and metal-valence observations. Compute bounds on the remaining oxygen contribution with shared calibration errors retained across states. Compare counterbalanced measurement sequences and separate matched specimens to test whether beam exposure itself changes the signal. Choose remeasurements using the worst feasible interval imbalance under each candidate calibration, including covariance and cost. Compare against uniform sampling on reserved cycles.

**Failure and prior work.** If a common conversion works under the controlled errors or the apparent anomaly follows acquisition order, retain the simple explanation. Search spectroelectrochemical charge balance, combined gas and X-ray methods, beam damage controls and optimal allocation of beam time. Expense and access to specialized equipment make this a lower priority until independent calibration data exist.

## Record still needed before any filing decision

- Human contributors, individual conception dates, employment, contracts, funding, ownership, custodian, reviewer, confidentiality terms and intended jurisdictions are unverified. Git history alone cannot supply these facts.
- Keep a dated log of earlier publications, public pushes and any private circulation. Include the source authors’ prior results and all adverse comparisons. Check the actual public history of the analytical milestone. This document does not establish any priority date.
- Obtain dated engineering drawings and experimental records, calibration logs, frozen analyses, raw failures, cost estimates and an independent reproduction. Compare each essential feature with published work and patent families, including claims and dates. Seek appropriate legal review before any disclosure decision regarding specific implementations.
- No filing, manuscript submission, third-party outreach or authorization to release this note has occurred here. No patent search or legal determination has been made.
