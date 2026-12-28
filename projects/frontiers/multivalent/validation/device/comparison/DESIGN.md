# When to remove the copper support from deposited magnesium

[Study summary](README.md) · [Sources and charge balance](METHODS.md) · [Voltage budget](support.csv) · [Collector cases](stripes.csv)

## Can lower Mg polarization alone pay for copper?

Yang's **separate** three-electrode experiment used magnesium as reference and counter, sulfur as working electrode, 0.05 C and 0.5 M Mg(TFSI)₂ in G2 with iodine. Source S3 sheet `Supplementary Figure 13` A:E from row 4, with an internal header S12 but channels matching S1 Fig. S13. Integrate against the common capacity column. Assign S discharge minus Mg stripping to terminal discharge. The branches give clear reasons for caution.

* The first 205 of 9,347 points through 23.841 mAh/g yield *negative* terminal discharge. S charge minus Mg deposition exceeds 2 V on 9,199 rows, although the G2 coin upper cutoff in methods is 2 V. Electrode-potential or calibration conventions and the separate three-electrode protocol need checking. We cannot validate these differences as full-cell voltages.
* Keep a contiguous discharge interval within 0.4–2.0 V, q = 24.074 to 1,051.233 mAh/g. Mean S discharge is 1.1919 V and mean Mg stripping 0.07643 V. The difference U is 1.11545 V. The same coordinate range gives mean Mg deposition −0.3314 V. A smaller charging loss could improve energy returned per input. Only the **stripping** term can directly increase discharge energy here.
* Under fixed capacity, fixed positive electrode trace, stable equilibrium reference and replacing all observed Mg stripping potential by zero, the fractional gain is g = (0.07643 + δ)/U. A common reference correction δ on both reported potentials cancels in U and survives in g. This generous model credits even any electrolyte polarization assigned to the negative. It excludes new active redox and changes to positive utilization.

Transfer that fraction only as a benchmark. Yang's actual pouch used foil at 0.1 C, with neither BP nor its measured polarization in this electrolyte. Its 490 mg total would allow 490 × g / 12 = **2.80 mg/cm²** of added mass at δ = 0. Replacing 110.6/12 by 2.4 BP composite + 2.2 Mg + 10.752 Cu adds **6.14**. To reach parity needs a capacity ratio of at least (1 + 6.1353 × 12 / 490)/(1+g) = **1.0765** at the ideal voltage. Even the heavier 585.75 mg layer ledger and δ = +50 mV together give only 5.53 mg/cm² allowance. In a two-face thought experiment divide both Cu backing and Mg foil equally between faces, retaining full other components per face. The required gain is still 14.82% on the original ledger. This favorable calculation leaves the whole positive collector per face to dilute the penalty.

**Counterexample.** Keeping all samples, including negative terminal discharge, and a +50 mV offset raises the apparent gain to 14.75%. It would cover the added mass on the two heavier ledger alternatives. Thus the disqualification depends on the electrode-potential interpretation and accessible window. The 50 mV is illustrative. It is no calibration certificate. [support.csv](support.csv) retains positive-only, full and windowed cases, plus a 25 µm foil and a 2.2 mg/cm² foil with equal initial Mg mass.

## Why consider unsupported black phosphorus?

Zhao already made freestanding BP (F-BP). Mg1 Figs. S4 and S16 show a film and a cross-section around 7.3 µm. S10 compares asymmetric deposition and stripping in APC electrolyte at 0.5 mA/cm² and 0.5 mAh/cm², 25 °C. Mg6 `Fig. S10a` E:J, rows 4–43 give the following averages.

| Substrate | CE over 40 cycles | CE in cycles 6–40 | Unreturned charge over 40 cycles if 0.5 mAh/cm² per deposit |
|---|---:|---:|---:|
| F-BP | 95.26% | 96.85% | 0.948 mAh/cm² |
| BP on Cu | 94.20% | 95.92% | 1.159 mAh/cm² |
| Cu | 86.45% | 89.06% | 2.709 mAh/cm² |

The Cu average exceeds the broad “less than 80%” description. The F-BP difference from Cu is equivalent to 0.80 mg Mg/cm² if assigned entirely to lost metallic Mg at 2.205 mAh/mg. The BP-on-Cu difference from F-BP is just 0.096 mg/cm² on that basis. These are charge-accounting proxies. Counting both a separate Mg loss and the same underlying parasitic charge would double count it.

