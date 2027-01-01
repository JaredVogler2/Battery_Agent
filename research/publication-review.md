# Publication assessment · 28 December 2026

**1 January 2027 update** · [Cold-electrolyte draft](../manuscripts/cold-electrolyte/) · [Source overlap](../manuscripts/cold-electrolyte/literature.md) · [Collaboration](../manuscripts/cold-electrolyte/collaborators.md) · [Publication route](../manuscripts/cold-electrolyte/submission.md)

The strongest follow-up to F21 is a methods paper on how data processing can reverse a cold conductivity ranking. A later release from the source team already shows separated readings and alternative fits. Independent laboratory verification, full-text priority checks and human ownership of the analysis remain open. The solvent benefits are hypotheses.

**31 December update** · [Single-particle methods manuscript](../manuscripts/particle-resistance/) · [Paper](../manuscripts/particle-resistance/article.pdf) · [Coauthor search](../manuscripts/particle-resistance/collaborators.md) · [Submission checklist and AI disclosure](../manuscripts/particle-resistance/submission.md). The shorter electrical test retains a large conditional exclusion with a 20-second period. It awaits independent mathematical review and calibration.

**31 December update** · [Lithium–sulfur recovery manuscript](../manuscripts/recovery-scheduling/) · [Paper](../manuscripts/recovery-scheduling/article.pdf) · [Coauthor search](../manuscripts/recovery-scheduling/collaborators.md) · [Scientific handoff](../manuscripts/recovery-scheduling/submission.md). The new calculation gives exact mismatch thresholds for two through six sequential probes with whole-second commands. Independent mathematical review and a test of the readout assumptions remain open.

**31 December update** · [Tungsten-treated cathode manuscript](../manuscripts/tungsten-balance/) · [Article](../manuscripts/tungsten-balance/article.pdf) · [Prospective collaborators](../manuscripts/tungsten-balance/collaborators.md) · [Scientific handoff](../manuscripts/tungsten-balance/submission.md). At the reported ratios a wider residue family accounts for at most 3.17% under the stated material balance. Matching the powder lots and establishing dry yield and the mass convention are priorities.

**[Updated review of all studies](novelty/)** · [Fourth round](../projects/frontiers/round-four.md)

Two additional candidates warrant independent methods review alongside the diffusion paper below. The [recovery schedule](../projects/frontiers/adaptive/validation/cohort/) gives matching specimen counts, with strong [mismatch sensitivity](novelty/scheduling.md). The [particle study](../manuscripts/contact-band/) gives quantitative tests for large resistance changes. For a materials collaboration, the [mass-balance comparison](../projects/frontiers/oxygen/validation/redox/wash.md) narrows the possible explanations for an existing cathode treatment. The [new mathematical literature review](novelty/charging.md) and [sodium tester audit](novelty/ageing_station/) qualify several earlier claims.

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

**Model-specific prediction, qualified by C73–78 below.** [Resistance changes and phase](../manuscripts/optical-controls/phase.md) gives a 17.50° separation for an existing amplitude record under an explicit 5% assumption. The strongest next result would be a blinded test on new particles with simultaneous amplitudes and phases, using newly computed bounds for each particle. No S19 validation phase is available. [Geometry and calibration](../manuscripts/optical-depth/) should accompany the uncertainty analysis if particle size is inferred from intensity. The source count and calibration conflicts remain open. These findings do not establish a cell performance gain.

## 28 December · Candidate methods paper on contact resistance

**Working title** — How much charge-storage dispersion can hide a resistance change in single-particle spectroscopy?

**Draft abstract.** We study when a common set of passive relaxations can mask a change in series resistance in optical impedance measurements. We construct positive spectra with equal complex readings at any finite set of frequencies and derive the sharp spectral strength required per resistance shift. At nonzero tolerance, separated subsets give robust lower bounds. We then analyze 16 pairs of published amplitudes for a Prussian blue particle before and after drying. Two circuits with resistance ratios five and twenty agree exactly at 0.2 and 0.4 Hz while fitting every amplitude within 5% of its observed peak. Without assuming any number of modes, a ratio of at least twenty requires the limiting slow to fast effective series capacitance ratio to exceed 7.2169745. A one-mode fit attains 7.216974678 to rounding. Common finite diffusion imposes different restrictions in slabs and spheres. These bounds suggest an independent test of the electrical interpretation and delimit the information available from the optical comparison.

