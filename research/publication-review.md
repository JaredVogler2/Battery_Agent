# Publication assessment · 28 December 2026

## 1. Lead methods paper

**Proposed title** — How calibration and experiment duration limit the detection of distributed diffusion times

[Exact identifiability and determinant proof](../manuscripts/uptake-amplitude/) · [Finite-time result and numerical certificates](../manuscripts/uptake-horizon/) · [Known-amplitude baseline](../manuscripts/uptake-timing/)

**Draft abstract.** A transient uptake experiment may show whether a single diffusion time can explain a heterogeneous population, even when it cannot recover the distribution. We study spherical particles with a prescribed concentration step and a known nonconstant distribution of positive diffusion times bounded away from zero and infinity. With known onset, a competing single-time response with unknown gain can interpolate any two distinct positive-time readings but fails at three. With a free baseline it can interpolate any three but fails at four. For bounded absolute error we characterize the best uniform approximation on a finite time interval. Three observations attain the full separation of the interval when the baseline is known. Four suffice with a free baseline, including the initial value. The optimal tolerance increases strictly with duration. For finite mixtures it becomes exponentially small at short times, with a first correction that depends on baseline information. For an equal-weight mixture of relative times 0.25 and 2.25, allowing 2% of the reference step under each explanation puts the critical duration at 0.590536 or 0.935556 in the same units, depending on whether the baseline is known or free. The result gives a measurement precision and duration requirement for distinguishing specified ideal responses.

**[Delayed first reading](../manuscripts/uptake-delay/).** With unknown baseline and amplitude, four well-chosen observations still achieve the limiting separation on a finite interval. The loss from missing the beginning can persist indefinitely. In the example above, starting at 0.0001 moves the critical terminal time from 0.93556 to 1.36938. A start beyond 0.000136145 makes guaranteed separation impossible at that precision. All times are relative to the model scale.

**[When five beat four](../manuscripts/uptake-onset/).** C47–C49 add uncertainty about the time origin under each explanation. Four readings still suffice for small enough uncertainty. At a specified larger uncertainty, five readings separate the alternatives at 0.554% per-reading error where any four fixed times fail. The difference in critical tolerances is only about 0.00108 percentage points. The mathematical limit is the strongest claim. Whether the effect matters experimentally needs a calibrated clock and a measured step shape.

