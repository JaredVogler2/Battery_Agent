# Checking the source measurements

**31 December 2026** · [Endpoint data](source_endpoints.csv) · [Audit program](source_check.py)

## Original experiment and rights

J. Ying, G. Liu, B. Wang, Y. Yang, L. Li, L. Deng, G. Li, X. Zhou, Z. Zou and Y. Wang. [A unified lattice–surface engineering strategy stabilizing oxygen redox in Li-rich cathodes for all-solid-state batteries](https://doi.org/10.1126/sciadv.aei9538). *Science Advances* **12**(44), eaei9538 (28 October 2026). [Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC13715697/).

The original team synthesized and tested the materials, published the comparison and discussed both the different responses to washing and a possible penalty from the thick coating. Their interpretation includes changes in transport and surface chemistry. We introduce the unchanged-charge comparison to isolate how much the mass denominator alone could explain.

Copyright © 2026 the authors, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). This project transcribes selected reported quantities, estimates values from the plots and calculates new comparisons. It does not redistribute either PDF, the XML or the figure images. Check rights before reusing protected source material, especially for commercial use.

## Evidence and limits

| Location | What can be checked | What remains unknown |
|---|---|---|
| Main paper, pp. 8–10, Materials and Methods | The precursor charge is 6 wt% relative to starting LRMO. C-LRMO was collected after sintering. W-LRMO@Spinel received the final water treatment, separation and vacuum drying. Washed-LRMO received a wash directly from pristine LRMO. | No paired dry yields or complete inventory of filtrate, vessel deposits and fines is available here. The two paths also differ in coating and heat history. |
| Main paper, p. 10 and Figs. S16 and S17, supplement PDF pp. 17–18 | Both panels show initial profiles at 0.2 C, 25 °C, 50 MPa, 7.64 mg/cm² with Li–In. The paper defines 1 C as 200 mA/g, giving nominally 40 mA/g. Voltage is plotted against Li⁺/Li. | The common conditions apply at the panel level. The figures do not supply per-cell balance records, tester logs, allocation or replicate distributions. |
| Main paper, pp. 3 and 10 and Table S2, supplement PDF p. 32 | All three rows match the [transcription](../../projects/frontiers/oxygen/validation/redox/wash_icp.csv). C-LRMO and W-LRMO@Spinel give Li of 1.196 and 1.175 and W of 0.0171 and 0.0125, respectively, each normalized to Mn of 0.540. | Mn normalization alone says nothing about total Mn recovery. Ni and Co also change. Absolute transfer and assay covariance cannot be recovered from these ratios. |
| Main paper, p. 5 and supplementary Figs. S15–S17 | The study already evaluated precursor dose, the unwashed coated sample and the plain wash. | Comparing one 0.2 C first discharge with another cannot establish long-term stability, a population effect or an isolated causal effect of W. |

**What does one gram mean?** The nominal composite contains powder, Li₃InCl₆ and carbon nanotubes in a 60:37:3 mass ratio. A 10 mg specimen contains 6 mg powder. The 10 mm die gives 6/(π × 0.5²) = 7.6394 mg/cm². This agrees with the plots' stated loading and supports interpreting the denominator as the cathode powder. Confirm that each gram in the two plotted capacities includes the complete tested powder, including any passive residues. A common multiplicative rescaling cancels from the ratio. Different corrections for residues or different actual currents per active mass can change its interpretation.

## Reading the endpoints a second way

The primary estimate uses [registered positions](../../projects/frontiers/oxygen/validation/redox/wash_anchors.csv) on rendered plots. An additional check reads the embedded rasters from the supplementary PDF directly. The program detects each frame from dark lines covering more than half the image height or width. The median left and right columns define 0 and 300 mAh/g. Within the frame, take the median horizontal position for each trace colour on each of the last 3, 6 or 12 scan lines above the bottom border. Convert the median of those positions to capacity. The existing reading coordinates enter only after extraction.

