# Source audit and reproduction

[Results](README.md) · [Pulse analysis](pulse.md) · [Rest analysis](clock.md)

These are readings estimated from existing journal figures. We reconstructed demand and time analytically. The source papers did the physical experiments. The repository includes numerical facts, analysis code and an original diagram. It contains no source figures, manuscripts or cycler files. Extra decimals preserve computations on rounded inputs.

## Knap, Zhang, Stroe, Schaltz, Teodorescu and Propp

[Significance of the Capacity Recovery Effect in Pouch Lithium-Sulfur Battery Cells](https://doi.org/10.1149/07401.0095ecst), ECS Transactions 74(1), 95–100 (2016). [Cranfield author manuscript](https://dspace.lib.cranfield.ac.uk/bitstreams/ff218fb2-cc64-48bb-8c22-f0a3f6399808/download) · [SciSpace](https://scispace.com/papers/significance-of-the-capacity-recovery-effect-in-pouch-44aashotyu). The manuscript identifies a [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/) license. Credit to the authors for Figs. 3–4 underlying [knap.csv](knap.csv).

* Experimental, Table I, Fig. 1, manuscript pp. 2–3. A 3.4 Ah OXIS Energy long-life pouch cell was preconditioned, discharged to 1.5 V, charged at 0.1 C to 2.26 V to stay on the low plateau, then given a four-hour initial relaxation. The authors repeated discharge steps and rests until 1.5 V. The reported capacity sums the pulses. The study targets the low plateau to limit high-plateau self-discharge. This does not rule out loss over the many hours of the longest tests.
* Start the analysis at the first discharge pulse. The four hours are common prehistory. Use $I=0.2\times3.4$ A for all Fig. 4 tests and the listed Ah step lengths. Using a common current makes the equal-charge ordering independent of its numerical scale. Fig. 2 varies current and normalizes by each current’s own continuous discharge. Fig. 5 varies temperature. Exclude those arms from the same-current comparison.
* Fig. 3, p. 4, native image 14 (975×589). The 0.2 C bars have tops near rows 173 and 86 with 0–3 Ah at rows 525–9. This gives about 2.047 Ah continuous and 2.552 Ah with 0.2 Ah steps separated by 240 min. The derived ratio about 124.7% agrees with 124.6% in the text and 124.68% digitized from Fig. 4. Set the illustrative reference to 2.05 Ah and vary it over 2.00–2.10 Ah. The 3.4 Ah rated value is a different quantity.
* Fig. 4, p. 5, native image 19 (975×579). Zero-based pixels. The 0 and 240 min ticks lie at x=77 and 957. The 100% and 135% ticks lie at rows 508 and 13. [extract.py](extract.py) centers each colored symbol in a fixed window around a visual landmark, averages matching pixel rows, rounds to a whole pixel and converts linearly. The 240-minute blue and red symbols overlap. Their small nominal conflict is unresolved at one point of stress. The key pair is isolated. Omit 0.5 and 1 min because of overlap near the origin. Omit 480 min from the text-only saturation comparison. The uninterrupted normalizer is 100% by definition. The ±1 point stress is about 14 pixels, comparable with the largest marker radius.
* The manuscript describes a cell and a procedure for consistent initial conditions. It does not establish a common numerical reference for all runs, randomized order, measurement drift, replicated error, matched internal temperature or individual pulse traces. The calculated hours presume flat nominal currents and pauses with no voltage hold or extra delay. Variations in the absolute reference can be decisive.

## Teng Zhang, Monica Marinescu, Sylwia Walus and Gregory J. Offer

[Modelling transport-limited discharge capacity of lithium-sulfur cells](https://doi.org/10.1016/j.electacta.2016.10.032), Electrochimica Acta 219, 502–508 (2016). [Imperial repository record](https://spiral.imperial.ac.uk/handle/10044/1/42404) · [Manuscript PDF](https://spiral.imperial.ac.uk/server/api/core/bitstreams/9e3b0e66-4b24-4ff0-bc78-e72236fc49db/content). Credit to the authors for Figs. 3–4 underlying [zhang.csv](zhang.csv). Teng Zhang also coauthored the pulse paper. The [polymer control](../rates/) with a Zhang citation concerns a different paper.

* Section 2.2 and Figs. 3–4, manuscript pp. 7–8. OXIS Energy Li–S pouch, 3.4 Ah rated at 0.2 C, lithium foil, carbon/sulfur composite and sulfolane solvent. The first discharge ends at 1.5 V. Treat a 1 C second discharge as 3.4 A, a 0.2 C second discharge as 0.68 A. The two protocol arms share a nominal 1 C first discharge and 30 °C. Neither the first-discharge amount in each variable-rest trial nor the cycle-by-cycle reset, ordering, replication or uncertainty is supplied. The equal initial inventory is an assumption.
* Fig. 3 follows a five-hour rest with a 0.2 C second discharge. Only the 1 C first-discharge entry joins the variable-rest series. Using all three initial currents would change the prehistory. Keep those other rows for audit. The total minus first experimental amounts are 0.230, 0.631 and 0.859 Ah after 0.2, 0.5 and 1 C respectively. The full 1 C first and total estimates are 2.551 and 3.410 Ah. The nameplate 3.4 Ah is not imposed as a hard total-capacity cap.
* Fig. 4 has experimental circles at 10, 20, 30, 60 and 120 minutes. The methods mention up to four hours, but the figure available here ends near 130 minutes and does not show a 240-minute value. No 240-minute observation is inferred. Omit the origin, which could be definitional. The 5-minute square is a model output. Separate simulation rows record predictions from the authors’ own model.
* Use vector path centers. Both panels run from PDF row 303.799 at zero to 138.113 at the upper tick, 3.5 Ah for Fig. 3 and 0.4 Ah for Fig. 4. Use centroids for the triangles. Filled Fig. 3 symbols and red Fig. 4 circles denote experiments. The triangle for 1 C then 0.2 C gives 0.8614 Ah. Subtracting the more precisely symmetric first and total centers gives a slightly smaller 0.8588 Ah. One symbol radius is about 5 mAh in Fig. 4. The combined half heights of the first and total markers correspond to about 100 mAh in Fig. 3. The [sensitivity table](sensitivity.csv) includes a deliberately broad ±5 mAh fast, ±110 mAh slow stress. It still requires at least 0.317 Ah separation at the slow stop under fast concavity. Marker dimensions do not measure cell variability.

## Christian Maurer, Walter Commerell, Andreas Hintennach and Andreas Jossen

[Capacity Recovery Effect in Lithium Sulfur Batteries for Electric Vehicles](https://doi.org/10.3390/wevj9020034), World Electric Vehicle Journal 9, 34 (2018). [Ulm copy](https://oparu.uni-ulm.de/bitstreams/12523d68-9207-4d4c-83b3-dfbee0131a86/download) · [SciSpace](https://scispace.com/papers/capacity-recovery-effect-in-lithium-sulfur-batteries-for-ofbdqm7lgd) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [maurer.csv](maurer.csv) contains numerical transformations from the authors’ measured symbols in Figs. 3 and 5.

* Sections 3.1–3.4 and 4.1, Figs. 3–5, Eqs. 3–4. Four-cycle blocks include conditioning in cycles 1 and 3, an uninterrupted cycle 2 and an interrupted cycle 4. The charge reference is nominal 0.2 C capacity. Tests used 25 °C ambient. Fig. 4 labels a 2.35 to 1.7 V window. Fig. 3 increases rest duration across successive blocks, which can confound age and rest. For Fig. 5 the pre-rest and post-rest currents vary together. The depth label alone does not specify identical states across currents.
* Manuscript p. 4, Fig. 3, 0.8 C after 100% depth. Read 12 blue vector markers including zero rest. The 80-minute position lacks a marker. The plot spans rows 537.029–408.023 for 0–12 points. On p. 6, Fig. 5, use the 48 nonzero-rest markers at 15, 30, 60 and 120 min. Zero gain drawn at zero rest is outside the listed four treatments. Each panel spans roughly 93.64 PDF units, with different ranges of −10 to 0, 0 to 8, 0 to 20 and 0 to 20 points. The plotted models are excluded. Vector symbols contain ten line segments. The largest approximate marker half-height is 0.23 point. The ±0.30-point sensitivity includes a margin for plotting.
* The second series supplies a useful negative control for reference drift and shape assumptions. There is no transfer of cell rating, time constants, baseline or uncertainty from either OXIS study.

## Source check

For a complete rerun place the linked PDFs outside the repository under the filenames below. Use Python 3.12, PyMuPDF 1.26.6 and Pillow 13.0.0 for extraction. Analysis and ordinary tests use the standard library and the parent F20 modules. The extra digits in all CSV outputs support deterministic regression tests.

| File | Bytes | SHA-256 used in extraction |
|---|---:|---|
| knap.pdf | 377685 | `57b9ca47a32419dd2a6f561f53aa10dd935aaff819c32d2b04e784b1649fb679` |
| zh.pdf | 418976 | `f027be6fe45e143a6931b77ba2d9e6be6b6f52807fce4ae337aedd6fcdb8e358` |
| ma.pdf | 457798 | `1f6659e9c65c16929925c0718d01f9347f087dd81458933a3abda4e8ad5600f5` |

Cranfield changes two 64-digit hexadecimal trailer ID strings between downloads. We checked two downloads byte by byte. Only that field differed. The Knap checksum above replaces the matching identifier array with `/ID []` for fingerprinting only. The reader opens the untouched PDF. Its first raw SHA-256 was `b7a4c65ee8ea82d04e809829d7b414c3b8ad8ed72f579d940a2951b98a4823d7`.

```sh
export F20_PHYSICAL_SOURCE=/path/to/external/pdfs
python3 -B test_physical.py -v
```

The optional test re-extracts all three inputs and compares the rendered tables with the checked-in estimates. To regenerate the inputs explicitly, run `python3 -B extract.py` with the same environment, then repeat the [analysis commands](README.md#reproduce). The independent checks include the parent first-stop and rate-surface solvers, every slope change of a repaired pulse history, corner enumeration under error, and first crossings on competing trajectories.