[zhao.py](zhao.py) checks B:C and R:S voltage histories. Take negative intervals over 0.5 h as deposition. Divide intervening time by preceding negative duration as an efficiency proxy, assuming equal current and no rests. F-BP agrees within 0.19 percentage point in cycles 1–37, then differs by up to 5.09 points in the last three. Cu agrees within 0.33 point. Mg1 Table 3 gives fitted symmetric-cell resistances after cycling, 12.9 Ω series and 43.1 Ω charge transfer for F-BP versus 8.7 and 24.9 Ω for BP on Cu. Neither geometry measures lateral sheet resistance or gives a pouch contact resistance. No inference about full-cell lifetime is justified from these comparisons. S10 has an excess Mg counter. Neither APC data nor the separate Mg@BP–sulfur test in borate establish BP compatibility with iodine in G2.

## A testable collector with a hard mass limit

The design question is whether a thin BP film needs full copper backing when much of the magnesium is stripped and connectivity may deteriorate. Consider the 3 × 4 cm face of the published pouch, with a continuous F-BP film, a 1 mm × 3 cm Cu edge bus outside the active area and n uniformly spaced 100 µm-wide longitudinal Cu stripes on the back. Thickness is 12 µm on bus and stripes. The current leaves across one full narrow end of the bus. No hardware has been built. We use the published current and size only to obtain a measurement target.

A thin test budget of 0.5/0.9 = **0.556 mg/cm²** comes from the general supported BP loading and 90% solids fraction of BP. A heavier budget of 2.4 comes from the CuS energy calculation. Neither mass was verified for the freestanding film. At 7.3 µm the heavy budget would imply an apparent density of 3.29 g/cm³. Treat it as a mass sensitivity at independently variable thickness and resistance. Hold Mg at 2.2 mg/cm², or 4.85 mAh/cm² theoretical. That exceeds the S10 deposition per cycle by almost tenfold. Nominal current density is 167.5 mA/g × 0.01155 g / 12 cm² = 1.6122 A/m², and mean first discharge U = 1.09035 V in the foil pouch. Both are transferred scales.

**Electrical bound.** For uniform normal injection j, let R be the effective in-plane sheet resistance of the BP/Mg film, r the specific contact resistivity to each stripe, and s the Cu sheet resistance. Width W, length L, bus width b, pitch p = W/n and Cu area fraction f = 0.0001/p are in SI units. Assume linear ohmic sheets, intact contacts, isotropy, negligible through-plane resistance beyond r and a full-width equipotential outlet on the end of the bus. Write I = jWL. A physically admissible current distribution gives the following upper bound on dissipated power per ampere.

~~~
Vtrial = j [ R p² (1−f)²/12 + r/f + s L²/(3f) ]
         + s I [ W/b + b/(3 f W) ].
~~~

Within each half pitch take horizontal sheet current per width j x(1/f−1) from the center of a stripe out to x = fp/2, then j(p/2−x) to the symmetry line. Its mean square is j²p²(1−f)²/12. This transfers j/f across each contact. Carry it longitudinally in Cu with linearly increasing sheet current from zero to jL/f. Inside the bus, let that current turn by decaying linearly to zero across width b while horizontal current accumulates toward the outlet, everywhere ≤ I/b. Integrating the two squared components gives the last bracket. This accounts for turning at narrow stripe entries. For edge collection alone use j R L²/3 plus the bus term at f = 1. Actual linear-network dissipation minimizes the quadratic cost over conserving flows. Subtracting the true flow leaves a divergence-free correction with zero cross term against the potential gradient, hence this is an upper bound. It says nothing about peak local current, temperature or nonuniform reaction.

**Pass condition.** If reference layer mass M is recomputed for the comparator foil and the candidate saves ΔM, its loss allowance is U ΔM/M minus any additional intrinsic penalty h. Require Vtrial below that allowance for a guaranteed advantage under *equal delivered capacity* in this limited model. Additional hardware mass affordable in mg is M(allowance−Vtrial)/U. A negative number means the trial cannot certify a benefit. A negative allowance precludes a gain with equal capacity, any nonnegative electrical loss and that assumed penalty. [stripes.csv](stripes.csv) inverts this inequality for R and leaves a blank where the trial fails even at zero R.

