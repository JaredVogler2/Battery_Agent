# Transfer physics and what the scope actually shows

[Study](README.md) · [Calculation](transfer.py) · [Publication hashes](evidence.py)

## Equipment evidence

[MEAN WELL RSD-60L-5 report](https://www.meanwell.com/Upload/PDF/RSD-60/RSD-60L-5-RPT.PDF), pp. 2–4. The tested 48 V full-load startup shows 38 ms setup to a cursor near 4.50 V. It does not establish 4.84 V availability by then. The reported full-to-minimum load test at 120 Hz gives 128 mV peak to peak. The 1 kHz result is 138 mV but its plot caption says full to 50% while the table says full to minimum. Use 138 mV only as a numerical stress magnitude. Neither test bounds input lag or the output transient at other voltages.

The p. 4 cold-start screenshot contains two traces. The 9.88 A peak occurred with a **rising input voltage**. Read the first 6 ms of the 640 × 480 image at zero-based columns 270–285. Blue is 10 V/div, cyan is 2 A/div and the time base is 20 ms/div. Each division is 50 pixels. [The reader](evidence.py) estimates zero levels at columns 195–254, uses trace medians at each column and interpolates one occluded cyan column. Trapezoidal integrals produce the [initial ramp estimates](cold.csv). Taking the trace edges and shifting the baseline by two pixels gives sensitivity cases.

| Quantity during this 6 ms window | Central | Edge cases |
|---|---:|---:|
| Input charge | 39.98 mC | 35.31–45.10 mC |
| Module terminal energy | 1.07 J | 0.86–1.30 J |
| Energy if a 48 V rail supplied the same charge | 1.92 J | 1.69–2.16 J |
| Extra support to preserve half of an 11.7 A direct load¹ | 0.56 J | 0.50–0.73 J |
| Extra support for two simultaneous starts at 13.497 A even with load off¹ | 0.76 J | 0.66–1.05 J |

¹ Conditional on replaying the measured current waveform from the stated rail. Integrate 48 times positive excess current over the available input budget. Coincident starts assume identical waveforms. These are diagnostic counterfactuals. Changing the source impedance or slope can change the current itself.

The 9.16 A median-column peak and even the 9.76 A edge case miss the scope's 9.88 A maximum. The ranges are **not** instrument uncertainty intervals. The report's full-load startup also differs from the proposed preloaded startup. The 6 ms estimate includes energy retained in capacitors and excludes the rest of startup. Treating it as a dissipated loss would be an error. The full event needs before-and-after stored energy, synchronized input and delivered power, and auxiliary draw.

## A transfer with the old supply still available

[Equivalent model](transfer.svg) · [Seven transitions](transfer.csv)

A pack emulator at V supplies fixed current I. All isolated modules take their input from that same source. The old tap is V plus k existing series contributions b. The new tap adds Δ = m b from m incoming stages. The old leg is modeled as reverse-blocking. A controlled series element on the new leg can temporarily sustain the difference between tap and load voltages. The incoming stages have a separate preload across their isolated outputs. No real controller, protective device or stable feedback loop is assumed available.

For fraction s of path current J through the incoming leg, the output current of each incoming stage is H = sJ + 1.2(1−s) A. The old stages carry J. Set the load voltage equal to the old tap less path drop d until sharing is complete. Then let u be the additional voltage delivered to the load. At each instant the model solves

```text
V I = V J + k b J / η(V,J) + Δ H / η(V,H)
U = V + k b − d + u
load current = J − C du/dt
pass dissipation = (Δ−u) s J
```

The [nominal map](../bench/curves.csv) gives settled efficiencies. The load-current program is hypothetical and may reduce useful power sharply. Both module input powers increase with their output current on the fitted segments. During sharing, J decreases and H increases. This follows by differentiating the balance with H = 1.2 + s(J−1.2) and positive slopes of both power laws. Consequently the maximum current in each module occurs at an endpoint. No energy returned through the load or negative useful current is allowed.

The three modeled periods are 0.75 ms sharing at fixed voltage, 0.25 ms with the new leg carrying all current at old voltage, and 2 ms increasing voltage with s = 1. Both interpolations use f(x) = 3x²−2x³ over a unit interval. **The middle period assumes isolation is verified before the voltage rises.** Waiting by itself cannot verify this.

The maximum capacitor current is 1.5 C Δ / t_rise. For nonnegative useful load the exact test for this cubic waveform is C ≤ J_final t_rise / (1.5 Δ). The first two-stage entry gives 1.466 mF nominally. The tightest stress vertex gives 1.324 mF. With a requirement to sustain a positive minimum load, replace J_final by its headroom over that minimum. There is no solution at constant full output power without another source of energy or a source-current change if all available power was already in use.

The [electrical ledger](transfer.csv) integrates output, preload, drop, module and pass losses with 1,200 midpoints per period. The capacitor gain is exactly C(U_final²−U_initial²)/2. At nominal conditions pass dissipation per transfer is 0.058–0.181 J, exceeding the prior 0.05 J allowance. The first two-stage event temporarily stores 0.541 J on the bus and peaks at 110 W in the pass element. Recovery of the capacitor energy remains unverified.

## Failed assumptions and margins

- The previous [trigger levels](../bench/methods.md) get 0.50 V extra headroom, giving 49.06, 44.22, 39.38 and 34.54 V. The high-current sensitivity skips the second threshold and starts with two stages. We test 16 simultaneous combinations at each event using input offsets −0.32 or +0.08 V for lag and sensor error, step magnitude 4.702 or 5.298 V including the 138 mV stress, efficiency 77% or 91% and path drop zero or 0.24 V. All steps take the same corner in each run. These are scenarios, **not** all possible mixed errors or switching excursions. The smallest initial loaded voltage is 48.086 V. Removing the new 0.50 V allowance would give 47.586 V.
- For an old branch erroneously still conductive during the rise, suppose a stiff voltage difference drives a lossless stray inductance L from zero current. Integrating the cubic gives reverse current Δ t³ (1−t/(2 t_rise))/(L t_rise²). At 100 nH, the first 0.10 A occurs after 20.03 µs for 5 V and 15.90 µs for 10 V. The chosen 0.10 A is a diagnostic tolerance. The actual current limit and stray parameters need measurement. The [LTC4359](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4359.pdf) electrical table gives a 0.5 µs maximum turn-off delay for a 0.1 V to −1 V step with zero gate capacitance. That result cannot certify release at tiny reverse bias with a real gate.
- [TI CSD19536KTT](https://www.ti.com/lit/ds/symlink/csd19536ktt.pdf), Fig. 4-10, has a [10 ms single-pulse envelope](soa.csv) around 46.5 A at 12 V, using the plot's maximum 0.4 °C/W junction-to-case rating. The nominal 3 ms transfer with the modeled 10 V maximum lift falls inside that graph. The graph cannot establish safety under repetition, short-circuit faults, poor cooling or a higher initial junction temperature. No gate-drive or commutation design follows.
- For a first-order lag in total converter input current A relative to demand A* = I−J, assume the nominal path-current and bus waveforms persist, supported by internal storage. Then τ dA/dt = A*−A. At fixed path demand the resulting **source-current deficit** is A*−A. With linearly interpolated command on 400 equal sharing subintervals h, errors follow e_next = e exp(−h/τ) + ΔA* (τ/h)(1−exp(−h/τ)). Each subinterval is monotone in error toward its local constant-slope equilibrium. Bisection gives the maximum τ meeting the diagnostic tolerance. Settling the remaining error draws on storage by V τ (A*_final−A*_initial), up to 10.8 mJ at 100 µs. Without adequate internal storage the assumed bus waveform itself may fail. **No measured input bandwidth was available.** The slow-share sensitivity uses 7.75 ms sharing and otherwise identical durations. Its 10 ms total pulse leaves no time margin on a 10 ms SOA comparison.

Continuous interpolation only bounds behavior on the modeled path. [Observed sample checks](sampled.csv) use the first reported points strictly below the readiness and engagement thresholds. Flag either less than 0.25 s per starting unit or more than 0.24 V lateness. The two currents reuse the same four traces, so six flags represent three threshold locations. The stress floor in that file uses the sampled voltage, k old steps of 4.702 V and 0.24 V path drop. It is not a measurement of an actual bus dropout.
