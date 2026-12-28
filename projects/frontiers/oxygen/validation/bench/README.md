# Four 5 V steps and a meter for the power they process

F19 · [Study plan](PLAN.md) · [Hardware and measurements](hardware.md) · [Proof and uncertainty](methods.md) · [Source cells](../extension/) · [Prior 480 W ceiling](../converter/)

**Measure the smaller branch directly.** A battery may supply most of a load's power through a wire while a converter supplies the extra voltage. Large input and output powers can be nearly equal. Subtracting independent measurements can hide the very loss we want to test. Four readings of the pack voltage, load current, converter input current and added voltage suffice to test a specified efficiency threshold.

On four published pouch curves at two assumed currents, the branch readings give **3.15–5.12 times narrower intervals** than four terminal readings for two efficiency benchmarks. Both designs use the same error allowance per channel. [The interval advantage can be proved](methods.md) away from the threshold. The numerical comparison also handles uncertainty at the threshold. The branch method identifies a disadvantage to a 98% benchmark in two cases where the terminal readings leave the sign open.

These are **software experiments using real cell data and separate manufacturer measurements**. We found no simultaneous measurement of these cells and converters. The meter and experiment replay work offline. Transfer switches, thermal performance of an assembly and cell-level benefits remain unvalidated.

![Energy by number of active voltage steps and predicted error intervals](meters.svg)

## Hardware result

The previous [480 W path](../converter/) could recover at most 91.57–91.70% of the energy arriving below 48 V at 11.7 A on these traces. The new test uses the **same high-current discharge** and a variable-power load accepting 48–70 V. One common source supplies both the direct path and the inputs of four isolated MEAN WELL RSD-60L-5 modules. Their output contributions enter in steps as voltage falls. The converter inputs need to handle only the fraction providing voltage lift. A load accepting the whole battery range directly would be the simpler control.

At 11.7 A one step suffices for 68.5–72.8% of the low-voltage energy. The hardware screen allows at most 154.1 W of combined module output on this duty. At the 13.497 A stress point **one step at entry fails**. A manufacturer full-load test at 48 V gives 12 A through the output plus 1.399 A through the input, 98 mA short of that source current. The testable alternative starts with two steps, with a 177.8 W combined upper bound over discharge. [Why ratings, temperature and the first transfer still matter](hardware.md)

| Song cycle at 11.7 A | Below 48 V (Wh) | All four at once | Stepped estimate | Stepped stress floor¹ | Net vs 95% (Wh) | Net vs 98% (Wh) |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 216.63 | 96.37% | 98.37% | 96.90% | +3.47 | −2.90 |
| 50 | 320.99 | 96.38% | 98.41% | 96.96% | +6.79 | −2.64 |
| 150 | 394.10 | 96.38% | 98.43% | 96.99% | +9.23 | −2.35 |
| 400 | 422.12 | 96.38% | 98.45% | 97.02% | +10.40 | −2.01 |

¹ Percentages are projected energy delivered from the below-48 V interval before common reserve and electronics costs. The stress floor is conditional on at least 84% efficiency of **each active module**, all specified voltage and timing allowances and no gaps. It includes 0.24 V path drop. This is a hypothesis to falsify. The comparable all-at-once floor is just 93.91–93.93%. At 13.497 A with the measured voltage versus charge held fixed, the stepped estimate is 97.73–97.76% and its stress floor is 95.93–95.98%.

The last two columns compare the nominal prediction with an ideal bypass above 48 V and a hypothetical flat 95% or 98% below. They charge the stepped path for early engagement, a common 2% reserve on both outputs and the [previous differential overhead assumptions](../instrument/). A conventional converter matching **96.63–97.51%** on the tail would break even at 11.7 A. Even the 95% comparison reverses on cycle 5 if keeping unused modules ready costs another **0.24 W each** throughout their inactive time. At 0.7 A neither Zheng cell enters the manufacturer's measured load span. We withhold that prediction. [Twenty cases](results.csv)