A reference point for testing is R = 457 Ω/square, the result of treating 7.3 µm as a uniform layer at the ~300 S/m crystalline conductivity cited by Zhao, not an electrode measurement. Take s = 1.5 mΩ/square (assumed 18 nΩ m Cu) and r = 10⁻⁵ Ω m². The measured sheet and contact values may vary by orders of magnitude with depth of discharge, porosity, anisotropy and Mg continuity.

| 25 µm foil challenge, thin BP budget, h = 20 mV | Supported mass per cm² incl bus | Mean collection bound | Remaining hardware allowance per layer |
|---|---:|---:|---:|
| 1 stripe | 3.060 mg | 60.2 mV | −16.25 mg |
| 3 stripes | 3.132 mg | 7.84 mV | 3.60 mg |
| 6 stripes (2% Cu) | 3.239 mg | 2.43 mV | 4.45 mg |
| 12 stripes | 3.454 mg | 0.88 mV | 2.48 mg |

The six-stripe option gives the largest conditional allowance among these choices. It tolerates R up to **3,940 Ω/square**, falling to **1,691** if r rises tenfold. At r = 10⁻³ Ω m² its contact term alone exceeds the allowance. A 50 mV intrinsic penalty defeats the thin design against 25 µm foil. The heavy film budget also fails against 25 µm even at zero loss. Against foil with equal Mg inventory (~12.6 µm at dense Mg), every support adds mass and must earn its place through voltage or usable capacity. Neither thin foil comparison demonstrates manufacturability. No grid configuration has been shown to beat a real matched control. Edge-only collection would cost ~393 mV at the proxy R. Continuous metallic Mg could reduce that greatly and make stripes superfluous.

**Next evidence.** Compare measured through-life sheet resistance, contact resistivity, tab and bus losses, added mass, delivered capacity and voltage in matched cells. Include edge-only F-BP, full Cu, stripes, real thin foil and a metal-inventory control. Establish the electrical assumptions on coupons and compare the lowest-mass arrangements within the same compatible electrolyte and positive chemistry. Require higher integrated discharge Wh/kg at equal elapsed time and at equal cycles without higher input per output or excess inventory discrepancy. Loss of active area, nonuniform stripping, corrosion, delamination, pinholes and unaccounted support or packaging mass can erase the small margin. These are research criteria, not instructions for cell operation.

## Prior work and patent risk

* [US9799919B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9799919), issued 24 October 2017, claim 1 covers constructing a cell with an uncoated anode collector, a nonaqueous solvent and soluble Mg salt, and a cathode, followed by charging to electrodeposit the active Mg. Claim 5 includes carbon paper, carbon cloth, metal, noble metal mesh and foil. Claim 16 adds a flow chamber among other limitations. The proposed comparison uses a preloaded BP film following Zhao. Bare-collector in-cell deposition is particularly close prior work.
* [EP3826095A1](https://data.epo.org/publication-server/rest/v1.2/publication-dates/20210526/patents/EP3826095NWA1/document.pdf), published 26 May 2021, p. 6 claims 1 and 9 include a Mg anode, sulfurated polyacrylonitrile cathode and halogen-free electrolyte with both Li and Mg salts, with glymes among the solvent choices. S/C and Mg(TFSI)₂ with iodine are distinct choices. The two patent PDFs are P1 and P2 in [sources.csv](sources.csv).
* [US9666865B2](https://patents.google.com/patent/US9666865B2/en) claim 1 uses an optional collector and a specified porous conductor preloaded with fine metal polysulfide. [US7629077B2](https://patents.google.com/patent/US7629077B2/en) claim 1 describes a multiply folded pouch with lithium foil in a mesh or grid collector. These two leads use the repository's [international claim records](../../../../../../research/patents/international/) and [US first-claim data](../../../../../../research/patents/), respectively. They are comparisons to normalized text.
* Zhao already demonstrated Mg deposition on F-BP. Yang already reported the prolonged G3 charge. Grid collectors, charge integration and ohmic loss minimization are established ideas. The immediate research contribution is a bounded accounting test on measured records and a falsifiable contact and mass target. No patentability, freedom to operate, exhaustive search or demonstrated invention is claimed.
