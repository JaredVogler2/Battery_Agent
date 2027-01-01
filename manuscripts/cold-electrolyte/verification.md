# Technical verification record

**1 January 2027 · Reanalysis for independent human review** · [Reproduction commands](REPRODUCE.md) · [Numerical run log](reproduction.txt) · [Review ZIP digest](https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/manuscripts/cold-electrolyte/review-package.zip.sha256)

The checks cover the data, calculations and file contents. They do not establish publication priority, experimental validity, a new electrolyte, sample independence or performance in a battery. Separate software implementations were written and run with AI assistance. This is not an independent laboratory replication or human peer review.

## Source and processing checks

| Evidence | Result |
|---|---|
| Three versioned source files | Matched the pinned sizes and SHA-256 values. The deposited data reconstructed the two converted inputs and sodium scope check. All 15,973 conductivity readings were represented. |
| Independent raw audit | Verified 1,085 lithium blocks, compositions and unit conversions. In the Rahmanian collection alone, checked all 5,035 readings against cell constant divided by resistance. Flagged the two Y016 blocks with inconsistent LiFSI amounts. Original values retained. |
| D1 fits | Reproduced 210 archived coefficient triples and errors. Largest absolute difference below 4.2 × 10⁻¹⁴ in this run. |
| D2 and D3 | Reproduced all ten residual exclusions, the comparison notebook’s 27 summary numbers and 36 plotted coefficients, two sets of 21 displayed error rows and the four panel identities. [Details](literature.md) |
| Separate raw ZIP regression | [checkfits.py](checkfits.py) uses scalar sampling, QR and a different regression origin. Maximum difference from the rounded [support table](support.csv) below 5 × 10⁻¹² in all 633 estimates and errors. The closest peer and residual decisions were respectively 0.000683 and 0.000893 log units from their cutoffs. |
| Effect of the disputed composition | Excluding **both** fit groups of Y016 leaves 637 order changes among 21,528 pairs. The focal comparison is unaffected. |
| Uncertain observation identities | [Independent enumeration of labelled groupings](test_grouping.py) agrees with the rational bounds for every focal formulation. The results cannot infer how many samples existed. |
| Prospective checks | Tested the blank inputs, rejection of reused preparation IDs, ties, strict thresholds, paired decisions and exact small-instance planning cases. All experimental forms remain empty. |

The replay uses the zero removals reported for the initial density screen. It does not independently retrain that screen or the original machine-learning workflow. Alternative subsamples hold that step fixed. The D2 and D3 comparisons are numerical reconstructions checked against available outputs. No saved D3 model is asserted to be the truth about the liquid.

## What the ranking checks isolate

- The estimated advantage of B over A at −20 °C is +0.728900, +0.480066 and −0.303941 mS/cm for D1, D2 and D3. All three smaller switches among the 10 higher-EMC comparisons first occur between D1 and D2.
- [Twelve cases](factorial.csv) hold exclusions fixed and integrate over the final log fits. The order switches when both −20 and −10 °C lose their lowest selected observation. This statement concerns those cases only.
- [120 ordered selections](triples.csv) reuse positions in both liquids at every eligible temperature. Of 47 cases with no retained value for A at −20 °C, 23 rank A higher. The shared positions differ from [varying a single temperature](setpoint.csv).
- [All-draw averaging](averaged.csv) enumerates every interim draw and every final draw for each specified selection, then cross-checks the fitted logs against rational projection weights. Of 400 cross-formulation selection pairs, 200 favour A. A second set of 180 cases varies one temperature at a time. The [supplement](supplement.pdf) gives a one-reading substitution that changes the order with the final counts unchanged. These cases overlap. Their frequencies are not estimates of laboratory probabilities.

## Review materials

The [article](article.pdf) and [supplement](supplement.pdf) are nine and ten pages. The four plots are vector PDFs. The document fonts are embedded, and the GitHub target paths in PDF links were checked against the repository. The ZIP contains the two research directories and an internal SHA-256 inventory. The email draft and journal planning remain on GitHub outside the scientific ZIP. The article and supplement still need human author decisions and independent verification.
