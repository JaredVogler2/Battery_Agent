# Independent evidence, calibration and source limits

[Summary](README.md) · [Replay code](fraction_sources.py) · [Tests](test_fractions.py)

## A wash benefit that reverses at the same rate

Louis Hartmann, Cheuck Hin Ching, Tim Kipfer, Max Koch and Hubert A. Gasteiger, [*Surface-stabilization of LMR-NCM by Washing with Aqueous Buffers to Reduce Gassing and Improve Cycle-Life*](https://doi.org/10.1149/1945-7111/ac7ef0), *Journal of The Electrochemical Society* **169**, 070516 (2022), [index](https://scispace.com/papers/surface-stabilization-of-lmr-ncm-by-washing-with-aqueous-2gptjnqg). Use the byline of the original article. [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Credit for the experiments belongs to the authors. The package stores factual readings and our numerical analysis. Obtain the unmodified article from the publisher.

Their Fig. 8 compares nominal **4.2 nm** buffer-washed Li₁.₁₄(Ni₀.₂₆Co₀.₁₄Mn₀.₆₀)₀.₈₆O₂ with and without a separate post-wash. Both have a four-hour 70 °C phosphate buffer treatment, nominally 0.22 M each K₂HPO₄/KH₂PO₄. The extra step is 3 × 25 mL purified water at room temperature per 5 g of starting material. They dry at 70 °C overnight then heat the cathode material at 300 °C overnight under dynamic vacuum. The name describes the predicted layer assuming complete conversion of buffer acid. Their own estimate using partial conversion is about 3.3 nm. The 2.1 nm comparator has half the nominal buffer concentration and a post-wash. The authors already report improved cycling with post-washing and superior performance of the thinner treatment.

Graphite/LMR coin cells have nominal capacities about 2.4/2.1 mAh/cm² at 25 °C, 80 µL 1 M LiPF₆ in FEC/DEC (2:8 by mass), and 250 mA/g at 1C. Post-activation limits are 2.0–4.6 V. The 1C observations below use 0.7C constant-current/constant-voltage charge and 1C constant-current discharge according to the methods. Cycles 15–17 are 0.1C charge/discharge. These cells use **liquid electrolyte, no W and a different Li-rich oxide** from the candidate. The reported errors are standard deviations of at least two repeat experiments. Individual trajectories, covariance across cycles, post-wash yield, salt inventory and matched mean voltages are unavailable here.

[Independent reading of Figs. 7 and 8](hartmann_graphite.csv). Rounded mAh per reported gram of LMR-NCM are shown. The as-received and 4.2 nm post-washed series repeat across both figures and count only once.

| Cycle | Discharge | As received | 4.2 nm no post | 4.2 nm post | 2.1 nm post |
|---:|---:|---:|---:|---:|---:|
| 8 | 1C | 214.3 | 199.5 | 164.8 | 241.7 |
| 10 | 2C | 183.2 | 181.6 | 124.4 | 222.5 |
| 12 | 3C | 154.8 | 165.4 | 103.9 | 206.1 |
| 14 | 1C | 206.0 | 196.3 | 150.5 | 237.5 |
| 17 | 0.1C | 235.9 | 214.8 | 229.7 | 256.7 |
| 18 | 1C | 214.1 | 197.7 | 218.4 | 239.6 |
| 20 | 1C | 210.1 | 196.1 | 218.7 | 237.7 |
| 100 | 1C | 163.6 | 176.3 | 200.7 | 215.6 |

**A stricter contrast.** Let a and b be the 4.2 nm post-wash means before and after the slow block, and c and d the corresponding no-post means. If a stationary multiplicative dilution or calibration factor per series times a shared response at matched rate could explain the comparison, bc/(ad) would equal one. In Fig. 8 the 14 → 18 responses are +67.97 and +1.39 mAh/g, giving a **66.58 mAh/g swing and ratio 1.442**. For ±e independently on the four means, the lower ratio is (b−e)(c−e)/[(a+e)(d+e)]. Its tie threshold is (bc−ad)/(a+b+c+d) = **17.22 mAh/g**. The ratio stays above 1.165 at e = 10. For independently signed multiplicative errors the tie threshold is 9.12%. A comparison that avoids the chart break at 18, cycle 8 → 20, gives 1.351 and lower 1.098 under ±10 mAh/g. [All contrasts](history.csv) include the untreated and 2.1 nm comparisons.

These are reading and robustness tests on plotted means. No cell-level statistical significance is inferred. A 4-pixel reading displacement is about 0.92 mAh/g. The wider ±7 and ±10 checks are illustrative, without taking a standard deviation for a confidence interval. The chart labels for the early formation and cycles 5–6 differ from the C/15 activation and 0.5C method description. We avoid using those cycles as matched rates. Text reports 213 mAh/g at cycle 100 for the green material and also for the yellow one. The graph gives about 201 and 216. Retain the discrepancy. The primary comparison avoids cycle 100.

Any stationary salt dilution is inseparable from a fixed mass error, and cancels. Actual extra salt could change effective current per active mass and interact with evolving transport. Different charge durations, polarization, cutoff access, time, activation, electrode balance and cell selection could create the response. There is no parallel branch skipping the slow block. The observation cannot establish recovery *caused* by those three cycles. To translate to energy per input mass, the post/no-post ratio of yield times mean discharge voltage must exceed **1.305** at 14 or **0.905** at 18. A favorable capacity ranking is insufficient. The thinner comparator leads the selected central capacities throughout. Include this lower-dose competitor in any phosphate comparison.

### Liquid and temperature controls

[Hartmann tables](hartmann.csv) and [converted amounts](metals.csv) use 5 g in 25 mL, 70 °C for four hours. In Tables IV–V, the acid (0.11 M H₂SO₄) and phosphate buffer leachates have 1234 and 1223 mg Li/L, within 1%. Dividing each ICP-OES concentration in mg/L by its atomic mass and multiplying by 5 mL/g gives 889.0 and 881.1 µmol Li/g. The sums for Ni, Mn and Co are **174.0 and 1.73 µmol/g**, a 100-fold difference. The authors already highlight suppressed transition-metal release under buffer. An assay tracking Li alone misses a large material penalty. Filtrate concentration alone cannot exclude precipitation. Water alone after 24 h at 70 °C gave <7 mM Li, equivalent to <0.13 wt% Li₂CO₃ if all contamination. No such bound was measured on Ying's powder.

Table VI shows first Li-metal half-cell discharges of 164.9, 238.8 and 222.5 mAh/g for the post-washed 4.2 nm treatment heated at 120, 300 and 450 °C under vacuum, versus 262.5 as received. This is C/15, 2.0–4.8 V, with subsequent cycles at C/10 to 4.7 V. It establishes a large temperature dependence in this system. It supplies no heat-only counterfactual for the candidate's second sinter.

[Fig. 2 kinetic readings](hartmann_kinetics.csv) give Li concentrations of 62.0, 93.3 and 142.0 mM at about 5, 15 and 60 minutes at 70 °C, compared with 108.3, 146.0 and 181.4 mM at 90 °C. The 25 °C measurement is only 14.6 mM even at 24 h. Table II lists 1, 2 and **4** minutes, whereas the caption starts at 5 minutes and the third point plots at 4.82. We exclude the first two and call the third nominally 5. As a timing stress, if it really represents 4 and the curve is monotone to 10, the first fraction of hourly Li could be anywhere from 43.7% to 56.7% at 70 °C and 59.7% to 72.3% at 90 °C. Even the order relative to a hypothetical 55% early W release can change. The 15 minute split avoids that particular timestamp. Small later reversals have been retained. No kinetic fit or transfer of absolute rates was made.

## Hydrogen and wash volume

Stefan Oswald et al., [*Effect of washing on nickel-rich NCMs*](https://doi.org/10.1039/D4TA03319A), *Journal of Materials Chemistry A* (2024), [index](https://scispace.com/papers/effect-of-washing-on-nickel-rich-ncms-methodology-to-ryx4nzg5ges7), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Our [Table 1 subset](oswald.csv) and [Tables 2 and 6 subset](protons.csv) reorganize their measured and inferred quantities.

* In LiNi₀.₈₃Co₀.₁₂Mn₀.₀₅O₂ at 25 °C, water-to-powder mass ratio 5, LiOH concentrations at 2, 12 and 60 minutes are 14.7, 21.6 and 29.0 mM. At about 1 g/mL the last value gives 145 µmol/g. At one hour the 1:1 and 25:1 solutions imply 101.7 and 202.5 µmol/g. Different wash volumes change recovered amounts. These are separate endpoint measurements. Refreshing water may change the path further.
* At 1 h and 5:1, 65 °C drying, prompt gamma activation analysis gives 1.7 ± 0.4 mol% H relative to transition metals. Table 6 gives 1.96% inferred by thermogravimetry and 1.42% by titration (Table 1 gives 1.41%). Subtracting the as-received thermal estimate 0.49% would give 1.47%. The 0.4 point scale translates to **36.6 µmol/g** on nominal Ying feed transition metals, or 73.2 for two adversely signed differences. This is comparable to or larger than both proposed late signals. Transfer of precision between materials has not been validated.
* With a severe 55 h, 25:1, 80 °C treatment the measured hydrogen ratios change from 26.6 ± 0.8% after 120 °C drying to 16.5 ± 0.7% at 180 °C, 8.1 ± 0.4% at 230 °C and 3.2 ± 0.3% at 300 °C. At 65 °C drying PGAA gives 25.5% while the severe titration gives only 13.4%, a condition the authors exclude for titration-based quantification. Their estimated mean Li₂CO₃ contamination of 0.21 ± 0.11 wt% informs the stress analysis. None of these values describes the target oxide.

## Lithium isotope mixing

Marcel Diehl, Marco Evertz, Martin Winter and Sascha Nowak, [*Deciphering the lithium ion movement in lithium ion batteries*](https://doi.org/10.1039/C9RA02312G), *RSC Advances* **9**, 12055–12062 (2019), [PMC9063489](https://pmc.ncbi.nlm.nih.gov/articles/PMC9063489/), [index](https://scispace.com/papers/deciphering-the-lithium-ion-movement-in-lithium-ion-15n1g6b7l7), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

[Selected table values](diehl.csv) from their NCM622/graphite cells with enriched electrolyte show 8.40 ± 0.17% and 93.25 ± 2.12% ⁶Li for pristine cathode and enriched electrolyte. Aged electrolyte measurements include 43.42 ± 2.30%, N = 3. Applying their equations 1–2 with **nominal** 7.59 and 95% to the formation-step means of 49.56 and 31.04% reproduces their Table 3 electrolyte-origin fractions 0.48 and 0.27. A storage cathode reading of 6.77% gives an impossible −0.0094 before truncation. This and the measured offsets warn against uncalibrated theoretical endpoints. Our test borrows the sizes of the printed ± values, then doubles them in a stress. It does not assume the method's accuracy transfers to aqueous tungstate.

### Other precedents and limitations

The following are abstract or index leads only. No numerical conclusion above depends on them.

* [Paik et al.](https://scispace.com/papers/lithium-and-deuterium-nmr-studies-of-acid-leached-layered-2i8wnd4b0h), [10.1021/cm0206385](https://doi.org/10.1021/cm0206385), used lithium and deuterium NMR for acid-leached layered lithium manganese oxides. [Engler et al.](https://scispace.com/papers/understanding-aqueous-processing-of-positive-electrodes-for-h3hqx4nx0dlm), [10.1002/aesr.202500416](https://doi.org/10.1002/aesr.202500416), use D₂O on NMC811. Labeling water is established.
* [Kim et al.](https://scispace.com/papers/dissolved-lithium-activity-confines-the-layered-to-rock-salt-c7fnyrfptvpl), [10.1039/D6NH00315J](https://doi.org/10.1039/D6NH00315J), report changing dissolved Li activity to suppress lattice extraction while maintaining residual lithium removal on high-Ni oxides. [Ren et al.](https://scispace.com/papers/aluminum-doping-and-lithium-tungstate-surface-coating-double-15p6wtgw), [10.24294/ace.v5i2.1642](https://doi.org/10.24294/ace.v5i2.1642), report Al doping with lithium tungstate on a closely related Li-rich oxide. [Hao et al.](https://scispace.com/papers/colloid-mediated-surface-reconstruction-through-high-valence-gs5hjk8k6os9), [10.1002/rar2.70592](https://doi.org/10.1002/rar2.70592), describe a W gradient plus a lithium tungstate coating on Li₁.₂Ni₀.₂Mn₀.₆O₂.
* [Song et al.](https://scispace.com/papers/comparison-of-multiple-preservation-and-digestion-methods-1mrvfr67e2), [10.1016/j.talanta.2024.126307](https://doi.org/10.1016/j.talanta.2024.126307), compare W preservation and digestion methods in environmental matrices. This motivates phase-specific recovery checks here. [Takami et al.](https://scispace.com/papers/lithium-isotope-effects-upon-electrochemical-release-from-3hkc6lm4b5), [10.5560/ZNA.2013-0080](https://doi.org/10.5560/ZNA.2013-0080), discuss electrolyte-dependent isotope effects in LiCoO₂. Quantify fractionation rather than relying on source separation alone.

## Local replay

The [parent source audit](../sources.md) documents Jiachen Ying et al., *Science Advances* (2026), [10.1126/sciadv.aei9538](https://doi.org/10.1126/sciadv.aei9538), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Offline tests verify SHA-256 of the two parent inputs before interpreting results.

Use a local cache outside the repository. The optional replay was tested with PyMuPDF 1.26.6, Pillow 13.0.0 and NumPy 2.3.5. Raw third-party material is not distributed here.

| File | Source | SHA-256 of copy read |
|---|---|---|
| st.pdf | [IOP](https://iopscience.iop.org/article/10.1149/1945-7111/ac7ef0/pdf) | `0e8e04457d97f6e85df3bfc797d72723854ccc1f90ed42943cff5facc65ebfa0` |
| owcam2.pdf | [Cambridge archive](https://api.repository.cam.ac.uk/server/api/core/bitstreams/2f12b7c9-12ac-40be-92b9-abf244ff7889/content) | `0e2b76c09c2ea0090816381c660b28b080735259e85bcbfc5fba734ac4e41eec` |
| diehl.xml | [PMC article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC9063489.1/PMC9063489.1.xml) | `f09fbe445befca4e1881bc6cffe01a724347998f58bd6464118fa1439fbce424` |

The IOP download has a variable cover. Code checks the SHA-256 of NFKC-normalized page text after removing whitespace and skipping the cover, plus the original embedded image hashes. The other two files have pinned binary hashes. Selected table readings are manually transcribed with automated text checks. Run `python3 -B fraction_sources.py /path/to/cache` to verify, or add `--write` to regenerate the two figure tables.

* Fig. 2 lies on PDF page 7 including cover. Read vector circle centers. In page points, x = 67.903–219.012 spans 0–8 h, with the 24 h cluster across a break, and y = 240.903–70.492 spans 0–220 mM.
* Figs. 7 and 8 are on PDF pages 12 and 13. For early cycles n use x ≈ 109 + 14.74 n, then x ≈ 374.8 + 6.34(n−18) from cycle 18. A deterministic local color-ring fit around marked search windows locates symbol centers within four pixels each way. Fig. 8 y = 14.5–774 and Fig. 7 y = 14.5–773 map 275–100 mAh/g. The overlapping life-test markers, axis break and error bars limit precision. This is a plot extraction, without raw cycler files.
