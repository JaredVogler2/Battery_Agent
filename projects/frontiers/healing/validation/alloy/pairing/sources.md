# Source trail and independent replay

[Study](README.md) · [Prior plan](plan.md) · [Physical controls](cycling.md) · [Pressure evidence](pressure/) · [High-loading evidence](loading/evidence.md)

Reviewed 28 December 2026. This exploratory study started after viewing the plots. The Wang route, continuous mixture bounds, lifetime comparison, pressure test and loading controls followed the [initial questions](plan.md). Tolerances are sensitivity choices. There is no blinded or independently registered outcome.

## Measurements used

**Lammi Terefe Kitaba et al.**, [Overcoming Chemo-Mechanical Instability at Silicon-Solid Electrolyte Interfaces in Solid-State Batteries](https://doi.org/10.1021/acsami.5c11621), *ACS Applied Materials & Interfaces* 17, 60411–60425 (2025), [full paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12598704/) and [supplement](https://doi.org/10.1021/acsami.5c11621.s001). Article and supporting information via ACS and PMC. The article names [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The digitized coordinates, new charts and calculations here credit Kitaba et al. and adapt the cited figures by reading, converting, smoothing and integrating plotted data. No source image is copied into this repository.

* Methods, pp. 60413–14. The authors use a 10 mm die, 100 mg Li₆PS₅Cl, 1.656 mg Si per disc, with total negative masses of 1.656, 2.76 and 3.00 mg. The last contains 1.8 mg Si–FG. The full-cell positive formulation is niobate-coated NMC811, electrolyte and carbon fiber in 75:23:2 mass proportions. In–Li is replaced with the positive in the full cells. The paper uses stainless steel collectors, 380 MPa powder compaction and 7 N m fixture torque. Torque alone does not supply running pressure. The [paired design](methods.md) uses different separator and collector masses.
* Fig. S12d–f, supplement p. 11, follows lithiation to about 6 mAh/cm² at 0.5 mA/cm². Use the **published Li voltage scale** despite the In–Li counter. The model uses 6 exactly. This is a separate experiment from Fig. 6 and Table S3 reporting 3499/2994 mAh/g Si for FG at C/20. Their nominal 1 C of 3500 mA/g with 2.1 mg/cm² gives 0.3675 mA/cm² at C/20. We cannot reconcile the stated 0.58 mA/cm² there with those inputs.
* Fig. S20a, p. 17, measured NMC811 against In–Li at C/20 from 2.5–4.3 V vs Li. Fig. 7a–f on p. 60420 and discussion pp. 60420–21 supply the full cell (2.4–4.2 V) and rate tests. Fig. S21 p. 17 gives the cycling series and 22.93 mg/cm² loading. Exact weights of individual cells are unavailable. Assume measured potentials refer to active material and the plotted traces represent the described experiments.

**Issei Sugiyama**, Toyota, [US12015153B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12015153), Figs. 5–7, Table 1 and cols. 12–14. Use the [reconstructed profiles](../positive/sources.md) for nominal Li₀.₇Mn₀.₅Ni₀.₂Co₀.₃O₂ and the materials with 0.1 Mn replaced by Al or Mo. Use Al and Mo directly from the digitized columns and O2 on the parent 0.2 mAh/g grid. These are 0.1 C liquid half-cells to 4.8 V and back to 2 V. The wording mentions 6 mg/cm², 45 µm and 2.4 g/cm³. The latter two multiply to 10.8 mg/cm². They may refer to different stages or boundaries. Neither supports 22.35 mg/cm² active. Do not infer a common pressure, solvent, current, exact loading or crystallography across studies.

**Wang et al.**, [Advanced Materials](https://doi.org/10.1002/adma.202508973), [source audit](art/verification.md). [Digitization](art/wang.csv) of Fig. 1g and Fig. S6b is credited to Wang et al., adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use the nominal 4 mAh/cm² external input and the endpoint readings $8(431-338)/(533-338)$ and $10(975-675)/(1079-675)$ mAh/cm² for subsequent and untreated electrical input. The negative was measured at 0.1 mA/cm². Its profile is combined with an oxide measured at a different current and in another electrolyte. Transfer of charge, formation loss and mechanical behavior remain unverified.

**Wubin Du et al.**, [ACS Energy Letters supporting information](https://doi.org/10.1021/acsenergylett.2c01637.s001), pp. 4, 6–7 and Table S1, p. 23. For one sulfide route the positive is coated with nominal 2 wt% LiNbO₃, then 425 mg coated particles with 75 mg Li₆PS₅Cl. A final 60:35:5 mixture of that material, more electrolyte and carbon gives approximately $0.60(425/500)(0.98)=0.4998$ active core by mass if fully retained. The 10 mg mix over a 10 mm disc then contains about 6.36 mg oxide/cm². The cell uses 100 mg solid electrolyte, In–Li and 15 N m torque. The test range is 2.0–4.8 V vs Li. LRCo10@5LN gives 245 mAh/g with 85% retention at 300 cycles at 0.5 C, and LRCo10@10LN gives 215 mAh/g with 83% at 1000 cycles at 0.5 C. These are separate rows and the initial capacities need not be at the long-cycle rate. Neither chemistry supplies a curve for the candidate. Only a **mass fraction scenario** is borrowed. [File check](../sources.py)

## How to repeat the readings

[extract.py](extract.py) includes source URLs, SHA-256 hashes, image numbers and coordinate conversions. All coordinates use the native image with origin at top left. In Fig. S12, object 70, follow the rising branch after the lower-left crossing and use the lower branch before it. Measure median rows of connected dark strokes column by column, using manual initial and end points and excluding the legend. In Fig. S20a, object 114, and Fig. 7a, object 593, use manual anchors along the first discharge through overlapping traces, scaling endpoints to the numbers in the paper. Fig. 7d–f uses [short readings](checkpoints.py) from the black C/20 lines on the same object. The result is [892 converted points](lines.csv).

[cycle.py](cycle.py) records manually read centers of the 150 Fig. S21 markers on object 115 and 150 Fig. 7b markers on object 593. Positions of first markers partly under efficiency squares and last markers at the right boundary are less certain. The source check verifies ink around each center in its series color. This only checks localization. Some markers overlap. The two plots provide a sanity check on scaling.

## Run

Use Python 3.11 or later. The regular suite regenerates 19 tables and two SVGs in memory. It uses the standard library and committed sibling inputs in [art](art/) and [positive](../positive/). Empty table fields indicate an unavailable comparison or unattainable finite threshold. Precision in the tables is for numerical audit.

~~~sh
python3 -B run.py
python3 -B figure.py
python3 -B test_pair.py -v
~~~

The optional optimization check uses SciPy. Separately, install PyMuPDF and Pillow to recheck the Kitaba PDFs, or point the tests at previously acquired copies. The fetch command downloads only missing files. Pass the folder containing the two originals named kit.pdf and intsi.pdf.

~~~sh
python3 -B verify_lp.py
python3 -B extract.py /tmp/kitaba --fetch
F17_PAIR_SOURCE=/tmp/kitaba python3 -B test_pair.py -v
~~~

Follow the linked [alloy](../sources.md), [positive](../positive/sources.md), [activation](art/verification.md), [pressure](pressure/) and [pouch](loading/evidence.md) instructions for the remaining independent replays. The primary files are not bundled.
