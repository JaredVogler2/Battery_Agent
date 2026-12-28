# F18 · Paired removable electrodes with a one-sided isotope pulse

[Why add the pulse?](README.md) · [Published benchmarks](evidence.md) · [Input examples](simulated_inputs.csv) · [Calculation](pulse.py) · [Simulated outcomes](pulse_results.csv)

This is a design for an analytical fixture, intended for specialist battery and isotope laboratories. All isotope readings here are **hypothetical**. The first task is to try to break the proposed measurement with known contamination.

## The original reservoir misses the intended regime

[F13](../prototype/README.md) suggested changing 0.6 to 1.0 mL of 0.10 M electrolyte at a fixed working stack. At full accessibility these volumes provide 60 and 100 µmol. A 2 mg V₂O₅ electrode contains 10.996 µmol formula units. Even five Mg per unit, taking all vanadium from +5 to metal, consumes only **54.98 µmol**. The smaller reservoir reaches a 20% reserve at x = 4.365. Storage limited to V(III) stops at x = 2 with 63.3% of the smaller supply left. Thus the original two volumes cannot bracket total exhaustion by this host alone.

The result changes with loading. At 7 mg the two volumes bracket x = 2, which requires **76.97 µmol**, although phase integrity, rate, wetting and counter capacity would still need checking. F13's accumulated charge also exceeds its formal host ceiling. Adding liquid cannot repair that contradiction. A response to the valve can reflect transport, parasitic reactions, a counter sink or changes in solvent supply. These calculations assume an otherwise closed, initially accessible solution with no metal supply from the counter. The Mg metal cells in the independent papers violate that assumption.

For separately conditioned **10 µmol** Mg and Ca coupons starting at x = 0.20 and 0.14, one 0.53 swing uses **5.30 µmol**. Either 0.10 M bath has at least 91% left. A 53 µL accessible inventory would exactly cover that swing. A 20% reserve needs 66.25 µL. These are [accounting limits](reservoir_limits.csv), not fill recommendations. If the minimum measured wetted volume exceeds the proposed crossover, eliminate the volume test. Instead retain a fixed, fully wet fixture and use the valve only for sampling after current interruption.

## Physical layout

1. Use matched cells, one stopped at discharge D and one at the next charge C. Use the same powder lot, loading, electrode formulation and current history through D, with an independent reference and separate sampling compartments for counter, separator and working electrode. Weigh every compartment. Do not substitute a 7 mg analytical pellet for a 0.8 mg cycling specimen.
2. Place the entire working coupon on a removable sealed current collector behind a shutoff. At current interruption, isolate it from the separator and counter. Route the first displaced liquid, each subsequent fraction and the final drained coupon into separate closed collectors. Keep valve volume, pressure, temperature and delays identical for isotope and sham samples. Record potential relaxation. End each trial before an independently selected host or counter limit.
3. Challenge the D coupon with a stable-isotope-enriched, composition-matched electrolyte. Use a natural-abundance sham on C. For Mg, enrich **all** Mg sources with ²⁵Mg and verify the actual isotope fractions. Prepare a matched matrix for the observed endpoint, including Al, organic ions and solvent. Matching only the initial concentration is inadequate. Use sacrificial duplicates for time and replacement controls. Never interpret a post-stop pulse as in-operando flux.
4. Quantify total metal and isotope fractions on the whole final coupon by calibrated mass spectrometry with matrix blanks, standards and independent dilution checks. Normalize by recovered Ti or half the recovered V amount after checking host recovery in all fractions. Measure chloride, Al, organic ions, B or intact perchlorate as appropriate **before** any digestion that introduces or destroys the analyte. Check K for the Ca hybrid. Use separate solids for diffraction, valence and spatial assays. Track hydrogen, gas, dissolved active material and counter polarization.

**Why isolate the separator?** The two thicknesses reported by Yoo et al. span 235 µm in all. Over 0.8 cm² their geometric volume is 18.8 µL. An illustrative 50% liquid fraction holds 9.4 µL. At a total Mg concentration of 0.50 M and a 0.4–0.8 mg TiS₂ loading, the proposed 0.04 labeled Mg per Ti allowance corresponds to only **0.286–0.571 µL** of fully labeled liquid with no solid exchange. [Other sizes](geometry.csv) illustrate how quickly this test loses sensitivity. These are equivalent amounts of retained tracer. A larger flow through the collector is possible.

