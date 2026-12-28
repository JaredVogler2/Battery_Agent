# An earlier sulfur treatment changes the lithium ledger

[Overview](README.md) · [Grant inputs](sulfate_inputs.csv) · [Calculated outputs](sulfate.csv) · [Rounding](sulfate_rounding.csv) · [Negative inventory](sulfate_inventory.csv)

**Existing disclosure.** Denis Yau Wai Yu and Katsunori Yanagida, Sanyo, [US 8,557,440 B2](https://patents.justia.com/patent/8557440), granted 15 October 2013, [USPTO grant scan](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8557440), application 12/895,132 published as US 2011/0076564 A1. A layered interior and spinel-rich surface on a Li-excess positive, including sulfur-based processing, are old ideas.

The nominal **same host** Li₁.₂Mn₀.₅₄Ni₀.₁₃Co₀.₁₃O₂ received 2, 5, 10 or 20 mass% ammonium sulfate in examples D1–4 in place of the phosphate treatment in A1. The route includes solution contact, 300 °C for five hours and water washing. Z omits treatment. These are liquid 1 M LiPF₆ in EC/DEC 3:7 metal-Li cells with oxide, acetylene black and PVdF at 80:10:10. Experiment 1 used 20 mA/g and 2.0–4.8 V for first-cycle efficiency. Table 1 supplies q and CE. The separate 29-cycle performance column uses another schedule. Table 6 supplies Raman intensities. Experiment 8, Table 7 supplies ICP proportions per 0.800 transition metal. **Oxygen was inferred by mass difference**, including any nonmetal residuals. D1 lacks a matching elemental table row. No operating temperature was imputed. The patent data are disclosed examples without independent replication.

| Example | Dose | Li | Initial CE | First charge, mAh/g | First return, mAh/g | Return electrons per 0.8 TM |
|---|---:|---:|---:|---:|---:|---:|
| Z | 0% | 1.197 | 75.9% | 319.6 | 242.6 | 0.7815 |
| D2 | 5% | 1.110 | 83.5% | 314.5 | 262.6 | 0.8326 |
| D3 | 10% | 1.043 | 85.5% | 313.2 | 267.8 | **0.8403** |
| D4 | 20% | 0.933 | **96.5%** | 280.2 | **270.4** | 0.8272 |

Normalize returned electrons as q M / 26801.48, M = 6.94 Li + 15.999 O + 0.54 × 54.938 + 0.13 × (58.693+58.933) g/mol. This assumes the nominal Mn:Ni:Co ratio and per-product-gram capacities. D4 wins per gram but loses to D3 per conserved amount of transition metals. The reversed rank survives simultaneous independent half-last-digit rounding of Li, inferred O, q and CE. [A 1.58% change](sulfate_limits.csv) to D4 mass per 0.8 TM could erase it. Input oxide yield was not given.

A second sensitivity counts the Li remaining after first discharge as L − γG, with G the first charge-minus-discharge gap in electrons per 0.8 TM. Restrict γ independently to [0,1] to allow from zero to one net Li removed per gap electron. Then D4 minus Z is at most

```text
0.933 − 1.197 + 0.24814 = −0.01586 Li per 0.8 TM.
```

The favorable rounding endpoint still gives −0.0141. The bound applies only to a closed ledger. Li exchange with other cell materials, conversion chemistry and external inventory can violate it. In another illustrative finite-negative screen a sink of 0.05 Li per 0.8 TM caps delivery at min(return, charge − 0.05) assuming all charging current transfers Li. D4 drops to 263.9 mAh/g against D3 at 267.8. No full-cell loss was observed in these tests. The 20% treatment already shows poorer cycle-29 retention than 10% in the grant.

**Claim detail.** Grant claim 1 specifies Li₁₊ₓ₋ₛMn₁₋ₓ₋ᵧMᵧO₂₋ₜ with 0 < x < 0.33, 0 < y < 0.66, 0 < s < 0.3 and 0 < t < 0.15. M is another transition metal. It also requires the inner layered and outward layered-to-spinel transition and an identical Mn:M ratio in those structures. Claim 2 adds a Ni/Co formulation, claim 3 a Raman intensity range 0.6 < I(635)/I(605) < 1.5, claim 4 a monoclinic inner component, claim 5 a protective layer and claim 6 a nonaqueous secondary battery incorporating the claim 1 material. A nominal formula, a shoulder and a Mn-rich region cannot establish the local ratios, composition deficits or structural progression.

[Jin's S9 spectra](raman.csv) yield direct 635/605 cm⁻¹ intensity ratios 0.535→0.685. Changing the sampled positions by up to 5 cm⁻¹ and optionally subtracting a chord from 300 to 750 cm⁻¹ gives 0.526–0.547 bare and 0.640–0.720 treated. This resembles the grant trend. The grant's measurement conditions are insufficient for transferring a lithium calibration. The finding weighs against novelty of broad spinel or sulfur surface concepts. This is a limited technical screen. It does not determine scope, status or freedom to operate.
