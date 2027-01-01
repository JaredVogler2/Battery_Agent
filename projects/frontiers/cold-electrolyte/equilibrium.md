# Can dilution alone explain the cold results?

[Analysis](analysis.md) · [Calculation](equilibrium.py) · [All model values](results/equilibrium.csv) · [Temperature targets](results/activity_targets.csv) · [Experiment](experiment.md)

**Simple dilution is a necessary control.** A model for two solvents predicts that exchanging seven percentage points of EC for EMC at 0.90 mol/kg LiPF₆ moves the EC liquidus only from about **+8.0 to +6.3 °C**. It cannot predict the actual PC blend. Good conductivity at −20 °C could reflect a liquid that has yet to crystallize, partial solidification with a conductive remainder, a different transition, thermal history or a measurement issue.

## A requirement for the equilibrium explanation

Use [Self and Bergstrom, 2024](https://doi.org/10.1021/acs.jpclett.3c03169), [accepted manuscript](https://publications.polymtl.ca/57241/), equations 1–7 and tables 1–3. For pure solid EC in equilibrium with a solution, with constant fusion enthalpy 13,020 J/mol, pure melting point 311.25 K and negligible fusion heat capacity change, use

```text
a_required(T) = exp[(13020/R)(1/311.25 − 1/T)]     T in kelvin
```

For thermodynamic stability against pure EC crystallization at −20 °C, its liquid activity on this convention would have to be at most **0.3152**. Other possible solid phases are an additional constraint.

The paper models EC activity in **EC and EMC with LiPF₆ only**, up to 0.95 mol/kg. On a 1 kg solvent basis set `e = w/0.088062` and `u = (1−w)/0.104105` in mol, where `w` is the mass fraction of EC. Let `y = u/(e+u)` and `m` denote the numerical salt molality in mol/kg. The EC terms in the published model reduce to

```text
ln(a) = ln[e/(e+u+2m)]
      − 0.66992 y² + 4.2840 y³ − 2.5671 y⁴
      + 0.042895 m^1.5 − 0.38832 m² + 0.066300 m^2.5 − 0.017291 m³
      + 2.7936 m^1.5 y² − 7.8747 m^1.5 y³ + 1.7636 m² y²
```

| EC/EMC, wt% | Calculated EC activity | EC liquidus at 0.90 mol/kg |
|---|---:|---:|
| 70/30 | 0.5834 | +7.99 °C |
| 63/37 | 0.5642 | +6.31 °C |
| 50/50 | 0.4972 | +0.14 °C |
| 30/70 | 0.2673 | −26.57 °C |

Relative to this **63/37 control**, the PC blend at the same EC mass fraction would need EC activity about **44% lower** for equilibrium stability against pure EC at −20 °C. Even moving the control liquidus down by 5 °C as a stress case leaves a 38% requirement. The assumed shift is illustrative. These numbers quantify an experimental hurdle, without measuring PC activity or placing an upper bound on what PC can do.

At 0.90 mol/kg the model's EC crossing for −20 °C is about **33.38 wt% EC** on the EC/EMC line. This helps explain why the competing 30/70 solvent baseline deserves a real test. We exclude PC and LiFSI from all calculated liquidus values. Only four original mass recipes fall within the specified model domain and contain both EC and EMC. For Y055 the calculation gives +8.57 °C. The low and high groups are distinct at 0 °C and approach each other at 10 °C. That agreement motivates differential scanning calorimetry, but cannot identify a phase transition.

A qualified laboratory should test sealed samples in both temperature directions, with and without representative electrode contact, under short and prolonged holds. A stable measured liquidus, a delayed crystallization onset and a contact effect call for different design decisions.
