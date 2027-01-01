# A cold conductivity split in lithium battery electrolytes

**F21 · 1 January 2027 · Reanalysis of published measurements and a proposed test**

**[Publication draft and complete review package](../../../manuscripts/cold-electrolyte/)** · [What the original investigators already showed](../../../manuscripts/cold-electrolyte/literature.md) · [Test of a ranking reversal](../../../manuscripts/cold-electrolyte/validation.md)

[Two advances in brief](https://github.com/JaredVogler2/Battery_Agent/blob/main/projects/frontiers/advances/brief.pdf) · [Complete data including 62 focal traces](data/curves.csv) · [Analysis](analysis.md) · [Pairing and resampling](pairing.md) · [Pilot](experiment.md) · [Sources](SOURCES.md) · [Reproduce](REPRODUCE.md)

A lithium battery's liquid carries charged particles between its electrodes. The same recipe sometimes conducted well in the cold and sometimes conducted less than half as well. The engineering opportunity is to screen for **how often the liquid performs poorly**, alongside its typical performance.

**Candidate change.** For a formulation constrained to 30% ethyl methyl carbonate (EMC) by solvent weight, replace 7 percentage points of ethylene carbonate (EC) with propylene carbonate (PC). That moves from **70/0/30 to 63/7/30 EC/PC/EMC**. Salt is additional. These nominal formulations were already measured by [Yan and colleagues](https://doi.org/10.1039/D3TA06249J) and released in [Fischer et al.](https://doi.org/10.5281/zenodo.18429013). We found a repeated split across five salt compositions and a failure mode for screening from a single fitted curve.

![All 62 observations at minus 20 degrees Celsius with fitted values overlaid for five salt mixtures](splits.svg)

## What changed at −20 °C

We counted low readings below **1.25 mS/cm**, an exploratory threshold inside a large empty interval. Within the 62 records, every cutoff above 1.006 and up to 1.794 gives the same labels. Each row compares two nearby salt loadings. LiFSI is lithium bis(fluorosulfonyl)imide. The remaining salt is lithium hexafluorophosphate (LiPF₆).

| LiFSI share of salt, nominal mol% | Low readings before → after | Mean, before → after (mS/cm) | Mean among higher readings, before → after |
|---:|---:|---:|---:|
| 0 | 5/8 → 0/4 | 1.281 → 2.026 | 2.046 → 2.026 |
| 10 | 6/8 → 1/6 | 1.119 → 1.758 | 1.967 → 1.994 |
| 50 | 3/6 → 0/6 | 1.511 → 2.055 | 2.261 → 2.055 |
| 90 | 4/6 → 0/4 | 1.391 → 2.437 | 2.403 → 2.437 |
| 100 | 3/8 → 0/6 | 1.871 → 2.459 | 2.416 → 2.459 |

- **Frequency.** The pooled count falls from **21/36 to 1/26**. The one exception, at 10 mol% LiFSI, was the worst of all 62 readings, about 0.574 mS/cm. These are counts of archived measurements at this temperature. The number of independent preparations is unknown.
- **Magnitude.** Giving each salt blend equal weight, the mean moves from **1.435 to 2.147 mS/cm**. Among observations above the cutoff it moves from **2.219 to 2.194**. A change in the frequency of low readings can account for the entire apparent gain. These conditional averages do not identify a physical state.
- **No threshold needed to find the pattern.** Discard each recipe's highest and lowest reading and inspect the largest ratio between neighbors in the sorted remainder. Among 74 eligible recipes the five originals rank first through fifth at −30, −20 and −10 °C. At −20 °C the five gaps are **2.03–2.50 times** and the next largest is **1.43 times**. The three temperatures come from the same experiment.
- **Why a fitted curve can mislead.** The archived smooth estimate for each of the five originals falls in its own gap. For the all-LiFSI case the curve predicts **1.700**, with readings just below and above at **0.999 and 2.310**. A researcher choosing a liquid for minimum performance needs the spread as well as the fit.

**A narrow target.** In [15 comparisons](analysis.md#does-the-separation-survive-changing-the-question), replacing one tenth of the initial EC with PC gave a +0.712 mS/cm change at 30% EMC, +0.009 at 50% and +0.002 at 70%. The absolute-gap ranking without a salt filter also puts the original five first among 160 eligible recipes in the primary collection at each cold temperature. A different formulation in the second collection displaces one of them at two temperatures.

## Where it could fail

All five original recipes appear together before the PC variants in the source file. At 20 °C their within-recipe variability is also larger. Different preparation blocks or equipment could contribute. A simple multiplicative calibration change cannot remove the entire split under the [normalization check](analysis.md). The archive does not identify crystals or establish causality. No new cells were built.

The 7% option has the highest median conductivity at −20 °C in **each** of the five [fixed-EMC comparisons](results/allocation.csv). That advantage depends on what the designer holds fixed. With LiPF₆ alone, a 30/0/70 solvent blend already gave a median of **2.605 mS/cm** versus **2.017** for the proposed 63/7/30 blend, at somewhat different salt loadings. The latter had the higher median at 60 °C, **15.834 versus 13.784**. There is no evidence here that it wins on safety, energy, power or life.

A shortcut based on the 0 °C and 20 °C readings separated the two groups in this file. In a [second collection](https://doi.org/10.5281/zenodo.7244939) it gave **12 false alarms in 60 traces**, with no true low readings and no comparable high-EC recipes. Keep the direct cold measurement. [All scope checks](results/transfer.csv)

## What to test first

Use **0.90 mol LiPF₆ per kilogram of solvent** in the two proposed formulations and a 63/0/37 dilution control. Randomize independent preparations, include electrode contact and long cold holds, and measure phase changes directly. If the control works equally well, the evidence for PC specifically weakens. If the advantage vanishes with carbon contact or time, stop before cell development. [Protocol, statistical design and scoring tool](experiment.md)

The [prior-art check](https://github.com/JaredVogler2/Battery_Agent/tree/main/research/patents/solutions) finds broad solvent overlap with a US grant. The prospective contribution is a way to expose a hidden performance risk and a controlled test of its cause. Publication priority, legal novelty and commercial suitability remain open.
