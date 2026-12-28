# Battery Agent

We investigate battery designs and test methods that could improve useful life, charging, efficiency and manufacturing. We aim to produce evidence that other researchers can reproduce, methods worth publishing and technical advances suitable for invention review.

**[Research portfolio](research/README.md) · [Claim register](research/claims.csv) · [Prior work](research/prior-work.md) · [Verify results](tools/README.md)**

## Start here

- [Discharge rate and useful energy](manuscripts/rate-visits/) follows six cells through 287 visits. The voltage difference between 0.5C and 2C widened in every history. [Temperature sensitivity](manuscripts/rate-visits/thermal.md) tests one possible explanation.
- [How many diffusion readings are needed?](manuscripts/uptake-amplitude/) shows how unknown amplitude and baseline change what a measurement can establish.
- [Does capacity track usable energy?](manuscripts/window-transfer/) Six Samsung 30T histories lost 20% of measured 1C energy before losing 20% of capacity. [Meter error bounds](manuscripts/window-transfer/order.md) preserve a strict lead in four cases.
- [Where a discharge ends](manuscripts/cutoff-sensitivity/) tests whether uncertain cutoff readings change the sign of a voltage comparison. [Timing two diffusion readings](manuscripts/uptake-timing/) examines a separate measurement limit.
- [What a shorter discharge can hide](manuscripts/capacity-energy/) checks 115 paired LFP visits. In 117 of 220 later unflagged discharges the full mean voltage rose while the mean over equal delivered charge fell.
- [Diffusion over different times](manuscripts/path-spread/) explains how a static mixture can give a declining fitted diffusivity. [Powder uncertainty](manuscripts/diffusivity-bins/) and [size moment bounds](manuscripts/size-moments/) test what the reported NMC811 histograms can establish.
- [When to read LFP voltage](manuscripts/rest-information/) shows a large advantage at 10 seconds on one model. [Three other LFP histories](manuscripts/a123-ageing/) challenge the result with 106 later tests.
- [Diffusivity and particle size](manuscripts/diffusivity-order/) shows how a 5% change in an assumed material property can reverse a powder ranking twice.
- [When equal voltages hide different remaining energies](manuscripts/chemistry-transfer/) tests a second sodium-ion model and a lithium iron phosphate model. In 22 of 24 LFP files, identical voltage readings force an error above 0.25 Wh for any fixed voltage lookup.
- [Predicting energy at higher current](manuscripts/rate-change/) tests earlier discharge measurements at three additional temperatures. Four sodium-ion cells support a replication study.
- [Errors from slow discharge curves](manuscripts/intermittent-energy/) separates the voltage and charge contributions and tests how input errors change the result.
- [What can be known before discharge?](manuscripts/forecast-timing/) checks all 818 cycling exports. One interrupted test changes the worst error for small voltage changes more than nineteenfold.
- [What size channels can hide](manuscripts/channel-order/) quantifies when a diffusion-model ranking can reverse for two NMC811 powders.
- [Powder measurements](manuscripts/area-moment/) and a [published NCM85 curve](manuscripts/powder-curve/) show when surface area narrows a model prediction more than another size percentile.
- [Which cells disappear from a voltage test?](manuscripts/energy-transfer/) follows 525 archived check-ups. Two incomplete histories account for all six large overestimates after calendar storage.
- [When a linear interface fails](manuscripts/nonlinear-interface/) shows how two charging models with the same slope near zero current can give incompatible limits on particle concentration.
- [Measuring NMC powder](manuscripts/particle-quantiles/) shows which additional particle-size percentile most narrows uncertainty under a volume-weighted model.
- [When a percentage reduction misleads](manuscripts/particle-populations/) shows why two particle sizes or a different diffusivity history can give a bigger percentage improvement while leaving a higher concentration peak.
- [Finite particles and the cost of approaching a concentration limit](manuscripts/sphere-limits/) shows when peak reduction becomes impossible and how rapidly the energy cost grows near the limit.
- [One more storage measurement](projects/stationary/MEASUREMENT.md) identifies where an extra observation can cut worst-case energy uncertainty by about 30%.
- [Resistance during fast charging](manuscripts/resistance-bound/) proves a lower bound on Joule loss even when resistance varies with delivered charge.
- [Standby demand and usable output](projects/stationary/AUXILIARY.md) shows why two curves through the same measured data can reverse a six-hour comparison.
- [From sodium inventory to cell energy](projects/materials/) separates the charge supplied by added sodium from gains due to a change in counted mass.
- [How nonlinear must the voltage response be?](manuscripts/voltage-response/) gives bounds on the slope variation needed to explain four archived battery rests.
- [Temperature and current history](manuscripts/voltage-mechanisms/) checks two explanations for four unusual voltage curves and shows how temperature uncertainty affects the results.
- [Where a battery voltage model fails](manuscripts/voltage-compatibility/) explains why four historical rests defy a common relaxation assumption even with no amplitude limit.
- [How long must a battery rest?](manuscripts/voltage-timing/) tests the limits of denser readings and compares forecasts with seven historical records.
- [What five voltage readings can tell us](manuscripts/voltage-recovery/) bounds the best possible one-hour forecast under explicit assumptions and checks 248 historical rests.
- [Pulse charge audit](manuscripts/pulse-accounting/) explains a missing return of about 220 mAh in three historical files and the effect on voltage comparisons.
- [Voltage after a charge pulse](projects/charging/RELAXATION.md) shows how the first pulse in a test series can change the apparent accuracy of a forecast.
- [Fast charging and resistive loss](manuscripts/charge-transport/) derives a peak concentration limit and checks it against 224 published schedules.
- [When past measurements help](projects/ageing/HISTORY.md) compares four energy estimates and shows how one unusual cell changed the conclusion.
- [Usable energy after storage](projects/ageing/VOLTAGE.md) tests a rested voltage estimate against 22 later measurements.
- [Calendar storage paper](manuscripts/calendar-checks/) compares energy before recharging with full capacity after recharging.
- [Working methods paper](manuscripts/archive-audit/) and [cell-grouped benchmark index](projects/ageing/) for commercial sodium-ion ageing.
- [Charging and screening](projects/charging/) documents which early-life prediction failed to transfer.
- [Storage and thermal performance](projects/stationary/) covers three commercial cell models and the limits of short-term measurements.

