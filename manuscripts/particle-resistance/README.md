# Optical amplitudes alone leave single-particle resistance changes ambiguous

**Research article for coauthor review · 31 December 2026**

**[Read the paper](article.pdf)** · [Proofs and proposed experiment](supplement.pdf) · [Download the review ZIP](https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/manuscripts/particle-resistance/review-package.zip) · [Reproduce the results](REPRODUCE.md) · [Verification and checksums](verification.md)

A Prussian blue particle responded faster after its electrode was dried. How much did the resistance change? The brightness measurements alone leave room for two very different answers. We found circuits with a **fivefold** and a **twentyfold** change that both fit the 32 published amplitudes, assuming an error allowance of 5% of each peak. They even predict identical amplitude and phase at 0.2 and 0.4 Hz. Those phases are predictions. The allowance still needs calibration.

The useful result for an experimentalist is a way to test a large resistance change. It combines the optical curves, a pair of electrical readings and an independent limit on how much effective series capacitance can change across frequency. **No new particle was measured.** The model's series resistance can differ from the fitted particle resistor in the [original study](https://doi.org/10.1038/s41467-022-30058-4).

## What the calculation rules out

Assume both states share a passive storage response within each model, with a separate constant optical gain per state. Let $P$ be the limiting low-frequency effective series capacitance divided by the high-frequency limit. For a resistance ratio of at least 20 and the same 5% optical allowance, the table compares an exclusion across all finite positive spectra with a specific circuit that fits all 32 readings.

| Electrical assumption | Every fit requires | One fit achieves |
|---|---:|---:|
| No electrical observation | $P>7.2169745$ | $P=7.216974677665$ |
| Effective series capacitance falls by at most 4× from 0.01 to 10 Hz | $P>1513.59$ | $P<1513.61$ |
| Same maximum fall from 0.05 to 10 Hz | $P>1383.71$ | $P<1383.73$ |
| Same indicated fall from 0.05 to 10 Hz with up to 2% relative error per endpoint | $P>1285.38$ | $P<1285.40$ |

**Why try 0.05 Hz?** One period takes 20 seconds, down from 1,000 seconds in the [earlier test](../contact-band/dispersion/). A stable measurement may still require many periods. At the true fourfold limit, one of the two remaining frequency ranges must account for a capacitance change greater than 18.59×. A large hidden response could still exist. An independently justified ceiling on $P$ is essential to this rejection test.

**What survives?** Both circuits in Figure 1 fail the fourfold electrical limit at 0.05 Hz. A different fivefold control fits the optics within 2.914% of peak and passes with $P=1.763$. At 10% optical allowance even a twentyfold circuit can pass with $P<2.781$. The analytical precision in the table cannot compensate for uncertain optical calibration.

## For a prospective coauthor

1. **Experimental electrochemistry.** See page S5 of the [supplement](supplement.pdf). Determine whether enough stable cycles are available on one particle, characterize blank and phase error and establish which electrical branch the optics follow.
2. **Mathematics.** Check the optical-only proof on page S2 and the four-direction argument on page S3. Look for a derivation from [existing interpolation and dispersion bounds](literature.md) or a physical counterexample.
3. **Original calibration.** Determine which phase, gain and capacitance constraints were available in the published experiment. See the [workbook audit](../contact-provenance/) before interpreting the comparison.

[Seven prospective collaborators and three draft messages](collaborators.md) · [Journal policy, author checklist and cover letter](submission.md)

This is an AI-assisted draft awaiting independent human scientific evaluation, agreement about contributions and editorial eligibility checks. OpenAI Codex and parallel agents contributed to the research, analysis, code and writing. The draft does not claim scientific priority, acceptance or experimental validation. No prospective collaborator is listed as an author.

## Materials for review

| Files | Purpose |
|---|---|
| [Article](article.tex) · [Supplement](supplement.tex) · [Format](style.tex) · [Build](build.py) | Editable LaTeX sources and PDF build |
| [Figure 1](figures/figure1.pdf) · [Data](figures/comparison.csv) · [Figure 2](figures/figure2.pdf) · [Data](figures/dispersion.csv) · [Plotting](figures.py) | Matched optical circuits and capacitance comparisons |
| [Models and exclusions](certificates/cases.csv) · [Exact proof files](certificates/) · [Search](discover.py) | Nine additional circuits, including two cases without a completed lower proof |
| [Replay](reproduce.py) · [Shorter windows](windows.py) · [Controls](test_windows.py) · [Guide](REPRODUCE.md) | Rational checks, six test suites and optional source audit |
| [Archive](review-package.zip) · [Builder](bundle.py) | Portable subset with internal SHA-256 manifest. Outreach and submission notes are separate. |

From the root of either the repository or the extracted archive, run the following with Python 3.11 or later.

~~~sh
python3 -B manuscripts/particle-resistance/reproduce.py --tests
~~~

The workbook check is optional. Two of 30 tests skip without it. [Original workbook and attribution](REPRODUCE.md) · [Normalized optical fractions](../../projects/charging/results/contact_band_amplitudes.csv) · [Earlier matched circuits](../contact-identification/) · [Claim register](../../research/claims.csv)

The optical values are derived from Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang (2022), [Supplementary Figure 19](https://doi.org/10.1038/s41467-022-30058-4), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each state's amplitudes were converted to rational numbers and normalized by its observed peak. All fitted circuits, predicted phases and electrical restrictions are part of this secondary analysis.
