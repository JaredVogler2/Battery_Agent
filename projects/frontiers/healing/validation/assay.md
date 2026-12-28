# A one-sided test for returned charge beyond a silicon host

[Main results](README.md) · [Code](assay.py) · [Thresholds](witness.csv) · [Independent control](graf.csv)

This is a proposed test of a specified host model. A positive result would still leave several mechanisms possible. A negative result cannot exclude metal or any other contributor.

## Which side of the cycle can answer the question?

An input of 10.90 mAh/cm² into a host limited to 10.01 requires at least 0.89 elsewhere under those limits. If all 0.89 is consumed irreversibly, returning 9.02 from the host alone is still possible. The first charge does not prove that a second reversible storage process contributes to the discharge.

Use the charged state immediately preceding the discharge. Let $n$ be the total moles of original silicon in the tested area, $f$ a lower bound on the **atom fraction** of the Si with no more than $u$ Li per Si, and $\nu>u$ an upper bound for the rest. Assume at most one returned electron per initially stored Li, no external injection or recharge, and no net supply from the measurement itself. Take $F=26801.48$ mAh/mol of electrons. A conservative upper bound gives the host every atom, every remaining lithium and perfect extraction.

$$Q_{\rm Si}\le Fn[\nu-(\nu-u)f].$$

This follows by adding the two populations' maximal lithium inventories. Allow known other contributions, including reversible side reactions and metering error, up to $B$. If $Q_-$ is a lower bound on discharge and $n_+$ an upper bound on Si, then the minimum **unassigned** returned charge is

$$L=\max(0,Q_- - B - Fn_+[\nu-(\nu-u)f]).$$

Without further restrictions the bound is sharp. At positive $L$ fill the host to its upper limit, spend all $B$, and supply the remainder separately. At zero, allocate just enough between the allowed sources. Kinetic, geometric or charge-balance restrictions can reduce the set of feasible allocations.

A positive signal requires

$$f>[\nu-(Q_- - B)/(Fn_+)]/(\nu-u).$$

If the right side is negative, even a fully utilized host is insufficient. A value ≥1 means this test cannot distinguish. Equality gives no signal. If an assay has an absolute error limit of three percentage points, its reported fraction must exceed the threshold by more than three points. Do not count the same instrument allowance in both $Q_-$ and $B$.

## Measurement that would change the interpretation of Kim's results

| Fraction that must be exceeded | 25 °C | 50 °C |
|---|---:|---:|
| Central, ν = 3.75, u = 0, B = 0 | 9.89% | 11.38% |
| Lower plotted discharge and upper total negative mass, same model | 13.00% | 14.24% |
| Lower discharge, upper mass, ν = 4.4, u = 0.25, B = 0.25 mAh/cm² | 29.63% | 30.47% |
| Minimum reading with ±3 percentage points error in the last scenario | 32.63% | 33.47% |

The conservative mass case counts even the binder as silicon and adds 0.05 mg/cm². At a **demonstrated lower bound** of 40% in the third row, at least 1.17 and 1.23 mAh/cm² would still be unassigned. No such fraction was measured here. The endpoint 4.4 and the background allowances are sensitivity cases, without a claim that the phases exist or that error will be this small.

Kim describes remaining crystalline Si, a charged-state surface photoelectron component assigned to elemental Li, and its disappearance on discharge. An 11% spectral area cannot be substituted for either bulk mass or atom fraction. The 0.62 mg/cm² negative electrode in their impedance experiment is a different loading. Their surface and impedance observations do not supply $f$ for these high-loading cells.

Measure the same active footprint before cycling, at the charged endpoint, and on return. Calibrate diffraction intensities with a phase standard and account for texture, attenuation, electrode movement, particle size and sample loss. Use a separate calibrated measurement of local occupancy and absolute Si inventory. Amorphization by itself does not show which atoms stored lithium. A diffraction intensity ratio is useful only if calibrated to the fraction of **all initial Si atoms** represented. Require a lower bound on low-occupancy Si including the poorly sampled regions. If measuring a companion electrode instead of the same specimen, include between-specimen variation in the bound. Check the Li and electron inventory with a calibrated orthogonal bulk measurement. A metal attribution would need independent chemical identification, evidence of removal on return, and a bound on dead metal, capacitive currents, interphase charge and alternative hosts.

## An external check that removes apparent signals

[Graf et al., Journal of The Electrochemical Society (2022)](https://doi.org/10.1149/1945-7111/ac4b80) already compared X-ray amorphization with returned capacity and discussed a shortfall. Their Table I gives Si and Cu refinement weights. Using the change in the Si/Cu ratio relative to pristine reproduces their first-cycle amorphous fractions to within 0.05 percentage point. The measurements are **after delithiation** in liquid-electrolyte graphite-containing electrodes. Applying them to the prior charged state requires that the relevant crystalline fraction persisted unchanged. That is a deliberately imperfect external challenge.

For each of two initial lithiation limits we use the corresponding first return quoted in the paper for both subsequent-cutoff arms. Do not treat these as four independent raw capacity measurements. Allocate graphite 105 mAh/g graphite, the paper's estimate, or 37.5 mAh/g Si at the 70:25 Si:graphite ratio. Give amorphized Si 3.75 Li/Si, the remaining Si zero.

| Initial limit, mAh/g Si | Later cutoff, mV | Table I amorphous | Needed | Central gap, mAh/g Si |
|---:|---:|---:|---:|---:|
| 600 | 170 | 11.42 ± 2.3% | 13.65% | 79.8 |
| 600 | 140 | 13.77 ± 3.1% | 13.65% | 0 |
| 1500 | 170 | 34.39 ± 7.9% | 37.24% | 101.8 |
| 1500 | 140 | 35.38 ± 4.3% | 37.24% | 66.4 |

**All three positive gaps vanish** if the available fraction increases by the corresponding Table I error. They also vanish if pristine and final refinement weights vary oppositely by their quoted errors, keeping Cu and Si complementary. Allowing graphite 372 mAh/g leaves only one tiny central gap. The paper's running text prints different uncertainties, so this uses the larger, explicitly tabulated ones. These are deterministic perturbations. The quoted errors are neither hard bounds nor simultaneous confidence limits. Retain the original authors' physical interpretation as a competing explanation.

## Prior work and remaining claim

[Graf](https://doi.org/10.1149/1945-7111/ac4b80) is direct prior work on the comparison. [Sanders et al.](https://doi.org/10.1021/jacs.3c07339) already quantified Li phases during fast charging by operando NMR ([discovery record](https://scispace.com/papers/quantitative-operando-7li-nmr-investigations-of-silicon-252l8yyoxd?utm_source=chatgpt&utm_medium=tool)). [US 8,557,413 B2](https://patents.google.com/patent/US8557413B2/en) already ties diffraction to two calibrated silicon electrodes. The useful research question is whether a bulk lower bound with explicit nuisance contributions predicts an **independently measured** change across a controlled dose series. The algebra alone does not establish a patentable invention.