**Decision.** Develop the [counterexample and data certificate](../manuscripts/contact-identification/) together. The [source audit](../manuscripts/contact-provenance/) establishes what was observed. Use the [two diffusion models](../manuscripts/contact-diffusion/) as competing physical explanations. The old two-frequency classification fails in the broader family even under exact timing. The 5% tolerance is hypothetical. Repeated amplitudes, phase calibration, bounded relaxation rates, stable storage across drying and other particles are the main experimental checks. Obtain a full comparison to [prior work](prior-work.md) and independent review of the bound and numerical proof. No priority, patentability or physical performance claim follows yet.

## 28 December · Candidate methods paper on cold discharge

**Proposed title** — Bounding nonlinear reaction contributions to cold discharge without resolving every relaxation time

**Draft abstract.** In a series model of symmetric Butler–Volmer reactions, current-dependent apparent resistance can be bounded without knowing the number of branches or their parallel capacitances. We compare two constant-current responses at equal time from rest and derive a sharp lower bound on the combined branch contribution at the smaller current. A comparison using averages over intervals ending at each target sample extends the result to enveloped inputs. We examine commercial sodium-ion and lithium iron phosphate cells from the Rehm archive. At 10 °C, the larger current gave smaller apparent resistance in 44 of 44 retained sodium-ion comparisons at nominal 100 ms. A waveform test retains a positive lower bound in 43 of 44 under a hypothetical ±5 mΩ error. The bound is zero on all 15 retained LFP comparisons at 10 °C and on all three models at 20–45 °C at this allowance. Allowing instead a fixed voltage error per dip leaves 43 cold sodium comparisons separated at 1 mV, 36 at 2 mV and none at 5 mV. Agreement with the model cannot identify the physical origin. These exploratory tests motivate independent validation across cells and instruments.

