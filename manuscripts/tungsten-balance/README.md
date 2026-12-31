# Testing a mass-loss explanation for the capacity gain of a washed tungsten-treated cathode

**Draft for independent scientific review** · 31 December 2026 · [Read the article](article.pdf) · [Proofs and experiment](supplement.pdf) · [Download the review package](https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/manuscripts/tungsten-balance/review-package.zip)

A powder can deliver more charge **per gram** after washing simply because some inactive material has gone down the drain. How much mass would have to disappear for this to explain the whole improvement? Can the reported elemental changes supply that much?

[Ying and colleagues](https://doi.org/10.1126/sciadv.aei9538) made and tested the material. They reported the wash comparison and proposed several mechanisms. We test a narrower explanation using their first-discharge curves and chemical assays. We collected no new cell data.

## What the comparison shows

Estimated capacities rise from **160.53 to 183.68 mAh/g** between C-LRMO and W-LRMO@Spinel in Fig. S16. If the total charge from the batch stayed fixed, the denominator would have to fall by 12.61%. The most favourable endpoints under our wider plot allowance still require about 7.08% dry mass loss.

| Calculation | Fraction of unwashed powder | Inputs |
|---|---:|---|
| Loss needed to explain the gain at the central readings | 12.61% | First-discharge endpoints |
| Smallest loss needed within the wide plot limits | 7.08% | Adverse shifts of five pixels |
| Ceiling from lost W as Li₂WO₄ | 2.10% | Measured initial cation mass as a floor |
| Ceiling allowing any neutral dry Li(I)–W(VI)–oxide mixture | 2.39% | Measured retained cation mass as a floor |
| Ceiling also allowing anhydrous LiOH and Li₂CO₃ | 3.17% | Same retained mass floor |
| Last ceiling with rounding and adverse 1% ratio errors | 4.84% | Independent shifts on each measured ratio to Mn |

The chemical cases are alternatives. They assume comparable powders, conserved Mn and no other material flows. The ceiling excludes a pure dilution explanation under those conditions. It cannot identify a mechanism, prove an energy increase per starting gram or establish actual yield. No manufacturing improvement or patentability claim follows.

**The result is sensitive to calibration.** Allowing both the chemical ratios and capacity scales to shift adversely by about 1.105%, in addition to rounding and graph limits, makes the broadest test inconclusive. The original plots cannot establish those tolerances. The [supplement](supplement.pdf) derives the boundary. A separate [precursor-dose check](source-audit.md) avoids the Mn assumption but requires information about yield before washing.

## What to do with the paper

1. Verify whether Fig. S16 and Table S2 use matching powder lots and whether the reported grams include the entire coating. Ask for the individual mass records, raw discharges and any dry recovery data.
2. Examine the [source audit](source-audit.md), [earlier work](literature.md) and [sensitivity calculations](bounds.csv). Try to invalidate the assumed material flows with observed fines, moisture, exchange or normalization differences.
3. Use the [matched-lot plan on p. S5](supplement.pdf) and [calculator](trial.md) to check charge and energy per starting gram separately. The supplied [example lots](trial_example.csv) are synthetic.
4. Review the [prospective collaborators and email](collaborators.md), [author responsibilities and submission plan](submission.md) and [verification record](verification.md). OpenAI Codex and parallel AI agents contributed substantially to the research, code, interpretation and writing. Human verification, originality review, authorship and journal eligibility remain open.

## Reproduce the calculation

From the repository root or the fully extracted archive, run with Python 3.11 or later.

~~~sh
python3 -B -S manuscripts/tungsten-balance/reproduce.py --tests
~~~

[Reproduction instructions](REPRODUCE.md) · [Mathematics and code](balance.py) · [Error boundary](frontier.csv) · [Source images remeasured numerically](source_endpoints.csv) · [Plot code](figures.py) · [Article source](article.tex) · [Supplement source](supplement.tex)

## Related work in the repository

The [original mass balance](../../projects/frontiers/oxygen/validation/redox/wash.md), [yield comparison](../../projects/frontiers/oxygen/validation/redox/yield/), [phase alternatives](../../projects/frontiers/oxygen/validation/redox/tungsten/evidence/) and [patent comparisons](../../projects/frontiers/oxygen/validation/redox/tungsten/prior.md) give background. A separate [model archive](../../projects/frontiers/oxygen/validation/redox/tungsten/models.md) contains selected relaxations and [electrostatic checks](../../projects/frontiers/oxygen/validation/redox/tungsten/review/) in an ideal crystal. Those predictions do not enter the mass bounds.
