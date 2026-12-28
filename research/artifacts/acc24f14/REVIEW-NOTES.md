# Publication assessment

**Develop a measurement methods paper on when the fourth reading helps.** Pages 12–14 address the hardest question. Optimizing the two earlier observation times is allowed in the three-reading comparison, with the present required. In a specific bounded-error model, extra history makes the four-reading advantage grow from below the numerical certificate width to roughly 6%. The example assumes a 1000 mV sum of absolute initial mode voltages, a free offset, a 0.5 mV error bound per observation, perfect timestamps and uninterrupted free relaxation. No battery performance gain follows.

The general result on pages 4–6 shows precisely when more history first helps an optimally timed pair in the interior regime. The numerical bounds on the fourth reading are separate. They demonstrate strict improvement for the illustrated range from 2.069 through 2.3 s of history. A strict mathematical onset time for the fourth reading remains unresolved.

## Relation to previous work

I checked the formulation in Brown and Grabovsky, [On feasibility of extrapolation of completely monotone functions](https://arxiv.org/abs/2401.15178v2), equations 2.1–2.4, Theorem 2.1 and section 7. The comparison uses a relative L2 discrepancy between completely monotone functions. Their difference already permits opposing signs. The support of the extremal measure in Theorem 7.1 refers to decay rates. Our discrete constraint applies to sampling times. We impose an absolute amplitude budget, a free offset and a uniform error per observation. Their results motivate this analysis and do not settle the finite comparison by direct substitution.

The other literature comparisons in research/prior-work.md are preliminary. Review work on optimal recovery with pointwise errors, sampling widths, exponential regression and Chebyshev systems before claiming priority. The finite-pulse diffusion shape and the idea of forecasting voltage from relaxation are established. The four-reading result and the lag cutoff are the specific candidates for peer review. No patentability conclusion, journal submission or new physical experiment.

## Scientific checks

The measured three-reading comparison loses on average to both the pair designed for bounded error and an exploratory two-point rule fitted on other cells. Report this result. The fitted rule used three LFP cells in rotation. The independent sodium transfer uses only one cell. On a separate product comparison, log time can also perform well. Shortened A123 pulses and much longer HAKADI discharges give conflicting evidence about the role of pulse duration. The fourth reading at rounded times lowers mean absolute error on each of the three LFP cells and raises it on the sodium cell. See page 15 and rounded-times.txt. These are the same cells analyzed earlier. The four-reading guarantee is theoretical and has no new cell validation.

Before submission, obtain an independent expert review of both the continuous proof and the finite covering of admissible three-reading schedules. Test sensitivity to timing jitter, shared meter bias, rest current and uncertainty about the magnitude and signs of initial modes. For physical validation freeze timing rules in advance, use new lots and an independent voltage channel, and compare both average error and the most adverse cases. Use cell-level estimates. Thousands of repeated pauses cannot substitute for independent batteries.

## Data attribution

Pier Giuseppe Anselma, Phillip Kollmeyer, Jeremy Lempert and Ziyu Zhao, [Battery Aging Dataset for HEV Drive Cycles applied to 2.5Ah A123 LFP Cells](https://doi.org/10.5683/SP3/23MFNE), Borealis 2023, version 1.1. A123 adaptations including summaries and plots are under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We checked duplicates, selected rests, fitted and tested voltage predictors, summarized errors and plotted contrasts. See projects/ageing/A123_DATA.md.

Mönikes, [HAKADI measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/tree/a13c42d6191927a813bdb9e4ea525579c1c8a130/Measurement_Data/HPPC_Test), [CC0](https://creativecommons.org/publicdomain/zero/1.0/). We extracted rests and calculated errors on one cell.

Mathias Rehm, Marco Fischer, Manuel Rubio Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen, [Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries](https://doi.org/10.1016/j.jpowsour.2025.236290), [TUM data](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected discharge pulses and rests, computed forecast errors and plotted the comparison by temperature. No endorsement by any data provider is implied.
