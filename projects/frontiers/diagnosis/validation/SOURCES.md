# F16 · Provenance, replay and related work

[Main results](README.md) · [Proofs](METHODS.md) · [Primary plan](PLAN.md) · [Later challenge](EXTENSION_PLAN.md)

## Data

Binghan Cui, Han Wang, Renlong Li et al., “[Long-sequence voltage series forecasting for internal short circuit early detection of lithium-ion batteries](https://doi.org/10.1016/j.patter.2023.100732),” *Patterns* (2023). [Open text](https://pmc.ncbi.nlm.nih.gov/articles/PMC10318363/) · [Data DOI, V1.0](https://doi.org/10.5281/zenodo.7703318) · [Authors' V1.0 tree linked from the deposit](https://github.com/swhlqu/voltage_prediction_and_ISC_detection/tree/V1.0). Accessed 28 December 2026.

The supplement in that tree, `Supplementary files.pdf`, has SHA-256 `92193755adc4219c829a068903b20112d1022c84fa7f5edc42183f81de45bd38`. Use Note 1 for equipment, charging, discharge, and the lost record. Use Tables S1–S3 for the policies, label split, chemistry and random duty cycle and Table S5 for the alternating order. The authors report 18650 graphite cells, nominally 2.7 Ah NCM811 and 2.4 Ah NCM523. They used a LAND CT2001, constant-current then constant-voltage charging to 4.2 V with a C/5 cutoff, and nominal discharge to 2.75 V. Nominal rates identify files only. For example, NCM811 nominal 1C charging records can be near 2.9 A. The calculations integrate the recorded current.

| Group | Cell numbers from S1 | Source folders | Role here |
|---|---|---|---|
| CC811_fit | 1–32 except the ten below | NCM811_NORMAL_TEST/CC and NCM811_ISC_TEST/CC | Explore and set thresholds |
| CC811 | 1, 6, 9, 10, 12, 13, 16, 17, 31, 32 | Same | Primary held-out test |
| CC523 | 33–36 | NCM523_dataset, BD and CS, CCCV | Chemistry and rate transfer |
| DST811 | 37–52 | NCM811_NORMAL_TEST/DST and NCM811_ISC_TEST/DST | Dynamic stress test |
| DST523 | 53–56 | NCM523_dataset, BD and CS, DST | Dynamic stress test |
| RT811 | 57 | NCM811_Random_test, BD and CS | Later random-profile test |

The CC811 split matches the authors' TRS/VLS battery assignments in S1. We reserved *all* the remaining groups here, irrespective of Cui's assignment. This is a different full-cycle question from the paper's voltage forecasting. The long-life series, cells 58–70, is outside the plans. It assigns different cells to different loads and provides no same-cell alternating reference of this kind.

[Main manifest](source.csv) and [random manifest](random_source.csv) give the relative filename, cell, group, ordered resistance slot, shunt indicator, source SHA-256 and every exclusion. The suffix `1000ohm` in a BD file marks the first ordinary cycle, which had no external resistor. A CS file with this suffix marks the nominal 1,000 Ω bypass. Slots descend through 1,000, 900, 800, 700, 600, 500, 400, 300, 200, 100, 50, 30, 20 and 10 Ω. We infer order from S5, without independent acquisition dates or switching logs.

The 1,596 inputs include 1,344 CSV and 252 XLSX files. Three duplicate pairs are identical at the byte level. On cell 30 the ordinary 200 Ω slot repeats 900 Ω and on cell 45 ordinary 600 Ω repeats 700 Ω. Retain the earlier slot in each. On cell 45 bypass 30 and 20 Ω are identical. Note 1 says 30 Ω is lost, so retain the file marked 20 Ω as a working assignment. `DST811_no45` excludes this entire cell. No two retained files have the same SHA-256. One ordinary development file, cell 7 at slot 30 Ω, ends about 876 mV above nominal discharge cutoff. We preserve it as a failed endpoint check.

The data DOI metadata identifies open access. We did not find an explicit redistribution license for the individual time series there. Only checksums, identifiers, derived measurements, model comparisons and our own graphics are included here. Consult the original source for the data and terms.

## Reproduce

From this directory with Python 3.11 or newer, the publication tables and image can be verified entirely offline using the standard library.

~~~sh
python3 -B test_validation.py
~~~

The test suite verifies the [primary analysis](validation.py), [uncertainty and order analysis](robust.py), [paired reference check](pair_audit.py), [SVG generator](figure.py) and synthetic physical invariants. Two extra checks run when `CUI_SOURCE` is set. The raw replay used Python 3.12.14, NumPy 2.3.5 and openpyxl 3.1.5. Use an unmodified V1.0 directory with the original relative paths and bytes from the two manifests. A local cache with files gzip-compressed individually under their unique original basename plus `.gz` also works.

~~~sh
CUI_SOURCE=/path/to/V1.0 python3 -B test_validation.py
~~~

[Replay](replay.py) verifies each hash, including excluded duplicates, checks both five-column headers, and requires finite time, current, capacity and voltage in each nonempty row of each leg. It uses seconds, A, Ah, an unused SOC/DOD field, and V. The first five columns contain charge and the last five contain discharge. Only fully blank rows in a leg are skipped. All distinct records have at least one repeated timestamp. The largest adjacent within-leg interval is 12 seconds. The [main](features.csv) and [random](random_features.csv) outputs contain one row per input including exclusion status. [Clock checks](clocks.csv) and [random clock checks](random_clocks.csv) add terminal voltage errors, interpolation widths, discharge counter decreases and a left-rectangle estimate of reverse charge throughput for auditing. All saved diagnostic results are deterministic. For the primary comparisons only the phase-relative measurements enter the statistical scores. `single_mS` is unlabelled. Columns from `scale_nominal` onward in the feature files use the supplied resistor for **model checking only**.

[Readout](readout.py) accepts four anonymous phase arrays from an existing cycle and its first ordinary reference. It has no file, cell ID or resistance argument. The additional raw test replays 28 labelled challenges after shifting both phase clocks independently to a common origin and clearing both capacity counters. The six anonymous outputs must reproduce the archived scores to five decimal places. Unblinded labels are still required to select the ordinary references and evaluate the results.

The scripts verify by default. To intentionally regenerate the derived files after a change, run in this order with `CUI_SOURCE` already exported.

~~~sh
python3 -B replay.py --write
python3 -B validation.py --write
python3 -B robust.py --write
python3 -B pair_audit.py --write
python3 -B figure.py --write
python3 -B test_validation.py
~~~

The local plans document the sequence of work. They were written during this analysis. They do not constitute an independently time-stamped preregistration. The uncertainty bound, reference-substitution test, omissions, fitted effective voltage and order contrasts are secondary checks on data already scored. The common-multiplier analysis followed those checks. Its full-cycle bounds are exploratory. There was no additional unexamined alternating cohort. Early landmark variants were explored on the development records and discarded. The single random-profile cell was kept for the separate challenge in the [secondary plan](EXTENSION_PLAN.md).

## Prior work and limits to interpretation

* Cui et al. used a learned prediction error from discharge windows. Their common upstream meter and parallel resistor explain why the measured current can differ from electrochemical current. They note the difficulty of weaker shunts. F16 evaluates integrated accounting and checks for confounding from clocks, order and endpoint mismatch. Here the evidence arrives after both recorded legs.
* M. Seo et al., “[Online Detection of Soft Internal Short Circuit in Lithium-Ion Batteries at Various Standard Charging Ranges](https://doi.org/10.1109/ACCESS.2020.2987363),” *IEEE Access* (2020), use a circuit model and inferred open-circuit voltage to estimate short resistance in standard charging. F16 does not directly compare their data or accuracy.
* S. V. Sazhin et al., “[Enhancing Li-Ion Battery Safety by Early Detection of Nascent Internal Shorts](https://doi.org/10.1149/2.0431701jes),” *Journal of The Electrochemical Society*, published online December 2016, study a self-discharge current measurement under potentiostatic conditions. No analogous controlled overvoltage is available in the cycling files used here. These last two literature comparisons are based on the published abstracts.

### U.S. grant leads

A focused [first-claim search](prior.py) over the [same pinned public corpus](../../../../research/patents/) returned [26 grant IDs](first_claims.csv). The source is [mhurhangee's normalized first claims](https://huggingface.co/datasets/mhurhangee/us_patent_claim1/tree/be0923cadfaaf175f959224a9bb9394c38f86c71), derived from PatentsView, with annual [file fingerprints](../../../../research/patents/sources.csv) covering 2005 through part of 2025. The search requires a cell or battery term and proximity of fault terms to charging, capacity or taper terms, or a constant-voltage timing and fault pattern. Hits include unrelated uses. Each hash covers the exact UTF-8 text in the corpus. To replay using the 21 local Parquet files and DuckDB 2.0.1, run `python3 -B prior.py /path/to/claims-folder`. This optional search is separate from the battery tests.

| U.S. grant | Relevant matter in the normalized first claim |
|---|---|
| [10,908,227](https://patents.justia.com/patent/10908227) | Aligns charge or discharge capacity against voltage and uses the aligned comparison or coulombic efficiency in a test preceding short-resistance calculation |
| [10,974,613](https://patents.justia.com/patent/10974613) | Aligned characteristics or coulombic efficiency in a safety probability and discharging method |
| [11,768,244](https://patents.justia.com/patent/11768244) | Compares constant-voltage duration with limits associated with charging modes |
| [11,894,527](https://patents.justia.com/patent/11894527) | Uses two current-change intervals with constant-voltage and current control in a self-discharge measurement |
| [12,061,241](https://patents.justia.com/patent/12061241) | Uses charging-current slope under constant voltage, with a subsequent slope check following an indication |

These observations concern the normalized first claims only. The links identify the grants. We did not verify the full grant text, status, other claims or families for this screen. Vocabulary, length filtering, missing years, applications, jurisdictions and other disclosures limit coverage. Charge accounting, characteristic alignment and taper monitoring have substantial prior work. This public study supports a narrow empirical and mathematical comparison. It establishes no novelty, legal rights, clearance or safety performance.