## A failure that changes the meter

The [earlier C meter](../instrument/) correctly bounds its **continuously regulated** model. [Two monotone synthetic traces](witness.py) give exactly the same 23 exported fields but put 135.09 and 46.58 Wh through the fourth step. At an assumed 86.8% module efficiency one yields 94.912% and the other 95.340% tail recovery. The manufacturer's interpolated curves give 95.831% and 96.165%. The required decision differs at 95% in the first test and 96% in the second. A shortcut that applies the old summary to a stepped topology can therefore fail.

For pre-screening, log charge and energy separately for each step count. For independent verification, [balance.py](balance.py) evaluates measured DC plateaux. This synthetic example has 120 seconds at 45 V pack, 10 A load, 1.25 A converter input and 5 V net added voltage.

```python
from balance import integrate
print(integrate([(120., 45., 10., 1.25, 5.)], peer=.95, overhead_Wh=0.))
# (0.60825..., 0.63715...) Wh of additional delivered energy after reserve
```

The caller supplies complete synchronized plateaux, calibrated errors, known durations and independently measured extra costs. The function has no actuator interface. Transitions and any storage changes need separate integration. [Resolution against a specified reference](balance.csv) and [limits of stock bench readbacks](readback.csv) answer different questions.

## Decisive test

1. **Test one module at a time before combining any power paths.** Blindly predict the steady DC current balance from the data sheet, then measure the actual input current and output lift at matched pack voltage and load current on each unit. The summed input currents plus load current must match the prescribed source duty. Reject the map or rating envelope wherever it fails. No switched pack is needed for that test.
2. In a separately qualified fixture, compare the branch estimate to a synchronized higher-accuracy reference on held-out points. Include an all-four control and an adequately rated 50 V conventional control. A reference difference outside its combined uncertainty with the meter falsifies the claimed interval. Unknown time, component variation, clipping, bus excursions or missing startup energy prevent a pass.
3. Only a continuous replay including measured handover, idle power, thermal drift and an equal final stored-energy state can rank implementations. At 560 W a hypothetical 1 mF load capacitor bridges **21 microseconds** from 48.24 to 48 V. A single module's published cold setup took **38 milliseconds**. A simple break in service fails this test.

## Reproduce

Run in this directory with Python 3.10+ and a C99 compiler. The quick checks use only the standard library.

```bash
python3 -B test_bench.py -v
python3 -B witness.py
python3 -B metrology.py
```

For raw replay use openpyxl, PyMuPDF and Pillow (tested with 3.1.5, 1.26.6 and 13.0.0). Keep copyrighted source files in an external cache. Omit `--fetch` to use an existing cache offline. The default compares to saved tables. Add `--write` for intentional regeneration, then `python3 -B plot.py` redraws the figure.

```bash
cache="$(mktemp -d)"
python3 -B curves.py "$cache" --fetch
python3 -B replay_bench.py "$cache" --fetch
python3 -B metrology.py
python3 -B test_bench.py -v
```

## Publication and engineering risk

The candidate contribution is the matched experiment, counterexample and error comparison. [Liu et al.](https://doi.org/10.1038/s41598-026-35857-z) already report a 1.1 kW partial-power converter on a 40–56 V battery. The module maker documents series operation. The [claim review](../../../../../research/patents/international/oxygen.md) identifies overlap in threshold bypass, metering and modular converters, especially US 2024/0372378 A1 claims 1, 6–7 and 9–12. [US 9,577,454 B2](https://patents.justia.com/patent/9577454) claims 1, 4–5 and 9 also address bypass of storage devices in a bidirectional grid circuit, including sequential bypass during charging. The latter claims were checked in the [screened corpus](../../../../../research/patents/international/index.csv), publication ID US-9577454-B2. Here the model adds converter outputs to one common source. Those differences need wiring-level and broader metrology prior-art review. No finding of novelty, patentability or freedom to operate follows.
