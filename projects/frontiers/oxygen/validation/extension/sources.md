# F19 extension source audit and reproduction

[Study and design decision](README.md)

## Primary experiments

**Munsoo Song et al.** [Enhancing the longevity of lithium-manganese-rich layered oxides by promoting oxygen redox reversibility](https://doi.org/10.1038/s41467-026-76366-x), *Nature Communications* (2026). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13534720/) · [Supporting figures](https://pmc-oa-opendata.s3.amazonaws.com/PMC13534720.1/41467_2026_76366_MOESM1_ESM.pdf) · [Source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13534720.1/41467_2026_76366_MOESM3_ESM.xlsx).

The authors' commercial-format graphite pouches use Li₁.₁₄Ni₀.₃₁₂Mn₀.₅₄₄Co₀.₀₀₄O₂, a ceramic-coated polyethylene separator and 1.2 M LiPF₆ in EC/EMC/DEC (20/70/10 by volume) with 0.5 wt% each vinylene carbonate and propane-1,3-sultone. They report a negative-to-positive capacity ratio of 1.07. See their methods on cell specifications, results on voltage regulation and scale-up, Figs. 3–4, 7 and S12, S33. The authors' spectroscopy motivates testing a low discharge limit. Oxygen state is not measured by this extension.

- **Song40.** Optimized formation at 35 °C over 2–4.55 V, then cycling at 25 °C, constant-current/constant-voltage charging to a 0.05 C taper and constant-current discharge. Methods give 40.9 Ah nominal, 0.33 C and about 11.7 A. Multiplying the first two does not give 11.7 A. We use the stated current for power and time and integrate energy independently of current. Main comparisons cover 4320 and 4330. Protocol 425200 has separate energy data through cycle 883.
- **Song1p5.** The results call these 1 Ah cells, the methods describe 1.5 Ah nominal stacks. We use the methods as the identifier and keep the positive-mass basis. The initial temperature for capacity balancing also differs between text and methods. Full-cell cycling is reported at 45 °C and 66 mA/g. The first plotted profile is after formation. The Fig. 4b endpoint capacities at cycle 150 (190.13 and 159.44 mAh/g) differ slightly from the article's cycling summary (188.7 and 160.6). Treat each curve as an observed example, without assuming it represents a population mean.
- **SongRHT.** Positive electrodes harvested from graphite cells, reassembled against Li with fresh electrolyte at 25 °C, tested over 2–4.6 V vs Li. The label 4320 or 4330 records prior aging history. These curves have a different voltage reference and cannot be used to size the converter. Omit the first 1 mAh/g of each reference discharge by common interpolation to bypass small initial capacity reversals in the end-of-life traces.

**Nengzhan Zheng et al.** [Upcycling spent layered oxides into high-capacity Li-rich materials for next-generation lithium-ion batteries](https://doi.org/10.1038/s41467-026-72531-4), *Nature Communications* (2026). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13385767/) · [Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13385767.1/41467_2026_72531_MOESM1_ESM.pdf) · [Source archive](https://pmc-oa-opendata.s3.amazonaws.com/PMC13385767.1/41467_2026_72531_MOESM4_ESM.zip).

**Zheng14.** First-cycle full-cell curves in Fig. 4f,g at 0.7 A over 2–4.8 V, with silicon–carbon and graphite negatives respectively. Methods report 30 °C and 0.8 MPa. Tables S6 and S7 list 4.99 mAh/cm² and a positive loading of 18.5 mg/cm². This is a separate material made from upcycled oxide. We use it to challenge the compression method at high loading and deep discharge. No inference about later-cycle tail energy is made from this pair.

Both articles state [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Consult the original terms, including third-party notices, for source reuse. The repository contains analysis code, calculated quantities and a new visualization of those quantities. It includes no source workbooks, source plots or sample-by-sample reproductions. No author endorsement or rights to commercial redistribution are implied.

## Workbook map and checks

[Source reader](source.py) uses zero-based column numbers. Each curve uses adjacent capacity and voltage columns. Skip the first three Song rows and the first two Zheng rows. Read numeric pairs, omitting blank padding. The source hashes below are SHA-256.

| Source | File | Digest |
|---|---|---|
| Song | `41467_2026_76366_MOESM3_ESM.xlsx` | `794eaa3c5caebd190f1993deb4d4f2de9497aebb9f975e7bc7f013e87cfaf2d5` |
| Zheng | `41467_2026_72531_MOESM4_ESM.zip` | `ea0551739f44171b5c89dd02ddd2db55712d0124daf286a195854eee2c291f77` |

| Sheet | Observations | Starting columns |
|---|---|---|
| Song `Supplementary Fig. 33` | 40 Ah, cycles 5, 50, 150, 400 | 4320 at 9, 12, 15, 18 and 4330 at 22, 25, 28, 31 |
| Song `Supplementary Fig. 33` | Positive-specific energy, all 400 cycles | Cycle and energy at 5–6 for 4320, 0–1 for 4330. The latter numeric columns are shifted from the headings |
| Song `Figure 7` | 425200, optimized formation, 883 cycles | Cycle and energy at 21–22 |
| Song `Figure 4` | Small full cells at cycles 1, 50, 150 | Charge 4320 at 47, 53, 59 and 4330 at 29, 35, 41. Discharge three columns later |
| Song `Supplementary Fig. 12` and `Figure 4` | Reassembled half-cell discharges at 50 and 150 | 4320 at 16 and 87, 4330 at 22 and 81 |
| Zheng archive `Source Date/Figure 4.xlsx` | `Figure 4f` Si–C and `Figure 4g` graphite | 0 for each concatenated profile |

**Integration.** S33 curve labels mention charge but include discharge in the same columns. Split there and in Zheng at the unique capacity drop exceeding 1 Ah. Retain acquisition order and reject decreasing capacity within a corrected branch. Where the first full-cell sample is at positive capacity, extend its voltage back to zero capacity. Omitting this bin would subtract at most 0.239 Wh per large-pouch discharge or 1.02 Wh/kg for small full cells. Repeated capacity at a pause contributes zero energy. [Voltage processing](voltage_profile.py) divides each linear segment at every voltage crossing in either direction. The Si–C trace switches sides of 3 V 17 times, so actual electronics should be checked for chatter, voltage drops and hysteresis. Use exact linear-profile integrals for energy and the moment, three-point Gauss quadrature for the nonlinear stage input. Independent midpoint and current balance tests check that quadrature. Energy units follow from Ah × V or mAh/g × V. Timing is inferred only for the constant-current large discharges.

**Cross-check on normalization.** Dividing integrated pouch Wh by reported Wh/kg in S33a gives implied positive masses moving from 226.34 to 220.07 g in 4320 and 226.81 to 225.89 g in 4330 from cycle 5 to 400. This is an unresolved inconsistency, potentially from varying specimens, sampling or normalization. The calculation cannot measure mass loss. In [comparisons.csv](comparisons.csv), `rescaled_high_gap_pct` multiplies each observed above-threshold energy share by the same-cycle S33a specific energy before comparing arms. This changes the unscaled −2.46% to +0.36% range into +0.12% to +1.04%. The [throughput](throughput.csv) totals use the specific-energy series as published. Each cycle index must appear exactly once. No correction, averaging or removal of outliers is applied.

**Engineering tables.** [measurements.csv](measurements.csv) includes the integrated quantities for all curves. In that file `high` means energy at or above the bus minimum. In [conversion.csv](conversion.csv) `high` is the upper bound on delivered energy. A zero in `discard_below_V` credits the whole trace down to the observed endpoint. A positive value excludes energy below that voltage. `deficit` is M and `stage_in` is W under the 85% model. [Sensitivity](sensitivity.csv) and [all-cycle calculations](cumulative.csv) use opposing scale errors by multiplying the modeled gain ratio by (1 − error)/(1 + error). The error at which the 5% target fails is given as a fraction. Negative values mean the bound already misses that target. Round-trip ratios use reported charging curves and omit charger losses, standby time and balancing. [Series mismatch](series.csv) evaluates each curve on the union of capacity knots, keeping the final voltage at duplicates, and stops at the first exhausted cell. The mismatch is constructed, with no independent pack measurements.

## Closest work and novelty limits

- [Arifiadi et al.](https://doi.org/10.1002/aesr.202400129) already distinguish activation and operating windows in lithium/manganese-rich graphite cells, including 4.5 and 4.3 V upper limits (abstract). Song directly establishes the deep discharge strategy in large pouches.
- [Anzola et al.](https://doi.org/10.1109/ACCESS.2020.2999062) review partial power architectures. [Qian Liu et al.](https://doi.org/10.1038/s41598-026-35857-z) report a 1.1 kW series converter with a 48 V bus and a 40–56 V battery. They report 14.3% of active power processed at full load. Their Fig. 23a peak of 98.15% is system efficiency in a charging test near equal bus and battery voltage. It cannot justify our active-stage efficiency assumptions or establish operation at 32 V.
- The contribution under examination is the combination of a loaded-voltage energy measurement, a bound on converter losses, and a test of whether an electrode advantage reaches the load. Concavity, voltage windows and series assistance are established. No claim of first invention, patentability or freedom to operate follows from this limited comparison.

## Reproduce

From this folder use Python 3.10 or later. Offline calculations and tests use the standard library. The optional workbook test used Python 3.12 and openpyxl 3.1.5.

```bash
python3 -B extension.py
python3 -B test_extension.py -v
```

For a full replay install openpyxl in your Python environment and use a cache outside the repository. The optional fetch downloads about 33 MB from the public links above, verifies both hashes and compares the calculated tables. Supplying the two files manually and omitting `--fetch` also works.

```bash
export F19X_SOURCE="$(mktemp -d)"
python3 -B source.py "$F19X_SOURCE" --fetch
python3 -B test_extension.py -v
```

To regenerate, run the source check with `--write`, then `python3 -B extension.py --write` and `python3 -B chart.py`. The test compares every derived table and the SVG, and verifies the raw-source summaries when the environment variable is set. Stored decimal precision supports deterministic replay and has no statistical interpretation.
