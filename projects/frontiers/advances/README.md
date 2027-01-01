# Two battery experiments worth testing

**1 January 2027 · [Four-page illustrated brief](brief.pdf) · [Prior work and US grants](../../../research/patents/solutions/) · [Claim register](../../../research/claims.csv)**

The first lead comes from measurements. The second comes from an inventory calculation. Neither has been tested in a new cell here.

## 1. Look for unreliable cold performance before choosing a lithium electrolyte

**Best first experiment.** At −20 °C five salt blends in one solvent mixture each produced both high and very low readings. A single fitted value for each blend missed that split. Exchanging seven percentage points of ethylene carbonate for propylene carbonate coincided with a drop in low readings **from 21 of 36 to 1 of 26**. A similar proportional exchange in two other solvent mixtures barely changed the mean.

The testable question is whether the first effect survives when preparation order, salt content, electrode contact and time in the cold are controlled. The substituted series also contained the single worst reading. The laboratory should retain every failure.

[Findings and individual measurements](../cold-electrolyte/) · [Source records](../cold-electrolyte/data/) · [Thermodynamic limits](../cold-electrolyte/equilibrium.md) · [Unknown sample identity](../cold-electrolyte/pairing.md) · [36-block test and scorer](../cold-electrolyte/experiment.md)

## 2. Check the two sides of a flow cell before testing a solid

**For a lab already set up for flow batteries.** Try 25 and 55 mL loops, with Prussian blue in the smaller loop. Start both liquids with 36.1% of the dissolved mediator oxidized. In a guarded model this leaves room for **100 mAh** while preserving the liquid-only comparison. Starting at 50% leaves too little room at that size. An independent way to challenge the result uses the difference in oxidation between the two liquids just before discharge. Even a 20 percentage point difference permits at most **98.17 mAh** if it already includes measurement uncertainty.

These limits depend on verifying all liquid in the fixture and the actual solid charge endpoints. Inlet, outlet and mean compositions can differ. The [52.5 mL calculation](../flow-inventory/ROBUST.md) uses only the wider mean limits. The [55 mL proposal](../flow-inventory/REVERSAL.md) accounts for the shift during one pass. Commercial cell voltage, net energy gain and cost remain untested.

[Charge model and controls](../flow-inventory/) · [Published data audit](../flow-inventory/SOURCES.md) · [Matched-inventory pilot](../flow-inventory/PILOT.md) · [Interactive assay worksheet](../flow-inventory/ASSAY.md)

## Reproduce and review

Run from the repository root with Python 3.11+. The first command uses only the standard library. The second needs NumPy and SciPy. The third requires Node.js. These studies used Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0.

```sh
python3 -B projects/frontiers/verify.py --only electrolyte flow advances
python3 -B projects/frontiers/flow-inventory/lp_check.py
python3 -B projects/frontiers/flow-inventory/check_sheet.py
```

The first runs the two test suites, compares the vector charts with recomputed geometry and checks the selected grant records. The second checks the design with independent linear programs. The third compares browser and Python calculations for 1,012 inputs. Optional full source replay is documented for [conductivity](../cold-electrolyte/REPRODUCE.md), [flow measurements](../flow-inventory/SOURCES.md#replay-the-reading) and [patents](../../../research/patents/solutions/#search-boundary-and-replay).

To verify the PDF run `python3 -B projects/frontiers/advances/brief.py` with ReportLab 4.4.9 and the Liberation fonts. Use `--fonts` to select the directory containing LiberationSans-Regular.ttf, LiberationSans-Bold.ttf and LiberationSerif-Bold.ttf. Byte identity depends on fonts and rendering dependencies. Use `--write` on [charts.py](charts.py) or [brief.py](brief.py) to regenerate the corresponding artwork. The charts use the measurement extract and calculated limits. The brief is a human-readable summary.

[Measurement attribution and terms](../cold-electrolyte/data/) · [Supporting figure terms, including noncommercial restrictions](../flow-inventory/SOURCES.md) · [Public disclosures](../../../research/disclosures.md). The composition families and broad approaches have substantial prior art. No filing, patentability or publication priority is claimed.
