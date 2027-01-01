# Joint limits on the blank and the solid-loaded run

[Overview](README.md) · [Model](inventory.py) · [Checks](test_inventory.py) · [Complete sensitivity table](design.csv)

**Start with a simple 25/45 mL example.** The [25/52.5 mL design](ROBUST.md) adds assay uncertainty, control fills and a larger allowance for incomplete solid charging. The [25/55 mL lab recommendation](REVERSAL.md) also reserves room for conversion in the stack.

![Blank and pellet-loaded inventory limits for the illustrative 25/45 mL model](counter.svg)

## Count oxidized equivalents

For a one-electron mediator, the full liquid inventory in mAh is `F c V / 3600` for concentration `c` in mol/L and volume `V` in mL, with `F = 96485.33212 C/mol`. Let `A` and `C` denote these inventories on the working and counter sides, with `C > A`. In both liquids allow oxidation fraction from `l` to `u`. Write `x,y` for their respective starting fractions.

```text
a = (u − l)A                    working liquid window
b = (u − l)C                    counter liquid window
z = A(x − l) + C(y − l)        liquid oxidized charge above both floors
```

Each transferred electron oxidizes one side and reduces the other. Assume fixed inventories, equal Faradaic charge on both sides and no other redox reservoirs. Baseline cycling may redistribute charge, but the value of `z` at booster addition must equal its initial value. Use the same liquid inventory for the blank and loaded comparison.

If two stores have windows `L,R` and fixed total `S` above their floors, the left store can occupy only `[max(0,S−R), min(L,S)]`. Its swing is at most the width of that interval.

```text
W(L,R,S) = min(L,R,S,L+R−S)             for 0 ≤ S ≤ L+R
```

Let `P` be the initial oxidized charge in the solid above its recurring lower limit. Let `h` be the excess of this initial charge over the recurring upper limit. A positive `h` represents a state that the fresh solid can bring into the tank but the cell cannot restore. A negative value represents headroom for further oxidation. Use `P ≥ 0` and `P−h ≥ 0`.

```text
Blank ceiling       W(a,b,z)
Loaded ceiling      W(a+P−h,b,z+P) = min(a+P−h, b, z+P, a+b−z−h)
```

If `z+h > a+b`, no recurring state can hold all the oxidized charge. The ceilings assume independently adjustable stores. Potential matching, hysteresis, gradients, incomplete wetting and reaction rates can shorten the swing.

## A unique shared setting and its limit

With `h = 0` and `P ≥ b−a`, getting the full blank window `a` requires `z ≥ a`. Getting the full loaded window `b` requires `z ≤ a`. At equality all four terms in each minimum are large enough. Thus the **only shared total inventory** that permits both maxima in this model is

```text
z = a             y* = l + (A/C)(u − x)
```

For the 25/45 mL example with 0.100 M mediator and the 5–95% window, `x = 0.50` and `y* = 0.30`. The 50% counter instead gives `z = (a+b)/2` and caps the loaded swing at `(a+b)/2`. With matched solid and sufficient capacity, the required counter volumes for a target `T > a` are at least `T/q` at the shared setting and `2T/q − 25` at 50%, where `q = (u−l)Fc/3600` in mAh/mL. Recalculate `y*` at each volume. The minimum-volume calculation assumes `P ≥ T−a`.

At P = 80 mAh and h = 0, holding the working fill at 50%, the example yields the following values in mAh.

| Counter oxidation | Blank ceiling | Loaded ceiling | Difference of ceilings |
|---|---:|---:|---:|
| 50% | 60.3 | 84.4 | 24.1 |
| 30% | 60.3 | 108.5 | 48.2 |
| 20% | 48.2 | 108.5 | 60.3 |

The 20% setting inflates the last column by 25% relative to the 30% setting only because the blank worsens. A difference of ceilings need not bound a difference of observed capacities. With the working fill free, many initial allocations give the same z.

For **any** shared starting inventory, the actual swings satisfy

