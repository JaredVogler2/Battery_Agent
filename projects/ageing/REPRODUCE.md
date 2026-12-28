# Reproducing the partial-discharge benchmark

Run from the repository root using Python 3.12 and NumPy 2.3.5. Primary results and the second-study subset are included as derived measurements. To regenerate predictions offline, use

```sh
python projects/ageing/scripts/benchmark.py
python projects/ageing/scripts/robustness.py
python projects/ageing/scripts/transfer.py
python manuscripts/archive-audit/errors.py
python tools/verify.py
git diff -- projects/ageing/results manuscripts/archive-audit
```

For raw-data verification run these steps **before** the offline analysis. Use a directory outside Git. The first two lines use the A01 inventory and approximately 1.1 GB of text exports. Retrieval reuses files that pass the published checksum. A changed archive requires review. The final command requires the [stationary study downloads](../stationary/REPRODUCE.md) for 10, 20 and 25 °C under /tmp/tum-battery. Only the four CY text files per temperature are read.

```sh
python projects/ageing/scripts/checkups.py /tmp/a02
python projects/ageing/scripts/prefix.py /tmp/a02
python projects/ageing/scripts/transfer.py /tmp/tum-battery
```

## Measurement and sampling

The [plan](BENCHMARK_PLAN.md) was committed at 9719e36, with the short-record amendment at e778615, before scoring. The [external plan](TRANSFER_PLAN.md) was committed at 797baeb after development scoring. These are timestamped project records, not formal preregistrations. The [index](results/folds.csv) references MATLAB files. For this benchmark we selected the first four digests per serial after sorting and used corresponding All_Cells text paths obtained by replacing the extension. Each text file is verified using its own SHA3-512 in the pinned manifest. No MATLAB execution is needed.

- The first pair of commands 17 and 18 after charge steps 14 and 15 measures nominal 0.625 A discharge followed by a voltage hold. Use final magnitudes of Ah-Step for each step, summed in mAh. Compare signed current integrated with right endpoints over step time to within 0.5% of that total. Mean current magnitude in step 17 is the absolute step Ah divided by its duration. Use the first occurrence even when the test repeats. The start field is the test timestamp, not an inferred ageing clock.
- Voltage samples are taken at the last reading at or before each minute with 1 ms tolerance for clock rounding and at most 15 s staleness. The model inputs are the leading voltage samples only. Nameplate, full trace duration, serial, file identity, channel, protocol, temperature and future charge totals are excluded from the predictor. Total preceding charge is scored separately as a direct comparator.
- The [primary table](results/prefixes.csv) has 130 records. See [two exclusions](results/exclusions.csv) and [the shorter record](results/short.csv). Missing records are never imputed. The primary table conditions even the short predictors on reaching 30 minutes, hence the sensitivity analysis. Suffixes of file names are not cycle numbers.
- For transfer use lines 24 and 25 and then 124 and 125, with voltage readings from the first step of each pair. Require exact source checksums and match measured capacities against the previously derived S03 table within 0.0001 mAh. [Input](results/transfer_inputs.csv) · [Predictions](results/transfer_predictions.csv) · [Summary](results/transfer.csv).

## Models and error tables

The ridge model fits an unpenalized intercept and solves squared-error minimization with unit L2 penalty on coefficients after training-only centering and population standard deviation scaling. Constant columns use scale one. Nearest-neighbor distances are ordinary Euclidean distances in volts. Equal-distance labels are averaged. Both use all training observations equally. Assess predictions with equal weight per serial after averaging a cell's absolute errors. Bias is estimate minus measurement. The record-level error percentiles are not cell-weighted. Leaving out a protocol means withholding every cell in that protocol in turn.

[Benchmark](results/benchmark.csv) · [Per-record estimates](results/predictions.csv) · [Paired cell scores](results/paired.csv) · [Shuffles](results/shuffles.csv) · [Alternative cell splits](results/regroup.csv) · [Subgroups](results/subgroups.csv)

