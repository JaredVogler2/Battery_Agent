# Measured inputs, prior claims and reproduction

[Study](README.md) · [Methods](METHODS.md) · [Extraction code](replay.py)

## What can be reproduced

Run from this directory with Python 3.10+ and the standard library. The checked-in files contain reductions only. The test suite checks all derived tables and exercises the independent error bounds. The last two commands regenerate the tables and graphic.

~~~sh
python3 -B test_reference.py
python3 -B separation.py
python3 -B analyze.py
python3 -B figure.py
~~~

Optional raw replay checks [sazhin.json](sazhin.json), [mccoy.json](mccoy.json) and [sturm.json](sturm.json). Use any subset of `--pdf`, `--pbm` and `--zip`. Poppler's `pdfimages` is needed for the patent image only. Replay checks against the bundled files by default. Adding `--write` replaces those files. The paper and patent downloads can have per-request cover sheets or metadata, so the verification uses the two relevant decompressed page streams and the decoded patent raster.

~~~sh
d=$(mktemp -d)
curl -fLsS 'https://iopscience.iop.org/article/10.1149/2.0431701jes/pdf' -o "$d/saz.pdf"
curl -fLsS 'https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10295606' -o "$d/grant.pdf"
pdfimages -f 5 -l 5 "$d/grant.pdf" "$d/p5"
curl -fLsS 'https://data.4tu.nl/file/58b1448d-6290-4556-b82a-d20f6f10714a/57beb2c5-22ba-4daa-82c3-7a9a4ef60843' -o "$d/delft.zip"
python3 -B replay.py --pdf "$d/saz.pdf" --pbm "$d/p5-000.pbm" --zip "$d/delft.zip"
~~~

## Soft shunts on one cell

