# A flow-battery test with less liquid in the counter loop

**F22 · 1 January 2027 · Proposed test fixture and calculated limits**

[Interactive worksheet](ASSAY.md) · [Illustrated brief](../advances/brief.pdf) · [Before-discharge check](REVERSAL.md) · [Proof](METHOD.md) · [Tolerance analysis](ROBUST.md) · [Lab comparison](PILOT.md) · [Published measurements](SOURCES.md) · [US patent screen](../../../research/patents/solutions/)

A battery researcher wants to measure how much charge a solid can store in a tank of circulating liquid. Every electron transferred on one side also changes the other side. The second tank can run out of room and hide what the solid can do. Our calculation identifies a starting charge that keeps a **liquid-only control** useful and makes a **100 mAh** test with solid possible on charge inventory alone.

**Proposed test.** Use potassium ferricyanide and ferrocyanide at a combined 0.100 mol/L, with 1 M KCl. The working loop holds 25.0 mL. Only this loop receives Prussian blue pellets. Set the oxidized share of the dissolved mediator to **36.1% on both sides** and compare with the customary 50%/50%. This is an untested symmetric laboratory device.

**For the lab, use a 55.0 mL counter loop at 50 mA and at least 20 mL/min per side.** Each pass can change oxidation by about 1.6 percentage points. Restrict mean and inlet oxidation to 6.6–93.4% on each side to leave space before 5–95% outlet limits, with direct monitoring. The 100 mAh target then lies between the two calculated limits of 99.151 and 101.007 mAh under the stated uncertainties. The tighter range reduces the nominal liquid-only ceiling to 58.16 mAh.

**Measure both loops immediately before discharge.** Even under favorable errors, a working-minus-counter oxidation difference below 23.94 percentage points excludes 100 mAh for this proposal. A 20-point upper limit permits at most 98.17 mAh. The [derivation and assay calculator](REVERSAL.md) give the limits and conditions.

![Inventory limits as a function of assayed oxidation difference](gradient.svg)

**Keep both readings.** A hypothetical pair of 50% and 24.75% with ±1 point errors leaves 100 mAh possible in the gradient check. Applying both measurements to a single mass balance caps the discharge at **99.56 mAh**. [Work through the example](ASSAY.md) or [download the offline worksheet](https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/projects/frontiers/flow-inventory/assay.html).

## How the choice of volume changes

For an inventory-only calculation with 5–95% mean limits, a smaller **52.5 mL** counter loop suffices. Applying the tighter protocol to that size leaves only 97.27 mAh of loaded ceiling at one allowed combination of errors. This is why the proposed lab test uses 55 mL.

![The design range between two capacity limits at a target of 100 mAh](window.svg)

### Original 52.5 mL comparison

| Starting oxidation, working / counter | Full blank ceiling allowed throughout the test box? | Bound on the loaded ceiling under the stated assumptions |
|---|---|---:|
| 50% / 50% | Yes | At most **99.503 mAh** |
| 36.1% / 36.1% | Yes | At least **100.562 mAh** |
| 50% / 29.5% | Yes | At least **100.536 mAh** |

These are worst cases for **the inventory limit**, with no lower bound on actual performance. The 50% setting cannot reach 100 mAh within the model. The other two pass this necessary condition. Rate, voltage, crossover and the solid's accessible charge can still defeat them. The [error model](ROBUST.md) includes ±1% inventory, ±0.01 starting fractions, up to 2 mAh drift between measurements, 1 mAh of additional unassigned drift and an independently verified range for the solid.

- **A useful control at 52.5 mL.** Starting both sides at 36.112903…% gives precisely the same total oxidized liquid inventory as 50%/29.5% at the nominal volumes. Their different potential gradients let the laboratory probe effects beyond the charge balance. The conditioned liquid carries about 28.85 mAh fewer oxidized equivalents than the half-oxidized reference. This change must come from outside the closed inventory.
- **A false success.** In the simpler [45 mL example](METHOD.md), starting at 20% instead of 30% counter oxidation makes the apparent boost 25% larger solely by reducing the liquid-only ceiling. Evaluate both absolute capacities.
- **A serious failure mode at either size.** If new pellets arrive with more oxidation than they can repeatedly regain, the available charge swing shrinks. A mismatch of 22.1 mAh can defeat the test even with the larger proposed counter loop. A small negative mismatch can let the 50% comparator pass. Verify both endpoints.

## Connection to measured cells

[Ergun et al.](https://doi.org/10.1021/acsomega.5c08835) used 25/95 mL nominal volumes. Their 100 mM potassium series gives approximately **64 and 104 mAh** before and after pellet addition. It motivates the target, without testing our smaller fixture or our starting charge. Two liquid-only results at 200 mM exceed nominal inventory. [All 54 readings](s1.csv) · [Source and licensing details](SOURCES.md)

The prospective contribution is the paired test, its error limits and the controls that could disprove its explanation. The underlying materials and charge conservation are established. This result makes no claim of increased battery energy density, demonstrated volume savings or patentability.

## Reproduction

Run from this folder with Python 3.11 or later. The first two commands use the standard library. The independent linear program requires SciPy and NumPy.

```sh
python3 -B test_inventory.py -v
python3 -B ../advances/charts.py
python3 -B lp_check.py
```

Tests cover exact discrete enumeration of three stores, [nominal calculations](design.csv), [uncertainty ranges](tolerances.csv), [candidate and failure cases](fixture.csv), [equivalent fills](controls.csv), graph data and the [45 mL illustration](counter.svg). The linear programs check the optimum, 48 volume or infeasibility results, both [reversal thresholds](reversal.csv) and 572 [paired assay cases](ASSAY.md). Run `python3 -B reversal.py --gradient-upper 0.20` to test an example assay bound. [Optional raw PDF replay](SOURCES.md#replay-the-reading).
