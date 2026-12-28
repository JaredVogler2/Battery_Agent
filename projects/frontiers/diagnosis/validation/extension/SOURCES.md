# F16 extension · Sources, related work and reproducibility

[Results](README.md) · [Mathematics](METHODS.md) · [Study plan](PLAN.md) · [Secondary plan](FOLLOWUP.md)

## University of Maryland CALCE battery data

Source accessed 28 December 2026. [CALCE Battery Data](https://calce.umd.edu/battery-data), Prismatic Cells, CS2 Battery, Data and Test Description. Page SHA-256 at access was `1dab122bd293c514488f067e1c747937e34da5741d2049870112da06130664da`. The [file manifest](books.csv) pins every workbook independently. The source ZIP for each cell follows the pattern [CS2_33.zip](https://web.calce.umd.edu/batteries/data/CS2_33.zip) with the corresponding cell number from the manifest.

The CALCE site lists prismatic 1,100 mAh cells with a lithium cobalt oxide cathode and traces of manganese. The usual protocol is 0.5C to 4.2 V, then hold to below 0.05 A, with discharge to 2.7 V except where overridden. We use the measured data instead of reconstructing unobserved portions from the nominal profiles. The site describes these as cycling and ageing programmes. We found no report of deliberate parallel resistors on these cells. We cannot independently certify their absence or exclude intrinsic parasitic loss.

| CALCE type | Pilot | Transfer | Description from the catalogue |
|---|---|---|---|
| 1 | 33 | 34 | 0.5C discharge |
| 2 | — | 35, 36, 37, 38 | 1C discharge |
| 3 | 3 | 9 | Discharge current alternates among 0.11, 0.22, 0.55, 1.1, 1.65 and 2.2 A |
| 4 | — | 7 | 0.55 A and changing cutoff |
| 5 | 5 | 6 | Initial full cycle, then approximately 2.7–3.77 V |
| 6 | — | 24, 25 | Initial full cycle, then approximately 3.77–4.2 V |

The two other CS2 cells, 8 and 21, use the CADEX tester and a different logging format. They were outside the [planned Arbin cohort](PLAN.md). We read all 13 Arbin ZIP directories, ordered regular date-stamped workbooks by date in the filename and used five preselected ordinal positions per cell. We inspected the earliest selected workbook on each of three pilot cells before finalizing the extraction rule. We reserved all five files on each pilot cell from the transfer group. They were never pooled into its 50-file result.

The 65 workbooks have 65 distinct SHA-256 digests and 1,280,552 channel rows before removing four repeated boundary records. Files span different portions of the cell histories. The filename date is not necessarily the first acquisition date. Files were never concatenated. [Integrity audit](integrity.csv) · [Checkpoint aggregates](segments.csv). Two CS2_5 workbooks (selected positions 4 and 5) contain restarts or counter decreases. The first also contains a block with nonpositive voltages. Both are excluded from the primary totals and retained as abstentions. Valid pieces remain in the audit. A separate sensitivity disallows any leg where the two-way counter difference lies more than 0.001 mAh outside the integrated adjacent-current range or any local difference above two seconds between the wall-clock and test-clock increments. This matters particularly on CS2_6 position 4, with a discrepancy of roughly 23 hours. That workbook is in the planned analysis and absent from the stricter sensitivity.

CALCE grants open access for research and requests citation of the relevant papers. Its CS2 list includes

1. Wei He et al., [Prognostics of lithium-ion batteries based on Dempster–Shafer theory and the Bayesian Monte Carlo method](https://doi.org/10.1016/j.jpowsour.2011.08.040), *Journal of Power Sources*, 196, 10314–10321 (2011).
2. Yinjiao Xing et al., [An ensemble model for predicting the remaining useful performance of lithium-ion batteries](https://doi.org/10.1016/j.microrel.2012.12.003), *Microelectronics Reliability*, 53, 811–820 (2013).
3. Nick Williard et al., [Comparative Analysis of Features for Determining State of Health in Lithium-Ion Batteries](https://doi.org/10.36001/ijphm.2013.v4i1.1437), *International Journal of Prognostics and Health Management*, vol. 4, issue 1 (2013 issue per CALCE).

The selected records are CALCE's. We derived the timing checks, integrated quantities, checkpoint summaries and model results and drew the figure. The source workbooks and time traces remain external.

## Alternating labelled challenges

Binghan Cui et al., [*Patterns* (2023)](https://doi.org/10.1016/j.patter.2023.100732) and [data V1.0](https://doi.org/10.5281/zenodo.7703318). [F16 source record, definitions and duplicates](../SOURCES.md) · [Additional integrals per cycle](cui_legs.csv). Each of the 57 cells has nominally 14 ordinary and 14 bypass records. The complete-sequence analyses omit cells 30 and 45 due to unresolved duplicate or missing slots. The isolated-record analysis retains all 1,593 distinct files. Charge, load and absolute-current integrals were rechecked against the original F16 phase totals. Active legs may be separated by unrecorded gaps. We use the supplied sequence from Supplementary Table S5 as the chronology. No independent timestamp or preparation record proves that only those currents flowed between legs. The joint analysis is conditional on that assumption or on the unrecorded effects fitting inside the allowed budgets.

We searched public dataset metadata for measured parallel resistors, short circuits and self-discharge. No second matched intervention series with accessible, leg-resolved, independently measured bypass currents was verified. For example, [10.5281/zenodo.25486283](https://doi.org/10.5281/zenodo.25486283) describes counterfactual injection and analysis on the **same** Cui dataset, [10.5281/zenodo.10656500](https://doi.org/10.5281/zenodo.10656500) describes vehicle failures rather than calibrated branch-current tests, and [10.25447/sit.21391377.v1](https://doi.org/10.25447/sit.21391377.v1) reports resting voltages. Those scope observations come from the metadata, without any inference about the validity of those studies. The CALCE comparison adds an independent ordinary protocol. The positive examples remain from one previously explored source.

## Closest related approaches

* T. Reichl and P. Hrzina, [Capacity Detection of Internal Short Circuit for Charge](https://doi.org/10.1149/08101.0209ecst) (2017) and [Capacity detection of internal short circuit](https://doi.org/10.1016/j.est.2017.12.006) (2018). The earlier abstract specifically discusses calculating internal short behaviour from capacity during charge. The single-cycle charge-cap comparison is in that broad family.
* K. Movassagh et al., [A Critical Look at Coulomb Counting Approach for State of Charge Estimation in Batteries](https://doi.org/10.3390/en14144074) (2021). Current error, numerical integration, capacity uncertainty and clock error are central concerns. Our sensitivity widths are assumptions, without a claim of calibrated confidence.
* Wang Jian-hong and R. A. Ramírez-Mendoza, [Applying Set Membership Strategy in State of Charge Estimation for Lithium-ion Battery](https://doi.org/10.37394/23202.2022.21.1) (2022). Bounded-noise state estimation and reachable sets have established battery applications.
* The one-sided recursion is also the standard storage-deficit calculation known as the **sequent peak algorithm**. See [On the equivalence of the sequent peak algorithm and the linear programming method for determining the capacity of a single reservoir](https://doi.org/10.1016/0022-1694%2886%2990146-0), *Journal of Hydrology* (1986). Here the unknown load enters through measured voltage integrals. The interval computations and the finite event-count comparison are applications of familiar techniques.

These comparisons are based on catalogue information, bibliographic records and available abstracts. They are not a systematic review. Earlier [F16 literature and claim leads](../SOURCES.md) also cover equivalent circuits, potentiostatic self-discharge, coulombic efficiency and taper monitoring.

## Supplemental U.S. patent screen

[claims.py](claims.py) screened 21 independently pinned [annual files](../../../../../research/patents/sources.csv) from the [shared patent study](../../../../../research/patents/), using [mhurhangee's first-claim dataset](https://huggingface.co/datasets/mhurhangee/us_patent_claim1/tree/be0923cadfaaf175f959224a9bb9394c38f86c71) derived from PatentsView. It selects cell or battery terms with charge-accounting language and either a fault or bound term. There were **87 distinct grants**, 17 with the fault terms, 72 with the bound terms, two in both sets. [IDs, years and SHA-256 of normalized text](claims.csv).

| Selected grant | Relevant matter in the normalized first claim |
|---|---|
| [US 10,073,145](https://patents.justia.com/patent/10073145) | Current integrals, voltage change and a self-discharge calculation depending on state areas |
| [US 10,908,227](https://patents.justia.com/patent/10908227) | Capacity–voltage alignment and an efficiency or aligned-characteristic test preceding short-resistance estimation |
| [US 11,513,162](https://patents.justia.com/patent/11513162) | Changes in state of charge and charge used for balancing over operating states |
| [US 11,867,765](https://patents.justia.com/patent/11867765) | Comparison to a virtual reference battery with an updateable electrochemical or equivalent-circuit model |
| [US 12,146,919](https://patents.justia.com/patent/12146919) | Ampere-hour integration and patterns in the state-of-charge trace of a starting battery |
| [US 12,235,322](https://patents.justia.com/patent/12235322) | Standby charge state change compared with expected discharge for leakage detection |

Only the normalized first claims were used. The matching expressions miss synonyms, other claims, publications outside 2005–partial 2025 and records omitted by the corpus. Links identify documents for further review. No complete claims, families, status, priority or clearance analysis is implied. This study establishes no patentability.

## Reproduce

Run commands from this directory. The standard-library suite checks the stored evidence and generated figure without a network connection. Python 3.12.14 was used.

~~~sh
python3 -B test_extension.py
~~~

Optional independent LP and mixed-integer confirmation used NumPy 2.3.5 and SciPy 1.17.0.

~~~sh
python3 -B verify_lp.py
~~~

Optional source replay also requires openpyxl 3.1.5 and NumPy. [source.py](source.py) with `--download` requests only public ZIP directories and the selected compressed ranges. Supply an external folder for 201,328,704 bytes of workbooks. If downloading manually, place the 65 files from [books.csv](books.csv) directly in the folder under their original basenames. The command without `--download` checks local hashes. Under `CUI_SOURCE` provide the original V1.0 files described in [F16](../SOURCES.md). Only the matching optional test runs if one variable is set.

~~~sh
export CALCE_CS2=/path/to/external/calce-folder
python3 -B source.py "$CALCE_CS2" --download
export CUI_SOURCE=/path/to/external/Cui-V1.0
python3 -B test_extension.py
~~~

The optional first-claim replay expects the shared study's 21 local Parquet files and DuckDB 2.0.1. Set `FIRST_CLAIMS` to their directory for the corresponding test, or use `python3 -B claims.py /path/to/claims-folder`. The default battery analysis needs no patent data.

The programs verify by default. To deliberately rebuild the derived files after a change, first export the raw battery paths, then use

~~~sh
python3 -B extract.py --write
python3 -B cui_source.py --write
python3 -B study.py --write
python3 -B schedule.py --write
python3 -B events.py --write
python3 -B compare.py --write
python3 -B thresholds.py --write
python3 -B figure.py --write
python3 -B test_extension.py
python3 -B verify_lp.py
~~~

The primary [plan](PLAN.md) is a dated local record with annotations made as issues arose, without external preregistration. [Later comparisons](FOLLOWUP.md) followed inspection of outcomes. No raw records were published by this analysis.