S. V. Sazhin, E. J. Dufek and K. L. Gering, [*Enhancing Li-Ion Battery Safety by Early Detection of Nascent Internal Shorts*](https://doi.org/10.1149/2.0431701jes), JES **164**, A6281–A6287 (2017), published December 22, 2016. © The Authors 2016, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We extracted chart centerlines, reduced them to window medians and timing markers, and replotted them. The experimental section identifies the same low-self-discharge 18650SA for all four validation runs, minimum rating 1.25 Ah, cell at 30 ± 1 °C, Solartron SI 1287 at 20 ± 1 °C. The paper specifies 4.2 V charge, taper to 25 mA, resistor connection after 5 min, end voltage 4.192 V in those runs versus a 1 h wait ending at 4.1943 V without it. “OCV” in Fig. 5 includes the resistor while connected. It is a terminal voltage under load. The published 1 pA resolution on the 200 nA range does not quantify accuracy on mA traces.

**Extraction.** PDF pages 5 and 6 including cover. PDF user coordinates in points, bottom left. The page stream SHA-256 values, labeled line ranges and chart boxes are pinned in [replay.py](replay.py). Each stroke's transformed Bézier endpoints are placed on the axes. Overlapping joins within 0.002 pt or backward are discarded. Linear interpolation between successive endpoints gives a one-second query grid. Original sample counts, sampling times and filtering are unknown. No early clipped current is used in the fits. The 361 overlapping current medians per run are highly dependent.

| Figure | Origin | Width × height | Axis spans | Curve key |
|---|---|---|---|---|
| 5 | 93.098, 615.486 | 166.510 × 96.125 | 0–4000 s, 4191–4197 mV | Red open, black 3227, green 990, blue 555 |
| 6 | 81.874, 82.191 | 180.697 × 92.770 | 0–8000 s, −20 to +10 mA | Same assignments |
| 3 | 81.203, 601.951 | 178.389 × 109.669 | 0–6000 s, −10 to +2 mA | Thick blue aged, thin black comparison |

Using half of the plotted stroke widths gives 0.02659 mV in Fig. 5 and 0.24108 mA in Fig. 6. These illustrate visual ambiguity. They are neither statistical confidence intervals nor limits on measurement error. The loaded Fig. 5 endpoints map to 4191.928 mV, about 72 µV below the nominal endpoint. Most of a common axis offset cancels in differences. Preserve the separate ±0.1 mV stress. In Fig. 6 the common 4200 s window gives 7.650 mA at 555 Ω and 0.036 mA open, compared to the authors' stabilized 7.7 and 0.054 mA.

**Age transfer.** Fig. 3 has a different 4.19054 V hold with 0.56 mV initial offset and reported 432 µA self-discharge. The authors report crossing around 840 s. The extracted first positive vertex and end of 30 consecutive positive seconds are 827 and 886 s. All 5558 pairs of blue and thin vertices differ vertically by 431.33–432.76 µA, consistent with subtracting the same offset. We count only the blue trace. Table I row 2 gives 456 µA magnitude from Eq. 3 through crossing. The full Eq. 2 fit gives 448 µA. Current-domain transfer uses the original reference measured in mA, without rescaling for the slight voltage change. The aged cell has no established internal fault label. These comparisons do not refit the source model.

## Independent intervention in a grant

C. H. McCoy, TIAX, [US 10,295,606 B2](https://patents.justia.com/patent/10295606), May 21, 2019, Fig. 2 and description, [USPTO original](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10295606) p. 5, drawing sheet 3. Also published as [US 2014/0266229 A1](https://patents.justia.com/patent/20140266229), September 18, 2014. This is **patent-reported measured current**, with one 100 Ω load on cell 4 and four nominally normal cells, following individual initial-current minimization. It is a single example with no corresponding voltage readout or raw validation file. The disclosure is independent of the Sazhin example but known to those authors (reference 30).

The native 2560 × 3300 bilevel image (object 24) is read clockwise. Axis map $(x,y)=(911,1397)+u(1468,-14)+v(-6,-682)$ for $30u$ min and $35v$ mA. Inspect the labeled traces first. In each selected 60 s band with ±4 s horizontal padding, isolate the two ink groups by the largest vertical gap in pooled pixels from 0–33.5 mA. Top ticks are outside that strip. Use 0 as the minimum control value and allow ±0.16 mA more for vertical placement (about 3 px). The four lower traces overlap, so we report a single outer envelope. A trial ending at 27 min was contaminated by annotation text and excluded. The 4, 5, 10 and 14 min reads avoid annotations.

For $(1+h)I_2-h I_1$ with $h\ge0$ the conservative loaded-minus-normal gap is $(1+h)(L_{2,\min}-N_{2,\max})-h L_{1,\max}$ before vertical padding. Divide by $2(1+2h)$ then subtract 0.16 mA to obtain a lower bound on the extra per-read tolerance for ranking, conditional on trace assignment and envelope coverage. At 600 s [the bound](grant.csv) is 6.54 mA for raw, 3.54 for rounded weights and 2.34 for the transferred shape weight. Initial current minimization and a much stronger shunt favor the elementary comparison. We do not infer conductance or transfer a threshold here.

## Independent high-current archive

J. Sturm, A. Rheinfeld, D. Buzon and A. Jossen, [JES **167**, 090521 (2020)](https://doi.org/10.1149/1945-7111/ab8873), Figs. 1 and 4 and Table III, [plot data v1](https://doi.org/10.4121/14060678.v1) (2021), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived by rescaling, matching and aggregating measurements. The archive `data.zip` is 29,592,791 bytes, MD5 `beb0f1d20cde245ef19429bfb0286461`. SHA-256 is checked on replay.

Use `Fig04/Fig04a.txt` and `Fig04/Fig04c.txt`. Skip the first eight guide coordinates. Each time reset starts a new series. The four current traces in order pair with P1 #7, #6, #10 and #5. Multiplying C-rate by Table III capacities 26.9, 24.5, 25.6 and 23.3 mAh recovers the reported peaks 4.9635, 9.2152, 10.0822 and 9.9496 A within 0.1 mA. In panel c omit the first two local-short traces. Assign the remaining four by order and characteristic voltage levels in Fig. 4c. This pairing is inferred. Voltage and current were measured with different instruments and have different timestamps.

[Apparent resistances](extreme.csv) divide median terminal voltage by median total current over $[t,1.2t)$. The voltage interval is also shifted by ±5 ms. At 0.1 s nominal 500 and 50 mΩ cases yield 508.94 and 51.16 mΩ. The 5 mΩ case spans only **1.40–2.54 mΩ** over these three lags, versus **5.01–5.02 mΩ** at 2 s. This is a transient discrepancy in terminal measurements. Timing, instrument dynamics, lead drops, different sampling density and low signal levels can affect it. The fourth case is a **0 V clamp**, never a negative control. We do not infer a microscopic resistance or evaluate a soft-short classifier here.

## Prior work and claims

The search used SciSpace, Crossref, Europe PMC, DataCite, the [existing patent index](../../../../../research/patents/international/index.csv) and individual descriptions and claims. Targets included induced shunts, balancing resistors, known leakage, voltage hold and potentiostatic self-discharge. Cui, CALCE and the previously used pack archive were excluded from the measurements. This is a targeted technical review, without a legal determination or a comprehensive novelty search.

* **The exact intervention family was disclosed.** Sazhin, Dufek and Gering, [US 10,036,779 B2](https://patents.justia.com/patent/10036779), filed November 30, 2015, granted July 31, 2018, Fig. 11, uses the very same resistor values and differing endpoints. Claims **1, 21** specify a DC hold below initial open-circuit voltage, no external load, measurement through current reversal and inference of self-discharge. Claims **2–3** add averaging or cumulative slope. Claims **22–24** address sigmoid models and **27–28** model/reference prediction. System claim **11** includes a user interface and lacks the explicit reversal condition. The external controls differ from the no-load phrase, yet the disclosure already teaches them.
* McCoy's grant claims **1, 14** include an at-rest pack, connected cell, variable source minimizing initial current and regulated equilibrated voltage. Claims **17–18** address increasing versus stable measured current. A rising current is common even on the Sazhin unshunted curve under a different initial step. The grant is narrower than the original publication.
* [US 10,330,715 B2](https://patents.justia.com/patent/10330715), claim **1**, uses two voltage resolutions and two potentiostat voltages before monitoring current. [US 11,894,527 B2](https://patents.justia.com/patent/11894527), claim **1**, uses two current-rate windows with conditional constant-current plus constant-voltage charging. [US 2026/0023125 A1](https://patents.justia.com/patent/20260023125), claim **1**, covers matched source voltage, timed current threshold and a manufacturing-line action. [US 2026/0276731 A1](https://patents.justia.com/patent/20260276731), claims **1–3**, describe parallel branches with current sensors and group references. The latter two are applications.
* [Xu et al.](https://doi.org/10.1149/1945-7111/acd35c) already infer self-discharge resistance from charging-current evolution with an OCV–state-of-charge capacitance model. [R-Smith et al.](https://doi.org/10.1016/j.egyr.2023.10.031) report calibrated measurements on 21 cells and 3–6 µA at 23 °C versus up to 97 µA at 40 °C (abstracts). [Roth et al.](https://doi.org/10.1149/1945-7111/acb669), Figs. 4–6, found that recent cycling could suppress the initial voltage-hold current, while anode overhang disturbed readings for weeks. Those cells and protocols cannot set a numerical correction here.

These disclosures make broad claims on early current extrapolation, references, or two timed reads risky. The defensible contribution is a falsifiable error bound and the assignment-versus-history comparison. The rounded weights are an exploratory approximation to a data-dependent filter. No patent claim or new product has been established.