```text
Qblank + Qloaded ≤ z + (a+b−z−h) = a+b−h
```

This sum rule also holds if `h` uses the actual solid oxidation at the charged endpoint of the loaded discharge. A 100 mAh discharge requires at least **39.70 mAh** of solid swing even with all 60.30 mAh from the working liquid. With the full blank, the 100 mAh target further requires `h ≤ 108.546−100 = 8.546 mAh`. For the pilot criterion of at least 95% of the blank, the corresponding nominal limit is 11.56 mAh. A system with a small 20 mAh solid window reaches at most 80.30 mAh at the matched setting. If instead `h = −20 mAh` and `P = 80 mAh`, even the 50% counter permits 104.42 mAh. The initial solid state can change which comparison is informative.

## Tolerance check

As a proposed assay specification, vary each full liquid inventory by ±1%, each starting fraction by ±0.01 and `h` from −10 to +5 mAh. Keep the 5–95% limits and require `P ≥ 60 mAh`. Across that box the 30% ceiling is at least **100.60 mAh** and the 50% ceiling is at most **97.17 mAh**. The lower figure for the 30% ceiling guarantees only that inventory by itself does not exclude 100 mAh.

For the 30% case the terms in the minimum are separately affine in every uncertain input and nondecreasing in `P`. Test each at all 32 corners with `P = 60`. For the 50% case the unfilled capacity term alone is bounded above by `0.46 × 1.01 × (A+C) + 10`. If measurement error, crossover or chemical loss makes these allowances untenable, recompute the bounds from the observed ranges.

## Optional 45 mL comparison under narrower tolerances

1. **Assay first.** In a qualified electrochemistry laboratory inventory all circulating mediator, including lines, wetted pores and cell. Independently assay total mediator and oxidation fraction in both loops. Determine the initial charge and the repeatable upper and lower limits of matched Prussian blue pellets by calibrated coulometry on sacrificial replicates. Check that an independently measured endpoint in the mediated geometry agrees. Record all conditioning charge outside the discharge comparison.
2. **Vary both levers.** Compare 30% and 50% counter fills with as-received and endpoint-conditioned pellets from each of at least three independent lots. Include liquid-only tests at both fills, a deliberately underfilled 20% arm to test the baseline artifact, and a 95 mL counter reference. Randomize order within lots and use fresh, independently assayed fills. Match working-side composition, active mass, geometry, flow, current, temperature and voltage cutoffs. Impose the liquid limits independently by monitoring both sides. Report all cycles and compare the second blank with the fourth loaded discharge for consistency with Figure S1.
3. **Track ions and potential.** At fixed 1 M KCl, changing 50% to 30% at 0.100 M total potassium salt adds `(0.50−0.30) × 0.100 = 0.020 mol/L` analytical potassium, or 0.900 mmol in 45 mL. The ideal counter potential shifts by `(RT/F) ln(0.30/0.70) = −21.8 mV` at 298.15 K. Measure both half-cell potentials, crossover, pH, liquid volume and potassium. Include a potassium-matched control by compensating supporting salt and check its conductivity separately. This control changes chloride and ionic strength.
4. **Decide on absolute capacities.** Require qualification of the inventory ranges first. A useful pilot outcome is a conditioned 30% run attaining 100 mAh while retaining at least 95% of its own assayed blank ceiling, with the paired 50% arm limited by counter oxidation. Verify that the counter approaches its bound and that solid swing agrees with charge passed minus working-liquid swing. If the 30% condition misses the target with spare counter capacity, pursue kinetics or potential alignment. A 50% result above its uncertainty-adjusted ceiling challenges the inventory assumptions. Repeat across lots before generalizing. An apparent boost caused solely by loss of blank capacity fails the test.

The altered fill also changes the driving force for crossover. Monitoring one liquid concentration alone cannot establish the closed redox balance. This fixture is a test of charge access in controlled cycling. A practical battery would still require distinct positive and negative couples, a voltage and efficiency assessment, and accounting for conditioning, pumps and long-term drift.
