# F19 · Can fewer converters recover the low-voltage tail?

[Plan](PLAN.md) · [Derivation and assumptions](methods.md) · [Source audit](sources.md) · [Patent and paper comparison](prior.md) · [Previous four-module study](../transition/)

**Keep the energy test. Deprioritize the hardware.** A hypothetical converter can recover hundreds of watt-hours that a 48 V load would otherwise leave in a lithium-rich pack. An ordinary converter can recover most of those same watt-hours. On four measured cell curves, a single fixed voltage addition with at most 92% conversion efficiency cannot beat a 98% conventional converter that bypasses at higher voltage, even with free switching and no auxiliary power. Two ideally chosen additions leave at most **1.57–3.37 Wh** per discharge for every extra loss. No tested one- or two-module model earns that margin.

This is an offline comparison using [Song et al.](https://doi.org/10.1038/s41467-026-76366-x) and five new [manufacturer data sheets](sources.md). It models sixteen matched graphite pouch cells and a variable-power load accepting **48–70 V**. No pack, new battery chemistry, power hardware or continuous current transfer has been demonstrated. Module count is only a proxy for complexity. Input disconnects, protection, filters and cooling are unresolved.

## A bound before choosing hardware

Imagine supplying nearly all power straight from the battery. A small isolated supply takes power from the same battery and raises the load voltage just enough to keep it running. Every unnecessary volt costs energy. The best first step is fairly small because most of the recoverable energy is near the voltage threshold.

For a 92% efficient added path the table shows delivered Wh relative to a lossless bypass and 98% conversion below 48 V. These are optimistic settled comparisons. The range on the two-level result reflects voltage binning alone. Each cycle can choose its own hardware in this first calculation.

| Cycle | Input below 48 V, Wh | Best single step, upper gain | Two steps, V | Best two-step gain, Wh | Perfect adjustment, upper gain |
|---:|---:|---:|---:|---:|---:|
| 5 | 216.63 | −0.55 | 4.30, 16 | 1.55–1.57 | 2.85 |
| 50 | 320.99 | −0.79 | 3.95, 16 | 2.41–2.44 | 4.30 |
| 150 | 394.10 | −0.98 | 4.10, 16 | 3.06–3.09 | 5.25 |
| 400 | 422.12 | −1.04 | 4.25, 16 | 3.34–3.37 | 5.65 |

- [Finite-level bounds](levels.csv) use an ordered partition of measured energy by voltage deficit. Even permission to discard low-voltage energy does not rescue one step. Against 99% on the tail, **two** steps also lose at this branch efficiency. A single constant conversion ratio has an independent obstacle. It must add at least 50% at 32 V but can add at most 45.83% near 48 V.
- [Freeze 4.30 and 16 V](transfer.csv) after cycle 5. The delivered loss relative to reoptimizing on each later profile is bounded by **0.042 Wh**. This is a retrospective check on related curves. It suggests stable sizing in the ideal model. The [break-even table](break_even.csv) puts the single fixed step near 92.9% branch efficiency before any other losses. A 3 Wh extra burden raises the cycle-5 requirement to about 97.8%.
- [Price the minimum adjustable output](floors.csv). At the earlier 49.06 V entry and 92% conversion, free continuous adjustment with a 9 V minimum can spend only **0.20 Wh** more on cycle 5. Even a perfect controller cannot pay 1 Wh unless the minimum is at most **6.58 V** under these assumptions. For 3 Wh the cycle-5 comparison fails even with a zero minimum. These are design thresholds, not claims that 92% is a universal ceiling.

## What the hardware data change

The following uses the 11.7 A duty, nominal temperatures, chart-efficiency transfer, and common 2% reserve. Each column after direct supply is a **change in delivered Wh compared with the named peer** for one adjustable 9–16.5 V Vicor DCM15 in series. It pays the earlier study's assumed differential electronics burden and explicit readiness and event costs. Service during each transition is assumed. Losing service invalidates the comparison.

| Cycle | Direct delivered Wh | vs direct | vs always-regulating i9C | vs ideal bypass + i9C | vs 98% tail | vs previous four steps |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 2,256.35 | +203.53 | +40.25 | −3.57 | −4.51 | −0.39 |
| 50 | 2,140.00 | +303.67 | +38.41 | −3.23 | −4.61 | −0.62 |
| 150 | 2,009.53 | +373.90 | +36.24 | −2.88 | −4.59 | −0.73 |
| 400 | 1,830.89 | +401.13 | +33.19 | −2.44 | −4.27 | −0.74 |

![After early engagement at 49.06 V the remaining margin turns negative on cycles 5 and 400.](margin.svg)

**Early entry costs more than the remaining advantage.** Without any other costs, the nominal efficiency model for DCM15 at 11.7 A still gains 0.30–0.70 Wh if conversion starts exactly at 48 V. The [calculation behind the figure](chart.py) charges for engagement at 49.06 V. That change alone brings the margin below zero on all four traces. Closer engagement would reduce the voltage allowance for handover.

**The conventional reference changes the decision.** TDK-Lambda's [i9C regulated 48 V charts](regulator.csv) cover every modeled input and output current by interpolation. Charging its loss on the whole discharge costs 46.67–50.33 Wh at 11.7 A. Charging it only on the tail gives about 97.55–97.56% there. Neither comparison qualifies an actual 48 V minimum. The nominal setting has no tolerance margin, the measured 42–54 V pass-through band is too low and 767–915 Wh arrive above even the 60 V maximum trim. Around 3.7 W at the single measured 48 V pass-through slice would be a substantial cost if sustained over the high-side hours. A conventional path paying just 0.55–2.60 W more than idealized bypass, averaged over the whole discharge, can reverse individual model rankings. This is why the bypass must be measured.

**Changing the trim assumption matters.** The [one-module runs](routes.csv) reuse nominal-trim efficiency or nominal-trim heat at the inferred load current. On cycle 5 the adjustable route beats a 95% tail by 1.85 Wh using efficiency transfer and loses 0.96 Wh using watt-loss transfer. At 13.497 A with the same cell voltage curve it can beat the four-step result by 1.98–3.03 Wh under efficiency transfer. It still loses against 98%. Even removing the recurring excess electronics burden leaves the 98% comparison negative with readiness and guard payments. A fixed 18 V DCM24 is worse. [Declared stress cases](stress.csv) allow either transfer, a further half percentage point of tail energy per compared map and 0.2 W differential uncertainty. All reduced-module cases still lose to 98% by at least 0.82 Wh. Some comparisons with the i9C cross zero.

**Keeping a module ready can reverse the best schedule.** A [two-module check](pairs.csv) uses actual nominal 5 V and 12 V maps. Compare going directly from 5 V to both outputs with using the 12 V output alone in between. Taking the 5 V unit out temporarily saves settled conversion energy, but the 5 V unit must be ready to return. With the DCM5 charged 4 W during that interval, exchange gains 0.47–0.91 Wh. With the RSD-60L-5 and its 1.2 A measured preload, exchange **loses** 0.36–0.67 Wh. The [RSD indifference budget](choice.csv) is only 4.30–4.36 W against about 7.23 W paid. A lower actual readiness cost or a qualified cold restart could change this choice. Neither schedule beats the ideal-bypass 98% reference here.

## Physical rejection tests

- A DCM24 connected throughout would see up to 68.224 V against 50 V continuous and 65 V absolute maximum. All four Vicor cases require high-voltage input separation. At the first engagement the DCM24 fixed-trim design has incompatible conservative constraints. Limiting a possible no-load step requires trim ≤15.06 V, while meeting the loaded endpoint requires ≥15.43 V. The fixed-18 model therefore budgets a separate preload. The DCM15 avoids that contradiction but falls to **47.88 V** in a full-ripple, low-tolerance endpoint stress at 11.7 A. [Entry calculations](entry.csv) distinguish stressed bounds from typical operation.
- The first break in current can last only about **70 μs** in a 1 mF constant-current load example. The module starts take milliseconds. A precharged 18 V addition through a fixed resistor needs at least **1.51 Ω** to limit the initial current to 11.7 A in a simple unbuffered contact model, yet no more than **0.029 Ω** at settled current to keep the drop within 0.24 V. The [other steps](contact.csv) also fail this test. A controlled energy buffer could change the physics. Its mass, dissipation, recovery and failure behavior are unmeasured.

**Decision-changing evidence** would be simultaneous battery-side and load-side energy, current and bus voltage for the identical duty through a margin-qualified conventional path and its best series challenger. Require equal initial and final stored energy, include all auxiliary rails, and reject any trial that misses the current tolerance or bus window. Prioritize the conventional path’s high-voltage loss and the 5 V module's actual hold and restart costs. Seek a positive lower bound on the gain after uncertainty. The closest [prior claims](prior.md), especially US 12,088,203 claims 1 and 14, also weaken any broad novelty claim to summing two auxiliary voltages with one source. The promising research artifact is the falsifiable sizing test.

## Reproduction

Run from this directory. Python 3.12 and NumPy 2.3.5 suffice for the saved summaries, exact small-problem enumeration and unit tests. Full replay also used openpyxl 3.1.5 and PyMuPDF 1.26.6. Plots and raw workbooks stay outside the repository. Commands check existing tables by default. The two cache directories may initially be empty.

```sh
python3 -B test_bridge.py
python3 -B evidence.py /tmp/bridge-pdfs --fetch
python3 -B replay.py /tmp/bridge-cell --fetch
F19_BRIDGE=/tmp/bridge-pdfs F19_CELL=/tmp/bridge-cell python3 -B test_bridge.py
```

The last command includes [pair](pair.py), [guard and transfer](margins.py), [stress](score.py) and [finite-level](bounds.py) checks. For intentional table regeneration run `evidence.py`, `replay.py`, `pair.py`, `margins.py`, `score.py` and `chart.py` with `--write`. The first takes the PDF cache, the next three take the cell cache, and the last two read saved summaries. [Claim replay](prior.md) is separate. Replacing a changed source digest without checking the document and chart geometry is inappropriate.
