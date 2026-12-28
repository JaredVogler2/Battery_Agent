# A discharge meter for choosing a battery interface

F19 · Working offline C99 measurement prototype · [Physical motivation](../extension/) · [Equations and error bounds](bounds.md)

A lithium-rich pouch can deliver much of its energy below a device's minimum input voltage. The question here is whether a converter handling only the missing voltage saves enough energy to pay for its electronics. **The answer can reverse at low current even when a larger fraction of the battery's energy arrives below 3 V.**

The meter streams a single discharge through a fixed-size integer state. It computes terminal energy, energy below 3 V, one voltage-weighted sum, conversion bounds and a separate comparison allowing ±5 mV error. It reads a file or receives records through a C function. It has no device interface, actuation or charging logic.

## What changed the design decision

We replayed ten public full-cell discharge curves. Six reach 2 V and four stop at 3 V. For the six deeper traces, we compared two routes serving a variable-power load requiring at least 3 V per cell.

- A conventional booster with bypass converts the entire low-voltage portion at 95% efficiency.
- A series stage at 85% efficiency supplies the missing voltage. Both routes have the same 2% energy reserve. We then stress the series route with **additional** operating costs that depend on time, current and threshold crossings.

The following are modeled **series output minus conventional output**, in Wh per discharge for sixteen identical cells in series. Positive favors the series route. The intervals include ±5 mV per-cell voltage error. The extra cost assumptions are a 0.50 W base load throughout discharge, an additional 0.80 W during boost, 2 mΩ in the pack current path and 0.05 J per threshold transition. These are engineering scenarios. No converter performance was measured.

| Published curve | Approx. time | Series advantage before extra costs, lower bound | With extra costs and voltage error | Maximum base load to guarantee a gain¹ |
|---|---:|---:|---:|---:|
| Song 40 Ah, cycle 5 | 3.79 h | 6.63 Wh | +3.35 to +5.74 Wh | 1.382 W |
| Song 40 Ah, cycle 50 | 3.82 h | 10.41 Wh | +6.94 to +9.55 Wh | 2.316 W |
| Song 40 Ah, cycle 150 | 3.77 h | 13.07 Wh | +9.54 to +12.04 Wh | 3.032 W |
| Song 40 Ah, cycle 400 | 3.55 h | 14.24 Wh | +10.83 to +13.22 Wh | 3.552 W |
| Zheng 14 Ah, Si–C, first discharge | 20.24 h | 7.07 Wh | −9.03 to −7.97 Wh | 54 mW |
| Zheng 14 Ah, graphite, first discharge | 20.53 h | 7.09 Wh | −9.21 to −8.15 Wh | 52 mW |

¹ Strictly below the unrounded value in [overhead.csv](overhead.csv), given the other assumed costs. The base load is the extra draw of the series design relative to the reference. This conservative break-even value is a sufficient limit. The two studies differ in chemistry, loading, current, temperature and cycling history. Their contrast cannot isolate the effect of current.

**Turning off the series electronics only on bypass fails the slow tests.** Even granting zero base draw while bypassed and retaining 0.50 W while active, the best modeled slow-cell margin is −1.50 Wh. Reducing the base draw to 20 mW throughout, while retaining the 0.80 W active penalty, leaves at least +0.65 Wh in both slow tests. This makes the active supply budget a measurable design requirement. With a 98% conventional booster and the original costs, the series route loses on all six nominal curves, even at the favorable end of the integration bounds. A conventional booster is the sensible first benchmark.

The Song results use a 48 V minimum output with bypass up to approximately 69 V. The higher-voltage Zheng curves require a wider input range. The model preserves the measured source current and allows load power to fall. It does not establish performance at constant load power, in a mismatched pack or at any other current.

## Run a real input through the meter

From this directory, using a C99 compiler and Python 3.10 or later for the tests, run

```bash
cc -std=c99 -Os -Wall -Wextra -Werror monitor.c stream.c -o /tmp/f19-meter
/tmp/f19-meter q 2 5 < demo_charge.csv
/tmp/f19-meter i 2 5 < demo_current.csv
python3 -B test_instrument.py -v
python3 -B replay.py
```

The two five-record inputs represent the same synthetic discharge. Both give **0.328533 Wh** and three threshold transitions. The series output interval is 0.319426–0.319525 Wh, the conventional interval 0.314988–0.314991 Wh. This deliberately sparse example cannot certify a positive difference after ±5 mV uncertainty. The meter reports the uncertainty even when it defeats the comparison.

The three command arguments are mode (`q` or `i`), declared discharge endpoint (2 or 3 V) and expected record count. Input is ASCII decimal integers with commas and a final LF on every line. There is no header, whitespace, unit guessing or interpolation across rejected frames. The two time fields make a reported synchronization error observable.

| Column | Meaning |
|---|---|
| 1 | Charge or current timestamp, elapsed milliseconds |
| 2 | Voltage timestamp, elapsed milliseconds, must equal column 1 |
| 3 | Positive loaded cell voltage in microvolts |
| 4, mode `q` | Signed cumulative discharged charge in microampere-seconds, increasing from zero. 1 Ah = 3,600,000,000 µA·s |
| 4, mode `i` | Signed **mean current over the preceding interval**, in mA, positive on discharge. The first value is zero |

A record starts at time zero, voltage ≥3.05 V and zero charge or current. Subsequent elapsed times strictly increase by at most 60 s. Zero increments are allowed for quantized pauses. Any charging interval, charge reversal, reported timestamp mismatch, gap violation, malformed input, truncated row or record count mismatch rejects the entire run. The declared count should come from independent acquisition metadata. The meter also checks 2–1,000,000 records, ≤24 h, nonzero total discharge ≤100 Ah, interval current ≤100 A, voltage from the declared endpoint minus 20 mV to 5 V, and final voltage within 20 mV of the declared endpoint. These are analysis limits for replay. They convey no safe operating range for any battery.

