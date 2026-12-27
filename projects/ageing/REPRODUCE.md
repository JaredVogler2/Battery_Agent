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