**Review decision.** Prioritize the observation-count result. Present C44–C46 as the known-onset baseline and C47–C49 as its extension. Ask an independent reviewer to check the shifted derivative comparison, the continuation near zero and the five-interval exclusion argument. Retain the kernel proof as an appendix and include the numerical bracket checker. Scope the contribution to the spherical kernel, the specified nuisance parameters and the finite-duration result. There are clear precedents for size distributions altering measured uptake and for optimal discrimination of competing regression curves. The [literature screen](../manuscripts/uptake-horizon/#scope-relative-to-earlier-work) is preliminary. Obtain an independent mathematical review of the determinant signs, optimality argument and asymptotic remainder. A useful transfer test is a reference powder with independently characterized diffusion times, a measured instrumental baseline, finite first observation delay and comparison to a single-time fit. Actual electrodes can depart from the ideal boundary condition.

## 2. Empirical methods paper

[Three discharge rates](../manuscripts/rate-visits/) · [Temperature and current](../manuscripts/rate-visits/thermal.md) · [Local tests and audit](../manuscripts/shared-windows/)

**Core observation.** Across six specific Samsung 30T histories, the final mean voltage gap between 0.5C and 2C exceeded its initial value by at least 95 mV over the first 1.50 Ah under the stated metering assumptions. Matched charge separates this change from loss of the discharge tail. A heat correction is much harder to interpret. Two rejections with unrestricted coefficient size at ±0.5 °C each depend on one visit with unusual temperature readings.

**[Cross-archive test](../manuscripts/sodium-rates/).** A60–A65 test a different rate pair in 33 sodium-ion histories. The every-cell criterion fails. A useful contribution is the method for finding the smallest uncertainty in the starting charge that can change the conclusion. In this example that is about 9.45 mAh for mean gap growth under the specified meter errors. The only clear decrease coincides with an anomalous record. Keep both the original and screened results.

**Review decision.** Keep all visits, include the sensitivity results and report the six histories separately. A second laboratory or counterbalanced rate order would test generality. The independent units are cells. Avoid treating the 287 diagnostic visits as independent treatment replicates. A change of intrinsic resistance or a preferred charge protocol cannot be inferred.

## 3. Conditional technical note

[Inventory balance](../projects/materials/) · [Loading and area sensitivity](../manuscripts/sodium-loading/)

**Review decision.** Keep as a reproducible accounting check. On a cathode-only mass basis the extra sodium can cover the reported gain. On a two-active basis with equal areas the inventory alone is insufficient. A comparison of the actual electrode areas and absolute capacities could resolve whether the distinction matters for the published cells. Until that evidence is available, avoid drawing conclusions about the authors' mechanism or the cell-level energy gain.

**[Two additional sources](../manuscripts/sodium-comparison/).** Distinguish the measured first-cycle energy decomposition from the conditional 200-cycle inventory test. The former locates about 81% of the added discharge energy beyond the control's capacity on the stated basis. The latter is sensitive to efficiency shifts of roughly 0.05 percentage points in opposite directions. The [separate pouch estimate](../manuscripts/sodium-comparison/core.md) depends on a mass linkage and cutoff that require confirmation.

**[Cumulative energy](../manuscripts/sodium-throughput/).** M07–M08 show that ignoring additive weight inflates conditional energy gains in three comparisons. Only four of 97 cycle energies are known in each arm. Identify the predicted intervals as sensitivity results. Prioritize obtaining the NVP energy logs and verifying its inconsistent initial energy reports.

## 4. Short methods application

[Storage test timing](../manuscripts/storage-control/) bounds the largest apparent constant-power advantage robust to duration mismatch across admissible interpolations. A five-minute allowance removes the guarantee for the two CY samples. A further 0.1% scale allowance removes it in both HAIDI samples too. Retain as a test-design example pending matched-duration measurements and calibration data.

[Matching output](../manuscripts/output-match/) adds a within-cell reversal at an exploratory target. At 3.365 Wh per cell in the 25 °C CY sample, all four first pairs favor constant current. All four second pairs favor constant power. Report both alongside the three unusable shape comparisons. This merits a repeat-order investigation with independently measured changes in stored energy.

These are research judgments. Peer review, scientific priority and patentability remain open. No journal submission or patent filing has been made.

## 28 December follow-up · Readings after a gradual start

**Methods candidate for independent review.** [C50–C53](../manuscripts/uptake-ramp/) extend the onset paper to a prescribed concentration ramp. The most useful contributions are a turning-point result for overlapping windows, a timing transition and a certificate against every four-time schedule even with jointly uncertain shares. The planned powder test gave a negative result at the primary allowance. At five times that allowance the mathematical effect survives rounding. The remaining margin can be about one millionth of the full step. Seek independent proof review, broader literature checks and a measured boundary response before claiming practical value.

**Secondary studies.** [M09–M10](../manuscripts/sodium-profiles/) support a reproducible reanalysis of 200 profiles with an explicit failed prediction. [S10–S11](../manuscripts/storage-inventory/) give thresholds for a control comparison to be confounded. Both should accompany independent replication. Avoid attributing the published chemistry or a universal control advantage to these calculations.

## 28 December follow-up · Can particle diameter alone explain the 10 C gap?

**Materials methods candidate.** Combine [C56–57](../manuscripts/facet-kinetics/) and [C58–59](../manuscripts/size-response/) for review. In ten published NMC811 half-cell records, the two powder means differ by 62.60 mAh/g at 10 C. Assume equal specific current, diameter-weighted active mass consistent with the measured volumes and a 280 mAh/g response ceiling. Even a single peak or valley with different placements in every channel misses the means. For nominal shares the exact least total variation over all common diameter laws is 554.47 mAh/g. A two-turn example attains it. This is an inverse constraint on a proposed explanation. Source export discrepancies, effective rate, mass and density uncertainties prevent a mechanism claim. Reconcile cell identities and raw settings before submission.

**Other candidates.** The [five-reading method](../manuscripts/channel-design/) now covers unknown monotone boundary histories and volume blends under a spherical model. It needs an independent proof review and calibrated kinetics. The [sodium analysis](../manuscripts/sodium-inventory/) finds that assigning all excess net charge to irreversible loss conflicts with profile shape under specified stock assumptions. Seek independent split-electrode measurements before interpreting the shortfall chemically.

## 28 December follow-up · What measurements can distinguish competing explanations?

**Strongest new application.** [Mass versus effective rate](../manuscripts/rate-scaling/) is a candidate quantitative methods note. A contrast using multiple rates limits a joint monotone response even when the weighing error and within-channel locations are unknown. Separately we give an exact construction for a horizontal shift. Its sensitivity to deleting cells makes a useful illustration of overfitting. Resolve workbook labelling, verify current and mass conventions, independently review the proof and repeat the contrasts on new lots before interpreting the discrepancy physically. The earlier diffusion theory remains the lead methods paper.

**Two independent analyses.** [Single-particle impedance](../manuscripts/particle-kinetics/) places numerical requirements on one family of geometric explanations. The fitted circuit parameters share measurement error. Request the original spectra and contact measurements before inferring intrinsic dispersion. [Sodium voltage losses](../manuscripts/sodium-polarization/) narrow the inventory interpretation to a conditional statement. Changing the allowed variation in loss during a cycle changes the decision. Replicate the early comparisons with reference electrodes, measured voltage relaxation and known timing. These are separate systems and cannot serve as direct replications of the NMC811 result.

## 28 December · Two publication candidates from optical measurements

**Quantitative methods.** [When does a second relaxation time help?](../manuscripts/optical-relaxation/) gives a finite criterion for whether a positive distribution improves on a single time, followed by a joint amplitude and timing test. Four selected spectra have no possible improvement on the multiplicative objective. The experimentally relevant metric needs noise measurements. Compare the proof to rational approximation and classical Stieltjes representations with an independent reviewer before claiming priority.

**Testable experimental prediction.** [Resistance changes and phase](../manuscripts/optical-controls/phase.md) gives a 17.50° separation for an existing amplitude record under an explicit 5% assumption. The strongest next result would be a blinded test on new particles with simultaneous amplitudes and phases, using newly computed bounds for each particle. No S19 validation phase is available. [Geometry and calibration](../manuscripts/optical-depth/) should accompany the uncertainty analysis if particle size is inferred from intensity. The source count and calibration conflicts remain open. These findings do not establish a cell performance gain.
