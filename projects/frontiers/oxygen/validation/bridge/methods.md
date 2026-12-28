# How much can a short list of added voltages buy?

[Results](README.md) · [Source limitations](sources.md) · [Finite-level calculation](bounds.py) · [Operating models](models.py)

## Same battery current at every comparison

Let V be the 16-cell terminal voltage, I battery current and j load current. A parallel-input isolated converter draws from the same pack and contributes a positive series voltage B. At a settled point with conversion efficiency η the direct path carries j and the converter draws Bj/(ηV). Then

```text
I = j + Bj/(ηV)
j = IηV/(ηV+B)
φ(V,B,η) = 1 − (V+B)j/(VI) = (1−η)B/(ηV+B).
```

A Wh of source energy loses φ Wh. A positive added voltage consumes some source current. For any 0 < η < 1, φ increases with B, decreases with V and decreases with η. Thus a universal ceiling on η gives a lower bound on losses. Equality is possible at constant η. We **assume** ceilings to test specifications, without treating a full-load data-sheet value as one. For a fixed ratio B=rV engaging at exactly 48 V, the endpoints require r ≥ 48/32−1 = 0.5 and r ≤ 70/48−1 ≈ 0.4583. Such a ratio cannot cover the whole tail, even before losses.

## Sharp optimization for k positive levels

The idealized path bypasses without loss above 48 V. Each distinct nonzero lift counts as a level irrespective of the number of physical modules needed to provide it. Lossless choice among the levels is allowed at every point. There are no guards, preloads, drops, switching delays, clock errors, power limits or extra costs in this bound. All V in the tail lie between 32 and 48 V. Any lift over 16 V is weakly dominated by 16 V and all remaining lifts keep V+B below 70 V.

For a given list of lifts, choose the **smallest** one covering each deficit d = 48−V. Sorted by d, this assigns contiguous intervals. Within an interval the best constant lift equals its largest deficit. Let measured source energy at ordered deficit i be wᵢ. For the discrete problem let F(k,j) be the lowest Wh loss to cover the first j observations with k nonempty intervals. Use F(0,0)=0, infinity for infeasible cases. The last interval proves the recurrence

```text
F(k,j) = min over h from k−1 to j−1 of
         F(k−1,h) + Σ(i=h+1..j) wᵢ φ(48−dᵢ,dⱼ,η).
```

Every minimizer gives an assignment, so this is sharp on the grid. Extra subdivisions never increase the minimum. To allow dropping the lowest voltages, minimize F(k,j) plus all wᵢ beyond j over j. Skipping a covered point can only lose energy since φ < 1. This relaxation even permits a virtual sink for the remaining charge. It need not be a physical stop policy through rebounds. With continuously variable lift, the minimum uses B=d pointwise.

[replay.py](replay.py) splits the original piecewise-linear V versus Ah curve at each 0.05 V boundary, exactly integrating V dQ per bin in [bins.csv](bins.csv). Assign **that same energy** first to each higher-voltage endpoint and then to each lower-voltage endpoint. The former reduces both the deficit and conversion loss and may even assign zero lift at the top, so gives a favorable relaxation. The latter overstates both, giving a realizable choice of levels in the idealized continuous-voltage model with loss no larger than the upper estimate. The same argument works with the discard option and bounds the smooth limit. Rounding a bin to eight decimals contributes at most 0.0000016 Wh per cycle. These intervals bound discretization alone. They give no statistical or physical uncertainty interval.

[levels.csv](levels.csv) reports the two loss bounds, delivered gains after a common 2% reserve, and the conservative step list. A 99% comparison is included. [break_even.csv](break_even.csv) inverts the one-level losses by bisection. A blank value means even lossless conversion cannot pay the given delivered-Wh expense. [transfer.csv](transfer.csv) freezes the cycle-5 two-level solution for all later curves and compares its conservative loss to each profile’s favorable re-optimized bound. This is a retrospective transfer check within one source, not independent validation.

## What a real adjustable part must do

For an unavoidable minimum output b while active, even free continuous adjustment can do no better than B=max(b,48−V). [margins.py](margins.py) integrates that favorable law from either 48 V or the inherited earlier 49.06 V threshold. After early entry the load floor is still just 48 V. No extra reserve against ripple or maximum trim is imposed beyond the 70 V ceiling. Solve the allowable b under additional delivered-energy costs of 0, 1 and 3 Wh. [floors.csv](floors.csv) is a numerical target calculation, with blanks if even zero floor fails. The fixed b examples are on the splitting grid. Inversion uses quadrature on the same grid and can place the final kink inside a segment.

## Scoring conversion maps

[replay.py](replay.py) integrates each discharge in source order, with constant first voltage back to zero capacity if required. Duplicate Ah contributes zero energy. Time in hours is dQ/I. Use three-point Gauss quadrature on each linear segment split at voltage gates, trim changes and line-map changes. The four profiles cross the primary gates once. Rebounds at a modeled engagement would require revisiting the latched logic. The [evidence audit](sources.md) explains the current and voltage brackets. First interpolate each chart linearly in output current and then in input voltage. Solve the power equation by bracketing j. The two plot modes are

```text
series, efficiency        VI = jV + Σ jBₘ/ηₘ(V,j) + P_idle
series, dissipation       VI = jV + Σ [jBₘ + Wₘ(V,j)] + P_idle
ordinary, efficiency      VI = 48j/η(V,j)
ordinary, dissipation     VI = 48j + W(V,j).
```

The RSD always uses its efficiency chart. Active modules carry the same j. Bₘ is loaded output including nominal droop at 25 °C. For a Vicor part this is trim + slope × (1−j/rated). The two ways to transfer a nominal chart to a different trim preserve either efficiency or dissipated watts at the same line and current. The gap is **model sensitivity**. Neither encloses actual losses by construction. Output-current extrema are sampled over the integration nodes.

