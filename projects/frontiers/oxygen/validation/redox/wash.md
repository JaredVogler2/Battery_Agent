# Does washing merely remove dead weight?

[Overview](README.md) · [Calculations](wash.py) · [Measurements](wash_bracket.csv) · [Interaction](wash_effect.csv) · [Source checks](wash_check.csv)

**31 December 2026** · [Mass-balance article and supplement](../../../../../manuscripts/tungsten-balance/) · [Broader dry mixture bounds](../../../../../manuscripts/tungsten-balance/bounds.csv) · [Source audit](../../../../../manuscripts/tungsten-balance/source-audit.md) · [Matched-lot calculator](../../../../../manuscripts/tungsten-balance/trial.md)

## What Ying et al. established

[Ying et al., *Science Advances*](https://doi.org/10.1126/sciadv.aei9538) synthesized Li₁.₂Mn₀.₅₄Co₀.₁₃Ni₀.₁₃O₂, applied an ammonium tungstate precursor, annealed and washed. Fig. 1 and the methods describe 6 wt% precursor relative to starting oxide, pH 9–10, reheating in air at 300 °C for 2 h and 700 °C for 10 h, then a one-hour water dispersion and drying at 150 °C for 4 h under vacuum. **C-LRMO** omits the final wash. **Washed-LRMO** starts with plain oxide, without coating or that second sintering. The 6 wt% precursor is neither the W content nor the coating mass fraction. Fig. S15 already compares alternative amounts. Their discussion of Figs. S16–17 explicitly states the opposite wash effects and suggests excessive coating resistance, alkaline protection against exchange and a Li-deficient spinel surface.

The present estimates compare the four paths. These are retrospective readouts at 0.2C, 40 mA/g, 25 °C, 50 MPa, 7.64 mg/cm², 2.2–4.6 V vs Li on Li–In cells with oxide, Li₃InCl₆ (LIC) and carbon nanotubes in a 60:37:3 mass ratio. The cell also uses an argyrodite layer. Their separate 60 °C Si pouch cannot validate these wash comparisons.

## Why the sign is credible

Define wash responses ΔW = W-LRMO@Spinel − C-LRMO in S16 and ΔB = Washed-LRMO − LRMO in S17. The descriptive interaction is ΔW − ΔB. The two plots' plain oxide profiles agree at roughly 150 mAh/g, 557 Wh/kg. The electrodes, lot pairing and error structure do not establish a randomized factorial contrast. The W series also changes pH, thermal and drying history. Attributing this interaction exclusively to W would require additional controls.

A falling first discharge with capacity Q(v) above v has energy

```text
E = v_min Q(v_min) + integral from v_min to v_max of Q(v) dv.
```

At a reading (vᵢ,qᵢ), let the true point lie within (±d,±uᵢ). For every v below vᵢ−d, Q(v) ≥ qᵢ−uᵢ. Above vᵢ+d, Q(v) ≤ qᵢ+uᵢ. Take the largest lower and smallest upper values from all readings, including zero and the endpoint upper bound. Integrate these staircases exactly. A piecewise linear middle trace gives the displayed estimate. No assumed local slope or shape enters either envelope. Sum interval endpoints with adverse signs. Constraints are **assumed reading limits**, with no statistical interpretation.

[Digitization](wash_anchors.csv) uses the nominal positions and pixel scaling in [sources.md](sources.md). For the overlapping S16 C-LRMO segment, the narrow analysis places its center under the plain curve with 2 extra horizontal pixels. Omitting those points altogether is preferable for the headline. At ±3 px horizontally and ±1.5 px vertically the interaction exceeds 183.7 Wh/kg even after omission. At ±5 and ±2.5 it exceeds 139.8. The near-zero lower edge of the treated-only response could reverse with slightly wider errors. The independent [main plot readout](ying_profiles.csv) gives about 548→673 Wh/kg to 2.5 V and 455→542 above 3.5 V. The full mean potentials to 2.2 V are 3.714 and 3.709 V, indistinguishable at plot resolution.

## The stoichiometric test

Table S2 normalizes all analyses to Mn = 0.540. For unwashed coated powder and final powder, the [inputs](wash_icp.csv) give Li = 1.196 and 1.175, W = 0.0171 and 0.0125. Let r be final/initial total Mn atoms of the represented batch. If only Li₂WO₄ carries away Li and W, the following residual must vanish in the absence of other sources.

```text
R = (Li_C − 2 W_C) − r (Li_final − 2 W_final)
  = 1.1618 − 1.1500 r.
```

At r = 1 the wash loses 0.021 Li and 0.0046 W per initial normalized unit, R = **0.0118**. Mn loss alone increases R. Closure requires r = 1.01026, a gain of Mn. A Li-rich residue, Li⁺/H⁺ exchange, W redeposition, unmatched batches or normalization bias could all matter. The authors' proposal allows other chemistry. This calculation targets a narrower *sole salt* mechanism.

- [Rounding and calibration](wash_assay.csv). Independent half-last-digit rounding gives R ≥ 0.0106 at r = 1. Adding an adverse fractional error ε on each printed Li and W ratio lowers that limit by 2.4302 ε. A ±0.5% bound permits zero. With ±0.25%, the residual still exceeds 0.0045. These are stress levels, with no supplied analytical uncertainty or covariance.
- [Normalization checks](wash_chemistry.csv). Conserving Co, Ni or their sum with Mn gives apparent r of 1.0074, 1.0143 and 1.0037. Ni normalization even flips the inferred sign. These inconsistent exact-conservation scenarios diagnose analytical, batch or material-flow uncertainty. The nominal contradiction alone cannot establish extra lithium dissolution.
- [Prospective solution targets](wash_solution.csv). At r = 1 with two O per starting normalized unit, a mass basis of 89.46 g/mol implies removal of 9.45 mg W and 1.63 mg Li per g unwashed powder. Li₂WO₄ would account for 0.714 mg Li. Directly measure the filtrate **and** fines, vessel residues and powder. Test R in absolute moles, with blanks, spike recoveries, duplicate digestions and a shared internal standard. Preserve a separate pre-wash aliquot of each lot. Require the propagated uncertainty to resolve the 0.915 mg/g excess. A Li/W ratio consistent with 2 after closure eliminates the need for extra Li loss in this test.

## Can passive dilution explain the gain?

Let Y be dry recovered g per dry unwashed g. Equal returned mAh per initial g requires Y = q_before/q_after. S16 centers give Y = 0.874. The most favorable wide endpoints give Y = 0.929. Compare this with lost salt mass of 0.0046 × 261.716 = 1.204 g per mole of normalized unwashed units. Even the mass of **only the measured cations** is 57.46 g. At r = 1, passive salt can remove at most 2.10% on this basis. At two O the fraction is 1.35%. The [null test](wash_null.csv) therefore fails with fixed powder normalization and the reported compositions. Distinct possibilities include activation of remaining material, altered transport, compositional change and errors in measured active mass.

A deliberately generous sensitivity gives every lost Li one new discharge site, even counting Li in removed salt. At two O and adverse wide endpoints, 3.99 mAh/g still remains unexplained by that allowance plus salt dilution. The extreme cation-only denominator makes this extended test inconclusive. This allowance is a diagnostic, with no claim of charge compensation or accessible sites.

[Hydration and loss stress](wash_stress.csv) treats extra inert mass as present only before washing and removed completely. With two O, the adverse wide case requires another 5.81 wt% of initial total mass beyond the nominal salt. Even ten H₂O per lost W leaves a capacity gain of 8.61 mAh per g input. At 5 wt% removable contamination the margin falls to 1.43, and 10 wt% reverses it. The ten-water case is an illustrative hydration burden. No hydrate was identified. With dry salt only, opposing ±2.99% capacity-scale errors can erase the adverse margin. Independently, using the analyzed cations and two O before and after, Mn retention below 94.15% can also erase it. This latter sensitivity allows loss of active material and uses the measured final composition, unlike the salt-only mass model.

**Technology gate.** Weigh to constant mass, assay retained moisture, measure Y, and require Y × E_after > E_before beyond lot and reading uncertainty. The current central energy readings require Y ≈ 0.874, whereas the wide energy intervals nearly touch even at Y = 1. Test the matched thermal, pH and water controls before selecting tungsten. A concentration dependence of R without a gain in mass-corrected energy would weaken the case for optimizing extra Li removal.

## Is the measured composition a two-Li-vacancy substitution?

This separate calculation starts at **pristine**, not C-LRMO. Fig. 1 and the ICP discussion consider W entering transition-metal (TM) sites. The electronic model replaces one Mn with one W. XANES constrains average Mn valence. The authors do not establish that every W atom substitutes Mn or that each compensating vacancy corresponds to Li leaving the recovered powder. The following is a deliberately restricted physical model, useful when interpreting the [defect study](tungsten/plan.md).

**Renormalization matters.** Let K = 0.540, w = final normalized W. If all W replaces Mn at fixed total site count, no independent Mn loss and no retained second phase, the final normalized formula represents S = 1 + w/K pristine units. Initially there were K S Mn atoms, leaving K after w replacements. For W(VI) replacing Mn(IV) with just two Li vacancies per W and removed Li absent from the assay,

```text
Li_pred = 1.204 S − 2 w
Ni_pred = 0.132 S
Co_pred = 0.135 S.
```

For washed powder w = 0.0125. The [predictions](substitution.csv) are Li 1.20687, Ni 0.13506 and Co 0.13813. Observed values are 1.175, 0.140 and 0.135. Ignoring Mn normalization would suggest (1.204−1.175)/0.0125 = 2.32 Li missing per W. The same apparent loss on a fixed-site basis is **4.55**. This number is evidence against the exact model, **not a measured vacancy count**. The analogous coated, unwashed values are 0.47 and 2.70. Relative Ni/Co rises by 6.06% washed and 6.78% unwashed. Pure Mn replacement cannot do that.

**Mixed replacement.** Suppose m,n,c are the amounts of Mn(IV), Ni(II), Co(III) replaced, with m+n+c=w. Then S = 1 + m/K, net removals are 2m+4n+3c Li, n Ni and c Co in final normalized units. A lithium-only fit allows a range. For x = m/w, (Li₀−Li₁)/w + x Li₀/K must lie between 3−x and 4−2x. With washed values this permits **21.1–39.7%** on Mn. The coated sample alone permits 78.4–83.5%. The assumed integer valences are illustrative. No corresponding fit of all measured metals exists at the printed centers. Even if Ni never leaves, the **maximum** possible normalized Ni is Ni₀(1+w/K), attained for all W replacing Mn. This falls short for both samples. This upper test does not rely on charge compensation or oxygen stoichiometry.

[Error thresholds](substitution_error.csv) allow a shared bound ε on independently signed errors of all reported nonzero Mn-normalized Li, Ni, Co and final W ratios. Optionally add half a printed digit on each. Mn is fixed by the reporting convention. Compare each product to pristine separately, allowing the pristine errors to differ across comparisons.

| Minimum ε for joint Li, Ni, Co, W fit | Centers | Plus rounding allowance |
|---|---:|---:|
| Coated, unwashed | 2.061% | 1.696% |
| Washed | 1.778% | 1.409% |

The thresholds are identical under all-Mn and mixed replacement because the Ni ceiling binds. For each trial ε, [code](substitution.py) intersects the W interval and nonnegative replacement amounts with the two linear inequalities per tracer imposing overlap between its measured final interval and S times its pristine interval minus the predicted removal. Every feasible bounded polytope has a vertex. Enumerate active row sets, check all inequalities and bisect ε. An [independent test](test_redox.py) brackets the threshold from the Ni inequality alone and verifies Li and Co can be satisfied at that point with m = w.

These are tolerances on **reported ratios**, not instrument precision. A single bulk digestion does not measure site occupancy. Separate phases, Li retained in salts, secondary manganese removal, preferential particle loss, sample variation or matrix effects would break the fixed-site ledger. Obtain absolute quantities on the same lot, uncertainties and covariance, phase-resolved W site populations and soluble inventories before choosing a defect concentration.