The first shuffle comparison uses the fixed A01 serial folds as the reference. Shuffles preserve protocol-by-fold counts of check-ups. The additional cell permutations either preserve accepted record count within each protocol or preserve numbers of cells per protocol only. Shuffled tests contain different configurations of repeated measurements. Fold and shuffle results are dependent, so percentiles describe sensitivity to assignment. The twin test deliberately injects the target example once for each curated test record in that fold. It uses the MATLAB copy indicator to simulate exact copies of the derived observation. It does not claim that text exports are duplicated.

## Credits and scope

- J. Bahrke et al., [TUM commercial sodium-ion ageing measurements](https://doi.org/10.14459/2026mp1840745) and [associated paper](https://doi.org/10.1039/D6EB00020G), 2026.
- M. Rehm et al., [TUM comparative electrical performance measurements](https://doi.org/10.14459/2024mp1762675) and [associated paper](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025.

Source data are credited under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The extracted measurements, filtering, partitioning, models, derived error tables and figure are our modifications. No endorsement by the original investigators is implied.

## Optional independent implementation

With scikit-learn 1.8.0 installed, run `python projects/ageing/scripts/crosscheck.py`. Its brute-force nearest neighbor and SVD ridge pipelines reproduced all 130 fixed-fold predictions for both 15-minute models to within 0.000001 mAh. This checks the estimator implementation using the same extracted inputs and partitions. It does not independently verify the measuring equipment.

## Calendar storage and voltage comparisons, A04–A08

Use Python 3.12.14 and NumPy 2.3.5 from the repository root. The source studies and CC BY 4.0 attribution above apply to all extracts and figures. The records are secondary analyses. The protocol commits are internal ordering records. They do not constitute independent registration.

For an offline run, the derived CSV files are already included.

```sh
python projects/ageing/scripts/transient.py
python projects/ageing/scripts/voltage.py
python projects/ageing/scripts/sequence.py --ninth-only
python manuscripts/calendar-checks/figure.py
python projects/ageing/scripts/voltage_figure.py
python tools/verify.py
git diff -- projects/ageing/results manuscripts/calendar-checks
```

The offline tests recompute the capacity, energy and prediction comparisons from the released measurements. To repeat extraction as well, first obtain the A02 exports with checkups.py as above, then use the following commands. Allow roughly 1 GB for calendar exports through the A07 comparison and 1.2 GB for the 24 efficiency files. Files are reused on repeat runs. The CY-only downloader includes the three previously sampled temperatures. It can use the same location as the stationary study.

```sh
python projects/ageing/scripts/calendar_files.py /tmp/a04 --initial --intermediate
python projects/ageing/scripts/transient_data.py --fetch /tmp/tum-battery
python projects/ageing/scripts/transient_data.py /tmp/a02 /tmp/a04 /tmp/tum-battery
python projects/ageing/scripts/transient.py
python projects/ageing/scripts/calendar_pairs.py /tmp/a04
python projects/ageing/scripts/arrival.py /tmp/a04
python projects/ageing/scripts/voltage.py /tmp/a04
python projects/ageing/scripts/countercheck.py /tmp/a04
python projects/ageing/scripts/sequence.py --ninth-only
python tools/verify.py
```

The [calendar downloader](scripts/calendar_files.py) uses the TUM manifest pinned in audit.py, verifying every retrieved text export using SHA3-512. Calendar files retain original folder names except the final folder, stored at the download root. The Rehm efficiency files use the stationary manifests and the [additional hashes](hot_inputs.sha256) and [sizes](hot_sizes.txt) for CY files at 30, 35 and 45 °C. These SHA-256 digests are repository fingerprints.

- [A04](POLARIZATION_PLAN.md) at 0c8df4f. The [extractor](scripts/transient_data.py) uses 10 s and every minute through 15. Use the last recorded point at or before the requested time, allowing 1 ms for clock rounding and 1 s staleness. Require current within 2% of 0.625 A at each sample. Reused measurements must agree with the earlier prefixes and transfer inputs to their saved precision. [Analysis](POLARIZATION.md)
- [A05](CALENDAR_PLAN.md) at ca701b1. [Script](scripts/calendar_pairs.py) · [Paired mAh and retention](results/calendar_pairs.csv) · [Channel and target audit](results/calendar_metadata.csv) · [Missing files](results/calendar_exclusions.csv) · [Contrasts](results/calendar_contrasts.csv) · [Sensitivity](results/calendar_summary.csv). The suffix is nominal charge percent. Start and end are visit start timestamps. Primary means use one row per serial from 00_Init_CUs. Four alternate exports in 00_neu have the same start dates and reference measurements. Two of those exports (008, 052) end prematurely later in the test. Cell 080 occurs only in the alternate folder. Cells 078 and 084 have intermediate records through check six. None of the three has a final record.
- [A06](ARRIVAL_PLAN.md) at 607257e. [Script](scripts/arrival.py) · [Cell results](results/arrival_cells.csv) · [Step checks](results/arrival_checks.csv) · [Group means](results/arrival_groups.csv) · [Contrasts](results/arrival_contrasts.csv) · [Sensitivity](results/arrival_summary.csv). Positive values mean energy delivered. The near-zero comparisons use absolute arrival Wh divided by the final reference Wh. The four-hour sensitivity accepts pauses within one second of four hours. See the [methods and figure](../../manuscripts/calendar-checks/) for both calendar comparisons.
- [A07](VOLTAGE_PLAN.md) at e2eba0a. Use [other cells' first visits](results/voltage_inputs.csv) for the calibration. [Voltage comparison](VOLTAGE.md) · [Counter check](scripts/countercheck.py). The independent check differences cumulative Ah and Wh across step boundaries and recomputes the interpolation without NumPy. The check uses the same original records.
- [A08](SEQUENCE_PLAN.md) at d068821. The [ninth-visit sensitivity](results/sequence_ninth.csv) runs offline. For the intervening visits, fetch the additional text files with `python projects/ageing/scripts/calendar_files.py /tmp/a04 --sequence`, then run `python projects/ageing/scripts/sequence.py /tmp/a04`. Preserve the original results. Review every exclusion, visit order and test channel before reporting any new result.

## Calibration and history checks

[Voltage uncertainty](VOLTAGE_LIMITS.md) · [A11 plan](HISTORY_PLAN.md) · [Analysis and figure](HISTORY.md) · [Source code](scripts/history.cjs)

Use Node.js 18 or later from the repository root. The analysis uses the JavaScript standard library and no external packages. Run this independent check separately from the Python suite.

```sh
node projects/ageing/scripts/history.cjs
```

The default command recomputes the five CSVs and the SVG in memory and compares them to the distributed files. Use `node projects/ageing/scripts/history.cjs --write` to regenerate. Input files come from A05, A06 and A07, all in the results directory. Regenerate those with the preceding raw-data steps if needed.

- [Predictions](results/history_predictions.csv) use Wh. The prior residual equals prior measured Wh minus the A07 lookup. The final signed error is estimate minus actual. The other-cell residual uses both target and donor exclusions.
- [Summary](results/history_summary.csv) uses one row per model and scoring subset. Models lookup, carry, personal and population are voltage alone, previous energy, own residual and other-cell residual, respectively. Counts compare the personal method against each alternative using 1e−10 Wh tie tolerance. Prefix omit removes a condition or serial only from scoring. [Full-set decision](results/history_gate.csv)
- [Calibration deletions](results/voltage_deletions.csv) remove one additional training serial while keeping the same 22 ninth visits. [Voltage bounds](results/voltage_bounds.csv) identify the pair attaining each maximum gap. The suffix on each ID denotes the visit folder. Energies are fixed while voltage tolerance changes. Calculations use integer nanovolts for interval endpoints.
- Consistency tests check chronology, serials, earlier predictions, final-label isolation, tied knots, endpoint clamping and interval feasibility. The A11 calculations and the A07 sensitivity analysis reuse already inspected outcomes. Neither is independent physical replication.

## Transfer and follow-up

[A08–A10 and A12–A15 paper](../../manuscripts/energy-transfer/) · [Transfer plan](CYCLING_ENERGY_PLAN.md) · [History plan](TRANSFER_HISTORY_PLAN.md) · [Repeat plan](REPEAT_PLAN.md)

Use Python 3.12 with NumPy from the repository root. The commands below after the first block use the released A05–A07 measurements, including the earlier visit-ten comparison. Regenerating those earlier inputs from raw data is a separate step above. Run `python3 -m unittest discover -s projects/ageing/scripts` offline for the predictions, decisions and sensitivity checks. These tests cannot verify raw file contents.

The raw comparison needs about 4.2 GiB outside Git. Use one folder for both cycling samples and the intermediate calendar subfolders. The existing calendar downloader also fetches the 35 final files, which these scripts do not use directly.

~~~sh
python3 projects/ageing/scripts/checkups.py /tmp/energy-transfer
python3 projects/ageing/scripts/checkups.py /tmp/energy-transfer --repeat
python3 projects/ageing/scripts/calendar_files.py /tmp/energy-transfer --intermediate --sequence
~~~

~~~sh
python3 projects/ageing/scripts/sequence.py /tmp/energy-transfer
python3 projects/ageing/scripts/cycling_energy.py --raw /tmp/energy-transfer
python3 projects/ageing/scripts/repeat_energy.py --raw /tmp/energy-transfer
python3 projects/ageing/scripts/check_transfer.py /tmp/energy-transfer
python3 projects/ageing/scripts/follow_up.py
python3 projects/ageing/scripts/rollback.py --raw /tmp/energy-transfer
python3 manuscripts/energy-transfer/figure.py
python3 tools/verify.py
git diff -- projects/ageing/results manuscripts/energy-transfer
~~~

[Sequence](scripts/sequence.py) and the figure write their outputs. To rebuild instead of comparing the other five scripts' CSVs, add `--write` to their commands in this order. With no raw folder, [cycling](scripts/cycling_energy.py), [repeat](scripts/repeat_energy.py), [follow-up](scripts/follow_up.py) and [counter audit](scripts/rollback.py) use the released extracts. [The separate counter and chronology check](scripts/check_transfer.py) requires raw exports.

- The [first sample](results/cycling_inputs.csv) combines 132 cycling and 46 calendar checks. The [second sample](results/repeat_inputs.csv) has 183 other cycling checks. The [other calendar visits](results/sequence_inputs.csv) contribute 164. The [calendar references](results/follow_up_references.csv) are an independent calculation on the same 210 calendar exports. All dates are local strings from the archive, with no time-zone conversion.
- The summary tables give equal weight to each serial present in a subset. Subset means may not combine to the overall mean. In the [first decisions](results/cycling_gates.csv) and [repeat decisions](results/repeat_full_gates.csv), every comparator must pass for the screen to pass. Leave-one-out gain is the smallest comparator minus candidate MAE when individually omitting scoring serials. Calibration remains fixed.
- In the [repeat coverage table](results/repeat_coverage.csv), tests and pairs are sample-wide denominators. Records, cells, median days, possible group changes under ±5 mV and zero corrections refer to the specific row. The [repeat plan](REPEAT_PLAN.md) tests two criteria separately. A successful small-change subset cannot override a failed overall screen.
- [Counter maxima](results/rollback_steps.csv) retain the adjacent pair with largest signed Ah-Step increase per discharge step. The scope is steps 11, 12 and the second 17 and 18. A negative maximum means all changes were negative. The 1 mAh threshold and follow-up comparisons are descriptive, chosen after inspecting the original outcomes.

## Forecast timing and pulse tests

From the repository root with Python 3.11+ and NumPy, compare the committed results offline. The pulse tests reuse the first-visit calibration in voltage_inputs.csv. The cycling analysis uses cycling_inputs.csv and repeat_inputs.csv. Recompute the A18–A19 tables before the rate analyses when rebuilding.

~~~sh
python3 projects/ageing/scripts/availability.py
python3 projects/ageing/scripts/intermittent.py
python3 projects/ageing/scripts/rate_change.py
python3 projects/ageing/scripts/rate_error.py
python3 projects/ageing/scripts/rate_sensitivity.py
python3 projects/ageing/scripts/test_forecast.py
python3 projects/ageing/scripts/test_rate_change.py
python3 manuscripts/intermittent-energy/figure.py
~~~

For a raw replay use dedicated directories outside the checkout and allow several GB. The first two downloads reuse the A09 and A13 samples. The third completes all 818 cycling files. The final two commands share 24 open-circuit exports, about 1 GB. The fetchers check source digests. Omit --fetch after downloading. Add --write to an analysis command to regenerate its CSV outputs. Re-run the offline checks and inspect any diff.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 projects/ageing/scripts/checkups.py /tmp/energy-transfer
python3 projects/ageing/scripts/checkups.py /tmp/energy-transfer --repeat
python3 projects/ageing/scripts/checkups.py /tmp/energy-transfer --remaining
python3 projects/ageing/scripts/availability.py --raw /tmp/energy-transfer
python3 projects/ageing/scripts/intermittent.py --raw /tmp/rehm-ocv --fetch
python3 projects/ageing/scripts/rate_change.py --raw /tmp/rehm-ocv
~~~

[Forecast timing](../../manuscripts/forecast-timing/) · [Pulse estimates](../../manuscripts/intermittent-energy/) · [Rate comparison](../../manuscripts/rate-change/) · [Rehm file manifest](intermittent.tsv)

## Additional cell models

[Transfer and plateau study](../../manuscripts/chemistry-transfer/) · [Plan](CHEMISTRY_TRANSFER_PLAN.md) · [Source manifest](chemistry.tsv)

From the repository root run the offline comparisons with Python 3.11+ and NumPy. A27 also reads the original CY results from the previous section.

~~~sh
python3 projects/ageing/scripts/chemistry.py
python3 projects/ageing/scripts/plateau.py
python3 projects/ageing/scripts/energy_budget.py
python3 projects/ageing/scripts/test_chemistry.py
python3 manuscripts/chemistry-transfer/figure.py
~~~

The optional raw replay downloads about 2.2 GB from the [Rehm archive](https://doi.org/10.14459/2024mp1762675) into a directory outside Git. Retain the double header in the original file. The parser verifies the repeated fragment before using the complete suffix in a temporary directory. The offline analysis stores only the surrounding C/20 curve knots used in interpolation and the pulse inputs.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 projects/ageing/scripts/chemistry.py --raw /tmp/rehm-ocv --fetch
~~~

Omit --fetch on subsequent runs. Append --write to the raw comparison to regenerate extracts and results. Then use --write on plateau.py and energy_budget.py before regenerating the figure. The tests include prefix conflicts, interpolation ties, counter timing, forecast independence from upcoming energy, exhaustive small interval problems and equal weighting of serials.

## Voltage during rest

[A28–A30 study](../../manuscripts/rest-information/) · [Plan](MEMORY_PLAN.md) · [Rehm measurements](https://doi.org/10.14459/2024mp1762675), CC BY 4.0. Run from the repository root with Python 3.11 or newer.

~~~sh
python3 projects/ageing/scripts/rest_bounds.py
python3 projects/ageing/scripts/rest_transfer.py
python3 manuscripts/rest-information/figure.py
~~~

For raw verification, supply the 24 CY and 48 HAIDI/HAKADI exports together outside Git. The first two commands retrieve missing files. Use the original repeated prefix on the affected HAIDI file.

~~~sh
python3 projects/ageing/scripts/intermittent.py --raw /tmp/rehm-ocv --fetch
python3 projects/ageing/scripts/chemistry.py --raw /tmp/rehm-ocv --fetch
python3 projects/ageing/scripts/pause_times.py --raw /tmp/rehm-ocv
~~~

The first two programs check the target energy extracts. The third reconstructs 1,355 windows. Omit --fetch for cached copies. Append --write to the relevant Python analyses to replace derived tables after review. Regenerate the SVG last.

## A123 checks

[A31–A32 study](../../manuscripts/a123-ageing/) · [Plan](A123_PLAN.md) · [Archive, terms and audit](A123_DATA.md). Default offline checks read the committed audit and observations.

~~~sh
python3 projects/ageing/scripts/a123.py
python3 projects/ageing/scripts/test_memory.py
~~~

For the optional source replay, use empty external directories. The downloader reads ZIP directories and compressed member ranges for 118 HPPC CSVs. The extract runs offline on those files. The optional last command fetches three MATLAB files, compares them to the initial CSVs, and requires NumPy and SciPy. Drop --fetch for local verification of the format pairs.

~~~sh
python3 projects/ageing/scripts/borealis.py /tmp/borealis-csv
python3 projects/ageing/scripts/a123_extract.py --raw /tmp/borealis-csv
python3 projects/ageing/scripts/a123_formats.py --raw /tmp/borealis-mat --csv /tmp/borealis-csv --fetch
~~~

The downloader compares source identity with [a123.tsv](a123.tsv). Only use its --write option when intentionally replacing the pinned manifest after a source review. The MATLAB check uses [a123_formats.tsv](a123_formats.tsv). To rebuild derived CSVs use --write on a123_extract.py and then a123.py. The tests cover clock resets, offset geometry, excluded future energies, ties, interior extrema, chronological donors and the released tables.

## Paired capacity tests

[A34–A38 working paper](../../manuscripts/capacity-energy/) · [A34–A36 plan](CAPACITY_PLAN.md) · [Revised order](REVERSE_PLAN.md) · [Source terms and audit](A123_DATA.md#paired-1c-discharge-checks). Use Python 3.11+ from the repository root. The default analysis uses the capacity audit and prefix minima plus A31–A32 extracts.

~~~sh
python3 projects/ageing/scripts/capacity_pairs.py
python3 projects/ageing/scripts/capacity_window.py
python3 projects/ageing/scripts/test_capacity.py
python3 manuscripts/capacity-energy/figure.py
~~~

Replay from 241 original files using a separate folder. Also replay the A123 HPPC checks above for the pulse inputs.

~~~sh
python3 projects/ageing/scripts/borealis_capacity.py /tmp/borealis-capacity
python3 projects/ageing/scripts/capacity_extract.py --raw /tmp/borealis-capacity
~~~

The downloader compares ZIP directories and verifies each member against [a123_capacity.tsv](a123_capacity.tsv). Pass --offline to verify cached files without requests. Only use its --write option when deliberately replacing the source manifest after review. To regenerate the derived tables add --write to capacity_extract.py, capacity_pairs.py and capacity_window.py in order, then redraw the figure. The audit and alignment tables are recomputed on raw replay. The tests cover chronology, prevention of future-value leakage, crossing confirmation, prefix extrema at knots and sign changes.

## Discharge windows and threshold order

[A39–43 and A45](../../manuscripts/window-transfer/) · [A44](../../manuscripts/cutoff-sensitivity/) · [Sodium plan](SODIUM_WINDOW_PLAN.md) · [Endpoint plan](ENDPOINT_PLAN.md) · [Joint error plan](ORDER_PLAN.md). Use Python 3.11+ from the repository root. Offline commands work from the included tables.

~~~sh
python3 projects/ageing/scripts/voltage_windows.py
python3 projects/ageing/scripts/cutoff.py
python3 projects/ageing/scripts/order.py
python3 projects/ageing/scripts/test_windows.py
python3 manuscripts/window-transfer/figure.py
~~~

For full source replay use separate folders outside the checkout. Reuse the 818 files from the three checkups.py commands under [forecast timing](#forecast-timing-and-pulse-tests) and the 241 files from [paired capacity tests](#paired-capacity-tests). The Samsung importer uses NumPy and SciPy with MATLAB support. This run used Python 3.12, NumPy 2.3.5 and SciPy 1.17.0.

~~~sh
python3 projects/ageing/scripts/duque_source.py /tmp/duque-1c
python3 projects/ageing/scripts/duque_extract.py --raw /tmp/duque-1c
python3 projects/ageing/scripts/sodium_extract.py --raw /tmp/energy-transfer
python3 projects/ageing/scripts/cutoff.py --raw /tmp/borealis-capacity
~~~

The Samsung downloader checks the [v2.0 catalog](https://doi.org/10.5683/SP3/UYPYDJ), ZIP directories and [289-member inventory](duque.tsv) across nine archives. It uses HTTP range requests and checks member lengths, CRC and SHA-256 locally. Whole ZIP checksums are catalog identifiers only. Use --offline on duque_source.py to verify existing members without network access. The sodium importer uses the A16 inventory and SHA3-512. The cutoff script checks the A34 audit and selects A38 pairs. See [Samsung and sodium licenses](../../manuscripts/window-transfer/#data-changes-and-reuse) and [A123 terms](A123_DATA.md).

Analysis commands compare generated CSVs by default. Add --write to regenerate, first the raw analyses then the offline analyses. The figure generator rewrites its SVG. Inspect git diff. Audits describe original exports. Comparison rows keep the reference for each retained visit and exact endpoint choice. The frequency table gives pooled counts and equal-serial percentages. Agreement rows show matched decisions. Life tables give start and end observations, first low reading, prior check before a confirmed pair, pair start and confirmation. Empty crossing fields indicate censoring. The order table gives one row per possible Ah pair. See the [inequalities and explicit tie checks](../../manuscripts/window-transfer/order.md). Threshold order is evaluated on the fixed right-endpoint spans only.

## Matched discharge rates

[Matched rates](../../manuscripts/rate-visits/) · [Thermal supplement](../../manuscripts/rate-visits/thermal.md) · [Primary plan](RATE_VISIT_PLAN.md) · [Exploratory plan](THERMAL_RATE_PLAN.md) · [Data credit and adaptation terms](../../manuscripts/rate-visits/#data-and-terms)

For offline reproduction from the root use Python 3.11+ with NumPy, plus SciPy for the LP cross-check. Run the following sequence.

~~~sh
python3 projects/ageing/scripts/rate_visits.py
python3 projects/ageing/scripts/rate_thermal.py
python3 projects/ageing/scripts/test_rates.py
python3 projects/ageing/scripts/check_rate_lp.py
python3 manuscripts/rate-visits/figure.py
~~~

To rebuild from source, first obtain the nine-archive subset of nominal 1C tests as above and add 1,135 half-rate and 289 double-rate extracts in the same external folder. Both manifests are pinned to Borealis v2.0. [Additional manifest](duque_rates.tsv) · [Retrieval](scripts/duque_rates_source.py). Use SciPy with MATLAB support. The full run used Python 3.12, NumPy 2.3.5 and SciPy 1.17.0.

~~~sh
python3 projects/ageing/scripts/duque_source.py /tmp/duque-1c
python3 projects/ageing/scripts/duque_rates_source.py /tmp/duque-1c
python3 projects/ageing/scripts/rate_extract.py --raw /tmp/duque-1c
~~~

Both fetchers accept --offline. Each analysis compares to disk by default. To regenerate, add --write to rate_extract.py, rate_visits.py and rate_thermal.py in that order and rerun the offline checks. The figure script rewrites its SVG.

The rates_ files distinguish input screening (audit), test matching (visits), full and partial work (parts and prefix), events (life), normalized gaps (retention), fixed-charge differences (contrast and summary), model contradictions (current), coefficient constraints (thermal) and independent temperature error thresholds (threshold). Join by record name, or by case and schedule folder. In the life and model results cycle refers to the corresponding 1C label. First selects the earliest initial half-rate test per visit. Second moves the baseline to the second matched visit. Matched requires valid temperature and a starting spread at most 2 °C. Compact limits between-test gaps to 4 hours. Both requires two clean distinct initial half-rate tests. Adjacent requires the next original schedule folder for confirmation. See the [supplement](../../manuscripts/rate-visits/thermal.md) for sign conventions and limiting values.

## Shared windows and temperature audit

[A54–A59](../../manuscripts/shared-windows/) use the same manifests and external source folder as the matched discharge analysis above. For raw replay, first check rates_audit.csv and rates_prefix.csv as above. Then run both extractors against all 1,713 files. Each checks the source manifest and audit again.

~~~sh
python3 projects/ageing/scripts/shared_extract.py --raw /tmp/duque-1c
python3 projects/ageing/scripts/rate_jumps.py --raw /tmp/duque-1c
~~~

For offline checks use NumPy and SciPy with HiGHS. We used Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. Solvers and rounding can vary across versions.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 projects/ageing/scripts/shared_rate.py
python3 projects/ageing/scripts/visit_influence.py
python3 projects/ageing/scripts/check_projection.py
python3 projects/ageing/scripts/rate_coefficient.py
python3 projects/ageing/scripts/test_shared.py
python3 projects/ageing/scripts/test_rate_jumps.py
python3 manuscripts/shared-windows/figure.py
~~~

Each extractor and analysis compares against disk by default. To regenerate, add --write in order to both extractors, shared_rate.py, visit_influence.py and rate_coefficient.py. Repeat the checks. The figure script always writes its SVG. Adapted shared_ CSVs, manuscript tables and SVG use the [source attribution and terms](../../manuscripts/shared-windows/#data-and-terms).

- windows gives 36 entries per usable trace. Equal x_Ah and y_Ah indicate a local bound. Otherwise the row bounds a charge-weighted mean. Entries precede the intersection with rates_prefix and numerical padding.
- models compares sign, cohort, window and drift assumptions. Blank drift fields mean untested or already excluded. support gives the limiting grid inequalities before the temperature allowance. projection gives a compact coefficient interval per visit, sign and test. Empty branches have no endpoints.
- influence gives the smallest number of whole visits that must be omitted at ±0.5 °C, one example, any unique single omission and the remaining omissions after a specified removal. jumps counts adjacent temperature changes by rate and repeat. coefficient compares minimum absolute common coefficients with the worst separate-visit minimum. Blank common values denote infeasibility. The fail columns allow individual coefficients of either sign.
- Cycle numbers refer to the 1C filename. Use cohort, cell and cycle together. Compact is a subset of primary and reuses its temperature audit. Repeat cohorts overlap.

## Sodium rate and registration tests

[A60–65](../../manuscripts/sodium-rates/) use the same 818 files as A39. Follow the three acquisition commands under [forecast timing](#forecast-timing-and-pulse-tests) and verify [the two reference cycles](#discharge-windows-and-threshold-order). Keep the source directory outside Git. Use Python 3.11+ and NumPy. The original replay used Python 3.12 and NumPy 2.3.5.

~~~sh
python3 projects/ageing/scripts/sodium_rate_extract.py --raw /tmp/energy-transfer
python3 projects/ageing/scripts/sodium_rate.py
python3 projects/ageing/scripts/sodium_registration.py --raw /tmp/energy-transfer
python3 projects/ageing/scripts/check_registration.py --raw /tmp/energy-transfer
python3 projects/ageing/scripts/test_sodium_rate.py
python3 manuscripts/sodium-rates/figure.py
~~~

The first three commands compare byte for byte with saved CSVs. Add --write to those three in order to regenerate. The fourth reads the raw endpoint files again with a separate parser and verifies the threshold signs using monotonicity instead of searching the window vertices. The second and last two commands work offline with only the repository. The figure command rewrites the SVG. See [attribution](../../manuscripts/sodium-rates/#source-and-reuse).

The sodium_rate_ filenames distinguish the trace audit, window witnesses, visit pairs (visits), endpoint comparisons (final), record selection (screen), sign counts (summary), local changes at MJBRe021 (nearby) and critical shifts (registration). Use record and role for a trace, baseline and record for a pair. Empty values retain unsupported or unobserved measurements. Cell counts in the summary count serials with comparisons. Widths use Ah and the shifts use mAh except for witness fields ending in skip_Ah. A role of charge measures backward from the end of line 54. The column repeated counts adjacent equal sample IDs. The back_step field uses zero-based indexing for the endpoint of the largest reversal, meaningful only when back_mAh is positive.
