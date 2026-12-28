# Can a live voltage step earn back its losses?

F19 · [Question fixed before scoring](PLAN.md) · [Dynamic test](dynamics.md) · [Hardware comparisons](controls.md) · [Prior art](prior.md) · [Earlier meter](../bench/)

**No-go for a live battery assembly. Go for a source-emulator test of the current transfer.** The main obstacle is keeping battery current constant as a new converter begins drawing power. The same voltage and capacity curve cannot be credited to a circuit that changes the current. A second obstacle is measuring a small net difference against a sufficiently good conventional converter.

The numerical experiment uses four published Song pouch discharges as the voltage-versus-charge input for sixteen matched cells. It preserves the earlier 48–70 V variable-power service requirement. A measured 48 V module startup trace, a 53 V reference converter report and two 28 V converter plots constrain different parts of the test. **No battery and converter operated together in these data.** The electrical model, including its failures, is an offline research prototype.

## Can the load keep running?

The [previous check](../bench/hardware.md) gave a 1 mF load about 21 µs before it dropped below 48 V in a 560 W interruption. A single manufacturer's cold startup took 38 ms. Here a new isolated stage is ready **before** it enters the current path. The old path remains available while the new one takes over at the original voltage. Raising voltage waits for electrical separation. The load temporarily accepts less current so the bus capacitor can charge.

![Equivalent current paths, voltage rise, varying load current and pass-element dissipation for two steps](transfer.svg)

- **An idealized transfer can balance.** Seven nominal transfers conserve energy to within 0.2 µJ numerically. With 1 mF, all tested extreme combinations of voltage, drop and efficiency retain at least 48.086 V and positive load current under the model. The two-step entry at 13.497 A requires load current to fall to 3.50 A nominally. **2 mF fails** the same 2 ms voltage rise even with ideal control.
- **The current is far less certain.** A hypothetical 100 µs delay constant in the converter input-current response causes 0.118–0.416 A peak mismatch if load current follows the ideal command. For a 0.10 A diagnostic allowance, the worst transfer requires at most 22.3 µs under that model. Extending the sharing interval from 0.75 to 7.75 ms raises that limit to 230 µs. Actual lag is unknown. The longer pulse needs a new thermal and energy assessment.
- **Interpolation hides missed transfers.** The continuous replay has at least 8.09 seconds per module between readiness and engagement thresholds. Decisions at the workbook samples alone miss 6 of 28 timing or voltage criteria. On cycle 50 the final readiness and engagement thresholds first appear in the **same sample**. In a voltage stress case the cycle 5 sample leaves only 47.978 V. This finding concerns the sampling of those profiles, without predicting how fast real electronics would sample.

[Seven electrical events](transfer.csv) · [28 timing checks](sampled.csv) · [Cold-start extraction](cold.csv)

## Is there still a gain?

Keeping every unused module continuously on a measured-range 6 W preload loses **70–102 Wh** relative to a flat 95% converter after costs. Actual standby power with no load is unknown. With no preload, the extra idle allowance is only **0.105–0.761 W per inactive module** across the cases. The alternative tested here uses the 6 W preload only near the next transfer. It also charges the stepped path for early activation, an illustrative full-power event debit and electronics overhead.

| Song cycle at 11.7 A | Net vs 95% (Wh) | Net vs 98% (Wh) | Net vs split 28 V benchmark (Wh) | Efficiency needed below 42 V to tie¹ |
|---:|---:|---:|---:|---:|
| 5 | +2.25 | −4.12 | −0.08 | 92.68% |
| 50 | +5.45 | −3.99 | +1.99 | 94.80% |
| 150 | +7.72 | −3.86 | +3.48 | 95.53% |
| 400 | +8.87 | −3.54 | +4.32 | 95.85% |

¹ The conventional model uses TI PMP23377 data in the measured range and the same early activation voltage. Above this efficiency on the remaining interval a conventional solution wins at the assumed costs. **The TI board itself requires ≥36 V.** Its measurements cover 78.77–82.21% of the below-48 V energy. At 13.497 A with the same voltage versus charge, an unmeasured 95% continuation below 42 V defeats the stepped model on all four curves. Only one such sign survives the declared two-route cost and efficiency stress. No full-range victory for either implementation has been measured.

Two TDK-Lambda converters on separate matched eight-cell sources offer a second comparison spanning the whole tail at 11.7 A, with separate loads. The estimates in the table change sign with cycle. **All four intervals include zero** when stressing both conversion estimates by 0.5 percentage point of tail energy each and relative cost by 0.20 W. The flat 98% control defeats the stepped design in all eight corresponding one-route stress tests. The numbers favor testing a conventional supply first where a measured 98% solution is feasible.

[Cost breakdown](readiness.csv) · [Support and break-even requirements](comparison.csv) · [Sensitivity](uncertainty.csv)

## What would change this decision?

A qualified source-emulator experiment can test three measurable conditions without a live pack.

1. Measure one stage's startup at the actual line and load, including the input-current waveform. Reject any case requiring negative useful load current, an unaccounted buffer or a violation of the source duty. Validate readiness before crediting the startup allowance.
2. With independent current, voltage and stored-energy measurements, test whether the old branch is isolated before the rise, whether the bus stays within its window, and whether demand and source-current tracking satisfy predeclared limits. Capture transients fast enough to resolve the allowed lag. The simulation cannot establish component protection or safe operation.
3. Obtain a matched conventional **32–42 V** loss map, including power to control and cool both paths. Require equal initial and final stored energy and a measured positive lower bound on net benefit. If a conventional path beats the crossover, retire the stepped hardware for that duty. The [meter](../bench/) remains useful for other interfaces.

## Reproduce

The quick checks need Python 3.10+ and the standard library. For source replay use openpyxl, PyMuPDF and Pillow. External files are hash checked. [Source URLs and checksums](evidence.py) complement the earlier [module](../bench/curves.py) and [cell](../extension/source.py) inputs.

```bash
python3 -B test_transition.py -v
python3 -B transfer.py
cache="$(mktemp -d)"
python3 -B ../bench/curves.py "$cache" --fetch
python3 -B evidence.py "$cache" --fetch
python3 -B replay_transition.py "$cache" --fetch
```

Omit `--fetch` with existing caches. The default compares recomputed tables to the repository. Add `--write` only to regenerate the tables intentionally. `python3 -B draw.py` redraws the equivalent model. [Claim checks](prior.md) are optional and separate.
