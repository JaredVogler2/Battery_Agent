# Separating wash kinetics from material loss

[Summary and proposed experiment](README.md) · [Code](protocol.py) · [Tracer challenge](tracers.md)

## What must close?

Use µmol of atoms per gram of dry C-LRMO as the common basis. At each sacrificial endpoint and for each element E in Li, W, Mn, Co, Ni and added tracers, require

```text
feed + fresh inputs
    = product excluding retained liquor + terminal liquor + collected filtrates
      + captured fines + filter/vessel residues + balance residual.
```

Quantify the residual interval and retain all routes whose possible missing amounts can change the verdict. Drying may deposit the terminal solutes on the product. A whole-cake digest that already includes them replaces the first **two** terms. Correct separately for blanks and any transfers between drying and analysis. Use gravity or centrifuge separations plus size-resolved filtration and digests, total unfiltered aliquots and microscopy to distinguish soluble material, colloids, coating fragments and escaped active particles. Define the operational filter cut before comparison. Particle-free liquor and digested fines answer different questions.

For every input use independently measured dry mass and absolute composition of matched aliquots. Use duplicate digestions, matrix-matched dilution series, phase-specific standards, additions before and after separation and storage-time recovery checks. A spike added after a filter cannot reveal loss on the filter. Assay carbonate and carbon independently with matched air/CO₂ blanks, measure alkalinity and residual LiOH and obtain Li, W and host-metal balance on the same split. Compare untreated, heat, bare-wash, pH, no-wash W and known salt controls. A late excess specific to W treatment must also exceed the paired control's upper residual at equal exposure, with its own blanks and the same feed basis.

## What the original composition permits

[Table S2 inputs](../wash_icp.csv) fix Mn to 0.540. **Assume** equal total Mn between represented powders and nominal two oxygen atoms per initial normalized unit. This makes 89.457718 g/mol. The [inventory](inventory.csv) becomes

| Element | Initial µmol/g | Product µmol/g | Apparent loss µmol/g |
|---|---:|---:|---:|
| Li | 13,369.44 | 13,134.70 | 234.75 |
| W | 191.15 | 139.73 | 51.42 |
| Mn | 6,036.37 | 6,036.37 | 0 by assumption |
| Co | 1,520.27 | 1,509.09 | 11.18 |
| Ni | 1,587.34 | 1,564.99 | 22.36 |

The apparent dissolved equivalent is **R = L − 2W = 131.91 µmol Li/g**. This is a design scale. The measurement compares solid ratios, without paired total masses, and the signs can change under [other normalizations](../wash.md). A pure Li₂WO₄ wash carrying out all released W and Li requires R = 0. If the only original Li source were that salt and W could return without its Li, at least 117.37 µmol of W must have participated, 61.4% of initial W. At least 65.95 µmol W/g, **47.2% of nominal final W**, would have to lose both Li and stay behind or return to the recovered powder, provided the apparent losses and closure are exact with no other W sink. Smaller Li release per W raises that minimum.

A possible ledger is 51.42 µmol/g intact salt removed and 65.95 µmol/g Li₂WO₄-equivalent converted to a retained WO₃-equivalent plus two aqueous LiOH. This balances elements with water. It makes no claim about the speciation or precipitation equilibrium at wash pH. The same liquid totals can result from retained W that never dissolved and Li released elsewhere. Measure W coordination and phase abundance before, during and after washing, and compare with a W-bearing liquor returned to a previously washed aliquot. X-ray absorption with standards, soluble isotope-tagged W exchange, diffraction and spatial maps can constrain those alternatives. An added W tracer can change saturation. An inaccessible W pool and a local dissolution/return loop need not exchange with a bulk tracer. Neither retained elemental W nor an isotope label by itself proves lattice substitution.

## Earlier tungsten and later lithium

For a pilot split k put A = early W, B = late W, C = early Li and D = late Li in **net additions to solution**. With all four positive,

```text
timing ratio J = A D / (B C)
timing difference = A/(A+B) − C/(C+D)
sign(J−1) = sign(A D − B C).
```

The sign is unchanged by replacing Li with Li minus any constant times W in the determinant. Common element-specific gain errors cancel from J. The direct concentration test of Li minus twice W still requires absolute calibration. Co-movement, even at a nonstoichiometric Li/W ratio, gives J = 1. Neither J > 1 nor a positive R establishes a second reaction. Variable composition of one dissolving phase, preferential escape of fines, W readsorption or a time-dependent matrix effect can also separate the signals.

With independent relative error ε on four positive integrated totals, the sharp lower ratio is J times [(1−ε)/(1+ε)]². The error to reach unity is |√J−1|/(√J+1). Applying this formula to bottle readings without correcting held liquor can give a wrong sign.

