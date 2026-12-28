# Sources, prior work and replay

[Results](README.md) · [Mathematics](METHODS.md) · 28 December 2026

## Experimental data

**Alternating interventions.** Binghan Cui et al., [Long-sequence voltage series forecasting for internal short circuit early detection of lithium-ion batteries](https://doi.org/10.1016/j.patter.2023.100732), *Patterns* (2023), [Zenodo V1.0](https://doi.org/10.5281/zenodo.7703318), [source tree](https://github.com/swhlqu/voltage_prediction_and_ISC_detection/tree/V1.0). Supplementary Note 1 and Tables S1–S5 describe the LAND CT2001, cell identities, rates, resistor targets and intervention order. See [source checksums](../source.csv) and [earlier extraction details](../SOURCES.md). No raw traces are republished.

* Dynamic NCM811 uses cells 37–52 excluding 45, which has duplicated or missing recordings. [Training aggregates](../challenge/training.csv) provide the earlier measurements. A fresh extraction from the 420 discharge waveforms and 112 NCM523 waveforms (cells 53–56) yields [markers.csv](markers.csv). All 532 reach the original voltage-only landmark. Clock origins, charge counters and gap lengths do not enter. Rounding voltages to 10 mV keeps every stop. Collapsing repeated times and retaining the first voltage before linear interpolation to 1 Hz loses 57 of 112 NCM523 stops, including the reference on each cell. The affected replay abstains.
* [Earlier phase totals](../features.csv) and [separate legs](../extension/cui_legs.csv) supply both-leg controls and the constant-current sensitivity on cells 1–36. Each reference analysis compares only eligible records. The primary dynamic endpoint is an interior pulse marker. The complete-leg check deliberately ignores endpoint guard failures and is diagnostic only.
* [Life records](../challenge/life.csv), [original file hashes](../challenge/files.csv) and [pinned URLs](../challenge/sources.csv) cover all 13 additional fixed-resistor assignments. [Cell 66](pilot.csv), at 400 Ω, provides a separate raw waveform comparison. The remaining fixed-history comparison uses only archived current-defined marker hours. Changing the reference does not restore information on the absolute background.

**Rate sweeps.** University of Maryland [CALCE Battery Data](https://calce.umd.edu/battery-data), CS2 type 3, cells 3 and 9, [selected workbook checksums](../extension/books.csv), [protocol, references and reuse](../extension/SOURCES.md). See He et al. [2011](https://doi.org/10.1016/j.jpowsour.2011.08.040), Xing et al. [2013](https://doi.org/10.1016/j.microrel.2012.12.003) and Williard et al. [2013](https://doi.org/10.36001/ijphm.2013.v4i1.1437). The [raw extractor](rate_source.py) reads all ten selected workbooks. Isolate constant discharge steps with current below −0.05 A, classify by nearest nominal current and require sextets in order, within 10 mA and 10 mV of the 2.70 V cutoff. Of 343 steps, one ends early at 3.664 V in cell 3, workbook 3, cycle 4. The 342 complete steps give 57 sweeps.

Primary $D$ is the change of the tester discharge counter from just before each step. Compute $J$ and an alternate $D$ by holding the first recorded value through the first logged step interval and trapezoids thereafter. The largest absolute charge difference is 0.051 mAh rounded up. Some last-workbook cell 9 high-rate steps have only two samples. Retain these in the [audit](rates.csv). These batteries aged, the rate order is fixed and the data have no independent intrinsic leakage measurements.

## Prior approaches and claims

Cui et al. predict voltage sequences under load. Our measurements need repeated duty and a long history to a late landmark. We did not compare early-warning performance. Capacity-based short detection by [Reichl and Hrzina](https://doi.org/10.1016/j.est.2017.12.006), and the [older patent comparison](../../../../../research/patents/international/diagnosis.md), narrow any novelty in estimating load from charge and elapsed time. In particular [US 10,908,227](https://patents.justia.com/patent/10908227) describes a resistance estimate using aligned capacity intervals, representative voltage and durations.

A [supplemental screen](patents.py) across the same [21 US grant files](../../../../../research/patents/sources.csv) returned [21 first claims](claims.csv) with battery, voltage, discharge, time and fault-related language. The [selected USPTO scans](grants.csv) are listed by URL and SHA-256. We read the relevant pages by OCR and compared normalized first claims. The closest technical overlaps include the following.

| Grant | Specific overlaps and limits |
|---|---|
| [US 9,625,529](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9625529), PDF pp. 13–14 | Claim 1 times voltage steps during discharge to calculate runtime and compensate remaining capacity. Claim 6 compares a measured step time with a stored time and replaces it when different. Claims 22–25 cover analogous apparatus functions. A voltage timer and reference refresh have close precedent. Here a particular pulse sequence selects comparable pre-step voltages to estimate a change in parallel conductance. |
| [US 10,473,725](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10473725), PDF p. 11 | Claim 1 uses two open-circuit voltages during ageing, capacities from a normal-cell discharge profile, and inspection time for leakage. Claim 6 subtracts the average normal leakage. Our clock uses durations to a repeated loaded-duty landmark. |
| [US 10,957,945](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10957945), PDF p. 13 | Claim 9 specifies an initial partial-discharge assessment followed by further timed partial discharges with voltage or relative impedance conditions to estimate battery state. This is relevant to any broad claim for timed partial tests. |
| [US 8,179,139](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8179139), PDF p. 10 | Claim 1 combines voltage drop during suspended current with a threshold raised in response to degradation. Age adaptation is an existing idea. |

The other two selected grants concern timed balancing under swelling conditions (US 11,196,096, claim 1) and open-circuit voltage comparisons over preset intervals (US 11,815,559, claim 1). [US 12,681,105](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12681105), claim 1 in the [international screen](../../../../../research/patents/international/index.csv), combines switched parallel resistors with neural-network peak imbalance detection. The present work issues no balancing commands. First-claim filters miss many documents, other claims and families. The technical contribution proposed for further review is the *resolution test and empirical comparison*. No patentability, clearance or safety conclusion is implied.

## Reproduction

Use Python 3.11+ from this directory. Run `python3 -B test_intervention.py` to verify all derived scores and the SVG, compare archived landmarks, test exact and indistinguishable examples and replay synthetic pulse crossings. This is offline with the standard library. `comparison.py`, `rates.py`, `readout.py`, `bounds.py`, `span.py`, `calibration.py`, `change.py` and `figure.py` each verify by default, or regenerate their own outputs with `--write`.

Optional raw replay uses the [F16 source directories](../SOURCES.md), the [CALCE and first-claim folders](../extension/SOURCES.md) and [life folder](../challenge/METHODS.md#replay) described previously. Dependencies are NumPy and openpyxl for the alternating and CALCE data, NumPy and pandas for cell 66, and DuckDB for first claims. All paths are local. Each environment variable activates only its corresponding optional check in the test suite. The equivalent direct commands are

~~~sh
python3 -B voltage_source.py "$CUI_SOURCE"
python3 -B rate_source.py "$CALCE_CS2"
python3 -B pilot.py "$CUI_CHALLENGE_LIFE/811_DST_400ohm.csv"
python3 -B patents.py "$FIRST_CLAIMS"
~~~

For full upstream verification run the [original F16 tests](../test_validation.py), [extension checks](../extension/test_extension.py) and [challenge tests](../challenge/test_challenge.py) with their documented environments. All raw-source scripts compare stored outputs unless `--write` is supplied. Tables in this directory use seven fractional digits except the CALCE step table, which uses nine. Calculations use ordinary binary floating point. The critical thresholds are conditional model limits, without statistical confidence coverage or directed-rounding guarantees.
