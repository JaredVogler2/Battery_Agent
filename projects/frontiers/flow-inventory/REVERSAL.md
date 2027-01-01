# Can this run still deliver 100 mAh?

[Design](README.md) · [Base model](ROBUST.md) · [Lab plan](PILOT.md) · [Flow cases](flow.csv) · [Reversal limits](reversal.csv) · [Code](reversal.py)

**A measurement at current reversal can exclude a target discharge.** For the proposed 25/55 mL test with both loops initially 36.1% oxidized, the working loop must be at least **23.94 percentage points more oxidized** than the counter loop immediately before discharge. If even the upper assay bound on that difference is 20 points, at most **98.17 mAh** can be delivered under the assumptions below. This is a calculation. A larger difference alone cannot establish capacity.

**A stronger check is available if both assay intervals are recorded.** The [joint calculation and interactive worksheet](ASSAY.md) give a case where the two readings together can exclude 100 mAh even though the gradient alone cannot.

## First account for the flow through the stack

[Ergun et al., sections 4.2 and 4.4](https://doi.org/10.1021/acsomega.5c08835) give an operating point of 5 cm², 10 mA/cm² and 20 mL/min in each circuit. Consider the 0.100 M series. A single steady pass at current I (A), total mediator concentration c (mol/L) and flow q (L/s) changes oxidation fraction by `s = |I|/(Fcq)`. This assumes all current converts one-electron mediator, no solid inside the stack and negligible transient storage there. A charging pass changes inlet fractions to `x_in+s_A, y_in−s_C`. Discharge reverses both signs.

At 50 mA and 20 mL/min the nominal shift is **1.555 percentage points**. Require each assayed concentration ≥0.099 M, actual flow ≥20 mL/min and |I| ≤50 mA throughout. The shift is then at most **1.571 points**. Bounds on total inventory alone cannot establish the concentration limit.

For operation in either direction impose **6.6–93.4%** on both inlet fractions to leave room before the 5–95% outlet limits. Impose the same tighter range independently on the inventory-weighted mean in each loop, in **every arm**, including blanks. This extra restriction on the means is a protocol choice. Measure the actual inlet, outlet and mean separately. At startup, with appreciable hold-up, nonuniform channels, a current taper or delayed mixing, the steady-pass equation can fail. Direct checks must prevail.

Keep the rest of the [assay box](ROBUST.md) including ±1% on each liquid inventory, ±0.01 on each initial fraction, |g| ≤ 1 mAh before the blank and |d| ≤ 2 mAh between tests. Re-establish **P ≥ 60 and 0 ≤ h ≤ 15.5 mAh** under the actual limits, current and flow. These conditions are unverified.

| Mean oxidation limits | Counter mL | Minimum fraction of full blank ceiling | Lowest loaded ceiling at 36.1%, mAh | Upper bound at 50%, mAh |
|---|---:|---:|---:|---:|
| 5–95% | 52.5 | 1 | 100.562 | 99.503 |
| 6.6–93.4% | 52.5 | 0.987 | 97.272 | 96.146 |
| 6.6–93.4% | **55.0** | **1** | **101.007** | **99.151** |

The blank's nominal full swing changes from 60.30 to **58.16 mAh**. Under the tighter guard, at least **41.84 mAh** of solid contribution is needed to reach 100 at nominal inventory. If the solid excess h can reach 18 mAh, the last row's minimum loaded ceiling falls to 98.51. Even an unlimited counter volume leaves the worst working span at only 99.58 mAh. Narrower guard limits may themselves increase h.

### Why 55 mL

Use [the interval inequalities](ROBUST.md#general-interval-for-a-counter-setting) with common fill f = 0.361. In the following expressions use mAh. A₊, A₋, C₊ and C₋ are the ±1% inventory endpoints. Write e = 0.01, ρ = 1, D = 3 for the combined drift bound and l,u for the mean limits. The lower volume constraints and the strict upper comparator constraint are

```text
C₋(f−l−e) ≥ A₊(u−f+e) + ρ                    blank
C₋(u−f−e) ≥ A₊(f+e−l) + ρ                    blank
(A₋+C₋)(f−l−e) ≥ 100−60+D                    loaded
(A₋+C₋)(u−f−e) ≥ 100+15.5+D                  loaded
C₋(u−l) ≥ 100                                counter span
(A₊+C₊)(u−0.50+e) + D < 100                  reference
```

The volume-independent working-span condition also holds for each selected window, and the blank and pre-addition inventories fit. Solving gives **54.3261 ≤ V < 55.7065 mL** to the displayed precision with the tighter guard, versus **52.1340 ≤ V < 52.8993 mL** with the original guard. Use unrounded values from `interval` to evaluate any boundary. These intervals refer to the nominal size with inventory uncertainty already included. The reference upper bound relies on enforcing the **same** guard on the reference.

## An early stop from two assays

Write x,y for the initial fractions on the working and counter sides, xH,yH for their inventory-weighted means immediately before the loaded discharge, and yL for the counter mean after it. Write hH for the **actual** loss of solid oxidation between introduction and that high endpoint. Then hH ≥ h. With unchanged active inventories, conserved oxidized equivalents and no side current,

```text
A xH + C yH = A x + C y + g + d + hH
Q = C(yL−yH) ≤ C(u−yH)
```

A target T therefore requires both

```text
yH ≤ u − T/C
xH ≥ x + [T + g + d + h − C(u−y)] / A.
```

In both proposed designs the bracket stays positive. Thus the most permissive case uses A₊ and C₊, x=y=0.351, g+d=−3 mAh and h=0. With T=100 mAh the limits are

| Counter mL | xH at least | yH at most | xH−yH at least | Ideal potential difference at least |
|---|---:|---:|---:|---:|
| 52.5, original guard | 52.645% | 24.634% | 28.010 points | 31.45 mV |
| 55, tighter guard | 50.175% | 26.233% | 23.942 points | 26.74 mV |

Values are rounded for display. [Exact computational limits and endpoint examples](reversal.csv) include a construction attaining each gradient with P=80, hH=h, yL=u and the solid at its lower endpoint at discharge end. Thus the joint necessary bound is sharp for freely adjustable stores. Chemical equilibration could prevent such states. The ideal Nernst values assume representative fractions, 298.15 K, equal activity corrections and no junction offset. Measured terminal voltage under load cannot substitute for composition assays. Moving charge between liquid and solid can continue during a rest.

For an assay **upper** limit G on xH−yH, substitute `xH ≤ yH+G` into conservation. Then

```text
Q ≤ C [u−f+e + (A G + D)/(A+C)]
Q ≤ C(u−l).
```

For G ≥ 0 the first expression increases with C. At fixed C the derivative in A has the sign of `GC−D`, so check both endpoints for A. Account for the assay error in G before applying the bound. For example, 18 points measured with ±1 point per assay gives G=0.20. The largest admissible Q is **96.328** or **98.166 mAh** respectively. If the gradient upper limit is negative, using zero in its place gives a conservative check.

```sh
python3 -B reversal.py --gradient-upper 0.20
python3 -B lp_check.py
```

The independent linear programs use actual endpoint charge balances with P=80, three inventory levels per side and continuous initial, final and drift variables. They attain the analytic bounds for the example and reproduce both threshold gradients. The proof above covers the intervening inventories. No measured discharge, protection logic or guaranteed capacity follows from this screening calculation.
