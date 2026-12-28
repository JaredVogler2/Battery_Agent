# What the meters can identify

[Study](README.md) · [Evidence](hardware.md) · [Steady-state model](bench.py) · [Four-channel estimator](balance.py)

## Physical comparison

Use positive discharge current I, pack-terminal voltage V, output current J, inserted voltage B and equivalent module efficiency η. Ignore storage changes in settled operation. The load may vary its power with voltage. In the partial-power circuit, input current A to the isolated converters is additional to J. All active output stages carry J. The idealized power balance is

```text
I = J + A                V A = B J / η
J = I V / (V + B / η)   delivered power = (V + B − d) J
```

For unequal modules replace B/η with the sum of each voltage divided by its efficiency. The independent standalone test needs only each input current and output voltage at the same V and J. The assembled result could differ through electrical or thermal coupling.

The [earlier model](../converter/reference.csv) sets B = 48 − V when V < 48. At 85% conversion efficiency that model loses 2.87–5.41 Wh in the Song tails. The stepped system instead loses about 3.54–6.55 Wh under the nominal map, plus 0.37–0.42 Wh from operating above 48 V before the crossing. Higher module efficiency need not compensate for processing an unnecessarily large voltage.

Use four identical 5 V modules. The fixed control enables all four at the first threshold. The stepped case begins with the smallest n meeting

```text
I × 48.64 / (48.64 + 4.84 n) ≤ min(12, 60 / 5.16).
```

This uses η ≤ 1 and stacks the worst voltage assumptions conservatively. A separate check applies the line and ambient ratings. Four thresholds for the reported voltage, in V, are 48.56, 43.72, 38.88 and 34.04. Each additional step can supply at least 4.84 V. The initial 0.56 V allowance includes ±0.08 V error in the **trigger** signal, 0.24 V load-path drop d and 0.24 V further pack decline before the settled step is available. Use the highest requested count so far on the positive-charge-increment trajectory. The two-step start skips the one-step state. The thresholds summarize steady operating points. They do not command a device. If a transfer results in a gap, a load change outside the duty or a later arrival, the model fails.

For a trajectory with trigger and response uncertainty, bracket each count between two first-passage histories. The earliest possible transition uses threshold + 0.08 V and the latest permitted uses threshold − 0.32 V. Enumerate every intermediate count for the [ratings](results.csv), allowing rebounds. The sensor error affects the count only. True voltage and charge here remain the workbook values. Low-current pauses, dynamic ringing, sensor drift on the energy channel and cell dispersion need separate tests. The load must accept up to 70 V for the Song scenarios and 77 V for Zheng, including bypass. The reported bus extrema cover the active portion only.

## Steady efficiency and a compact screening statistic

Interpolate the [curves](curves.csv) linearly first in input voltage and then in module output current. A linear segment η = a + bJ with a > 0 gives strictly increasing J/η. All fitted segments meet this condition. Solve the unique current balance by bisection on 1.2–12 A. The report sensitivity replaces only the 48 V curve. Split the charge trace at thresholds and at 48 V. Preserve source order, use the initial voltage for any unreported initial charge increment and assign zero energy to duplicate charge values. Integrate the fitted model with three-point Gauss quadrature. The results have numerical integration and chart-reading errors. A blank result means input energy outside the load map. Numerical precision in the saved tables serves reproduction.

For a fixed count with total boost B and a specified output drop d, loss per source Ah is

```text
L(V) = V [(1−η) B + η d] / (η V + B).
```

It decreases with η and increases with d. It increases with B when (1−η)V > d, true over the assumed range. The worst tail loss therefore uses the earliest possible engagement, 5.16 V per step, η = 0.84 and d = 0.24 V. The opposite case uses the latest permitted engagement, 4.84 V, η = 0.91 and zero drop. These efficiency limits are **conditional**, chosen to surround all observed 50–100% chart knots. The fitted and rating computations place active Song modules above 55% rated current assuming the lower efficiency holds. Real modules operating at substantially worse efficiency could invalidate that premise.

For each count record charge Q, energy E and voltage extrema l,u. L is concave since V/(ηV+B) has nonpositive second derivative. For a positive Q, an exact arithmetic bracket on Wh lost is

```text
m = E/Q
Q [(u−m)L(l)+(m−l)L(u)]/(u−l) ≤ loss ≤ Q L(m).
```

When u = l both sides equal Q L(l). Endpoint mixtures attain the lower bound and constant voltage gives the upper bound if l,u are allowed limits. The stress floor uses the upper bound. The meter span reports the two bounds' separation for that same **fixed stress function**, at most 5.20 mWh for 11.7 A stepped and 25.54 mWh at 13.497 A. It excludes uncertainty in the function itself. This statistic does not determine a general current-dependent loss map.

