# Measurement contract and numerical audit

[Meter and results](README.md) · [Core implementation](monitor.c) · [Automated checks](test_instrument.py)

## What is integrated

The model assumes piecewise constant current during discharge and voltage linear in elapsed time over each interval. With constant current, the voltage is also linear in discharged charge. On a zero-charge pause energy is zero and time costs still accrue. The bus minimum U is 3 V. The load accepts higher input voltages directly. All energy below U is served through the modeled converter.

Let dE = V dQ, total energy E = ∫dE, tail T = ∫[V < U] dE and moment M = ∫[V < U] (1 − V/U)dE. The brackets denote an indicator. For ordered endpoint voltages a ≤ b of a crossing interval, the charge and time fraction below U is (U − a)/(b − a). The meter uses both directions. A sample at exactly U is on the high side. A horizontal segment at U contributes nothing to T. The low side of a clipped segment with endpoints a and b contributes its charge times these mean voltages to T and M respectively.

```text
(a + b) / 2
[a(U − a) + b(U − b) + (a + b)(2U − a − b)] / (6U)
```

The second expression is the exact integral mean of a quadratic. E uses the full interval endpoints without the split.

### Series versus full boost

For V < U, let z = 1 − V/U. The series stage takes input current from the battery and supplies the extra (U − V) in series with the direct path. With efficiency η, terminal power balance requires

```text
V Icell = V Iload + (U − V) Iload / η .
```

Therefore the fraction of terminal power lost to conversion at η = 0.85 is `g(z) = 3z / (17 + 3z)`. With Z = max(0, 1 − Vmin/U), concavity gives the chord and Jensen bounds

```text
3M / (17 + 3Z)  ≤  L = ∫tail g(z) dE  ≤  3MT / (17T + 3M).
```

The right endpoint uses energy weights and is set to zero for an empty tail. This expression is increasing in M and T. The series delivery interval comes from 0.98(E − L) with the loss endpoints reversed. Full boost with 95% efficiency and the same reserve delivers 0.98(E − 0.05T). Bounds apply to the stated constant efficiencies. If 85% is only a lower efficiency limit, only the lower series output bound survives.

### Voltage uncertainty with an unknown sign at every sample

Near U the indicator defining T jumps. An error analysis based only on percentage changes in T can miss entire intervals. Assume charge and clock are correct and every voltage endpoint can shift by up to ε = 0.005 V. Keep the linear interpolation assumption on the actual and recorded traces. Each complete interval whose **larger** endpoint is below U − ε is certainly in the tail. An interval whose **smaller** endpoint is at most U + ε is possibly in the tail. Accumulate the full measured energy of each such group as S and P. For total discharged charge Q,

```text
max(0, S − εQ) ≤ Ttrue ≤ P + εQ .
```

The integrand of M per unit charge, V max(0, 1 − V/U), is continuous and 1-Lipschitz over the admitted voltages. Its derivative below U is 1 − 2V/U and above U it vanishes. Hence |Mtrue − M| ≤ εQ for any sequence of these changes. Even the lowest accepted perturbed voltage is at least 1.975 V, giving Z ≤ 0.35. Combining this with the preceding loss bound gives

```text
60 max(0, M − εQ) / 361 ≤ Ltrue ≤ 3(M + εQ) / 17 .
```

Subtracting the converter outputs cancels the same uncertain E. Combine the adverse endpoints in **0.98(0.05Ttrue − Ltrue)** to get the two signed `adv95` fields. This is per cell before differential overhead. The nominal absolute delivery fields include numerical rounding and the moment interval. Only the signed comparison fields also include the ±5 mV uncertainty. No independence or Gaussian errors are assumed. Undetected timing shifts, missing curvature, clock or charge scale errors and variation in actual efficiencies fall outside the bound.

### Extra cost per pack

[replay.py](replay.py) compares sixteen identical cells with the same current in series and a fixed 48 V minimum at the load. Multiply the per-cell difference by 16. Subtract the following incremental losses, each expressed in load-equivalent Wh.

```text
C = Pbase h + Pactive htail + R ∫ I² dt_hours + Eswitch Ncross / 3600
```

