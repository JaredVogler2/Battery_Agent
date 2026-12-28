# F17 source audit and reproduction

[Main results](README.md) · [Before the first series](plan.md) · [Before the Ham check](transfer-plan.md) · [15 original file addresses and SHA-256 digests](source.py)

The two dated logs record exploratory decisions before reading particular series. They were not independently registered. The Lee ten-cycle comparison, NCM substitution, Kim and Graf analyses, error ranges, reserve targets and redesigned stack were developed with results visible. No confidence intervals or independent replications are implied.

## Reproduce

Run in this folder using Python 3.11+. Offline tests use the standard library.

~~~sh
python3 -B test_validation.py -v
python3 -B run.py
python3 -B budget.py case.json
~~~

To audit original sources, install NumPy, Pillow, openpyxl and PyMuPDF (imported as fitz) in an isolated environment. Internet access to the public source servers is needed only for initial download. The loader stops on changed bytes except for the IOP article. IOP regenerates the cover on download. For that paper it also accepts the pinned digest of whitespace-normalized text on pp. 2–10 using PyMuPDF 1.26.6. A cached file with the listed digest is also accepted.

~~~sh
export F17_SOURCE=$(mktemp -d)
python3 -B source.py "$F17_SOURCE" --fetch
python3 -B test_validation.py -v
~~~

After intentional changes the regeneration commands are as follows.

~~~sh
python3 -B source.py "$F17_SOURCE" --write
python3 -B run.py --write
python3 -B figure.py
~~~

No original article, workbook or micrograph is redistributed. The source audit re-extracts three published series and the Lee branch endpoints, checks selected anchors against the source rasters, and verifies digests. Manual reading, assignment of figures to cells, model assumptions and interpretation require human review. CSV rounding in generated tables is to nine significant digits for computational replay only. Numeric precision is limited by each source.

## Published sources and changes

