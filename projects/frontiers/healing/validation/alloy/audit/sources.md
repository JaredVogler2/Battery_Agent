# Source audit and reproduction

[Results](README.md) · [Marker extraction](extract.py) · [Analysis](audit.py) · [Tests](test_audit.py)

This retrospective reanalysis preserves calculated numbers and narrow transcriptions from primary documents. All sample preparation and physical measurements are credited to their original authors. Calculated ranges are deterministic sensitivity checks. They exclude unknown experimental variance.

## Patent and its comparison

Takuya Matsuyama, Toyota Jidosha Kabushiki Kaisha, [US12308382B2, All-solid-state battery](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12308382), May 20, 2025. [US20220173431A1](https://patents.justia.com/patent/20220173431), June 2, 2022. The U.S. specification and application share the experimental account. Section 1.1 gives the oxide, protective treatment, electrolyte, carbon and mass recipes. Section 3 supplies the two-terminal procedure and [Table 1](../table1.csv). Table 1 calls the endpoint the discharge capacity of the positive electrode. We take the nominal positive active material as denominator. The final coating assay and per-cell masses remain unknown.

The optional Fig. 5 cross-check uses grant PDF p. 6 at its native 2560 × 3300. In two 49-pixel windows take median row and column indices with over 21 dark pixels across the symbol. Columns 640 to 2017 cover 0 to 100%. Rows 2172 to 1333 cover 0 to 250 mAh/g. The two results are about (11.91%, 195.6) and (12.64%, 214.2). Marker widths exceed the difference in horizontal position. Table 1 has priority for the numerical test. The figure offers a transcription check only.

The grant lists Japanese priorities 2020-197154 and 2021-123559. Attempts to recover a separate ratio series through public family and inventor records did not establish an independent measurement. The Japanese dossiers were not verified. The U.S. title page, priority entries, application, figure and grant are counted as one source. This audit does not assess claim scope or novelty.

## Positive electrolyte control

Valerie Siller, Linfeng Xu, Laurent Castro, Aurélie Guéguen and Mario El Kazzi, [Electrochemical and Mechanical Evolution of Sulfide-Based Solid Electrolytes](https://doi.org/10.1002/smll.202508796), Small 21, e08796 (2025). [PMC12632433](https://pmc.ncbi.nlm.nih.gov/articles/PMC12632433/) · [SciSpace](https://scispace.com/papers/electrochemical-and-mechanical-evolution-of-sulfide-based-1yiajdvzqlej?utm_source=chatgpt&utm_medium=tool).

The 80:20 Li₃PS₄ to vapor-grown carbon fiber electrode gives 86 mAh/g on the initial high-voltage CV sweep (Fig. 1c, SI Fig. S1). Here CV means cyclic voltammetry. Operando XPS step 1 gives 149 mAh/g, 96% by 3.4 V (Figs. 2–3, SI Fig. S3a). Both normalize by Li₃PS₄. In the source the potentials are on the Li/Li⁺ scale. The subsequent steps to 2.4 V and back show little activity. The later reduction to lower potentials shows a different response. We credit no automatic return of oxidized electrolyte charge. Only the hypothetical transfer of its released lithium to cathode vacancies is tested. Positive-electrode losses and negative-side losses must be separately resolved.

The [calculation](electrolyte.csv) keeps a fixed 0.239/1.5 g/g positive-electrolyte ratio, applying the four active-mass conventions from the [parent study](../) only to the negative/positive ratio. Li, Si, S, P, I and Br molar masses are 6.94, 28.085, 32.06, 30.973762, 126.90447 and 79.904 g/mol. One mole of electrons is 96485.33212/3.6 mAh. The formal amount of Li₃PS₄ per precursor batch is twice the smaller of the Li₂S moles divided by three and P₂S₅ moles. None of the mass allocations is a characterization of the milled electrolyte.

## Silicon response control

So-Yeon Ham et al., [Overcoming low initial coulombic efficiencies of Si anodes through prelithiation in all-solid-state batteries](https://doi.org/10.1038/s41467-024-47352-y), Nature Communications (2024). [PMC10998844](https://pmc.ncbi.nlm.nih.gov/articles/PMC10998844/) · [SciSpace](https://scispace.com/papers/overcoming-low-initial-coulombic-efficiencies-of-si-anodes-44t7gpfp7p?utm_source=chatgpt&utm_medium=tool).

* Fig. 4, PDF p. 4, raster 91, 1500 × 599. The four efficiency labels are transcribed. Use the normalized discharge axes from column 145 to 730 and rows 498 to 18 for 2.0 to 4.5 V. The two plotted curves at nominal Li/Si 0 and 0.25 are black and magenta. The authors use 75 MPa, room temperature, C/20 and a LiCoO₂ positive. The panel reports normalized capacity and does not establish identical absolute first-charge amounts.
* For a chosen normalized Si capacity $q$, let $a$ be the unknown ratio of the reference charge on the 0.25 curve to that on the Si curve. Compare the latter at $q$ to the former at $q/a$. [Markers](ham_markers.csv) record minima and maxima of per-column row medians over the full registration bands. Expand both x ranges by two pixels on each side after floor and ceiling. Add independent ±2 rows per curve and ±1 row at each voltage tick. The comparison assumes that registration uncertainty is multiplicative and checks the displayed polyline columns. It does not cover arbitrary warping, different charge origins or sample variance.
* Fig. 3a, raster 90. Steady current rows near columns 445–551 are approximately 433, 294, 187 and 165. The logarithmic current axis runs from 100 to 0.0001 mA/cm² at rows 22 and 441. The highest nominal conductivity label reads 1.8 × 10 S/cm. The unit stress takes ±3 rows on current and ±1 on endpoints. Compare the applied voltage annotation with Methods. The resulting length is what a uniform through-plane interpretation would require. Actual polarization geometry, effective current-bearing area and calibration are not assumed known.

## Six full cells with measured first inputs

Yusuke Abe, Ippei Saito, Masahiro Tomioka, Mahmudul Kabir and Seiji Kumagai, [Effects of Excessive Prelithiation on Full-Cell Performance of Li-Ion Batteries with a Hard-Carbon/Nanosized-Si Composite Anode](https://doi.org/10.3390/batteries8110210), Batteries 8, 210 (2022). [Akita record](https://air.repo.nii.ac.jp/records/5942) · [Publisher HTML](https://www.mdpi.com/2313-0105/8/11/210) · [SciSpace](https://scispace.com/papers/effects-of-excessive-prelithiation-on-full-cell-performance-3gn6n9bh?utm_source=chatgpt&utm_medium=tool). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

* Sections 2.4–2.5 and 3.3–3.4, [Table 2 inputs](abe.csv), Figs. 1 and 5. NCM523 positive, 80:20 hard carbon to nanosilicon negative, organic electrolyte. Electrochemical prelithiation on Li metal in a separate cell, disassembly, assembly into a full cell and aging at 70 °C for about three hours. Inputs to prelithiation include side reactions. The 0.1 C full-cell test uses 2.5–4.2 V. Half-cell lithiation uses a 0 V lower cutoff against Li. The test histories and effective anode rates differ. Table 2 reports positive thickness from 38 to 60 µm and negative thickness from 70 to 88 µm. The changes in RL113 are particularly large.
* Table 2 gives design capacities $C_C$ and $C_A$, calculated with 150 and 530 mAh/g, and measured prelithiation capacity. Thus active masses are $C_C/150$ and $C_A/530$ grams. First-charge and discharge endpoints use **positive** grams. Composite normalization of combined negative input uses **negative** grams. The area check uses 15 mm disks and the two reported active loadings. Even if cathode and anode areas differed slightly, Table 2’s own capacities supply the first normalization. We treat 150 and 530 as design conventions.
* Fig. 5, native image 248, 1141 × 1401 on p. 9. Read the horizontal extent of the shaded band for RL0 and the rightmost colored pixels adjacent to the upper and lower voltage endpoints for the other cells. Panel e supplies an independent rendering of each ratio. [Marker table](abe_markers.csv) includes the calibrations. Endpoint stress ±3 pixels, zero and 250 ticks ±1 pixel. The printed mAh quantities get ±0.005 mAh and the stated efficiency ±0.05 point. RL0 pre-input stays zero.
* Fig. 1a, image 120 on p. 4. The first green lithiation trace reaches column 432 near zero V, with 0 to 900 mAh/g at columns 70 to 516. Stress the endpoint by ±6 pixels and ticks by ±1. This measures the first cycle directly. The 531 mAh/g result in Fig. 3 is third-cycle extraction. Neither empirical quantity fixes a theoretical maximum.

## Reproduce

Ordinary tests use Python 3.12 and the standard library. Run from this directory.

```sh
python3 -B audit.py
python3 -B test_audit.py -v
```

The optional checks use PyMuPDF 1.26.6, NumPy 2.3.5 and Pillow 13.0.0. Store the four linked paper files outside the repository with the filenames below. The grant is a separate optional path.

| Input | SHA-256 |
|---|---|
| [h5d.pdf](https://air.repo.nii.ac.jp/record/5942/files/riA_2022_21.pdf?download=1) | `44e6fdcd994bbdfc9925a10599489ea31f99482ed9b84dc82c41298edd631b14` |
| [n.pdf](https://pmc-oa-opendata.s3.amazonaws.com/PMC10998844.1/PMC10998844.1.pdf) | `12ab775b1d70d6afa7a1570a370fca3be2361cb6d74b9030720596ab2ec48a7d` |
| [s1.pdf](https://pmc-oa-opendata.s3.amazonaws.com/PMC12632433.1/PMC12632433.1.pdf) | `bb2d21b13662ed5f9e4bf4340330c6b8867b92e15798b24c53521cee9c6f2369` |
| [s1s.docx](https://pmc-oa-opendata.s3.amazonaws.com/PMC12632433.1/SMLL-21-e08796-s001.docx) | `34e55a565a32a42e0d5150d5e518bc49019ee9ab2e8f0fa2c52476b2edd90fa5` |
| [Grant PDF](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12308382) | `4af71078384b5f656b505bf570f97ff1d7f9a3d9429ea7ddc33700b773745d07` |

```sh
export F17_ALLOY_SOURCE=/path/to/four/paper/files
export F17_ALLOY_GRANT=/path/to/grant.pdf
python3 -B test_audit.py -v
```

The tests reproduce the two numerical marker files, check the electrolyte capacity and its normalization, and optionally read the grant drawing. To rebuild the marker files run `python3 -B extract.py` with the environment set, then rerun the analysis. The source Table 2 transcription, composition recipes and figure annotations also warrant manual inspection. Decimal places retained in generated tables reflect computation rather than experimental precision.
