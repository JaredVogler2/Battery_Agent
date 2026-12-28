# Which atoms left, and which came back?

[Study](README.md) · [Primary evidence](evidence.md) · [Underlying balance](balance.md) · [Code](protocol.py)

The following are **synthetic challenges** to run on separate analytical aliquots. The timing and release scales are deliberately chosen from the [scenario set](streams.csv). No isotope data for the Ying material were found here.

## A late lithium pulse tests a specific intervention

A candidate fallback if the short water wash leaves a resistive layer is to change the **last** bath's lithium activity. The target is continued cleaning with reduced loss of original host lithium. [Kim et al.](https://doi.org/10.1039/D6NH00315J) already propose Li-rich washing for high-Ni oxides. Lithium in solution could also suppress tungstate dissolution, increase redeposition, add counterions or mask replacement of the original Li.

First establish the water-only timing and balances. Then compare a matched third water bath, a Li-bearing third bath, its isotope-enriched twin and controls for pH, counterion and ionic strength. Treat Li activity, pH, concentration and the counterion as potentially distinct causes. Quantify W removal, host metal loss, residual salt, water and interfacial resistance in each. Require equivalent W removal or report the change explicitly. Check the tracer against unlabeled kinetics, changes in speciation and blinded mixed isotope standards. This is an assay proposal, with no recommendation to introduce a particular salt into a finished solid-state electrode.

### Two mechanisms with identical elemental analyses

After ordinary first and second baths let C be old Li in held liquor and I the new Li supplied. In the third bath let b be the net transfer of old Li from solid to liquid and u the net transfer of new Li in the other direction. The terminal mobile pool M includes the final filter cake's liquor. All amounts are µmol Li atoms per initial g. For two distinguishable, well-mixed isotope sources with measured ⁶Li atom fractions p₀ and p₁, and outgoing mixture p,

```text
M = C + I + b − u
p M = p₀(C + b) + p₁(I − u)
b = M (p₁ − p)/(p₁ − p₀) − C
u = I − M (p − p₀)/(p₁ − p₀).
```

The simple two-endmember mixing rule is established practice. The new test asks whether the lower net dissolution in the third bath can exclude concealed uptake for this specific wash sequence. Assumptions include no other Li source, no significant isotope fractionation, matched isotope abundance in old liquor and old solid exports, and a known final mobile volume. If held liquor has another measured abundance, replace p₀C by its measured inventory. Independent digestion and isotope analysis of filtered solids, deposits, fines and retained wet liquor must close both isotope ledgers.

Take the 70 front model. The last bath of the pure-water arm has 1.0284 µmol W/g and 45.2364 µmol extra Li/g beyond two per W. Suppose adding Li reduces its apparent net Li transfer to only the two associated with W. Assume its W transfer is unchanged.

| Hypothesis | Old Li export b | New Li uptake u | Net b − u | Predicted ⁶Li | Inferred b, stress interval |
|---|---:|---:|---:|---:|---:|
| Suppressed extra loss | 2.057 | 0 | 2.057 | 90.13% | −2.21 to 6.54 |
| Extra loss plus replacement | 47.293 | 45.236 | 2.057 | 40.35% | 41.75 to 53.00 |

