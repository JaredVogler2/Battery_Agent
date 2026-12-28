# When does a voltage jump measure a change in bypass current?

[Results](README.md) · [Pre-score plan](PLAN.md) · [Exploratory plan](FOLLOWUP.md)

## Source boundary

This is a secondary analysis of the measured files in [RemusTeodorescu/4680-cell-models, revision ca2e933](https://github.com/RemusTeodorescu/4680-cell-models/tree/ca2e9334b6cce54be69edd4abb159ac0b33f0ff0/Micro-short-circuit-detection-in-LFP-4680-modules/lab_data/resistor_tests), located through a public repository search for lithium and “soft short”. Measurements by Nicolai A. Weinreich, AAU Energy, Aalborg University, 19–24 November 2026. Lab data and the adaptations of those measurements here are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original repository attribution © 2026 Remus Teodorescu, Nicolai A. Weinreich, Berke Bilgin, Yi Zhuang and Wenzel Prochazka. Changes include selection, time interpolation, medians, contrasts, timing comparisons, model calculations and a new figure. No endorsement implied. [Manifest](inputs.csv) includes SHA-256 for each measurement file used and the source README.

R. Teodorescu, N. A. Weinreich, M. B. Bilgin, W. Prochazka and G. Simon, [*Advanced BMS with soft short-circuit detection using a sensorless multi-timescale thermal DFN model and a GRU detector*](https://arxiv.org/abs/2612.29564v1), preprint, 17 December 2026, section 5.6, Figs. 13–15 and Table 10. [PDF](https://arxiv.org/pdf/2612.29564) SHA-256 `c24998781e4c4242aad3c3386310c9ef7a14c25a2c5f6315508f78af1f02bdd3` at retrieval. The paper and archive labels were public and known before this test. The plan is a local record, with no independent timestamp or blinding.

The paper already shows larger voltage responses than predicted at rest and uses a current mismatch correction for dynamic profiles. It evaluates a learned detector by treating the cell with external resistor R as a nine-parallel group with equivalent resistor R/9, using the ordinary record for 22 other groups and adding monitor noise. The 20 noise realizations use one physical cell. The authors report an approximately 7.7 mΩ pre-closure correction, 11.5 and 3.6 mV changes in inter-run differences, and detection delays of 3.6 and 1.1 minutes for the 3 and 10 Ω physical cases respectively when armed five minutes in. Our estimand is a local signed voltage discontinuity and a change in nominal conductance. We use future samples, different filtering, no simulated module, and no added noise. Peak offsets cannot be compared to real-time detection delays. The prior [F16 source review](../reference/SOURCES.md) also covers earlier measurement and patent claims. This study makes no novelty or clearance determination.

## What entered the calculation

A four-wire potentiostat measured one approximately 15 Ah LFP/graphite BYD cell in a 25 °C chamber. The resistor was manually switched across the terminals. The current column covers the potentiostat, positive into the cell, and omits resistor current. B2 supplies only voltage and temperature with time. The paper gives inferred switch times and nominal resistances. Unknown actual R includes the leads. Holding chemistry fixed within one cell helps, but day, history, state of charge and experimental order can all confound transfer.

| Run | Window from file clock, s | Grid | Nominal changes |
|---|---:|---:|---|
| B2 | 0–24787.4 | 10 Hz | 10, 3, 1 Ω at rest, about 30 min each |
| B5 | 13750–36823 | 1 Hz | 30, 100 Ω after discharge, about 2 h each |
| B3a | 12375.2–17772.1 | 10 Hz | 3 Ω under dynamic load |
| B3b | 32350.4–37747.3 | 10 Hz | 10 Ω under dynamic load |
| B4 | 15657.7–21054.6 | 10 Hz | Repeat dynamic profile with no added branch |

The two B0 files served only to check availability and endpoints. The source describes B1 as a duplicate. [extract.py](extract.py) checks hashes and clock order, interpolates the measured signals linearly at the stated grid, and rejects interpolation gaps above 1.001 s. The [profile reductions](records.csv) give 11.381–11.382 Ah net ordinary discharge magnitude for each dynamic run. Each eligible time must support the full windows. The dynamic scan retains 43,196, 43,175 and 43,143 of 53,970 grid times respectively after boundaries and current gating. No comparable crossed voltage holds are present. A 4 V NMC discharge landmark from [contrast](../contrast/) would be inappropriate for this LFP profile.

## Two comparisons with times supplied

Let A, B, C, D be chronological voltage medians in four windows bracketing a reported change. Use positive sign for a closure, negative for a removal. Write $v=(B+C)/2$ in volts. With medians in volts, the simple pair uses $d=B-C$. The slope correction is

$$
d=(1+k)(B-C)+k(D-A).
$$

On symmetric windows with centers at ±a and ±b, $b>a$, choosing $k=a/(b-a)$ cancels an affine background. Both scores equal an ideal abrupt drop on a constant baseline. Curvature, sampling through a switch and dynamic polarization break this idealization. We call the corrected estimate `joint` in tables. [Window data](known.csv) and [comparisons](compare.py) let a reader replace either formula.

1. **Transfer of the earlier statistic.** For spacings $h=61,65,70,75$ s the four 60-observation medians end at offsets `round(30+j*h/2)` seconds for j = −3, −1, 1, 3, sampling backward every 1 s. Use $k=0.5$, the same rounding and symmetric correction as [F16 jump](../reference/analyze.py). At 70 s the actual centers are −104.5, −34.5, +35.5, +105.5 s. The first B2 10 Ω closure replaces the prior study's calibration trace. Scale each estimate to $100d/d_{10}$ mS. Exclude that calibration edge from the nine scored rest edges, retaining its paired opening. All main scores use the times as reported. The nominal targets are signed $1000/R$ mS.
2. **Short version.** At 10 Hz take samples 2–11 and 12–21 on each side, $a=0.65$, $b=1.65$ s and $k=0.65$. At 1 Hz use samples 1–2 and 3–4 per side, $k=0.75$. Require a recorded current span below 0.1 A within ±3 s where available. Shifts are in grid samples. Convert $d$ to mV and estimate $1000\,d_{\rm mV}/(vz)$ mS with $z$ in mΩ. Using the mean of the inner voltages to approximate the branch voltage includes a small drop-dependent bias. The B2 coefficient is $10d_{\rm mV}/v$ at the designated closure. Separately, B4 yields a calibration from ordinary current steps, as described below.

For [ordinary calibration](pulses.csv), retain jumps of at least 4 A with no larger one-sample jump within ±1 s, current ranges below 0.1 A on both sides from 0.2 to 2.1 s, and inner median difference of at least 4 A in magnitude. Use median $z=d_{\rm mV}/(I_{\rm before}-I_{\rm after})$ across pulses, with the same voltage statistic used for scoring. The 59 corrected [responses](impedance.csv) span 7.847–8.441 mΩ and the simple-pair median is 8.242 mΩ. The scale describes a windowed response to this current history. Treating it as a universal internal resistance would erase the main finding.

The signed match criterion at known times is the correct sign and magnitude at least half the weakest nominal conductance in the group, 5 mS for rest or 50 mS dynamic. The four time-matched B4 blanks should be below 50 mS in absolute value. These criteria are separate from voltage-only peak thresholds. [charge.csv](charge.csv) uses B4 calibration, both source and accepted-peak conductances, and [source-time voltage integrals](exposure.csv). Negative charge estimates are retained. The separate `blind.csv` readout infers both integration limits from the scan.

## A limit on fixed calibration

[transfer.py](transfer.py) compares measured $x=sRd_{\rm mV}/v$ at the same nominal R and direction $s$ across two records. For a positive calibration z, the ratio of indicated to nominal conductance magnitude after orientation by s is $x/z$. It is the normalized response that matters. No proportional recalibration can erase a difference in x.

For independent ±0.1 mV errors on all four medians we evaluate all 16 corners. Each response is a linear fraction with strictly positive denominator here. Along each coordinate it is monotone or constant, so corners suffice. We vary the center of each event independently on its 10 Hz grid. The original ±0.2 s set yields corrected minimum rest/dynamic ratios of 1.440 and 1.348 for the 3 Ω closure and removal. Even ±0.3 mV per median gives 1.213 and 1.134. At 10 Ω and ±0.1 mV, the analogous ratios are 1.011 and 0.898. [matched.csv](matched.csv) gives both directions, both estimators and the error radius at which separation is lost.

As an additional post hoc stress, [limit.py](limit.py) widens the centers to ±0.5 s, covering the largest measured shift between a retained 10 Hz peak and its label. [All 88 windows](wide.csv) satisfy the gate. Use A for the smallest feasible rest response and D for the largest dynamic one. For an independent effective resistance uncertainty fraction f, multiply the respective bounds by $1-f$ and $1+f$. The normalized response relative to true conductance then uses true R in x. For $A>D>0$ every common positive z obeys

$$
\max_{\rm two\ edges}\left|x/z-1\right|
\ \ge\ \max(A/z-1,1-D/z)
\ \ge\ (A-D)/(A+D).
$$

The last expression follows by equalizing the two terms at $z=(A+D)/2$. This gives the most optimistic bound for these separate boxes. With overlap we report zero. For the 3 Ω closure, ±0.5 s, ±0.1 mV and **nominal** resistances yield 11.465 versus 8.351 mΩ and at least 15.71% relative error on one edge. If the rest resistance were exactly 3 Ω, a dynamic series increment of at least about 1.119 Ω would be needed for resistance variation alone to account for that contrast. At f = 5% the bound falls to 10.80%, at ±0.3 mV and 5% to 2.20%. The 10 Ω cases have no positive bound under the ±0.5 s, ±0.1 mV stress. [All cases](limit.csv)

These are deterministic tests of **this estimator** under assumed error boxes. Actual tolerances are unknown. The proof permits a different scale for another statistic. It cannot exclude reliable sizing using a changing calibration or independently measured branch current.

## Timing, coverage and noise

[Scan](extract.py) computes short scores at every eligible time without event annotations. It sorts by decreasing absolute score, breaks ties by earliest time and suppresses both signs within 30 s of each retained score. [peaks.csv](peaks.csv) retains absolute scores ≥0.2 mV. Lower scores cannot change higher-ranked picks. A match needs the same sign and distance ≤3 s from an annotated edge. Thresholds besides 1 mV are exploratory. In B5 the 1 Hz voltage windows reach ±4 s but the current gate extends only ±3 s. At t = 4 s the outer voltage window includes the end-of-discharge current transition at file time 13750.3 s, causing a spurious 47.57 mV corrected response. It remains scored.

[Supplement](support.py) subtracts B4 contrasts at the same relative grid times and at ±0.1 and ±1 s, requiring both current gates. This uses B4 as a comparison trace and thus leaves no independent negative profile for that variant. It also forms a sufficient perturbation bound for a fixed 2 mV threshold T. With absolute per-grid current errors ≤e, the span changes by at most 2e. A gate is certain if the measured span is below $0.1-2e$ A and possible only below $0.1+2e$ A. Use the maximum span of both traces for the paired comparison.

Take the highest absolute possible background score B outside all ±3 s boxes, including the unshunted record for standalone scans. For each box i find the highest correctly oriented score $H_i$ at a certainly eligible grid time and the largest opposite score $W_i$ at any possibly eligible time, floored at zero. Every window median changes by at most u given per-grid absolute voltage error ≤u. The score changes by at most $Lu$, where $L=2$ for the pair, $L=2+4k=4.6$ for the correction, doubled for a two-trace difference. It suffices to have

$$
Lu < \min\left(T-B,\ \min_i(H_i-T),\ \min_i (H_i-W_i)/2\right).
$$

No background pick then reaches threshold. A correct-sign candidate in every box remains above threshold and above all opposite candidates there. The 30 s suppression radius exceeds the diameter of each box and is shorter than the gap between boxes. Hence exactly one matching peak per box remains. With the corrected standalone score, even for e = 0.02 A, B = 1.59649 mV, minimum H = 2.71651 mV and the limiting half-gap = 0.38211 mV, giving u below 0.083068 mV. Negative margins indicate no certificate from this inequality. [Grid extrema](envelopes.csv) · [Bounds](certificates.csv)

This is a sup-norm perturbation test of fixed grid traces, gates and annotations. It does not certify calibration, charge estimates, true switch time, resampling errors or unseen runs. The source paper's simulated 0.3 mV RMS monitor noise has a different meaning. No comparable tolerance to that noise has been demonstrated.

The retrospective [two-channel readout](blind.py) requires aligned run arrays and uses no nominal R or source event times. It accepts exactly one closure followed by one opening, or reports quiet on zero picks and abstains on other patterns. It requires at least five ordinary pulses more than 3 s before each accepted edge and uses their median response. The selected 2 mV onsets used 53 and 45 preceding pulses. During a sustained bypass those later pulses may themselves be affected. The integral in V h is trapezoidal on the detected interval. Multiplying by conductance in mS gives mAh. The two-edge variant uses half the signed difference of conductance estimates. The whole-run sorting and consistency check preclude a real-time latency claim.

## Independent audit of the B5 time labels

[timing.py](timing.py) mirrors `step_times` in the authors' [analysis/meas2.py](https://github.com/RemusTeodorescu/4680-cell-models/blob/ca2e9334b6cce54be69edd4abb159ac0b33f0ff0/Micro-short-circuit-detection-in-LFP-4680-modules/analysis/meas2.py). Use source samples strictly within 120 s of 4500, 11700, 15370 and 22580 s after file time 13750 s. Select the largest absolute $V_{j+3}-V_j$ and report the time at j+1. The raw orientation here is later minus earlier, so expected signs are negative for closure and positive for removal. The four times round exactly to the README labels.

For sensitivity use neighboring medians of 5, 15, 30, 45 or 60 samples per side within those windows. [timing_windows.csv](timing_windows.csv) includes 87 other disjoint 240 s blocks, skipping the first block after discharge, the incomplete last block and all blocks intersecting the source search intervals. Some controls include sustained resistor exposure. They test unrelated step magnitudes, with no assertion that the control blocks are exchangeable or independent. Count equal or larger absolute extrema after rounding to six decimals in mV. [annotation.csv](annotation.csv) includes the anomalous final sign and the later positive maxima. We cannot resolve the time from voltage alone.