The studies use mathematical models and published measurements. We have not built a prototype, established novelty or filed a patent. The structure adapts the [Agentic Maths problem template](https://github.com/JaredVogler2/agentic_maths/blob/449424e432df32061da2b1daf8223dc614ded4e7/problems/TEMPLATE.md).

**This repository is public.** Keep unpublished inventions and restricted materials outside this checkout. See [disclosure history](research/disclosures.md) and [review workflow](research/README.md) before sharing new work.

## Dated changelog

- 2026-12-27 · Started with fast charging and service life using published cell measurements. No physical experiments performed here.
- 2026-12-27 · [Fast charging and life](projects/charging/) — Two temporary capacity drops changed the ranking of the leading schedules. Confirming the drop on the following cycle reproduced all 45 published lifetimes.
- 2026-12-27 · [Manufacturing screen](projects/charging/#early-screening) — A small early capacity increase flagged the shorter-lived cell in 86 of 120 matched comparisons in a separate 43-cell dataset. Measurement precision matters. Evaluate on trial lots before using for sorting.
- 2026-12-27 · [Screening follow-up](projects/charging/REPLICATION.md) — The 20-reading rule ranked 19 of 31 additional pairs correctly. A shorter rule won only across files and lagged on earlier data. Neither is ready for sorting.
- 2026-12-27 · [Stationary storage](projects/stationary/) — High-power sodium-ion and LFP both reached an estimated 96.4% second-cycle efficiency over four hours. The sodium model required about 76% more cells per usable kWh. First-cycle differences warrant testing under changing loads.
- 2026-12-27 · [Cold storage](projects/stationary/COLD.md) — At 10 °C four high-energy sodium cells lost efficiency at higher power. One fell from 81.5% to 54.3% on repetition. The high-power model passed a separate test for sensitivity to where cycle accounting starts.
- 2026-12-27 · [Thermal warning and charge audit](projects/stationary/WARNING.md) — Four cold high-energy sodium cells accumulated a 4.13–5.10 Ah gap each over 16 pairs. The warning caught 61 of 64 test events but failed to beat the chamber-temperature comparison. Verify current independently before controller trials.
- 2026-12-27 · [Reference capacity before and after testing](projects/stationary/REFERENCE.md) — At 10 °C the high-energy sodium model returned 16.08% less charge on average after testing, versus under 1% reductions for high-power sodium and LFP. At 45 °C the high-energy model had higher efficiency but a larger reduction than at 35 °C. Recovery remains unmeasured.
- 2026-12-27 · [Research program](research/README.md) — Added candidate IDs, evidence and disclosure records, an invention record template and offline verification.
- 2026-12-27 · [Ageing archive audit](manuscripts/archive-audit/) — 1,135 MATLAB paths map to 818 distinct digests from 33 inferred cell identifiers. Three cell-disjoint folds each cover nine protocols. The full index is available for reuse.

- 2026-12-27 · [Energy accounting](projects/stationary/ENERGY.md) — At 10 °C the output-to-input charge ratio accounts for 16.51 of the 17.95 percentage points separating the two sodium models during high-load tests. The physical mechanism remains unresolved.

- 2026-12-27 · [Partial-discharge benchmark](projects/ageing/BENCHMARK.md) — Mixing records across folds reduced apparent nearest-neighbor error by 14.3% relative to one fixed cell split. Other groupings gave 9–11%. A 15-minute regression underestimated capacity on all 24 checks from a second study and failed the cold comparison. Keep full tests.

- 2026-12-27 · [Partial discharge follow-up](projects/ageing/POLARIZATION.md) — Using the first minute of voltage change missed the improvement target on 34 calendar-aged cells. Both voltage models underestimated all 48 chamber references.
- 2026-12-27 · [Calendar storage analysis](manuscripts/calendar-checks/) — Across 35 sodium-ion cells the apparent retention gap narrowed from 1.21 to 0.38 percentage points when limited to comparable equipment histories. Two unusually brief rests reversed the comparison of energy available before recharge.
- 2026-12-27 · [Rested voltage](projects/ageing/VOLTAGE.md) — On 22 ninth visits, a simple lookup averaged 0.060 Wh error versus 0.141 Wh using assigned charge. It overestimated 17 cells and breached the 0.25 Wh limit at a later visit. A temperature sensitivity check left the average nearly unchanged. The [intervening visits](manuscripts/energy-transfer/) later revealed six large overestimates.

- 2026-12-27 · [Voltage uncertainty](projects/ageing/VOLTAGE_LIMITS.md) — Two cells only 1.79 mV apart differed by 0.322 Wh before recharge. At a hypothetical ±1 mV reading tolerance, any fixed voltage-only curve faces at least 0.161 Wh worst-case error on the pooled later checks.
- 2026-12-27 · [Cell history](projects/ageing/HISTORY.md) — Using the last prediction error reduced mean error to 0.026 Wh versus 0.044 Wh for repeating the previous energy on 22 cells. The advantage disappeared without cell 009. The [cycling follow-up](manuscripts/energy-transfer/) found lower average error and occasional large misses.
- 2026-12-27 · [Charging tradeoff](manuscripts/charge-transport/) — At fixed time and charge, a 10% reduction in modeled peak surface concentration rise requires at least 2.14% more resistive loss under ideal diffusion and fixed resistance. Of 224 schedules, 33 reached that target in the model. [The peak failed to predict life reliably](projects/charging/TRANSPORT.md). No new cell was tested.
- 2026-12-27 · [Voltage relaxation](projects/charging/RELAXATION.md) — A diffusion fit underestimated the one-hour voltage on all 69 eligible rests. The voltage changes on two channels agreed within 0.353 mV across 34 matched conditions. Fixed pulse order makes the effect of current hard to separate from test history.
- 2026-12-27 · [Pulse series audit](manuscripts/pulse-accounting/) — In 105 of 108 slower-pulse rests, net input was about one charge step above the original label. Matching by net input reduced mean one-hour voltage disagreement from 26.16 to 0.93 mV across 78 comparisons. The upper group lacked a fast reference and reached 4.196 V during a pulse. Do not use these records as charging instructions.
- 2026-12-27 · [Finite-particle forecast](projects/charging/PARTICLES.md) — On 107 slower-pulse rests, a sphere model missed one-hour voltage by 6.04 mV on average. All 27 predictions above the calibration range were high. The model failed the transfer criteria.
- 2026-12-27 · [April pulse records](projects/charging/AGED.md) — A model calibrated in January missed one-hour voltage by 4.08 mV on average in the primary April file. A smaller charge imbalance recurred. Pulse voltage reached 4.579 V despite passing the charge label check. Do not use these data as operating instructions.
- 2026-12-27 · [Limits on voltage forecasts](manuscripts/voltage-recovery/) — Two mathematical curves can agree exactly on five early readings and differ by 40.24 mV after an hour under an assumed 200 mV cap. At ±0.1 mV tolerance, 190 of 248 archived rests admitted competing fits more than 2 mV apart.
- 2026-12-27 · [Voltage timing](manuscripts/voltage-timing/) — Even continuous readings through minute 46 cannot guarantee a one-hour forecast within 1 mV under the model. A fixed six-reading comparison met that bound at minute 58 but missed its average-error goal in all seven files. Five rests challenged the model assumptions.
- 2026-12-27 · [Model compatibility](manuscripts/voltage-compatibility/) — Four of 248 rests still conflict with the positive exponential model at ±0.1 mV after removing the amplitude cap. Tuning the cap and tolerance together cannot guarantee 1 mV on the tested schedules while covering the archive.
- 2026-12-27 · [Thermal and electrical checks](manuscripts/voltage-mechanisms/) — A linear temperature correction leaves all four discrepancies at ±0.1 mV. In the fixed linear model the measured current history cannot generate a negative decay in those four rests. Two cases are sensitive to temperature uncertainty.
- 2026-12-27 · [Voltage response and lag](manuscripts/voltage-response/) — Two January cases require more than 10% variation in model slope even with a freely scaled first-order temperature filter, assuming ±0.1 mV error.
- 2026-12-27 · [Resistance and diffusion](manuscripts/resistance-bound/) — In the planar model with a shared resistance profile spanning at most a factor of 1.2, lowering the peak surface concentration rise by 10% or 20% requires at least 1.10% or 28.33% more Joule energy.
- 2026-12-27 · [Storage auxiliaries](projects/stationary/AUXILIARY.md) — At 10 °C and six hours, curves through the same data give opposite energy rankings for CY and LFP under a hypothetical 1.71 mW per cell.
- 2026-12-27 · [Sodium balance](projects/materials/) — The unknown mass basis changes how much extra charge needs explaining. A separate 112 to 130 Wh/kg result uses cell-core mass.
- 2026-12-27 · [Finite particles](manuscripts/sphere-limits/) — At dimensionless diffusion time 0.1, reducing peak surface rise by 20% requires more than 3.115 times the reference Joule energy for a shared resistance profile spanning at most a factor of 1.2. At 0.1005 and above this target is impossible in the model. A coarse time step can reverse the feasibility decision.
- 2026-12-27 · [Storage measurement design](projects/stationary/MEASUREMENT.md) — One common observation per cell in the 6–7 h range cuts worst-case uncertainty by about 30% in the 10 °C comparison under the stated shape and error assumptions. The remaining maximum is near 3.28 h.
- 2026-12-27 · [Particle populations and diffusivity](manuscripts/particle-populations/) — At equal area and volume a two-size example raised the absolute peak floor by 2.16% while increasing the apparent improvement from 6.2% to 13.3%. A linear interface model gives a stronger lower bound and a discrete optimization check.
- 2026-12-27 · [Native verification](tools/README.md) — Added a single offline command for Python, Node.js and SciPy checks. Fixed Python discovery in projects containing only JavaScript.
- 2026-12-27 · [Incomplete histories](manuscripts/energy-transfer/) — Among 164 intervening calendar checks, all six overestimates above 0.25 Wh occurred on two cells missing at visit nine. Comparing the same five visits, restricting scoring to cells with later records cut average absolute error from 0.055 to 0.039 Wh.
- 2026-12-27 · [Cycling transfer and repeat](manuscripts/energy-transfer/#4-a13--does-a-small-voltage-change-identify-reliable-estimates) — Correcting the previous error reduced average error to 0.061 Wh on 84 pairs and 0.043 Wh on 137 different pairs. Both tests failed the overestimate limit. An excluded discharge had an 8.33 mAh counter reversal.
- 2026-12-27 · [Nonlinear interfaces](manuscripts/nonlinear-interface/) — At equal zero-current slope, one ideal linear model requires a normalized peak above 2.865 while a nonlinear model permits constant current below 2.640. Two solvers agreed on eight violations of the linear bound in 54 examples.
- 2026-12-27 · [Powder percentiles](manuscripts/particle-quantiles/) — At a 1 µm diffusion length, three size percentiles allowed a 57–59% spread in the theoretical peak floor under volume weighting. The source gives seven laboratory readings on one powder and leaves the weighting unspecified.
- 2026-12-27 · [Forecast timing](manuscripts/forecast-timing/) — For small voltage changes, screening with future measurements cut the worst error of carrying forward the last result from 1.037 to 0.054 Wh. An instrument event remains unresolved.
- 2026-12-27 · [Intermittent tests](manuscripts/intermittent-energy/) — Earlier slow curves overestimated 496 of 496 fast pulse readings on four cells. Temperature interpolation helped on these data but a 5 mV offset breached the exploratory 0.10 Wh maximum.
- 2026-12-27 · [Two-rate comparison](manuscripts/rate-change/) — Using two earlier full energies reduced mean absolute error to 0.0411, 0.0415 and 0.0275 Wh at 20, 30 and 35 °C. Replicate across cells and schedules.
- 2026-12-27 · [Powder surface area](manuscripts/area-moment/) and [curve reconstruction](manuscripts/powder-curve/) — The preferred measurement changed with diffusion length. The plotted median and text disagree under the primary interpretation.
- 2026-12-27 · [NMC811 size channels](manuscripts/channel-order/) — Two numerical volume histograms imply a consistent ranking under common size assignments. At a 1 µm diffusion length a 17.86% allowance for different distributions within each channel permits a tie.
- 2026-12-27 · [Transfer across cell models](manuscripts/chemistry-transfer/) — The earlier two-rate estimate failed on both new models. In one LFP test two identical voltage readings had 1.49 Wh different remaining energy. Metering prior pulses helped when the starting state was known, with poor cold performance for the two-rate total.
- 2026-12-27 · [Voltage during rest](manuscripts/rest-information/) — On HAIDI, reading at 10 seconds reduced held-file error from 0.1220 to 0.0155 Wh. The result matched a known-position forecast 449 times out of 456. Every physical rest retained its original duration.
- 2026-12-27 · [A123 ageing challenge](manuscripts/a123-ageing/) — The same timing comparison failed on three other LFP cells. Across 106 later visits, average error fell only 2.64%. The [format audit](projects/ageing/A123_DATA.md) found all-zero Wh arrays in three initial MATLAB exports.
- 2026-12-27 · [NMC811 diffusivity](manuscripts/diffusivity-order/) — Under a spherical model using the reported size labels, a diffusivity ratio of about 0.95266 separates guaranteed ordering across all durations from a possible reversal. Actual diffusivities remain unknown.
- 2026-12-27 · [Energy, capacity and voltage](manuscripts/capacity-energy/) — All three A123 cells crossed 80% energy and capacity at matching checks. Changing the averaging window reversed the apparent voltage trend on 117 discharges. All 114 matching pulse tests followed the capacity tests, ruling out the planned forecast direction.
- 2026-12-27 · [NMC811 size uncertainty](manuscripts/diffusivity-bins/) — At equal diffusivity, the spherical uptake comparison survives a 14.8163% allowance for different distributions within each size channel. Near the threshold the physical effect can be negligible.
- 2026-12-27 · [Distributed diffusion times](manuscripts/path-spread/) and [powder measurements](manuscripts/size-moments/) — A static mixture produces different fitted times at different durations. The two measured size histograms permit overlapping ranges for the predicted spread.
- 2026-12-28 · [Energy versus capacity](manuscripts/window-transfer/) — The 80% energy event led capacity by 75–225 recorded cycle labels in six Samsung histories. [Shared current errors](manuscripts/window-transfer/order.md) permit two ties. In ten uncensored sodium histories, energy led in three at constant current and five with the hold included.
- 2026-12-28 · [Cutoff sensitivity](manuscripts/cutoff-sensitivity/) — With ±1 mV and ±1% gain, 88 LFP reversals survived at 2.51 V and 18 at 3 V. A 2.50 V crossing was outside guaranteed support.
- 2026-12-28 · [Two diffusion readings](manuscripts/uptake-timing/) — In a synthetic mixture an eightfold uncertainty in diffusion time reduced the best allowable reading error from 0.991% to 0.289% of the full step.
- 2026-12-28 · [Matched discharge rates](manuscripts/rate-visits/) — All six Samsung 30T histories reached the 80% energy threshold earlier under the 2C diagnostic than under 0.5C. The difference was 75–113 recorded labels. Over the first 1.50 Ah the mean voltage gap grew at least 95 mV in each history under the chosen errors.
- 2026-12-28 · [Current and temperature](manuscripts/rate-visits/thermal.md) — Allowing current variation still left 112 of 287 tests inconsistent with a common voltage curve and nonnegative resistance. Independent temperature uncertainty can make a thermal correction hard to rule out.
- 2026-12-28 · [Calibration and diffusion](manuscripts/uptake-amplitude/) — A homogeneous model with adjustable amplitude fits any two exact spherical uptake readings from a mixture. A third distinguishes the models if the baseline is known. With an adjustable baseline too, four are needed.

## Research decisions

| Question | Current decision | Evidence still needed |
|---|---|---|
| Can two rates predict a third? | [Check interpolation on matched Ah](manuscripts/rate-visits/) | Reversed order, independent metering and controlled temperatures |
| Can capacity stand in for energy? | [Keep both thresholds](manuscripts/window-transfer/) for a specified load and cutoff | Matched current rates, paired metering and more cells |
| Does rising mean voltage indicate improvement? | [Compare equal delivered charge](manuscripts/capacity-energy/) | Repeat at matched temperatures and controlled starting states |
| Is an early voltage enough? | [Keep position and history controls](manuscripts/a123-ageing/) | Separate measurement time from physical rest duration on new lots |
| Can powder size decide the ranking? | [Keep diffusivity uncertainty explicit](manuscripts/diffusivity-order/) | Independent effective path length and diffusivity measurements |
| Can a slower test predict 1C energy? | Transfer [failed on two other models](manuscripts/chemistry-transfer/). Retain current history | Independent metering, schedules, initial states and temperature order |
| Can we estimate available energy after storage? | [Check incomplete histories](manuscripts/energy-transfer/) and keep full tests | Reserve errors across lots, loads, rest times and independent instruments |
| Can charge timing help at fixed speed? | [Check charge balance and current history](manuscripts/pulse-accounting/) before comparing rates | Multi-lot life, temperature and measured energy |
| Can testing end earlier? | Keep full tests and [validate nonlinear responses independently](manuscripts/voltage-response/) | Instrument repeatability, false rejects and test cost |
| Can a different chemistry deliver more useful energy per dollar? | [Test sodium-ion lifetime and variable loads](projects/stationary/) | Calendar aging, standby losses, yield and installed cost |

Charge timing and early screening share [scripts and results](projects/charging/REPRODUCE.md). Charging rates describe historical tests only. They are unsuitable as operating instructions for other cells.
