# Filtering can reverse low-temperature conductivity rankings in lithium electrolytes

**Research draft for independent review** · 1 January 2027 · [Article, 9 pages](article.pdf) · [Supplement, 10 pages](supplement.pdf) · [Download all review files](https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/manuscripts/cold-electrolyte/review-package.zip)

Two battery liquids switch places in a cold-weather screening test when the same laboratory records are processed differently. At −20 °C the filtered curve puts one liquid first even though **all six of its readings at that temperature have been left out**. A scientist choosing between the liquids needs to know which readings went into each curve.

[Yan and colleagues](https://doi.org/10.1039/D3TA06249J) made the measurements. [Fischer and colleagues](https://doi.org/10.1039/D6DD00149A) released the [lithium data](https://doi.org/10.5281/zenodo.18429013) alongside their sodium study. Their [software release](https://doi.org/10.5281/zenodo.20748573) already compares processing methods and plots separated cold readings. Here we test the consequences for a **choice between formulations**. The researchers have not reviewed or endorsed this analysis.

## How the choice changes

The two liquids contain about equal moles of LiFSI and LiPF₆. **A** uses 70/0/30 ethylene carbonate, propylene carbonate and ethyl methyl carbonate by solvent weight. **B** uses 63/7/30. Salt loading differs slightly, 0.8868 versus 0.8952 mol/kg of solvent. The numbers below are fitted conductivities in mS/cm.

| Processing at −20 °C | A, ID 132 | B, ID 133 | Readings used at −20 °C, A / B | Higher estimate |
|---|---:|---:|---:|---|
| D1 · Original curves | 1.298 | 2.027 | 6 / 6 | B by 0.729 |
| D2 · Reduced set | 1.612 | 2.092 | 3 / 3 | B by 0.480 |
| D3 · Additional filters | 2.394 | 2.090 | **0 / 3** | **A by 0.304** |

![Three selected readings for A are removed in two stages. The fitted rank of A and B switches between the reduced and filtered schemes.](figures/reversal.png)

For A, the lowest selected reading had no close neighbour. The two higher readings disagreed with an interim fit. The final estimate extrapolates from −10 °C and warmer. Swapping one selected reading for another at **0 °C alone** also switches the predicted winner at −20 °C. [Trace each exclusion](d3.csv) · [All fitted values](support.csv) · [A single substitution, Supplement S10](supplement.pdf)

Across five salt mixtures, **21 of 36** readings for A and **1 of 26** for B fell below a retrospective threshold of 1.25 mS/cm. The lone exception in B was the lowest reading of all 62. The archive lacks preparation identities. These counts cannot tell us the probability of a new sample performing poorly, whether anything froze, or how a battery will operate. The formulations were already known.

## For the reviewing scientist

| First question | Where to check |
|---|---|
| What did the originating group already show? | [Source map, attribution and priority limits](literature.md) · [Original data notes](../../projects/frontiers/cold-electrolyte/SOURCES.md) |
| Can the result be reconstructed? | [Reproduction guide](REPRODUCE.md) · [Verification record](verification.md) · [All 62 readings](focal.csv) |
| What should a screening report preserve? | [Ten distribution summaries](screen.csv) · [Reusable single-temperature tool](screen.py) · [Subset counts](subsets.csv) |
| What can settle the scientific question? | [Two validation studies and blank inputs](validation.md) · [Original pilot](../../projects/frontiers/cold-electrolyte/experiment.md) |
| What is still required for publication? | [Journal fit, author decisions and AI disclosure](https://github.com/JaredVogler2/Battery_Agent/blob/main/manuscripts/cold-electrolyte/submission.md) · [Proposed collaboration](https://github.com/JaredVogler2/Battery_Agent/blob/main/manuscripts/cold-electrolyte/collaborators.md) |

OpenAI Codex and parallel AI agents contributed substantially to the work. This draft awaits independent human verification, complete comparison with the journal texts and supplements, and agreement on authorship. No new experimental results, submission or patent claim are represented here.