[The counterexample](witness.py) has identical common ramps through 49, 34.34, 34.14, 33.94, 33.74 and 32 V. Add 40 plateau frames times weights (1,0,3,0) or (0,3,0,1) at the equally spaced internal points. Frames last ten seconds at 11.7 A. Weight difference (1,−3,3,−1) annihilates every polynomial of degree ≤2. Thus total charge, tail energy and the old voltage-weighted moment agree exactly. The 34.04 V transition separates the two middle points. A 23-field comparison using the compiled C adapter confirms identity even after integer rounding.

## Metering the performance difference directly

Let r = 1 for V ≥ 48 and r equal a specified reference efficiency below 48. If the converter inputs draw A and the net added voltage is B, the surplus power over the prescribed reference is

```text
D = U J − r V I = [B + (1−r)V] J − r V A
U = V + B            I = J + A
```

A four-channel terminal meter reads U, J, V and I. A branch meter reads B, J, V and A. **B and A must be separately sensed**, not obtained by subtracting the terminal measurements. Both use the same channel count. Include all relevant branch losses in the readings or add external costs separately without double counting. Energy storage entering or leaving either measurement boundary must be reconciled.

Assume each positive voltage reading x has absolute error at most gx + e, each current reading y at most gy + f, and all lower endpoints are positive. The test design targets g = 0.0015, e = 3 mV, f = 2 mA, including calibration residuals. For any fixed r between 0.5 and 1 and matched nominal readings, the interval widths obey

```text
W_terminal − W_branch ≥ 8 g r V J + 2(2r−1)e J + 2 r f V.
```

**Proof.** A product of independently bounded positive voltage and current has width 4gxy + 2ey + 2fx. Call this w(x,y). The exact terminal width is w(U,J) + r w(V,I). The branch width is at most w(B,J) + (1−r) w(V,J) + r w(V,A), since measuring V and J once can only tighten the separate-product bound. Subtract and substitute U = V + B and I = A + J. The advantage depends on the power carried directly and survives equal absolute offsets under the stated assumptions. Unequal isolation errors, common drift cancellation or a known exact source current can change the comparison.

When the V interval crosses 48 V, split it there and include both one-sided values. Each expression is affine separately in each channel within a segment. Extrema occur at corners. The implementation evaluates both pack-voltage endpoints per segment, with the other channels at the monotone extremes. The proof above applies per fixed r. The [numerical widths](balance.csv) also include the threshold ambiguity. We split the simulated trace at both edges of this ambiguity region before quadrature. The intervals are exact for the resulting discrete plateaux up to floating-point error. No interval certification of the continuous interpolant or of an actual device is claimed.

## Fair controls and observability

Let T be source Wh below 48 V and L all projected module losses including the early-engagement region. Using the earlier aggregate relative costs,

```text
C = (0.50 + 0.002 I²) hours + 0.80 active_hours + 0.05 events / 3600
net Wh vs peer = 0.98 [(1−peer) T − L] − C
break-even peer = 1 − (L + C/0.98)/T.
```

This favors an ideal instantaneous bypass in the reference. The 2% reserve applies to both throughputs. C is an illustrative excess cost on the stepped side. The 0.24 V static drop belongs to the separate stress calculation. Idle allowance divides net Wh versus 95% by unused module-hours, including bypass. Negative means the comparison already fails. Event count is the number of changes in settled state, including the first. No gross advantage over a physically tested conventional implementation has been established.

[Stock bench results](readback.csv) compare **two separate output measurements** centered on the model predictions, treating C as known. From the [B&K data sheets](hardware.md), use independent worst-case power errors ±(0.2% + 0.2% of 1500 W). For measured Wh E over h hours take lower and upper true values (E ∓ 3h)/(1 ± 0.002). The full-discharge calculation leaves all 16 signs open. Canceling identical bypass service outside the active window and assuming perfectly matched inputs resolves six. For the normalized case allow independently uncertain source readbacks in that window. At displayed constant current I and input energy X, use

```text
X± = (X/I ± 0.03h) (I ± 0.06) / [(1 ∓ 0.0002)(1 ∓ 0.001)].
```

Normalize each output interval by its own input interval and rescale to X. All 16 intervals include zero. Normalization cannot cure unmatched source trajectories. The active budget column gives the equal independent absolute error per output channel that would exhaust the nominal difference, assuming identical sources. These calculations omit further timing, temperature and dynamic errors. The branch study instead tests one device against an **assumed reference law**. Resolving the sign there does not resolve which of two actual devices wins.