### Carryover

Use fresh water vⱼ, previous and current held volumes hⱼ₋₁ and hⱼ in mL/g and equilibrated soluble concentration cⱼ in mM. Let h₀ = 0. For the water-only sequence without evaporation or incoming solute,

```text
net addition zⱼ = vⱼ cⱼ + hⱼ₋₁(cⱼ − cⱼ₋₁)
collected mass fⱼ = (vⱼ + hⱼ₋₁ − hⱼ) cⱼ .
```

Include the terminal held mass hₙ cₙ in the balance. Check mixing with separated supernatant and cake liquor. Measure evaporation, sampling withdrawals, incoming ions and volume changes explicitly where relevant. A negative net increment is a possible reuptake signal. Never force positivity by clipping it.

Let dₖ be the true early share difference and gₖ its counterpart using collected mass in the numerators but **complete** totals in the denominators. Since cumulative collected mass equals cumulative addition less held mass and hₖ cₖ is the held fraction of the mixed pool,

```text
ρₖ = hₖ / (vₖ + hₖ₋₁)
gₖ = (1−ρₖ) dₖ + ρₖ gₖ₋₁ .
```

With unit v, half-unit hold and fractional releases W = (0.80, 0.01, 0.19) and Li = (0.20, 0.65, 0.15), d₂ = −0.04 while g₂ = +0.0733. Renormalizing just to the collected bottles has a different bias.

### Sharp bounds for the measurement box

[Calculation](protocol.py) models each measured concentration as true concentration times (1 + independent error) times (1 + element gain). In the main stress the former is bounded by 5%, the latter by 2%. Fresh volume is 5 ± 0.02 mL, held volume 0.25 ± 0.05 mL, common to both elements. An ideal left-censored measurement lies between zero and the stated floor before back-propagation. These are proposed sensitivities. They omit nonlinear speciation and uncontrolled sampling error.

For fixed volumes, the early sum uses positive coefficients through k. The late sum has coefficient −hₖ on cₖ, positive coefficients thereafter and zero before k. Hence minimizing J requires all early W concentrations low and later W high, with Li reversed. The shared boundary concentration helps both inequalities. For the maximum reverse all directions. The same monotonicity bounds the early W share. Decline to quote a ratio if any early or late net amount can reach zero or less.

After choosing these concentration endpoints, early totals depend on v₁…vₖ and h₁…hₖ₋₁. Late totals depend on vₖ₊₁…vₙ and hₖ…hₙ₋₁. These sets are disjoint. As each volume varies, the remaining expression is fractional linear with a strictly positive denominator, hence monotonic or constant. Its extrema occur at volume corners. The absolute excess is affine at fixed concentrations and gains. Enumerating gain endpoints handles negative net increments. The resulting [bounds](separation.csv) are sharp for this box. Extra correlations, exact gravimetric constraints or required nonnegative increments would change the feasible set.

## Stressing the proposed stopping test

[Simulated streams](streams.csv) use the nominal endpoint totals above with R assigned the **shape** of Hartmann's separately measured 5, 15 and 60 minute Li curves relative to one hour. These buffered single-bath measurements are neither a prediction for Ying nor measurements on refreshed solutions. W is hypothetical. The model names 70 and 90 refer to those two source temperatures. Front-loaded W uses 85%, 13%, 2% of released W, moderate uses 55%, 20%, 25%, slow uses 15%, 30%, 55%. Lockstep matches R timing. The distinct salt-only null removes the same W and no excess Li.

| Scenario and cut | Early share of net W, lower | J range | Late R lower, µmol/g |
|---|---:|---:|---:|
| 70 front, 5 min | 82.52% | 2.67–4.72 | 65.21 |
| 70 front, 15 min | 97.54% | 9.13–17.35 | 41.38 |
| 90 front, 15 min | 97.54% | 4.89–9.21 | 23.27 |
| 70 moderate, 15 min | below 75% | 1.05–1.61 | 38.05 |
| 90 moderate, 15 min | below 75% | 0.68–1.04 | 19.87 |

In 70 front the last solution gives about 50.80 mg W/L and 65.64 mg Li/L. At an effective censoring threshold of 100 mg/L after dilution correction, the late R lower limit becomes −9.87 and the ratio is unresolved. At 5% error the total R lower limit is still positive. [Censoring and recovery](detection.csv) stress total and late evidence separately. Hartmann reports 0.43 mg Co/L in one matrix, and [W prior examples](../tungsten/sequence.csv) report liquid W on the tens-to-hundreds ppm scale. These are useful orders of magnitude, without demonstrating an attainable Li or W quantitation limit for this sample.