These [pulse calculations](pulse.csv) use C = 2.364, I = 75 (5 mL at 15 mM), M = 79.421, p₀ = 0.0759 and p₁ = 0.95. Both mechanisms give the same total Li in bulk product and liquid. The old and new isotope-specific transfers differ. The independent amount errors are ±10% on C, ±1% on I, ±5% on M, centered on the synthetic readings. The endmember and final fraction stresses are ±0.17, ±2.12 and ±2.30 **percentage points**, drawn as scales from [Diehl et al.](evidence.md#lithium-isotope-mixing). They are assumptions for the present matrix. The old fraction (p₁ − p)/(p₁ − p₀) increases in both endmembers and decreases in p across the physical interval. Bound at the corresponding corners, intersect the fraction with [0,1], then bound each net amount. Negative outer bounds permit net readsorption of old carry or analytical ambiguity. Net added Li uptake must in reality be between zero and I.

Even doubled isotope errors leave separated old-export intervals for these two **centered** 15 mM readings and for the smaller 25.76 µmol/g replacement challenge in 90 front. These comparisons cannot identify atom sites, isotope fractionation, repeated reversible turnovers or simultaneous exchange and return with zero net isotope flux. New Li trapped on surfaces could yield the same signal as Li inserted into the oxide. Check phase-sensitive spectra and retained liquor before interpreting uptake.

### A dose can be too large

Here is a prospective readout criterion with exact amounts. Let a = C + 2W in the last stage, r the challenged extra export and d₀, d₁, d the respective absolute uncertainties on the old, new and measured isotope fractions. The first model gives p = (p₀a + p₁I)/(a+I). The second replaces a with a+r and I with I−r **in the numerator**. For independent adverse errors across the two alternative worlds, the minimum measured gap is

```text
G = [(p₁−p₀)r − d₀(2a+r) − d₁(2I−r)]/(a+I) − 2d .
```

A complete replacement test requires I ≥ r. To ensure positive separation, for d₁ + d > 0 require

```text
I < [(p₁−p₀)r − d₀(2a+r) + d₁r − 2da] / [2(d₁+d)].
```

The ceilings are 90.96 and 51.59 mM in the two front-loaded W cases. With doubled isotope errors they fall to 46.23 and 26.12 mM. The shared range for these **specified challenges** at doubled errors is approximately **9.05 to below 26.12 mM**. At 15 mM the smaller of the two stressed gaps is 12.38 percentage points. At 100 mM neither passes at the original errors. These figures assume known a, r and I. Vary them using the water control and measured transfer ranges before choosing a dose. This is an analytical discrimination window. It provides no evidence that 15 mM is the most effective chemistry. If a much larger activity is required, measure the label in another phase or improve analytical precision first.

## Why bulk hydrogen cannot prove host exchange

Consider the Li excess r left after nominal salt removal. Two element-balanced histories are indistinguishable by liquid Li, alkalinity, net solid mass, bulk elemental oxygen and final H alone.

1. Exchange r solid Li for r hydrogen atoms from water, yielding r LiOH equivalents in solution.
2. Dissolve r/2 Li₂O-equivalents of a Li-rich residue, forming r LiOH equivalents. Independently retain r/2 water molecules on the recovered solid.

The second history loses r/2 oxygen atoms and gains the same number back. Its net mass loss per Li is Li + O/2 − H₂O/2 = Li − H, as in the first history. The full R = 131.91 µmol/g requires just **1.188 mg retained water/g** to mimic exchange and gives 0.782 mg/g net loss excluding the W salt. “Li₂O-equivalent” defines an elemental counterexample, without identifying a phase observed on this cathode.

On separate, matched analytical samples consider wash water with known deuterium and ¹⁸O atom fraction excesses pD and pO over measured backgrounds. For retained solid excess isotope amounts after correcting for final element inventories and entrained solution, form

```text
T = excess D / pD − 2 excess ¹⁸O / pO .
```

Ideal intact molecular water retention adds zero to T regardless of amount. Proton insertion with no oxygen transfer gives T = r. At 10 percentage points excess of each label the full signal would be 13.19 µmol D/g, and hydration would add 6.60 µmol ¹⁸O/g, about 295 atom ppm relative to the nominal two-oxygen feed inventory. With equal absolute isotope errors η on final corrected amounts and exact pD = pO = p, the error in T is at most 3η/p. For two ideal hypotheses with a midpoint threshold require η < pr/6, or **2.20 µmol/g** for the full R, **0.754 µmol/g** for the 70 front late segment and **0.429 µmol/g** for 90 front. [Sensitivity](tracers.csv) also reports 2% and 50% excess cases. Differences between sacrificial endpoints must budget the error of both readings.

**Critical failure.** Extra exchange of r/4 oxygen atoms with the water, independent of H, moves the ideal exchange result to the midpoint. That is 0.1475% of the nominal oxygen inventory for the full signal and just 0.0288% for the smaller late signal. Surface M–O–Li → M–O–H conversion can match the entire isotope signature of lattice exchange. Air moisture, acid–base exchange, hydroxylation, trapped liquor, H loss on drying and isotope fractionation can also invalidate the inference.

Use identical enrichment throughout separate sacrificial runs, plus unlabeled and singly labeled controls. Vary drying stage and assay evolved water, carbon species and residual H. Measure independent oxygen exchange on matched Li-depleted material. Validate recovery against mixtures of intact added water and standards with bound protons. Require an independently assignable proton environment by quantitative solid-state ²H/⁶Li NMR with relaxation, signal loss and paramagnetic visibility checks, or another validated site-sensitive probe. If the oxygen exchange bound or site assignment fails, report only the elemental and isotope balances. **A D or Li signal is insufficient to select an oxygen-redox mechanism.**