- **One module.** Activate at 49.06 V with readiness from 49.46 V. DCM24 uses fixed 18 V full-load trim. DCM15 uses trim clipped to 9–16.5 V from a target of 49.06−V. The requested static trim rate inferred by linear interpolation is recorded in [routes.csv](routes.csv). Time between discrete measurements is far too coarse to establish transfer dynamics. DCM15 readiness spends the 7 W enabled no-load budget. The DCM24 equation permits a high light-load output. Spend a hypothetical 40 W input instead to represent loading above 10% after startup. Both no-load costs are recorded. No actual preloader was tested. The settled old path loses any readiness watts before the new path can provide service.
- **Two modules.** The [pair replay](pair.py) considers DCM5 or RSD 5 V first, DCM12 second. The 12 V module engages at 49.06−4.84 = 44.22 V and starts readiness 0.40 V earlier. The add-only path retains both to the end. Exchange removes the 5 V contribution at that point, keeps it ready and reinserts it at 49.06−11.64 = 37.42 V. The 4.84 V allowance is inherited from RSD. A 3% low DCM5 setpoint is 4.85 V or above on the loaded branch at 25 °C. The 12 V, 3% low allowance is 11.64 V. These are design gates, not worst-case transient guarantees. Charge 4 W, 6 W respectively for enabled DCM5, DCM12 and 6 W divided by the measured 1.2 A efficiency for the RSD preload. Neither a lower RSD no-load power nor a cold restart is ruled out. [choice.csv](choice.csv) prices readiness at the solved currents. Its indifference hold W is a first-order energy budget holding those currents fixed. Re-solving with another standby current may shift it.
- **Ordinary comparator.** Apply the [i9C chart](regulator.csv) over the whole profile, then in a separate favorable comparison only below 48 V, with costless perfectly timed bypass otherwise. The `buck_zone48set_Wh` entry uses the same regulated 48 V chart over inputs above 60 V. It does not estimate buck loss at a 60 V setpoint. The all-regulated chart avoids selector transfer. Its low output setpoint remains a qualification failure. The pass-through projection uses no implied operating claims outside the measured 48 V slice.

Let L be conversion, preload and readiness loss over the entire curve. Direct-only service loses every Wh below 48 V. A favorable peer loses (1−η_peer) times that tail. Keep the same [earlier overhead scenarios](../transition/controls.md) and add a conservative event debit conditional on uninterrupted duty.

```text
C = (0.50 + 0.002 I²) × total hours + 0.80 × active hours
D = 70 I (Σ startup seconds + 0.010 × transfer events) / 3600
delivered Wh = 0.98 (terminal Wh − L) − C − D
advantage over an ideal-bypass peer = 0.98 (peer loss − L) − C − D
```

C and D are differential costs of the series route. Use the prior 0.250 s startup for RSD and 0.040+0.0002+nominally budgeted maximum soft-start time for each Vicor. Charge each start once. The 10 ms/event allowance is longer than the preceding study’s 3 ms. Reconnection of an already ready unit has no extra startup. The time windows are hypothetical and can double count part of the settled debit. The 0.24 V path loss allowance is a **separate voltage stress**, with no duplicate energy charge. The peer and total battery both carry a common 2% useful-output reserve. [stress.csv](stress.csv) takes either plot transfer per device route, allows ±0.5% of tail input energy per compared map before reserve, and ±0.2 W of differential burden over all hours. Comparisons with exact 95/98% pay that map error once. The i9C comparison pays it twice. Larger shelf-to-system changes could swamp this screen.

## Why ordinary contacts do not resolve the current transfer

1. **Entry voltage.** At 25 °C, let T be DCM24 fixed full-load trim. A no-load step permitted by the accuracy and light-load bounds must satisfy 49.06+1.02(T+1.2631)+4.29 ≤ 70 to guarantee the upper limit. This requires T ≤ 15.0604 V. At 32 V, even the largest nominal boost from its loaded line above 10% current cannot meet 48 V at the −2% corner after 0.24 V drop unless T ≥ (16+0.24)/0.98−0.9×1.2631 = 15.4346 V. Hence no fixed trim guarantees both extremes in this rectangular uncertainty model. Concurrent extremes need not be attainable on the same sample. Preload, clamping, a constrained selector and different gating could change the result. DCM15 escapes this particular contradiction. Its separate low-end stress subtracts a whole 555 mV ripple excursion after the −2% allowance. A half excursion gives a different result.
2. **Bus-capacitor continuity.** For a locally steady source and output current j, a linear ramp into a 1 mF bus needs at least C_bus ΔV/j seconds if the external load can go to zero. A cubic 3x²−2x³ needs 1.5 times that since its peak slope is larger. Retaining half j for the load doubles those times. A break before connection with no buffer supports a constant-current load I for C_bus(49.06−0.24−48)/I seconds at the first gate. Neither estimate includes ringing, controller lag or current mismatch. These are conditional calculations without help from other stored energy.
3. **One fixed resistor.** In a stricter ideal circuit, the old path is reverse blocked and the series branch is precharged. There is no input buffer or series inductance relieving source current, and the only added series impedance is R. At connection the bus capacitor holds the old voltage. Even ignoring converter input current, R ≥ ΔV/I is necessary to limit the immediate rise in direct source current. Use the lowest 25 °C setpoint step before positive load-line increments. At the modeled settled current j, limiting drop to 0.24 V requires R ≤ 0.24/j. [contact.csv](contact.csv) compares both. This excludes only this simple contact model. Separate precharge and run paths, inductors, energy storage and active slew could solve the conflict, with extra parts and losses. It says nothing about device safety.
