# How to verify the rate challenge

[Study](README.md) · [Analysis](rates.py) · [PDF extraction](extract.py) · [Pulse extraction](pulse.py) · [Diagram](figure.py)

This is an exploratory analysis of numerical observations in three public manuscripts. Rates, temperatures, the 126 mAh/g and 70% tests and the 3.10 V line were selected after viewing the materials. The SVG is an original mathematical reconstruction. No source figures or papers are redistributed. Literature discovery included SciSpace, Europe PMC and citation metadata. Numerical results use the original sources below.

## Materials and scope

**L — Yueyang Lan et al.** [Thermal Warning and Shut-down of Lithium Metal Batteries Based on Thermoresponsive Electrolytes](https://doi.org/10.1002/advs.202400953), Advanced Science (2024), [PMC11337062](https://pmc.ncbi.nlm.nih.gov/articles/PMC11337062/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Numerical points adapted by mask extraction, calibration and grouping. The 5LCST-5/5IL electrolyte is a thermoresponsive polymer in an ionic liquid mixture. Fig. 4 reports the ordinary rate series, with 140 and 120 mAh/g in the text. The authors describe cycling at 50 °C and an initial rest in the supplement. The history at each individual rate is unknown. The 0.1 C return median is 160.2 versus 164.0 initially. The text’s 164 on return could describe a single cycle.

Fig. 5e labels 0.5 C. The present early and late readings come directly from this graph. For 2, 6 and 12 h the profile endpoints are 58.6, 89.5 and 128.8 mAh/g versus 57, 88 and 125 in the article text. At 12 h the stressed image range is 127.0–130.5, so even a 1 mAh/g text allowance leaves the sources apart. The 24 h dashed trace is visible near 2.55 V at 132.1 mAh/g. Its observed partial charge provides a lower bound on terminal charge for a continuous discharge. No extrapolation was used. The red after-LCST profile appears near 15.4 mAh/g at cutoff while the article mentions 12. Keep [S11 percentages](../../README.md#source-and-clock-audit), text and Fig. 5e distinct. Fig. S15 is a different, transient event.

**Y — Yuewang Yang et al.** [Self-protecting aqueous lithium-ion batteries with smart thermoresponsive separators](https://doi.org/10.48550/arXiv.2203.09152), 2022, pp. 12–15, preprint Figs. 5b and 6c. [Journal version](https://doi.org/10.1002/smll.202203035) is a bibliographic lead. We used the preprint. The pouch cells pair lithium manganese oxide with carbon-coated lithium titanium phosphate and 1 M LiNO₃. In Fig. 5b blue marks the modified separator and red the hydrophilic comparator. The ordinate is mAh/g. A prose instance of mAh/mg at 4 C conflicts with that axis. Fig. 6c alternates between central block medians near 106.5, 0, 101.8, 0 and 97.8 mAh/g. Its unlabeled rate prevents a pre/post rate comparison. Small negative lower limits near zero reflect coordinate stress only.

**Z — Jianjun Zhang et al.** [Taichi-inspired rigid-flexible coupling cellulose-supported solid polymer electrolyte for high-performance lithium batteries](https://doi.org/10.1038/srep06272), Scientific Reports 4, 6272 (2014), [PMC4152750](https://pmc.ncbi.nlm.nih.gov/articles/PMC4152750/), [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Figs. 5a, 6a and electrochemical evaluation on p. 7. We report numerical facts only. The solid polymer includes poly(ethylene oxide), poly(cyano acrylate), lithium bis(oxalate)borate and cellulose. We use the blue and green observations common to both temperatures, excluding the black comparison from another paper, extrapolated smooth lines and the extreme 160 °C condition. The nearby text gives 134 and 118 mAh/g at 80 °C for 0.5 and 1 C. Fig. 5a gives 133.4 and 117.9. Fig. 6a gives 137.2 and 119.5. Both graph readings enter separate checks. We cannot establish matching cell identities, charge policies, cycle numbers or randomization. All capacities are read in the authors’ specific units.

## Image assumptions

All coordinates are zero based in intrinsic rasters extracted from fixed PDFs. The SHA-256 checks guard against re-pagination and changed image objects. For a coordinate $p$, zero tick $z$, upper tick $w$ and upper capacity $C$, compute $C(p-z)/(w-z)$. The last column gives the assumed independent radii of point and tick errors in pixels.

| Panel | Page, PDF image xref | Coordinate | Zero to upper tick | Upper value | Point, tick |
|---|---|---|---|---:|---|
| L4b | 6, 74 | y | 494 to 103 | 150 | 8, 1.5 |
| L5e | 7, 90 | x | 1517 to 1902.5 | 150 | 3, 1.5 |
| Y5b | 13, 86 | y | 409 to 87 | 120 | 5, 1.5 |
| Y6c | 15, 100 | y | 306 to 50.5 | 200 | 4, 1.5 |
| Z6a | 6, 23 | y | 951.5 to 35.5 | 180 | 12, 2 |
| Z5a | 5, 19 | x | 144.5 to 1204.5 | 160 | 8, 2 |

For marker series take bounding-box centers of colored connected components ordered by x. A four-pixel square opening removes the green connecting line in Z6a. Green triangle centers can be slightly displaced and some red Y5b points are partially masked by blue. The radii span about a symbol radius, including outlines. Profile readings are median colored x positions at the plotted cutoff row, with the exception of L5e at 24 h. The corresponding row and search windows are in [extract.py](extract.py). Rate labels are checked against the logarithmic ticks in Z6a. Other rate blocks follow the labels on groups of five cycles.

[Grouped ranges](groups.csv) use medians of independent point bounds and also retain the extreme individual limits. For a return sequence, any *monotone* drift at the bracket rate places the missing baseline between the starting and returning medians, assuming comparable five-cycle blocks. [Contrasts](contrasts.csv) subtract the middle block across that interval. Blank end means a plain first-block comparison. Drift that reverses direction, history carried over between blocks or cell mismatch could explain differences. The cycles are not independent replicate cells.

For S15 take the median purple trace row for each of 269 columns in panel c of the DOCX raster. [Positions](pulse_positions.csv) include a shading indicator from row 132. The 0–80 mAh/g ticks span columns 932–1233. The 2.4–4.2 V ticks span rows 346–74. Stress each endpoint and trace coordinate by 2 pixels and each tick by 1.5 pixels. For crossings linearly interpolate within the first straddling pair in each segment. Bound the position between the point before the earliest possible hit and the latest guaranteed hit, assuming no hidden oscillations between samples. The shaded width is 33 columns with ±2 pixels per edge. A five-minute duration comes from the S15 caption. [Sensitivity](pulse.csv) includes 4.5–5.5 minutes as an illustration of rounding. Neither interval constrains artistic placement of shading or the real current.

All stress intervals are deterministic sensitivity calculations. They cover graph reading under the declared assumptions only. [Interaction ranges](interaction.csv) evaluate independent corners of the four capacity intervals. Over these intervals the signs of the differences are fixed and each reported expression is monotone or fractional-linear in one variable at a time. [Clock floors](clocks.csv) use conservative products of separate lower bounds. In the notation of the [study](README.md), the target-time floor equals

$$ (x-v)(1/r_s-1/r_f)+g\max(0,1/K-1/r_s). $$

The stop-time floor is $g\max(1/K,1/r_s)$. The floors are strict for $K\ge r_s$. Taking $1/K=0$ represents an unlimited upper speed. The clock tables treat each inferred rate and actual charge as exact within a given replay. Instrument timing, current error and cell variation need separate measurement.

## Reproduction

Offline with Python 3.11+ from this directory, using the parent [solver](../inverse.py) in the cross-check tests.

~~~sh
python3 -B rates.py
python3 -B pulse.py
python3 -B test_rates.py -v
~~~

For raw replay add PyMuPDF, Pillow, NumPy and SciPy. Tested with PyMuPDF 1.26.6, Pillow 13.0.0, NumPy 2.3.5 and SciPy 1.17.0. Use the exact bytes below. The tests check the source hashes before extraction.

~~~sh
export RATES_PDF=$(mktemp -d)
export RATES_SI="$RATES_PDF"
S3=https://pmc-oa-opendata.s3.amazonaws.com
curl -fsSL "$S3/PMC11337062.1/PMC11337062.1.pdf" -o "$RATES_PDF/lan.pdf"
curl -fsSL "$S3/PMC4152750.1/PMC4152750.1.pdf" -o "$RATES_PDF/ccpl.pdf"
curl -fsSL "https://arxiv.org/pdf/2203.09152" -o "$RATES_PDF/arxiv.pdf"
curl -fsSL "$S3/PMC11337062.1/ADVS-11-2400953-s001.docx" -o "$RATES_SI/ADVS-11-2400953-s001.docx"
python3 -B extract.py "$RATES_PDF"
python3 -B pulse.py --source "$RATES_SI"
python3 -B test_rates.py -v
~~~

To regenerate, add `--write` to the extraction, pulse and rates commands in that order, then run `python3 -B figure.py`. No original documents need to be retained in the repository.
