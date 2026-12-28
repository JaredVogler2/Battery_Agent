# Evidence, replay and related claims

[Results](README.md) · [Mathematics](METHODS.md) · 28 December 2026

## Measurements

Binghan Cui, Han Wang, Renlong Li et al., [Long-sequence voltage series forecasting for internal short circuit early detection of lithium-ion batteries](https://doi.org/10.1016/j.patter.2023.100732), *Patterns* (2023). [Open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC10318363/) · [Zenodo V1.0](https://doi.org/10.5281/zenodo.7703318) · [V1.0 files](https://github.com/swhlqu/voltage_prediction_and_ISC_detection/tree/V1.0). See Supplementary Note 1 and Tables S1–S5 for LAND CT2001 testing, nominal assignments and order. We use graphite 18650 cells with 2.7 Ah NCM811 or 2.4 Ah NCM523 positive electrodes and their dynamic stress test files. The original article evaluates voltage prediction. Its early-warning task differs from estimating a signed change after several hours on a repeated profile.

* [Source hashes](../source.csv) cover the original recordings. [The earlier source explanation](../SOURCES.md) gives directories, layout, exclusions, supplement hash and data reuse notes. There are 15 cells 37–52 excluding 45 because of repeated or missing data, and four NCM523 cells 53–56 including the previous pilot 53. The 28 episodes per cell alternate nominally ordinary BD and shunted CS at slots 1,000, 900, 800, 700, 600, 500, 400, 300, 200, 100, 50, 30, 20, 10 Ω. The stated load is $1000/R$ mS on CS and zero on BD. Sequence is inferred from the published design without acquisition or switch logs. **An algorithm given the ordinal could simply look up the target.** No waveform scoring method here receives that input. Selecting a verified ordinary reference does require external information. A repeated fixed order may still encode ageing or other effects in the signals.
* [extract_contrast.py](extract_contrast.py) checks every one of the 532 raw SHA-256s via [the original reader](../replay.py). Only discharge time, current and voltage enter. The clock starts at the first discharge sample. [landmarks.csv](landmarks.csv) stores derived features at 50 mV spacing including 10 mV quantization replay. [pulse.csv](pulse.csv) checks the large step sizes against upstream measurements. Measurements are derived and rounded to nine decimal places. We found no explicit license for redistribution of individual waveforms and include no raw waveform files.
* [inputs.csv](inputs.csv) pins the original manifest, prior algorithms and the derived aggregates used for scoring and cross-checks. The earlier [voltage-only comparison](../intervention/) provides the ordinary reference clock and full-discharge controls. Its 3.50 V estimate and the recomputed first clock agree within 0.00001 mS. The secondary life analysis reads the earlier [three-marker table](../challenge/life.csv) from the separate fixed-assignment files, [hashes](../challenge/files.csv) and [URLs](../challenge/sources.csv). Fixed comparisons omit a pair if either required marker is absent. Their original extraction found comparable pulse stages using current. We did not rerun the full life histories through this new voltage-only detector.

## Prior work

The [earlier international claim comparison](../../../../../research/patents/international/diagnosis.md) and [later grant audit](../intervention/SOURCES.md) provide source directions and screening limits. We rely on those checks, with these specific implications.

| Prior material | What matters for this comparison |
|---|---|
| [US 10,908,227 B2](https://patents.justia.com/patent/10908227), claims 1, 4, 11, 12 and description Figs. 4D–4E, [USPTO image](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10908227), PDF p. 28 | Capacity–voltage alignment, a prior characteristic, resistance determination and the aligned charge difference divided by summed durations across opposite legs are close art. Our contrast uses two *discharges*, a sign-selected single exposure and a verification problem over bounded placement errors. Substituting time for delivered charge in a repeatable profile alone gives little basis for novelty. |
| [US 9,625,529 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9625529), claims 1, 6 and 22–25, PDF pp. 13–14 | Discharge voltage-step timing, reference updates and capacity/runtime estimation anticipate broad timer and refresh proposals. |
| [US 10,473,725 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10473725), claims 1, 6, PDF p. 11 | Leakage from two open-circuit voltages, a normal discharge profile and elapsed inspection time, with a normal leakage correction. Here the repeated pre-step voltage is a dynamic marker. |
| [US 11,215,679 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11215679), claims 1, 9–10, and [US 11,867,765 B2](https://patents.justia.com/patent/11867765), claims 1, 2, 4 | Relative capacity changes, voltage-based state comparison, leakage and adaptive comparator ideas have close precedent. The specific comparator and filtering conditions differ. |
| [Reichl and Hrzina](https://doi.org/10.1016/j.est.2017.12.006), [Movassagh et al.](https://doi.org/10.3390/en14144074) and [Wang and Ramírez-Mendoza](https://doi.org/10.37394/23202.2022.21.1) | Capacity-based short detection, current integration errors and bounded battery state estimates are established topics. The comparison here does not reconstruct their algorithms or measure superiority to them. |

Combining a discharge timer, matched voltage intervals, measured charge, a pulse resistance estimate and an ordinary control is technically straightforward. The useful research candidates are the **direct comparison with symmetric time-only controls**, the three-state falsification of one assignment under a stated budget and the bound on integrated duty despite an unknown placement shift. Linear optimization, interval propagation and minimax contrasts are standard mathematical tools. The prior searches are selective, with incomplete language, family and claim coverage. No legal assessment, guarantee of originality or freedom to operate follows.

## Reproduce

From this directory use Python 3.12. The standard-library replay usually takes about 15 s and requires the surrounding repository. It verifies the upstream pins, all calculated tables and graphic, signed and offset controls, marker behavior, bounded paths against integer enumeration, three-state certificates against independent direct fitting and reported scores. It skips raw replay unless `CUI_SOURCE` is supplied.

~~~sh
python3 -B test_contrast.py
CUI_SOURCE=/path/to/V1.0 python3 -B test_contrast.py
python3 -B crosscheck.py
~~~

Raw replay used Python 3.12.14, NumPy 2.3.5 and openpyxl 3.1.5. Supply the original source tree or gzip each original file independently under its unique base name plus `.gz` in one local directory. [Crosscheck](crosscheck.py) is optional and used SciPy 1.17.0 with HiGHS. It solves separate full trajectory linear programs for the two displacement signs and extrema on all 600 profiled scenarios and 250 deterministic random boxes. It requires agreement within $10^{-6}$ mAh. These are numerical checks, with no directed rounding or statistical coverage claim.

All table scripts verify by default, or regenerate with `--write`. To refresh after a reproducible source or method change, run these in order with `CUI_SOURCE` already exported.

~~~sh
python3 -B extract_contrast.py "$CUI_SOURCE" --write
python3 -B analysis.py --write
python3 -B reference.py --write
python3 -B signed.py --write
python3 -B drift_guard.py --write
python3 -B occupancy.py --write
python3 -B shift.py --write
python3 -B responsive.py --write
python3 -B contrast_figure.py --write
~~~

| Script | Output guide |
|---|---|
| [analysis.py](analysis.py) | [Per-episode estimates](episode.csv), [scores](scores.csv), [per-cell scores](cells.csv), [exploratory window grid](scope.csv) and [positive drift checks](drift.csv). `first` and `adjacent` are first and previous baselines. The latter can be loaded. |
| [reference.py](reference.py) | [Verified ordinary comparisons](ordinary.csv), [scores](verified.csv), [minimum-gain sweep](design.csv). Suffixes 35 and 36 refer to the 3.50 and 3.60 V stops. `R40` means fixed 40 mΩ. `planned` indicates the 3.90–3.50 V span, including subsequent methods on those states. |
| [signed.py](signed.py) | [All adjacent and skipped pairs](changes.csv), [direction scores](direction.csv), [held-cell calibration](fitted.csv) and [fixed assignment controls](fixed.csv). `voltage35` is the proposed signed comparison. `H` and `D` in the fixed series mean time and measured delivery. |
| [drift_guard.py](drift_guard.py) | [Profile checks](guard.csv), [flagged examples](departures.csv) and [earlier training markers](../challenge/training.csv) for the pulse timing comparison. |
| [occupancy.py](occupancy.py) | [No-template duty at central readings](bounds.csv) and [measurement widening](envelope.csv) on two examples. Blank bounds mean incompatibility. |
| [shift.py](shift.py) | [Constant-load feasibility](shift.csv), including minimum residual costs, comparison cells and voltage witnesses. |
| [responsive.py](responsive.py) | [Profiled duty](duty.csv) including shift stress, relaxed outer bounds, comparison with simpler inequalities, and amplitudes at each extremum. `inf` permits unrestricted amplitude. |
| [contrast_figure.py](contrast_figure.py) | [Paired means](paired.csv) and [graphic](comparison.svg). |
