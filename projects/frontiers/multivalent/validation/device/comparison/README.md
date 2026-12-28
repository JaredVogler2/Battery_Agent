# F18 comparison · Does a lighter magnesium electrode earn its place?

**Two magnesium–sulfur cells delivered almost the same fifth discharge energy. One took 54% more energy to charge the previous time.** We traced the difference in published measurements from [Yang et al.](https://doi.org/10.1038/s41467-026-70598-7) comparing diglyme (G2) with triglyme (G3). Through charge four, the G3 record needs **at least 864 mAh per gram of sulfur** beyond a generous allowance for both sulfur and iodine. This is a test of the chemistry and the records. Internal chemical transfer, additional redox reactions and data errors can all produce the discrepancy.

**The best case for Mg deposited on black phosphorus (BP) also weakens on a common clock.** Against Mg foil in a nano-CuS cell, the reported charge delivered in 50 cycles was 1.84 times as large. Reconstructing 400 h of operation gives only **1.14–1.15 times** as much. Those are conditional estimates from the same cycling panels, with no direct timestamps. Voltage, mass and cell life still decide the winner.

These are new checks of published measurements. We found a reason to test a lighter collector, and no demonstrated superior device. [Study sequence](PLAN.md) · [Methods and provenance](METHODS.md) · [Collector proposal and prior art](DESIGN.md) · [Earlier device accounting](../)

![Net charge in the G3 cell crosses the sulfur plus iodine allowance on charge three, with a 54% higher fourth energy input than G2.](comparison.svg)

## Where the extra charge went is still open

The authors already identified prolonged charging with G3 and suggested a polysulfide shuttle. Our contribution is to bound how much charge needs explaining and to compare the cost of nearly equal output. These are separate coin-cell profiles from Supplementary Fig. 3. Values in Wh/kg use sulfur mass only.

| Solvent | Charge 4 input, Wh/kg S | Discharge 5 output, Wh/kg S | Net charge from the start of charge 1 to the end of charge 4, mAh/g S |
|---|---:|---:|---:|
| G2 | 1,851 | 1,112 | 1,409 |
| G3 | 2,856 | 1,105 | 3,250 |

**More than 92% of the input gap falls outside the published plot.** The figure stops at 1,200 mAh/g. Integrating its line paths independently gives about 1,850 and 1,927 Wh/kg S for the visible fourth charges. The workbook carries G3 out to 1,678 mAh/g. The independent integrations agree on the visible part of the four profiles above. The extra G3 cost depends on that workbook extension.

A full two-electron sulfur conversion allows 1,675 mAh/g. Granting every molecule of iodine in the nominal coin electrolyte a full two-electron swing adds up to 711 under the stated loading range. Only G3 among four solvent records breaks the combined limit, already by charge three. The excess through charge four survives removing cycle one and separately survives shifting all charge and discharge capacities 2% in the favorable directions. If excess current is a subset of the measured charging current, **at least 11.18%** of the first four charges' energy is outside that two-inventory accounting, even assigning the excess to the lowest available voltages.

**The cutoff matters.** The G3 source curves run to about 2.0 V despite a 1.9 V methods value. Ignoring all charging from the first 1.9 V crossing of each leg drops the four-charge excursion below the generous limit. Still, 59% of the charge-four energy difference accumulates before 1.9 V. This arithmetic cannot predict what earlier stopping would do to later discharge. [All 19 curve pairs](solvents.csv) · [Capacity, energy and cutoff checks](METHODS.md#direct-solvent-controls-and-iodine)

## A test that allows any initial state

Imagine a bucket that holds 1,675 units. Discharging fills it with reduced sulfur and charging empties it. Even with a free choice of initial fill, the most it can empty **net** over any stretch is 1,675 units. Every cycle can look reasonable and still fail this test. Check the largest excursion in either direction, including the ends of individual half-cycles.

| Experiment | Required reversible range, mAh/g S | Excess above 1,675 | First failing cycle |
|---|---:|---:|---:|
| [Yang et al.](https://doi.org/10.1038/s41467-026-70598-7) Fig. 6c, 35 rate-test cycles, measured discharge and charge | 1,183 | 0 | — |
| Fig. 6d, 120 cycles at 0.1 C, primary reading | 2,425 | 750 | 68 |
| Same, allow every efficiency ±1 percentage point | ≥2,020 | ≥345 | 89 |
| Same, weakest of eight readings allowing every efficiency ±0.5 point | ≥1,844 | ≥169 | by 106 |
| [Zhao et al.](https://doi.org/10.1038/s41467-024-52949-4) Fig. S39a, borate Mg@BP with sulfur, primary reading | ≈2,294 | ≈619 | 27 |

The Yang interval runs from the **start of charge 3 through the end of charge 119**. Its 2,425 mAh/g net charge exceeds sulfur's nominal limit by 45%. The entire record's net charge is only 1,832. With ±1 point, even the full-record minimum drops below 1,675, while the interval still crosses it. Neither the first nor the last state must be known. This tests charge that **cannot be explained solely** by the measured current driving S⁰ ⇄ S²⁻. The 750 is cumulative over many cycles. It does not imply loss of 45% of sulfur, nor does it identify a particular shuttle or electrode.

The 120-cycle G2 experiment also used iodine. At its reported loading, crediting all iodine reduces the primary excess from 750 to **282 mAh/g S**. A ±0.696-point efficiency allowance or a different cycle ordering can now remove it. Treat this as a weaker test than the direct G3 curves. [Iodine stress tests](iodine.csv).

Three checks determine what we can claim.

* Yang defines efficiency as charge/discharge. The eight readings allow either efficiency direction, either capacity label and either ordering within a pair. All eight fail when the efficiencies can move by 0.5 point. At ±1 point two interpretations can pass. In the primary reading, ±1.8542 points can explain the crossing with fixed capacities. [Full sensitivity and exact threshold](windows.csv).
* Zhao gives discharge capacity. Assuming the same discharge/charge convention as in their CuS methods, the last cycle alone changes the decision. The inferred charge for cycles 2 and 5 differs sharply from the neighboring profile panel. Reversing the ratio can remove the failure. **Treat this as a data check only.** The 120-cycle result does not require Zhao's efficiency convention.
* The published tests use different chemistries, rates and histories. A raw signed current and time log with a sulfur assay and independently calibrated charge channels could settle the arithmetic. Blank electrolyte, carbon and mediator controls, followed by paired sulfur speciation and metallic Mg inventories at the two interval ends, would test which process actually closes the balance.

## How much voltage must the support buy?

Using the [original CuS masses](../METHODS.md), the two coatings plus negative current collector total 22.602 mg/cm² for Mg@BP. With a hypothetical 50 µm foil the corresponding figure is 15.95. At equal mean discharge voltages the heavier support needs 1.417 times the delivered charge on this basis.

| Zhao nano-CuS comparison | BP/foil discharge | Mean voltage ratio needed against 50 µm foil | Against 100 µm foil |
|---|---:|---:|---:|
| 50 discharges each | 1.839 | 0.771 | 0.499 |
| 200 h, conditional | 1.133 | 1.251 | 0.809 |
| 400 h, conditional | 1.139 | 1.244 | 0.805 |

The 400 h row compares 23 and 35 completed discharges and any partial delivery, assuming both directions at 50 mA/g with no pauses. At equal voltage, adding **31.8 mg/cm²** equally to both stacks would restore parity against the 50 µm case. Extra inactive mass can make the relative ranking look better while both batteries get worse. The physical 50 µm comparator comes from Yang's sulfur pouch. Its performance in the CuS test is unknown. [Rates, idle time, alignments, 25 µm stress and mass sensitivity](deadlines.csv).

## Which architecture merits a test?

In Yang's **separate** three-electrode Mg–S data, the central discharge interval attributes only **76 mV** to Mg stripping and about **331 mV** to Mg deposition on charge. Crediting both to discharge would greatly overstate the opportunity. Even removing the full stripping drop raises discharge energy by just **6.85%** under fixed profiles. Transferring that percentage to the authors' single-layer 490 mg mass ledger fails to cover the **15.03%** added by replacing their Mg foil with the nominal Cu-supported Mg@BP. A capacity or longevity benefit would have to help. [Support and reference uncertainty](support.csv).

We would test a thin freestanding BP film with sparse conductors against **both** thin foil and full Cu support, first within one compatible chemistry. The [electrical design screen](DESIGN.md) includes a separate bus, contact losses, a strong 25 µm foil challenge and an equal-Mg foil limit. In the favorable thin-film case, only 4.45 mg of uncounted mass could consume the calculated remaining margin against 25 µm foil. The published film is real. Its loaded resistance, mass, retention and compatibility at pouch scale remain open.

Yang's pouch itself needs a provenance check. Fig. 6f's tenth discharge integrates to about **24.8 Wh/kg** of the tabulated layer. The workbook pair labeled 10 yields 29.0, and matches the plotted fifth cycle much more closely. The authors give 22.87 from a tabulated capacity and 1.1 V. The collector dimensions introduce a separate uncertainty. [Audit](METHODS.md) · [Competing mass ledgers](pouch.csv). None is a packaged-cell measurement.

## Reproduce

These checks use Python 3.12 and the standard library offline.

~~~sh
python3 -B test_comparison.py
python3 -B study.py
python3 -B figure.py
~~~

`study.py --write` regenerates seven CSVs from [Yang aggregates](yang.json) and [Zhao aggregates](zhao.json). Use `figure.py --write` to update the graphic. To rebuild the aggregates, place the seven non-patent entries in [sources.csv](sources.csv) in an external folder under the cache names or URL basenames. Patent PDFs are optional. Use openpyxl 3.1.5, NumPy 2.3.5, Pillow 13.0.0 and PyMuPDF 1.26.6 for the pinned artwork extraction. Raw replay checks SHA-256 first.

~~~sh
python3 -B replay.py /path/to/cache
F18_COMPARISON_SOURCE=/path/to/cache python3 -B test_comparison.py
~~~

Multiple cache paths are accepted as separate command arguments or a colon-separated environment variable on Linux. Only `replay.py --write` replaces aggregates. The extraction depends on figure order, rendering and worksheet layout. Inspect any changed source before updating.