Base power is extra draw throughout discharge. Active power is the additional draw below the bus threshold. Each guard interval contributes its full duration to the corresponding lower or upper bound on active hours. For the conservative upper cost, count every interval touching the [U − ε, U + ε] band as a possible crossing. The lower switching cost is zero. Actual hysteresis, repeated unsampled transitions or externally imposed minimum on-times require characterization. Electrical resistance is the extra equivalent resistance referred to pack current. The I² term assumes constant interval currents. Ripple can make actual heating higher.

The main scenario uses 0.50 W, 0.80 W, 0.002 Ω and 0.05 J respectively. They are assumptions for testing the sensitivity of a proposed interface. The sufficient base power ceiling `idle_W_limit95` uses the lower guarded advantage less the upper non-base costs, divided by hours. The `off_only95` test makes the base draw zero on bypass, keeping 1.30 W total during boost. The `base20mW95` test instead assumes 0.02 W throughout plus 0.80 W active. The `nominal98` fields use 2% conventional tail loss with the original overhead and unperturbed voltages. The approximate conventional efficiency at parity, using the upper nominal series loss and central time estimates, is `1 − (Lhigh + C/(16 × 0.98))/T`. This comparison never assumes a power stage has been built.

## Units and range proof

- Input charge is integer µA·s. Each product of mA and ms yields µA·s. Multiplying by µV gives pJ. Divide pJ by 3,600,000,000 for µWh. Output field suffixes specify the units. The `i2_mA2ms` accumulator holds mA² ms, divided by 3.6 × 10¹² for A² h.
- With current ≤100,000 mA and Δt ≤60,000 ms, ΔQ ≤6 × 10⁹ µA·s. The code bounds a positive current input before multiplication and a charge increment before accumulation. Q ≤3.6 × 10¹¹ µA·s and V ≤5 × 10⁶ µV imply E ≤1.8 × 10¹⁸ pJ. The accumulator fits unsigned 64 bits with margin. Final energies ≤500,000,000 µWh fit unsigned 32 bits. The comparison fits signed 32 bits.
- The largest trapezoid numerator is ≤6 × 10¹⁶. The moment denominator is 18,000,000. Splitting its integer quotient before multiplying the remainder by ΔQ keeps the intermediate below 1.08 × 10¹⁷. A direct ΔQ² could overflow. Divide ΔQ by Δt first and multiply quotient and remainder separately. Total accumulated current squared is at most 3.6 × 10¹⁶ mA² ms before rounding. The largest final Jensen numerator is below 8 × 10¹⁷ even bounding M and T by the total energy.
- Round each interval product to nearest integer. Allow one pJ per record and an extra 1,500,000 pJ per crossing for T and M because the split charge is rounded to the nearest µA·s and its energy weight never exceeds 3,000,000 µV. This also covers the final half-unit rounding of the moment. Complete-interval guard sums require only the per-record allowance. For nominal timing use one µs per split and one mA² ms per record as conservative allowances. Round bounds outwards through the final conversion to µWh. These are arithmetic allowances only.
- The host adapter accepts at most 95 characters per record before the LF and rejects non-integers, overflow and trailing fields. The streaming API requires initialized caller-provided storage and one discharge per initialization. It cannot authenticate records, detect an unreported polarity convention or identify a physical sensor lag if metadata claim the channels were synchronized.

## Tests and evidence

The tests compile with strict C99 warnings promoted to errors. The suite checks the same discharge in two unit systems, a sticky-error C harness, malformed and truncated input, polarity and synchronization faults, endpoint failures, the maximum 100 Ah case, and a hidden energy interval. It compares 55 seeded synthetic traces with exact rational integrals and checks the guarded bounds against positive, negative and independently perturbed endpoint voltages. The independent floating comparison integrates the full nonlinear converter input using the [earlier Python implementation](../extension/voltage_profile.py).

The raw replay verifies all ten measured profiles and the stored perturbation results. A separate GCC undefined-behavior sanitizer build was also run against those data without diagnostics. The optional [benchmark](bench.c) processes synthetic linear ramps and worst-frequency crossing patterns in memory. The core requires C99 with fixed-width 32- and 64-bit integer types. Runtime library calls for wide integer division may be needed on smaller processors.