1. Zhang et al., [Silicon-based all-solid-state batteries operating free from external pressure](https://doi.org/10.1038/s41467-025-56366-z), Nature Communications (2025), [PMC11761052](https://pmc.ncbi.nlm.nih.gov/articles/PMC11761052/). Main Fig. 2, source workbook sheets Fig. 5e and Fig. 5f, SI Fig. 16 and author replies, especially response to the N/P question and Table R2, p. 38. We extracted charge, capacity and efficiency, compared overlaps, summed trajectories and recalculated mass and volume budgets.
2. Lee et al., [Decoding Electro-Chemo-Mechanical Coupled Failure in Silicon Monoxide-Based Anodes via Operando Pressure Monitoring for All-Solid-State Batteries](https://doi.org/10.1002/advs.78812), Advanced Science (2026), [PMC13771295](https://pmc.ncbi.nlm.nih.gov/articles/PMC13771295/). Fig. 5 (PMC asset g001) and SI Figs. S18, S20. We digitized markers and branch endpoints, compared nominal ratios and calculated density requirements.
3. Ham et al., [Overcoming low initial coulombic efficiencies of Si anodes through prelithiation in all-solid-state batteries](https://doi.org/10.1038/s41467-024-47352-y), Nature Communications (2024), [PMC10998844](https://pmc.ncbi.nlm.nih.gov/articles/PMC10998844/). Methods, Figs. 4–6, SI S11 and published peer review. We read coordinates, integrated curves and tested alternative normalizations and stack budgets.

The authors of these three open articles provide them under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Check original notices for individual supplementary or third-party items. No endorsement implied.

4. Kim et al., [Pushing the Limits: Maximizing Energy Density in Silicon Sulfide Solid-State Batteries](https://doi.org/10.1002/adma.202502300), Advanced Materials (2025), [DOE OSTI author manuscript](https://www.osti.gov/biblio/2575388). Figs. 2–4 and Table 1, method, interpretation of Fig. 6f and XPS discussion. We report independently computed quantities, numerical readings and an original graphic. The manuscript is copyrighted. It was inspected directly. The reference to SI S10 describes the authors' main-text report of that experiment.
5. Graf et al., [Effect and Progress of the Amorphization Process for Microscale Silicon Particles under Partial Lithiation as Active Material in Lithium-Ion Batteries](https://doi.org/10.1149/1945-7111/ac4b80), J. Electrochem. Soc. (2022), Table I, equations 1–3 and the discussion of Fig. 8. Factual first-cycle inputs in the analysis are manually transcribed. The article carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). No figure, adapted illustration or original table is included.

Discovery through SciSpace included [Ham](https://scispace.com/papers/overcoming-low-initial-coulombic-efficiencies-of-si-anodes-44t7gpfp7p?utm_source=chatgpt&utm_medium=tool), [Kim](https://scispace.com/papers/pushing-the-limits-maximizing-energy-density-in-silicon-dul2n2g07n0h?utm_source=chatgpt&utm_medium=tool), [Jing](https://scispace.com/papers/high-performance-sheet-type-sulfide-all-solid-state-1qy7rwefe1m8?utm_source=chatgpt&utm_medium=tool) and [Hu](https://scispace.com/papers/fusion-bonding-technique-for-solvent-free-fabrication-of-all-4xjxwgse75?utm_source=chatgpt&utm_medium=tool). Sources used for quantitative analysis were inspected independently. The design note identifies abstract-only comparisons.

## Extraction notes

- **Zhang.** [Source rows](cycles.csv) give specific discharge in mAh/g of LCO and CE in percent, by N/P label times ten, plus independently labeled charge in the overlapping sheet. The absolute discrepancy between that charge and capacity divided by CE is <0.10 mAh/g. Use the reported 20 mg/cm² LCO for conversion. Treating 5+5 and 10+10 mg as the total negative per cell follows Methods and Table R2. The surrounding response text also uses mg/cm². Do not mix areal and absolute masses without an area.
- **Lee.** [Pixels](pixels.csv) use zero-based positions from the upper left of embedded TIFFs 18 and 20 in the original DOCX. S20a spans x=160–669 for 0–1000 mAh/g. S18b spans 605–945 for 0–4 mAh/cm². Endpoint masks and two manually located S18a marker centers are in [source.py](source.py). S18a y=306–52 represents 0–200 mAh/g. Use ±3 px on measured coordinates, ±1 on origins and ±2 on spans independently. The [Fig. 5h filled markers](lee25.csv) use y=547–390 for 0–200. ±3 µm on allocated sections is a separate assumed stress.
- **Ham.** [Manual landmarks](ham.csv) identify the axis type and calibration. SI S11 uses source PDF p. 14, embedded 1247 × 516 color raster and mask. Charge and discharge endpoint stress uses ±3 px, ±1 on origin and ±2 on span. Figure 4a is normalized only. The 4 mAh/cm² design value is illustrative for it. NCM in Fig. 5b lacks an established active mass here, so the output states the maximum allowable active mass instead. Methods specifies 5 mg Si per cell excluding the Li addition and a 10 mm holder. The Fig. S11a 22 mg charge reads about 4.50 mAh/cm² against 3.7 theoretical in text. Panel b gives 3.48 mAh total, close to panel a's 3.53 using the 10 mm area. The two higher loadings' area and mass readings also agree within 2%. These panels are two normalizations, not replicates.
- **Ham integration.** Sparse [S11a](s11.csv) and [NCM Fig. 5b](ncm.csv) discharge landmarks are manually read in source pixels, including approximations at curve crossings, initial drop and cutoff. S11 uses y=430–60 for 2–4.5 V. NCM uses 839–598. The source audit checks S11 endpoints and visible discharge landmarks after x=179. The remaining hand selections are preserved for review. For the 57 mg dry LCO example the in/out reading is 10.56/10.08 mAh/cm². Its 28.19 mWh would require about 119.4 mg total for 236 Wh/kg or 379 µm overall for 947 Wh/L. Even without other positive ingredients or foils, retaining the Methods' 75 mg separator would give at most 211 Wh/kg under high plot stress. The authors explicitly assumed a 30 µm separator. [Integrated results](integrated.csv) · [All host checks](transfer.csv)
- **Kim.** [Kim landmarks](kim.csv) use embedded images 176 and 186 on manuscript pp. 10 and 12. Fig. 3a x=107–554 for 0–12 mAh/cm², y=408–83 for 2–4.5 V. Fig. 4a x=108–572 for 0–14, y=392–36 for 2–4.5. [Color checks](kim_source.py) include charge endpoints x=513, 520. The 50 °C discharge has a short occlusion near x=305. [Long traces](kim_markers.csv) use one median row per visible column in fixed discharge bands, **not** recovered individual cycles. Fig. 2d and Fig. 3b have different image widths. One missing 3b column is omitted. Compare equal fractions of horizontal extent over the first 500 nominal cycles. Fig. 2b and 4b use discrete marker medians. Use ±4 px on row, ±1 on origin and ±2 on span. Time registration, clipping, load uncertainty, between-specimen variability and unmeasured voltage changes are outside those allowances.
- **Energy stress.** [Quadrature](transfer.py) uses linear interpolation between anchors for the central integral. Assume voltage decreases between anchors. Lower and upper step sums use respectively right and left voltages. Moving every internal knot and final charge toward smaller capacity minimizes the integral for descending nonnegative steps. The opposite shift maximizes it. Use ±2 px horizontal (Kim ±3), ±4 px vertical, ±1 px axis zero and ±2 px axis span. The high initial upper bound is the 4.5 V plot edge. The last anchor is at 2 V. These ranges allow calibration and plot-reading error. They do not cover arbitrary departures between knots, branch misassignment, different cells, or data acquisition errors.