**Decision.** Prioritize [the reaction comparison](../manuscripts/pulse-kinetics/). The cold sodium subset comes from five cells and several decisions followed inspection. Include all exclusions, the dependence on waveform assumptions, the limited transfer of the [six-frequency rule](../manuscripts/impedance-pulses/) and the [upper-band failure](../manuscripts/impedance-extrapolation/). Compare the paper with Rehm and related work in full, independently review the finite-time proof and test new serials at matched initial conditions before inferring a chemical mechanism. The C74 constant in the preceding entry has a [verified classical precedent](../manuscripts/contact-identification/bounds.md#relation-to-a-classical-derivative-inequality).

## 28 December · Revising the cold-pulse paper after the rest audit

**Working title** — What can two discharge pulses establish without a fully relaxed battery?

Lead with the [long-rest comparison and uncertainty test](../manuscripts/pulse-history/). The original 43 of 44 [kinetic result](../manuscripts/pulse-kinetics/) assumes relaxed starts. The two pulse classes have very different prior activity. Under an explicit initial-state budget the shorter-rest test depends on the additional baseline measurement and on current accuracy. The comparison between two nominally long-rest discharges survives larger uncertainty. Across the same 18 screened cell and charge settings, the count under stress was 16 at 10 °C and zero at 20 °C. These are repeated settings across five sodium cells under a fixed pulse order. No chemical mechanism is established.

Develop the [one-observation proof](../manuscripts/pulse-history/bounds.md) as the principal mathematical result. Cite [prior observations and static scaling](prior-work.md) explicitly. Independently review the optimal-recovery argument and test whether the result transfers across order, instrumentation and cell batches before making a general battery claim.

## 28 December · Voltage prediction from sparse observations

**Methods candidate** — [When can another reading improve a rest forecast?](../manuscripts/rest-forecast/bounds.md) Lead with the sharp history cutoff for signed modes under uniform bounded noise, followed by the rational bounds for a two-second history. In that scenario a three-point rule is within 0.0000000001 mV of the continuous-history optimum. Verify scope against optimal recovery and Laplace extrapolation, obtain independent mathematical review and address timing uncertainty. This result extends C93 and is separate from the earlier powder identifiability paper.

**Application** — The [retrospective forecast](../manuscripts/rest-forecast/) distinguishes guaranteed error from average performance. At the main timing the three-reading rule adapted to recorded timestamps loses to the pair, which loses to a simple fit trained on other cells. The [duration challenge](../manuscripts/rest-diffusion/) limits a physical interpretation of the fitted weight. Retain these counterexamples in the paper. The change of objective and limited independent cells preclude a general measurement recommendation. No physical improvement, priority or patentability conclusion follows.

**C101 update.** Lead the voltage prediction paper with [when four readings improve on three](../manuscripts/rest-forecast/four.md). The proof combines continuous observation bounds with a separate impossibility argument for every choice of two earlier times plus the present. Increasing accessible history from 2 to 2.3 seconds in the example makes the gain about 6%. This is a mathematical error reduction. Treat practical significance as open. Check the nearby extrapolation work in [prior work](prior-work.md) before making a priority claim.

**C102 follow-up.** Include the [timestamp comparison](../manuscripts/rest-forecast/rounded.md). Reusing the original pauses, four readings beat three on LFP and lose on a sodium cell. The fitted two-reading rule remains better on average on all four. Neither the original nor supplemental comparisons validate a worst-case bound on physical cells.

## Five future battery studies · 28 December 2026

**Recommendation for this group.** Develop [F05](../projects/frontiers/adaptive/) as a methods note on what sparse recovery measurements can distinguish. Keep [F03](../projects/frontiers/multivalent/) as a separate benchmark. Neither a novel composition nor demonstrated cell improvement follows. This assessment preceded the [limited grant screen](patents/).

**Working abstract for F05.** We bound the error of two classes of monotone recovery curves using six digitized capacity ratios from a published thermoresponsive electrolyte study. With the plotted time origin, immediate nonnegative mixtures of first-order recoveries require at least 7.36 percentage points of maximum error. Mixtures with up to four independent exponential waits per path still require more than 1.73 points. We construct a five-stage mixture and a delayed parallel model that each fit within one point. Their predictions differ by 7.55 points at 50 minutes. A shift in time origin changes the inference and the reported reference capacities require clarification. Early measurements with synchronized timing could distinguish the two examples. A fit does not identify a microscopic process.

**Conditions for moving forward.** Independently check the [certificates](../projects/frontiers/adaptive/proof.md) and establish the original clock, specimens and denominator. Validate the preselected early-time comparison on new data. For F03, freeze the target and model family before a new calculation. The calculated ranking is useful only in accessible phases. The other [three studies](../projects/frontiers/) motivate controls for leakage, silicon utilization and oxygen accounting. Keep them separate from performance claims.

## 28 December · Five follow-ups

**First methods candidate in this round.** [When to measure recovery after a thermal switch](../projects/frontiers/adaptive/next/) includes an abstract, an explicit pair that coincides through one hour, a proof over continuous rates and failure cases for timing uncertainty and model flexibility. The conditional mathematical result merits independent review. Resolve the source clock and obtain a separate timed series before interpreting the fitted response as material kinetics.

**Second candidate.** [Paired rest diagnosis](../projects/frontiers/diagnosis/next/) bounds the mismatch that cancels a persistent loss even with continuous voltage records. Check its assumptions on opposite histories and measure calibration drift. A laboratory guarantee is still missing.

[Silicon controls, multivalent benchmarks and oxygen attribution](../projects/frontiers/round-two.md) are candidates for validation studies. This stage lacked device validation and preceded the patent screen.

## 28 December · Prototype decisions

**First paper for these five investigations.** Combine [F10](../projects/frontiers/adaptive/next/) and [F15](../projects/frontiers/adaptive/prototype/) as a study of how observation duration changes discrimination of kinetic models. Publish the all-rate inequalities, refits and counterexamples together. An independent two-current dataset and original clock verification would materially strengthen the physical case. Include the sensitivity to a 0.3-point increase in reading tolerance.

**Second paper.** [F13](../projects/frontiers/multivalent/prototype/) suggests a cumulative chemical inventory audit and a switchable reservoir experiment. Obtain the original time series and verify the effect of relaxation, counterelectrode and formation history before claiming excess current in a real cell. A small hidden chemical reset can resolve the model contradiction.

**Materials priority.** [F14](../projects/frontiers/oxygen/prototype/) defines a testable coating study. Obtain a replicated interaction between core and coating and measure full-cell lithium loss before drafting a performance paper. [F11 and F12](../projects/frontiers/round-three.md) supply exploratory signal checks. Neither has a labeled validation set. See the [patent comparisons](patents/) before describing novelty.
