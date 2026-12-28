# Fast charging, usable life and early screening

[Research log](../../README.md) · [Evidence](SOURCES.md) · [Reproduce](REPRODUCE.md)

[Forecasting voltage](../../manuscripts/rest-forecast/) links a [measurement limit](../../manuscripts/rest-forecast/bounds.md) to recorded rest tests. A [duration comparison](../../manuscripts/rest-diffusion/) tests how well a familiar diffusion curve explains them.

[After partial rest](../../manuscripts/pulse-history/), what can two current pulses establish about a battery? The analysis includes the [optimal single-measurement correction](../../manuscripts/pulse-history/bounds.md) for free decay.

[NMC811 at high rate](../../manuscripts/facet-kinetics/) compares ten half-cell histories with a size-only prediction. The [variation analysis](../../manuscripts/size-response/) provides an exact lower limit on how sharply capacity must change with size. [Uncertain size channels](../../manuscripts/channel-design/) tests the diffusion schedule separately.

[Gradual starts and rounded powder shares](../../manuscripts/uptake-ramp/) extend the observation-count test to linear concentration ramps. The fifth reading helps in both powder models only at the larger of two tested onset uncertainties to the resolution used.

[When the start time is uncertain](../../manuscripts/uptake-onset/) identifies a limit of four observations. Under specified onset uncertainty, five readings separate two ideal model classes at an error where every fixed set of four fails.

[When measurements begin late](../../manuscripts/uptake-delay/) shows how a delay can reverse which mixture is easier to distinguish. Above a critical delay even indefinite follow-up cannot separate the models at the stated precision.

[How long to observe diffusion](../../manuscripts/uptake-horizon/) gives the shortest observation window that can distinguish a specified mixture at a given reading tolerance. The result assumes an ideal surface step with known onset.

[Calibration and the number of observations](../../manuscripts/uptake-amplitude/) shows why two readings cannot reject a homogeneous spherical model if its amplitude can vary freely.

[Timing two uptake readings](../../manuscripts/uptake-timing/) bounds the measurement precision needed to distinguish a known mixture of diffusion times from a homogeneous fit. Scale uncertainty can sharply reduce the allowable error.

The [powder area study](../../manuscripts/area-moment/) derives sharp bounds for a measured surface-area moment. The [NCM85 test](../../manuscripts/powder-curve/) compares a reported median with a vector trace and ranks two ways to reduce uncertainty. [Two NMC811 powders](../../manuscripts/channel-order/) show how much variation can hide within a size channel. The [diffusivity comparison](../../manuscripts/diffusivity-order/) finds the critical ratio for the point-diameter model across all durations. A 5% assumed disadvantage can reverse the ordering twice.

[Joint size and diffusivity uncertainty](../../manuscripts/diffusivity-bins/) changes the point-size conclusion. [Distributed diffusion times](../../manuscripts/path-spread/) can make a constant-material model appear to slow down at longer observation times. [Size moment bounds](../../manuscripts/size-moments/) quantify the uncertainty for a two-powder comparison.

The [nonlinear interface paper](../../manuscripts/nonlinear-interface/) derives a peak bound that permits redistribution. A constant-current example rules out using a zero-current slope alone. The [NMC111 powder analysis](../../manuscripts/particle-quantiles/) shows how percentile weighting affects the lowest possible peak.

The [particle populations paper](../../manuscripts/particle-populations/) tests how particle size, current partition and a changing diffusivity affect absolute and relative concentration peaks. See the [plan](MIXTURE_PLAN.md).

The [finite-sphere study](../../manuscripts/sphere-limits/) gives the exact peak limit, the cost of approaching it and a numerical convergence counterexample. See the [calculation plan](SPHERE_PLAN.md).

The [resistance study](../../manuscripts/resistance-bound/) tests when lowering the diffusion peak must cost Joule energy and when a shared resistance trend can reverse the ordering of two schedules.

The [voltage response study](../../manuscripts/voltage-response/) measures how far an increasing voltage function must depart from a linear response in four archived rests. See the [retrospective plan](RESPONSE_PLAN.md).

The [temperature and history paper](../../manuscripts/voltage-mechanisms/) checks all four exceptions against a constant temperature response and 248 current histories. It also quantifies sensitivity to unmeasured initial polarization. See the [retrospective plan](MECHANISMS_PLAN.md).

The [compatibility study](../../manuscripts/voltage-compatibility/) tests whether the model underlying a forecast can also match the archived voltage curves. Four rests remain incompatible at ±0.1 mV regardless of amplitude. Two already show the discrepancy by minute 14. See the [retrospective plan](COMPATIBILITY_PLAN.md).

The [voltage timing paper](../../manuscripts/voltage-timing/) compares the benefit of one extra reading with a mathematical limit for continuous sampling. The estimator reduced the largest observed errors but lost to the last reading on average. See the [comparison plan](TIMING_PLAN.md) and [density plan](DENSITY_PLAN.md).

The [April transfer check](AGED.md) found large voltage forecast errors and pulse voltages up to 4.579 V. The [mathematical working paper](../../manuscripts/voltage-recovery/) examines whether any predictor using five early readings could guarantee a small error under stated assumptions.

The [pulse charge audit](../../manuscripts/pulse-accounting/) found a short return step in three slower-pulse records. The [finite-particle test](PARTICLES.md) shows why voltage transfer should be checked across the actual charge range. Some archived pulse voltages reach 4.196 V. Treat these records as research evidence only.

The [transport comparison](TRANSPORT.md) found that the modeled diffusion peak failed both life-ranking tests. A [working paper](../../manuscripts/charge-transport/) gives a lower bound on resistive cost when that peak is constrained. Both use published schedules.