| Figure and powder | Trace | Rendered estimate (mAh/g) | Native raster, last 6 rows (mAh/g) |
|---|---|---:|---:|
| S16 · LRMO | Blue | 150.00 | 150.00 |
| S16 · C-LRMO | Orange | 160.53 | 160.62 |
| S16 · W-LRMO@Spinel | Red | 183.68 | 183.90 |
| S17 · LRMO | Red | 150.00 | 150.07 |
| S17 · Washed-LRMO | Blue | 96.13 | 96.34 |

The two treated endpoint medians stay at the same values across the three scan depths. The native estimate requires **12.66% loss** for unchanged total charge versus **12.61%** from the primary readings. Over all 15 comparisons the largest shift was 0.220 mAh/g rounded up. The [existing colour check](../../projects/frontiers/oxygen/validation/redox/wash_check.csv) also reproduced all 111 visible positions within its local search windows when rerun against the downloaded PDF. It excludes eight obscured C-LRMO positions.

These readings share the same published plots. Their agreement checks coordinate extraction. It does not measure experimental uncertainty, prove the assumed reading limits or replace raw profiles. The final coloured row only approximates the physical cutoff.

## A dose check independent of the ICP ratios

Read the stated precursor formula (NH₄)₁₀H₂(W₂O₇)₆ as H₄₂N₁₀W₁₂O₄₂. The formula mass is 3060.444 g/mol using H 1.008, N 14.007, W 183.84 and O 15.999. With Li 6.94, the Li₂WO₄ formula mass is 261.716 g/mol. If the nominal precursor supplies all W and even the W still seen after washing is counted as potentially removable, the largest equivalent salt mass from 6 g precursor per 100 g starting oxide is

~~~text
6 × 12 × 261.716 / 3060.444 = 6.15713 g.
~~~

The primary ±5 pixel comparison gives a minimum loss fraction of 1 − 157.5/169.5 ≈ 0.07079646. For the entire W dose to supply this fraction as salt, the dry pre-wash mass would have to be at most **86.97 g per 100 g starting oxide**. This is a threshold on the pre-wash mass, distinct from the fraction recovered in the wash. Neither yield was measured here. Hydration of the nominal precursor would reduce its W content per gram. The calculation assumes no additional W supply and does not cover other lost material.

## Repeat the audit

These three files were downloaded from the public PMC archive and checked on 31 December 2026. The XML and supplement agreed byte for byte with the earlier archived input hashes. Use the linked versions with the filenames below, all in one directory.

| Original | SHA-256 |
|---|---|
| [PMC13715697.1.pdf](https://pmc-oa-opendata.s3.amazonaws.com/PMC13715697.1/PMC13715697.1.pdf) | `dd7bfcec1abf45eef8f106bdc450c740fe5dcd70eca47b4bc0d4fdcc1cb97310` |
| [PMC13715697.1.xml](https://pmc-oa-opendata.s3.amazonaws.com/PMC13715697.1/PMC13715697.1.xml) | `7098471870c305ce6fe314853be9050c363169034eb32d0f8792c1a84b6da9b2` |
| [sciadv.aei9538_sm.pdf](https://pmc-oa-opendata.s3.amazonaws.com/PMC13715697.1/sciadv.aei9538_sm.pdf) | `a15f8e746ab9a78e9e6ce0d617bbf9977439c017e248409e3a5625e0ae58ac77` |

From the repository or extracted review package root, the first command uses the standard library to check the endpoint table, plot scaling and dose calculation. The second also checks all file hashes, selected methods in the XML and the three Table S2 rows. It recomputes the native-image estimates and compares them to the supplied table. Tested with Python 3.12.14, PyMuPDF 1.26.6 and NumPy 2.3.5. Add `--write` to the second command only to replace the native endpoint table.

~~~sh
python3 -B -S manuscripts/tungsten-balance/source_check.py
python3 -B manuscripts/tungsten-balance/source_check.py /path/to/originals
~~~
