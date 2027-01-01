# Choosing a test that can distinguish the two fills

[Main result](README.md) · [Inventory proof](METHOD.md) · [Flow correction for the lab](REVERSAL.md) · [Test plan](PILOT.md) · [Code](fixture.py) · [Stress cases](fixture.csv) · [Equivalent fills](controls.csv)

## What the proposed experiment must distinguish

A useful test leaves enough charge to complete a **100 mAh** cycle with Prussian blue, preserves the full allowed liquid-only swing, and places the ordinary 50%/50% comparison below 100 mAh. “Enough” means that counting oxidized equivalents does not exclude the target. Transport, reaction rates and equilibrium may still prevent it. Keep the working loop at **25 mL** of 0.100 mol/L potassium ferri/ferrocyanide. Vary the nominal complete counter-loop volume `V`, in mL. Use the 5–95% range in both liquids. All charge numbers below are in mAh.

These are proposed **assay and design limits**. They were not established by the cited experiments.

| Quantity | Range used for this calculation |
|---|---|
| Each complete liquid inventory, including lines, stack and pores | ±1% relative to nominal |
| Initial oxidation fractions about their nominal values | ±0.01 absolute each |
| Oxidized solid charge above its repeatable lower endpoint on addition, P | At least 60 |
| Incoming solid charge above the repeatable upper endpoint, h | From 0 to 15.5 |
| Change in total liquid oxidized equivalents between the blank and addition, d | ±2 |
| Additional net liquid charge drift after assay and before blank, g | ±ρ, test at ρ = 1 |

Take all combinations in the box, with no probability law. The two shifts apply to the conserved total at different times. They do not license a change in active mass, leakage or parasitic current during either measured swing. Those conditions invalidate the model. The 15.5 upper limit is a stress scenario related to the [source's ambiguous solid mass basis](SOURCES.md). The alternative 22.1 case fails.

## General interval for a counter setting

Use [the two-store proof](METHOD.md). Let `a,b` be the allowed liquid swings, `A,C` their pre-guard capacities, `l,u` the guard endpoints, `x,y` the initial working and counter fractions and `z=A(x−l)+C(y−l)+g`. At solid addition the total available above the floors becomes `z+d+P`. The loaded working-side span is `a+P−h`. To allow a blank swing of at least B₀ and a loaded swing of at least T at every `|d| ≤ d₀`, require

```text
B₀ ≤ min(a,b)                  T ≤ min(a + P_min − h_max, b)
max(B₀, T − P_min + d₀, d₀) ≤ z ≤ a+b − max(B₀, T + h_max + d₀, d₀)
```

The last term on each side guards the liquid before adding solid. For ρ = 0, [robust.py](robust.py) intersects the resulting intervals in nominal y across the uncertainty corners. The formulas are affine in each uncertain quantity separately, so the corners suffice. A larger counter volume at an admissible starting fraction supplies both more filled and more unfilled capacity. Bisection gives the volume floor. [Sensitivity table](tolerances.csv) varies h, offset and required blank fraction. Empty fill intervals mean no common setting at that volume. At h_max of 20 or 22.1, the working span alone can fail at the low inventory and minimum P, regardless of counter volume.

With the **working fraction fixed at 50%**, full blank and ρ = 0, the robust volume floors are **51.155 mL** with adjustable counter fill and **75.645 mL** with the counter fixed at 50%, a 32.4% reduction in the modeled counter-volume requirement. Both calculations include the ±2 mAh allowance. Varying the working fraction changes this comparison. It is a floor for a specific target, without any measured saving or system-level energy benefit.

## Design with a fixed 50% working fill

Let `k = F × 0.1/3600` mAh/mL, `A₀ = 25k`, `C₋ = 0.99 kV`, `C₊ = 1.01 kV`, `B = 0.46 × 1.01 A₀` and `D = 117.5 − 0.44 × 0.99 A₀`. For a nominal counter fill y consider three margins.

```text
M1 = C₋(y − 0.06) − B               full blank, filled charge
M2 = C₋(0.94 − y) − D               loaded target, unfilled charge
M3 = 98 − B − 0.46 C₊               exclude the 50%/50% comparator
```

The first comes from `z ≥ a`. The second comes from `a+b−z−d−h ≥ 100`. The third uses `a+b−z−d−h` as an upper bound on the comparator's swing with h at its smallest value, 0. These requirements use the adverse corner for each expression. If `ρ ≤ min(M1,M2)` and **ρ < M3** they hold. At equality with M3 the comparator may reach 100. Other constraints must also be checked.

For any y, `min(M1,M2) ≤ (0.88 C₋ − B − D)/2`. The right side increases with V while M3 decreases. The largest possible common margin lies at their intersection, with M1 = M2. [Calculation](fixture.py) gives **52.469533 mL, 29.462963% and 1.535184 mAh**. At this point all remaining inequalities hold by evaluating the original intervals at every corner. With minimum P, the corner favoring the comparator attains its upper bound. Larger volumes relax the comparator restriction in the wrong direction. This is the supremum of the strictly discriminating radius. Equality fails the strict test.

At **52.5 mL and 29.5%** the three margins are 1.606, 1.536 and 1.497. At ρ = 1 the loaded ceiling stays at least **100.536**, while the conventional ceiling stays at most **99.503**. Starting the two loops at different ratios introduces an ideal initial potential difference of about 22.4 mV. There is an alternative that avoids that initial gradient.

## Same composition on both sides

Let the common nominal ferricyanide fraction be f. The first two margins become

```text
M1 = C₋(f − 0.06) − 1.01 A₀(0.96 − f)
M2 = (0.99 A₀ + C₋)(0.94 − f) − 117.5
```

M3 stays unchanged because the comparison is still 50% in both loops. M1 rises and M2 falls with f. For fixed V their intersection maximizes the smaller. Each increases with V in the relevant interior, so the intersection with M3 again gives the largest common margin. The [solver](controls.py) gives **52.508 mL, 36.1425% and 1.4873 mAh**. The [independent LP](lp_check.py) checks the computed crossing at its working fraction.

For the rounded proposal, **36.1% in both loops and 52.5 mL counter volume**, the margins are 1.393, 1.562 and 1.497. The tested extra allowance of 1 mAh leaves a full blank ceiling and loaded ceilings of at least **100.562** versus at most **99.503**. Solving at ρ = 1 and f = 0.361 gives a narrow nominal interval of about **52.134 to below 52.899 mL**, including the modeled inventory errors. The bounds are calculated before rounding. The lower end is set by M2, and the upper by M3. Independent interval checks give the same decision on both sides of the boundaries.

### What would break the comparison?

- **Negative h.** With h as low as −0.5, the conventional limit reaches 100.003 at ρ = 1. The planned separation fails. Verify the incoming and repeatable solid states independently.
- **Larger h or a smaller active window.** At 50%/29.5% with ρ = 0, h_max = 22.1 gives a minimum ceiling of 94.94. P_min = 50 with h_max = 15.5 gives 94.20. [Stress cases](fixture.csv) reports the comparator's upper bound separately from its largest corner value at P_min. A corner maximum need not equal a global maximum for general settings.
- **Charge moved inside the loop.** If a pellet gains q electrons from the working liquid, `P → P−q`, `h → h−q` and `z+d → z+d+q`. The total and the recurring window are unchanged. Preconditioning can change this accounting only if equivalents enter or leave the inventory being compared. Record their source and energy cost.
- **Insufficient measurement resolution.** At ρ = 1 the conventional arm is only about 0.50 mAh below 100. Current integration, losses, mass uncertainty or state uncertainty beyond the specified limits could erase that separation. Stop or redesign before inferring a mechanism.