**Why use an endpoint test?** [Lopes et al.](https://www.osti.gov/servlets/purl/1473598), Fig. 2 and Methods, measured Mg release from MgCr₂O₄ using Mg-free 0.2 M LiTFSI. A signal near 100 µg/L would be only 41 parts per million **of** the 2.43 g/L Mg background of a 0.10 M Mg bath. Their 10 µL/s flow would replace 0.6 mL in one minute if operated once through. Transferring that apparatus directly would change the inventory question.

## A lower bound that tolerates some exchange

Let D and C be measured total metal per host formula, E the external charge in electrons per formula, and T the amount in the D specimen traceable to the enriched pulse, expressed in metal atoms per formula. Let a₀, aₚ and a be measured tracer isotope fractions before the pulse, in the pulse and in the specimen. Assume two-source mixing after bounding fractionation and instrument bias.

~~~
g = (a − a₀)/(aₚ − a₀)
T = D g
~~~

Require independent evidence that at least fraction r of the residual mobile metal comes from the pulse. If R remains as mobile salt, then T ≥ rR. Additional isotope exchange into the solid only increases T under this assumption. Positive contamination on the charged specimen can only reduce apparent return. Bound all remaining adverse effects together by h, in metal atoms per formula. This includes unswept solids and any pulse-induced change in actual host content.

~~~
true host metal change ≥ D_low − C_high − T_high/r − h
W = 2 × host metal change / E − 1
~~~

For a nonnegative host change, divide its lower bound by E_high to bound W. In the restricted two-carrier model W is the fraction carried by MgCl⁺. Otherwise W measures excess metal relative to two-electron storage. For the F13 oxide test use the metal change itself. The charged endpoint needs total metal only for this **lower** bound. An upper bound would reverse the direction and require a tracer or independent contamination limit on C.

[The general threshold calculation](tracer.csv) uses independent bounds on D, C and T. With D = 1.00, C = 0.14, E = 1.02512, ±2% metal, ±1% charge, r ≥0.90 and h ≤0.01, the largest T_high that can establish W ≥0.50 is **0.04561 per Ti**. At 0.040 the lower bound is 0.512. At 0.100 it is 0.383. At ±10% metal and ±5% charge even a perfectly clean coupon cannot clear this gate from these central readings. These tolerances must include between-cell variation.

**Use the raw isotope readings when available.** [pulse.py](pulse.py) accepts CSV rows with metal amounts d, c, electrical e, relative uncertainties metal_rel and e_rel, the three isotope fractions natural, pulse and specimen, a common absolute isotope error, minimum replacement and the hidden allowance. For a desired return or excess choose goal and threshold as in the example inputs. The program uses a tighter coupled bound D_low × max(0, 1 − g_high/r) − C_high − h, since the same D appears in the measured total and isotope correction. For a common isotope error b, g_high = min(1, (a − a₀ + 2b)/(aₚ − a₀)). This uses the high specimen and both low reference fractions. Calibrate the three fractions in the actual matrix, without assuming nominal natural abundance.

- **Simulated TiS₂.** Fractions 0.100, 0.900 and 0.128 with ±0.001 error give W ≥0.519. A specimen fraction of 0.180 gives only 0.382. Unknown liquid replacement or pulse effects preclude either conclusion.
- **Simulated F13 Mg.** At the target compositions 0.73 and 0.20 the same reference fractions with specimen 0.120 give ≥0.4795 returned. A specimen fraction of 0.128 drops the lower bound to 0.4716, below the 0.477 gate. For the Ca example use a calibrated ⁴⁴Ca system and 0.67 and 0.14 endpoints. The simulated lower bound is 0.4839. Treat the common 0.01 hidden allowance for these examples as an engineering target requiring separate calibration in each chemistry.
- **Counterexample.** In [the central free-residue minimum](carriers.csv), MgCl⁺ transfer is zero, but the D specimen contains 0.38244 Mg per Ti in residues. If just 0.04444 is mobile at 90% exchange, T = 0.040. The remaining ≈0.338 is hidden. Incorrectly assuming h = 0.01 produces a false majority result. This is why a low measured isotope fraction alone must never trigger acceptance.

## Blinded challenge and rejection rules

Use a balanced, randomized pilot with at least three independent D/C pairs per condition. Report each pair. This pilot size is for finding failures. A claim about mean performance needs a power calculation from measured variance and a separate batch.

| Challenge | Measurement and reason to reject |
|---|---|
| Known soluble residues across 0, 0.02, 0.05 and 0.10 Mg/Ti | Blind the analyst. Compare no pulse, same flow with natural isotope and enriched pulse under identical drain times. Reject if the upper contamination estimate ever undershoots a known retained amount after accounting for independently recovered effluent and uncertainty. |
| Shielded pores, precipitates and delayed exchange | Split sacrificial coupons by depth, quantify local liquid composition, repeat at several displacements and collect all effluent. Establish a lower limit on replacement in retained liquid. A clean outlet alone cannot do this. Bound unseen material by an independent exhaustive recovery and phase-specific check. If r and h cannot be bounded on real electrodes, report an inconclusive result. |
| Exchange or dissolution during the pulse | Pair rapid isolation with increasing hold times and matched shams. Measure Mg, Ti or V in all fractions, including counter and separator. Reject a bound if pulse-driven storage change, lost solids, isotope discrimination and other hidden effects can jointly exceed h. Mass closure by itself cannot exclude compensating exchange. |
| Carrier challenge | Measure the same matched charge window in expanded TiS₂ and the Zr₂S₄ control. Reject discrimination if the Ti lower bound does not clear 0.50 or a separately established Zr upper bound reaches 0.50. Require independent checks on PY, Al, Cl, plating, proton activity, competing current and host valence before interpreting W as a carrier fraction. |
| Simpler control | Compare against careful validated rinsing, direct liquid mass accounting and anion assay. If any simpler method supplies the same contamination limit at similar precision and lower cost, drop the pulse hardware. |

An isotope label can exchange without current. There may be **no timing window** that replaces mobile liquid completely enough before host exchange overwhelms the signal. A failed test establishes a measurement limit. It does not rule out storage. For F13, preserve the original charge agreement, phase stability, hysteresis, cumulative drift and cycle criteria. A lower bound on one transition cannot replace them.

## Prior research and invention leads

[Diehl et al.](https://doi.org/10.1039/C9RA02312G) measured rapid Li isotope mixing in NCM622/graphite cells. [Ho et al.](https://scispace.com/papers/quantifying-lithium-ion-exchange-in-solid-electrolyte-3t4hompv) report Li exchange in an interphase even without applied potential. [Saito et al.](https://scispace.com/papers/calcium-isotope-effects-accompanying-electrochemical-14seecb2br) report Ca isotope fractionation in graphite. These cautionary precedents do not establish r or h for Mg in TiS₂. [Wang et al.](https://scispace.com/papers/25mg-nmr-studies-of-mg-ion-battery-materials-swtkpj5felge) discuss ²⁵Mg NMR characterization, and [Johnson, Ingram and Cabana](https://www.osti.gov/servlets/purl/1798452) emphasize multiple independent checks on oxide cathodes.

SciSpace patent abstracts flag [Mattera et al. (2001)](https://scispace.com/papers/quantitative-analysis-of-electrochemical-battery-elements-3431p6fs86) on labeled electrolyte and imaging, [Matsumoto (2015)](https://scispace.com/papers/lithium-ion-behavior-evaluation-method-in-all-solid-lithium-3zh8w30c61) on isotope contrast, [Liu et al. (2016)](https://scispace.com/papers/method-for-measuring-electrolyte-distribution-in-lithium-ion-5cjxzj9grk) on electrolyte distribution from tracer content, and [Hayashi (2017)](https://scispace.com/papers/method-for-evaluating-positive-electrode-material-for-2z17aqqpno) on isotope profiles in electrodes. These records are search leads only. Their patent numbers, families and claims were not verified here.

The narrow engineering question is whether a separator-isolating collector, selective post-stop pulse on the endpoint that can bias a lower bound, and a measured penetration and retention limit together outperform a conventional rinse. The underlying conservation law, isotope labeling, sampling and these host materials all have precedents. No novelty, patent eligibility or freedom-to-operate conclusion follows.