The [one-hour voltage comparison](RELAXATION.md) tests the model against observed voltage after charge pulses and documents where early extrapolation failed.

## What changes when the charging time stays fixed?

Attia and colleagues tested nine schedules with five cells each. Each targets 0–80% charge in ten minutes. A C-rate expresses current relative to nominal capacity. We reconstructed the fourth rate from the time left after three equal 20 percentage point steps. The results below use the first of two successive discharges below 0.88 Ah as the end of life.

| Group | Four rates in C | Mean cycles | Median | Minimum | Mean Ah delivered before cutoff | Modeled resistive loss above constant 4.8C |
|---|---|---:|---:|---:|---:|---:|
| 2 | 4.8 / 5.2 / 5.2 / 4.16 | 890 | 864 | 774 | 913 | 0.83% |
| 3 | 5.2 / 5.2 / 4.8 / 4.16 | 912 | 888 | 775 | 936 | 0.83% |
| 8 | 8 / 7 / 5.2 / 2.68 | 496 | 477 | 443 | 510 | 19.17% |

[All groups and cutoffs](results/protocols.csv). Groups 2 and 3 isolate order while holding the set of currents fixed. Their 21.6-cycle difference is small relative to cell variation. Removing the longest-lived cell in each gives 842 vs 848 cycles. Group 8 differs in several ways, so its shorter life cannot be attributed to any one step.

Each segment delivers equal charge, so at constant resistance the integral of current squared over time relative to constant current is the arithmetic mean rate divided by 4.8. This idealized comparison excludes the final 20%, temperature effects, changing resistance, auxiliaries and voltage losses. Ah measures charge. Neither column establishes energy efficiency. The constant reference is calculated only.

## Defining useful life

One low reading at cycles 872 and 1056 in two cells was followed by recovery above 0.88 Ah. Taking those readings literally gives 217 and 110 fewer cycles than reported, moving group 3 just below group 2 (889.6 vs 890). Requiring 2, 3 or 5 consecutive readings reproduced all 45 labels when dated to the start of the run. A live decision would have to wait for confirmation. This retrospective metric must never delay safety responses.

At a stricter 0.99 Ah cutoff, group 3 still leads on mean life at 789 cycles, but group 4 has a higher observed minimum (694 vs 673). Five cells cannot establish a warranty floor.

## Early screening

**Update 2026-12-27** · The [second transfer test](REPLICATION.md) failed. Keep both rules out of production sorting.

Within each schedule, we compared mean discharge capacity over readings 16–20 against 6–10. A **larger increase** predicted **shorter life**. The discovery set scored 64.5/90 pairs with half credit for ties. We explored multiple windows on those cells. We then [fixed the test](transfer.md) before scoring a separate 43-cell file, using its column positions as supplied.

The second set scored **86/120 (71.7%)** across eight identical-profile groups. Shuffling scores within each group 50,000 times gave one-sided p ≈ 0.00050 including the observed ordering. This preserves shared cells across comparisons. It assumes exchangeability within groups. Three groups supply 84 pairs. Even excluding the strongest 25/28 group leaves 61/92. This is a ranking result, with 34 incorrect comparisons and no calibrated prediction of cycles remaining. Batch, temperature and channel differences could explain part of the association.

[Added noise calculation](results/noise.csv) shows how fragile the ranking could be. Independent Gaussian error of 0.1 mAh standard deviation per reading gives 70.8% expected accuracy, compared with 60.4% at 1 mAh. These are hypothetical errors on top of recorded values. Drift and correlated errors require separate testing.

## Next experiment

Use qualified facilities and manufacturer-approved limits. Randomize channels within at least three new lots and blind analysts to final outcomes. Compare groups 2 and 3 only where both are authorized. Record input and discharge Wh, peak temperature, test time, scrap and life. Halt on any safety limit. Retain both candidates unless an independent lot-level comparison supports a practically useful gain (proposed 5% in lifetime delivered Wh without worse temperature or efficiency).

Run the screen in parallel with full cycling, with no production rejects. Measure channel repeatability and compare against initial capacity alone. Require at least 65% matched accuracy in each lot and a pooled lower confidence bound above chance using resampling of independent cells within lots. Stop development if the screen fails these gates or extra cycling and false rejects outweigh savings. These are proposed engineering targets. No factory savings have been measured.

## Comparing size and speed

[C60–62](../../manuscripts/rate-scaling/) test a common response across six discharge rates and distinguish weighing errors from rate shifts. [C63–64](../../manuscripts/particle-kinetics/) check a family of geometry and transport laws using individual Prussian blue particles. See [reproduction](REPRODUCE.md) for the independent data sources.

## Optical tests of particle dynamics

[C65–66](../../manuscripts/optical-relaxation/) compare one relaxation time with arbitrary positive distributions. [C67–68](../../manuscripts/optical-depth/) quantify depth uncertainty. [C69–70](../../manuscripts/optical-controls/) and [C71–72](../../manuscripts/optical-controls/phase.md) examine sensitivity to contact and a possible phase discriminator. All use distinct sections of one publication.

## Identifying resistance changes

[C73–76](../../manuscripts/contact-identification/) prove that timing alone can leave two resistance changes tied and derive a separate constraint on electrical dispersion. [C77–78](../../manuscripts/contact-diffusion/) compare homogeneous diffusion in two geometries. [C79–80](../../manuscripts/contact-provenance/) check the workbook against two published presentations of the same control.

[Pulse prediction](../../manuscripts/impedance-pulses/) connects six complex readings to the voltage drop of a current step. Compare its [frequency assumptions](../../manuscripts/impedance-extrapolation/) with the [two-current bound](../../manuscripts/pulse-kinetics/) for cold sodium-ion cells.
