# Reproduce F21

[Study](README.md) · [Source versions](SOURCES.md) · [Data and licenses](data/) · [Statistical checks](pairing.md) · [Proposed experiment](experiment.md)

From this directory use Python 3.11 or later. The main check is offline with the standard library. It verifies the input hashes, recalculates all 20 result tables and compares their bytes. It also checks the calculation against small exhaustive assignments, thermodynamic limits and trial scoring cases.

```sh
python3 -B test_electrolyte.py -v
python3 -B ../advances/charts.py
```

The first command also runs `study.results()`, `pairing.results()`, `equilibrium.results()` and `trial.results()`. Each can be verified or regenerated separately with the same entry point, for example

```sh
python3 -B -c 'import study, pairing; study.verify(pairing.results())'
```

To deliberately regenerate a table set pass `write=True` as the second argument to `study.verify`. The pilot template is empty by design. Score a copy according to the [protocol](experiment.md).

## Optional raw replay

```sh
python3 -B extract.py --download
```

This retrieves the two versioned Zenodo deposits (~178 MB total), validates byte counts and SHA-256, reads the specified CSV members without executing upstream code and compares three stored data files. Downloads use a temporary directory. Existing copies work too. Keep the misspelled filename from the second deposit if using the examples below.

```sh
python3 -B extract.py --archives data.zip Conductivtiy_experiment.csv
python3 -B independent.py data.zip Conductivtiy_experiment.csv
python3 -B replay.py data.zip
```

The archive names above are paths supplied by the researcher. The optional `--write` flag for `extract.py` replaces the three extracts after input verification. [Independent audit](independent.py) reads raw inputs from scratch, checks all 5,035 second-archive conductivities against cell constant divided by resistance, checks masses and mole amounts and recomputes the main comparisons. It uses only the standard library. [Replay of the original fits](replay.py) uses NumPy, tested with 2.3.5. It reconstructs all 210 retained curves to a 1e−10 absolute tolerance without the original learning package. It checks the deposited fit procedure, without retraining the authors' optimization models.

## Result map

| Files in [results](results/) | Contents |
|---|---|
| `classification.csv`, `transfer.csv` | Per-block classification and performance by collection, salt range and monotonicity |
| `recipes.csv`, `allocation.csv`, `contrasts.csv` | All 78 in scope, fixed-EMC grid, five comparisons and their equal-weight summary |
| `gaps.csv`, `margins.csv`, `replicates.csv`, `normalization.csv` | All temperature rankings, error margins, four-trace subsets and unknown matching to 40 °C |
| `backgrounds.csv`, `absolute_gaps.csv` | Three matched solvent series and full-archive absolute gap rankings without a salt filter |
| `fits.csv`, `resampling.csv` | Match to archived model rows, fit errors, exact recombination counts and single-draw spread |
| `pairings.csv`, `persistence.csv` | Sharp correspondence intervals and adjacent-temperature test |
| `equilibrium.csv`, `activity_targets.csv` | Model cases and required equilibrium activity |
| `planning.csv`, `joint.csv`, `pilot_template.csv` | Exact decision probabilities under hypothetical rates and blank 36-block worksheet |

Temperatures in column names are °C. `min_k`, `max_k`, `mean_k`, `harmonic_k` and `mean_upper` refer to −20 °C. Ratio, error, probability and coefficient-of-variation columns are fractions unless explicitly given in percent. Counts of CSV records and physical samples serve different purposes.