The [host adapter](stream.c) emits one CSV result only after a successful finish. On rejection it returns nonzero and writes the reason to standard error. The [C API](monitor.h) uses caller-owned, non-null storage. Call `f19_init` once, `f19_push` in order, then `f19_finish` exactly once. Check every status. Errors persist until reinitialization and a failed finish clears its report. Consult [bounds.md](bounds.md) for units, accumulator limits and assumptions.

## Public replay and failure tests

The [source audit](../extension/sources.md) gives author credit, license notices, original workbook locations, hashes and exact column mapping. The cache is read only by this prototype. For a new replay use the earlier downloader outside the repository and have openpyxl installed. No original workbook or sampled trace is redistributed here.

```bash
export F19X_SOURCE="$(mktemp -d)"
python3 -B ../extension/source.py "$F19X_SOURCE" --fetch
python3 -B replay.py --source "$F19X_SOURCE"
python3 -B test_instrument.py -v
```

[Song et al.](https://doi.org/10.1038/s41467-026-76366-x) supply eight absolute Ah traces in supplementary Fig. 33, 40 Ah graphite pouches cycled with the same upper limit and two lower limits. [Zheng et al.](https://doi.org/10.1038/s41467-026-72531-4) supply the other two in Fig. 4f,g. We exclude mass-normalized curves to avoid assuming electrode masses. The operating voltages and partial-power architectures are prior work, including [Liu et al.](https://doi.org/10.1038/s41598-026-35857-z). There is no novelty or patentability determination here.

**Clock provenance matters.** Source workbooks provide Q and V. The Ah replay uses the measured charge increments. Elapsed times are reconstructed as Q divided by the reported discharge currents, 11.7 A and 0.7 A respectively, rounded to milliseconds. Repeated Q values receive a minimum one-millisecond step. Where the first charge sample exceeds zero we prepend the same voltage at Q = 0. The current-mode test reconstructs each interval's average current from these records and rounds to mA. All time, current, controller and resistance results depend on that reconstruction. The monitor was tested with synthesized timing faults and has no access to the authors' acquisition clocks.

| Challenge | Observed result |
|---|---|
| [Precision](precision.csv) | All ten full integrations fall inside both C output intervals. The largest disagreement in low-voltage energy was 2.42 nWh. This measures numerical error on those samples |
| Current mode | Reconstructing signed mean mA changed total energy by at most 2.85 mWh |
| Decimation | At stride 8 only the two Zheng traces passed the gap check. One lost 16 crossings and shifted tail energy by 52.6 mWh. Stride 16 rejected all ten |
| Misalignment | All ten one-millisecond timestamp mismatches were rejected. A hidden one-sample voltage delay with matching timestamps passed and shifted energy by up to 124 mWh |
| Noise and bias | Alternating ±5 mV produced up to 98 additional crossings. A constant +5 mV shifted tail energy by up to 359 mWh. An undetected +1% charge scale error shifted energy by up to 1.57 Wh |

[replay.csv](replay.csv) contains meter summaries. [stress.csv](stress.csv) contains 100 signed changes from the reference stream or a rejection reason. Perturbations are deterministic. The lag keeps the original endpoints. Decimation always retains the first and last records. The 60 s cap is only a rejection threshold. A synthetic test hides over 0.2 Wh of tail energy inside a permitted 30 s interval. Unobserved features can defeat any piecewise-linear reconstruction.

Without the cache the test suite compiles both C modes and exercises the synthetic and stored results. Only the original-source comparison is skipped. With the cache, [replay.py](replay.py) rebuilds the monitor, checks both source hashes, streams raw records in memory and verifies all four tables. Add `--write` to the command with `--source` only when regenerating tables.

## Measured implementation cost

The core uses integer arithmetic without heap allocation or trace retention. On the tested x86-64 Linux host (Xeon Platinum 8573C, GCC 14.2, `-Os`), the meter occupied **112 bytes** and the report **32 bytes**. The freestanding object had 1,680 bytes of text, zero static data, no undefined symbols and a largest reported individual stack frame of 56 bytes. Three runs of 10 million intervals gave median CPU times of about **18 ns per interval** on a linear discharge and **30 ns** with repeated crossings. These host timings exclude CSV and acquisition. Recheck 64-bit division, stack use and timing on the target microcontroller.

```bash
cc -std=c99 -Os -ffreestanding -fstack-usage -c monitor.c -o /tmp/f19.o
size -A /tmp/f19.o
nm -u /tmp/f19.o
cat /tmp/f19.su
cc -std=c99 -Os monitor.c bench.c -o /tmp/f19-bench
/tmp/f19-bench
```

## Measurement required before proceeding

Replay identical source waveforms into both candidate stages using a programmable source and independent power analyzers. Measure synchronized source and delivered Wh, controller supply energy during bypass and boost separately, incremental series resistance, actual transitions including chatter, and temperature. Do not count controller losses twice if already included in a measured stage efficiency. Check voltage and current calibration independently. Vary logging rate until the measured difference converges, including near the threshold.

Require a positive lower uncertainty limit on the paired load-energy difference across the intended duties and a meaningful power-rating, mass or cost benefit. If a conventional device approaches 98% on the measured tail, retest the comparison with its actual map before choosing series hardware. No prototype decision should depend on a peak datasheet efficiency or an unsupported discharge endpoint.
