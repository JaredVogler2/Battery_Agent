# Three denominators and a check on the W dose

[Decision](README.md) · [Inputs](../wash_icp.csv) · [Solver](inventory.py) · [Independent linear program](check_linear.py)

Ying's Table S2 gives ratios per Mn = 0.540. We call its pristine, coated and washed materials F, C, P. Assigning two O per normalized unit and counting only listed elements gives molar masses **85.723711**, **89.457718**, **88.289995** g. The assignments are assumptions. Oxygen, proton uptake, residual salts, adsorbates and secondary phases require separate measurements. The figures below are nominal ceilings, never measured recoveries. Zero recovery remains feasible from the ratios alone.

## 1. Coated input → washed output

If every Mn survives, P/C is at most 88.290/89.458 = **0.98695** by mass under those assignments. At this ratio, the initial gain in [Fig. S16](../wash_bracket.csv) is ~77 Wh/kg of C. Combining the wider reading errors with hidden segments omitted gives **−8 to +162**. If only 85% survives, even the central difference becomes **−16**. The alternative that removal of dead Li₂WO₄ *alone* explains all of the measured gain faces the separate [stoichiometric limit](../wash.md).

For cumulative work let f be usable dry P per dry C. To win one needs the as-yet unreported coated work to fall below f times the washed work on the same program. The [gate](wash_gate.csv) includes this calculation with 161 cycles, f = 0.85–1. The 0.2C initial comparison and 0.5C long-term gate are distinct experiments.

## 2. Incoming pristine oxide → product

Normalize the pristine aliquot to one unit. Let the coated and washed batch contain b and a units. No incoming Li, Ni, Mn or Co during this process gives

```text
a P_i ≤ b C_i ≤ F_i       for i = Li, Mn, Co, Ni.
```

Mn forces a ≤ b ≤ 1. Coated Ni = 0.142, initial Ni = 0.132, so b ≤ 0.92958. This yields a ceiling on **mass** of 0.92958 × 88.290 / 85.724 = **0.95741**. Dropping the intermediate assay gives **0.97108** directly via 0.132/0.140. Insisting on b = 1 instead would require 0.587 g of new Ni per 85.724 g pristine, equivalent to 11.4 wt% of the entire 6% precursor dose if it were the only external source. [Stage checks](stage.csv)

These ratios could equally indicate sampling differences, analysis error, an inconsistent normalizer or material loss. A homogeneous loss of powder cannot change element ratios. The nominal ceiling permits selective host loss. It does not show that the required partitioning is chemically realizable. A common multiplicative calibration factor for Ni across stages cancels in the units ratio. Independent ±3.65% errors on its two ratios would admit b = 1 for Ni alone. Co also needs checking.

### Adverse boxes

[Route table](route.csv) permits independent relative errors on each nonzero non-Mn cation, optional half-last-digit allowances (0.0005 or 0.00005 for W), and 2 ± 0.05 oxygen. Central O and just half digits give **0.96525**. Independent ±1% alone gives **0.98014**, ±2% gives **1.00145**. W enters with the precursor. Using anhydrous (NH₄)₁₀H₂(W₂O₇)₆, available W is 0.06 × 12 / 3060.444 mol per gram F. The code checks that the upper coated W fits even the lower feed mass. Hydration, purity or a different reagent could tighten the bound.

For the sharp maximum in this box model one may set b = a. The ordered C and P coefficient intervals allow decreasing excess C inventory to just cover P or the lower C ratio. For each host cation choose the absolute final amount x in

```text
[a P_low, min(a P_high, F_high)].
```

This requires a ≤ min_i F_high/C_low. The least compatible feed is max(F_low, a C_low, x). For fixed a the objective is a ratio of positive affine functions in each region. Its maximum occurs at interval ends or the bend x = max(F_low, a C_low) clipped into that interval. Between ratios of F edges to C or P edges these candidate values are affine in a too. Enumerating the bends and the ceiling suffices. Choose high final W and O, low feed O. The witness columns give actual absolute amounts in this mathematical model. A separate LP scales every amount by feed mass and retains the intermediate variables.

## 3. Equal upstream budget for two processes

Kong co-fires Li₂WO₄ with an oxalate precursor, so no pristine intermediate can be weighed there. Set the reference to **85.2839 g nominal oxide per 0.8 mol host transition metals**, before credit for W. Each nominal recipe has LiOH with 5% excess. This is neither equal total reagent mass nor equal cost.

Let the starting metal budget be B and h be units of pristine Ying oxide produced. At exact ratios h ≤ min B_i/F_i. For a common nominal 0.54 Mn, 0.13 Co and 0.13 Ni, Co forces h ≤ 0.96296 before Ni limits the coated step. For Ying's specified commercial carbonate with Mn:Co:Ni = 4:1:1 the limit is 0.98765. In the error boxes choose h = min B_i/F_low, then raw_i = min(B_i,h F_high). Increasing h up to this limit can only increase the available absolute host amounts. Set a = min raw_i/C_low and final_i = min(raw_i,a P_high). Ordered ratio edges guarantee a compatible coated amount. This simultaneously maximizes every final component. The [outputs](equivalent.csv) include both constructions.

| Feed used for YW | Maximum output per reference | Maximum reconstructed kWh/kg | KW yield to tie, using capacity history | KW yield to tie, interpolating profile energies |
|---|---:|---:|---:|---:|
| Common nominal, exact ratios | 0.9267 | 81.12 | 1.0002 | 0.9985 |
| Stated carbonate, exact ratios | 0.9505 | 83.20 | 1.0258 | 1.0241 |
| Stated carbonate, ±1% ratios | 0.9721 | 85.09 | 1.0492 | 1.0474 |

The apparent common-feed tie is **arithmetic, well below measurement resolution**. The central interpolation choice alone flips it. The common nominal case is counterfactual. Changing the feed may change the voltage and yield. For a measured work ratio R = Y₁E₁/(Y₂E₂), independent adverse fractional errors u per factor give a lower bound R[(1−u)/(1+u)]². Hence u must be below (√R−1)/(√R+1) to certify a gain with those bounds.

### Is 5W a sufficient recipe?

Kong SI2 labels the addition 5% Li₂WO₄. We could not establish its denominator there. SI40 Table S1 describes layered occupancy Li₁.₂Mn₀.₅₁W₀.₀₃Ni₀.₁₃Co₀.₁₃O₂ after combining the sites. They also report surface Li₂WO₄. If 5 g Li₂WO₄ per 100 g nominal oxide were supplied, that gives only 0.01629 W per nominal unit. Even putting all W into that fitted phase supports **≤0.5431** such units and ≤54.31% of feed Ni in them. One such unit needs **9.21 g/100 g** before allowing for the shell. A 5 mol per 100 mol interpretation gives 15.34 g/100 g and passes this particular check.

This does not determine the actual recipe, occupancy precision or phase fractions. A refinement is not a whole-batch assay. Ask for weighed doses, retained W, total layered fraction and all other W-bearing phases. A hypothetical KW yield of 1.05 is an accounting stress in [cases.csv](cases.csv), without adopting the incompatible full layered conversion at 5 wt%. [Basis alternatives](kong_basis.csv)