### Conductivity counterexample

In a fixed linear two-solute model, normalize the conductance response of one mole of a LiOH-like solute to one, and call the response of one mole of Li₂WO₄ α. This is a model coefficient, without assigned physical units. Start from 70 front. Shift W release by δ = (−25, +10, +15) µmol/g across fractions and the second solute by −αδ. Both totals are preserved. At each stage αW + R is unchanged, including carryover by linearity. For **every α between 0.5 and 2** the adjusted release stays nonnegative and reverses the sign of both timing differences. The W share at 15 minutes changes from 98.0% to 68.83%. [Examples](conductivity.csv) include endpoints and midpoint. The argument also holds between collection times if each pair of releases has the same normalized temporal shape within that interval. No conductivity coefficient was fitted.

A nonideal multicomponent solution can have other dependencies. A conductivity-only rule need not reconstruct either element if it predicts the desired performance on held-out lots. Train such a rule on temperature-corrected conductivity versus time and compare against the two-element cut, fixed time and full wash. Quantify missed targets and assay cost. An independent, calibrated pH or alkalinity signal can already break some two-solute aliases.

## How small must the other losses be?

Under a restricted passive model, assume no W redeposition, a total host contribution at most two Li per removed Mn + Ni + Co atom, and bound all other Li sources by U. Require a positive lower margin for

```text
Li release − 2 W release − 2 host metal loss − U.
```

This cap allows congruent Li₂MnO₃ loss. Selective Li leaching or metal reprecipitation breaks it. For the 70 front late segment the nominal 5% stress permits at most 20.69 µmol host metals/g if U = 0, or just 5.69 µmol/g if U = 30 µmol Li/g. The direct [whole-hour calculation](alternatives.csv) gives R ≥ 107.98. With a separately certified host upper limit of 33.54 µmol/g, a 0.13 wt% Li₂CO₃ allowance leaves 5.72 µmol/g. At 0.21 wt% it fails by 15.93. Without host or assay losses, 0.487 wt% Li₂CO₃ alone could supply all nominal R. These carbonate cases use [other materials](evidence.md) as stress scales. An unconstrained LiOH or other Li-only residue makes a positive attribution impossible.

**Bulk recovery can look excellent yet be uninformative.** Independently bound every absolute feed and product inventory around the displayed centers by ±e. If a species has initial F and product P, its maximum loss is F − P + e(F + P). Under no unrecorded W or host input and no return of metal stripped of Li, this test allows any unmeasured metal loss to feed the passive explanation. Using only the dissolved Li lower bound 217.38 µmol/g, the apparent W and host losses and the 0.13 wt% carbonate allowance, the remaining margin crosses zero at **e = 0.0330%**. With zero carbonate allowance it crosses at 0.1277%. [Calculation](capture.csv) gives the exact threshold of this conservative test. It does not jointly fit all phase or flow constraints.

This is why direct assays of the small streams, fines and equipment residues matter. In the main stress only 5.72 µmol Li/g of margin survives the illustrative direct bounds. Unrecovered W above 2.86 µmol/g or additional unassigned host loss of the same molar magnitude could eliminate it. No inference of selective exchange is warranted unless those gaps, residual alkali and W return are bounded independently.

## Does an extra Li signal require W?

Even a positive late R is compatible with ordinary leaching of the same oxide. Run the same fraction schedule on a W-free, vehicle and heat-matched control. Compare on equal starting host inventories and convert back to the treated gram basis. For a deliberately conservative screen, subtract the entire upper limit for Li released by that sham, plus certified upper limits on *additional* host and contaminant contributions. Keep host contributions and sham releases separate when measuring them. Counting the same source twice only weakens exclusion.

[Paired examples](paired.csv) use the 15 minute split. With 5 µmol/g additional metal loss at two Li per metal and 10 µmol/g other additional Li, the maximum admissible sham release for a positive contrast falls to **21.38 µmol/g** in 70 front and **3.27** in 90 front at the main stress. A 15 µmol/g sham leaves +6.38 and −11.73, respectively. A 35 µmol/g one, chosen from the order of magnitude of Hartmann's *different* plain-water test, defeats both. These are counterfactual ceilings. Use the actual matched control and uncertainty before any claim.

A negative margin is inconclusive. A *smaller* corrected release for treated powder than for the sham could instead support the authors' alkaline-protection idea. To test that direction compare both lower and upper bounds in matched pH arms and separate changes in carbonate, W redeposition and proton occupancy. A difference attributable only to alkalinity weakens the case for W as the necessary ingredient even if the resulting process works.
