# F09 audit · How much does the choice of plot matter?

The same paper shows discharge profiles in two places. Substituting Fig. 1c lowers the two minimum declines by **5–6 mV**. The conclusion survives, but the millivolt values depend on the plot. These are two representations in one study. The second rendering supplies no independent cell replication.

| Discharges and assumptions | Shares only | One signal span and quarters | Necessary opposition, cycle 2 / 100 |
|---|---:|---:|---:|
| Fig. 2, main analysis | 212.15 mV | 312.52 mV | 17.71% / 12.72% |
| Fig. 1c, same 55% / 34% shares | 206.53 mV | 307.46 mV | 17.25% / 12.32% |
| Fig. 2, shares estimated from electron counts | 208.07 mV | 310.64 mV | 16.95% / 11.89% |

Each decline is the minimum possible **larger** fall in the two charge-weighted mean voltages. Opposition is the separate signed calculation holding both means fixed, without spectral constraints. Values are rounded to nearest 0.01 mV or percentage point. In particular 313 mV is a rounded estimate. The nominal Fig. 2 minimum is 312.516 mV to three decimals. The alternate profiles and the one-span constraint from Fig. 2 are combined only for sensitivity.

## Independent optimization

[Code](crosscheck.py) · [All runs](crosscheck.csv) · [Assumptions and source credits](README.md)

We sampled voltage at 2,000 and 8,000 equal-capacity bin midpoints per discharge. The joint linear program assigns oxygen charge between zero and one bin width in every bin. It minimizes a common ceiling on both group declines, fixing each total oxygen share and optionally imposing the five intensity boxes with separate per-cycle gains and intercepts. This directly optimizes both discharge allocations without using the main contrast formula. At 2,000 bins it gives 212.14 and 312.51 mV for Fig. 2. The 8,000-bin answers agree with the main analysis within 0.003 mV. For Fig. 1c the table uses one million midpoint samples and the main rearrangement formula with its certified quarter allocations. The direct 8,000-bin estimates differ from these by less than 0.01 mV.

For the signed check each bin's oxygen charge equals an ordinary allocation plus positive excess minus reversal. Minimize the sum of excess and reversal at fixed oxygen charge and energy. Fig. 2 minima are 18.91% / 14.14% at 2,000 bins and 18.88% / 14.11% at 8,000. These exceed the conservative 3.4 V bound as expected. Concentration near endpoint voltages makes the discrete optimum grid dependent. This does not demonstrate actual opposing reactions. Blank cells mean no million-bin signed optimization was run. Only the main analysis supplies rigorous area enclosures.

For the last table row we use the 8,000-bin solution. In this check, Fig. 2a,d endpoint widths imply about 274.7 and 207.1 mAh/g using the 0–250 and 0–200 ticks respectively (drawing pairs 9/14 and 40/44). For the nominal composition with molar mass 85.284 g/mol and Faraday constant 96,485.33212 C/mol, one electron per formula unit gives 314.26 mAh/g. Dividing the reported 0.48 and 0.22 electron equivalents by the plotted discharge equivalents gives 54.91% and 33.38%. Both inputs are rounded and may come from different samples. These alternative shares test denominator sensitivity. They cannot independently calibrate the spectra.

## Extraction and verification

John-Joseph Marie et al., [Trapped O₂ and the origin of voltage fade in layered Li-rich cathodes](https://doi.org/10.1038/s41563-024-01833-z), *Nature Materials* 23, 818–825 (2024), Figs. 1c and 2. [Original PDF, page 819](https://pmc-oa-opendata.s3.amazonaws.com/PMC11150160.1/PMC11150160.1.pdf#page=2). The source and these digitized, normalized and reanalyzed data are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No endorsement implied.

With PyMuPDF 1.26.6, use zero-based page 1 and drawing indices 41 and 33 for cycles 2 and 100. Verify legend colors against indices 48 and 44 and use indices 25 and 31 for the 2 and 5 V ticks. Normalize each increasing horizontal span independently. Sample each line or cubic at 129 parameter points from the original floating-point controls. The Fig. 2 comparison uses the main rounded controls and decreasing horizontal direction. CSVs retain eight decimal places at most for replay, without implying measurement precision.

Use the [main download instructions](README.md#source-and-replay) to set MARIE_PDF. The first command checks Fig. 2 from stored coordinates. The second checks the pinned article and all seven rows. Append `--write` to the second to regenerate.

```sh
python3 -B crosscheck.py
python3 -B crosscheck.py "$MARIE_PDF"
```
