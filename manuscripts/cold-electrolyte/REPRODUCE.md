# Reproduce the cold-electrolyte study

[Article](article.pdf) · [Supplement](supplement.pdf) · [Source map](literature.md) · [Verification record](verification.md) · [Validation tools](validation.md)

Download [the ZIP](https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/manuscripts/cold-electrolyte/review-package.zip) and extract it, or clone the repository. Keep the two directory trees together. For the following commands start at the root containing `manuscripts/` and `projects/`. Python 3.11 or later is required. Tested on Linux with Python 3.12.14. Use the original LF line endings.

## 1. Check the stored evidence offline

```sh
python3 -B -S manuscripts/cold-electrolyte/reproduce.py --tests
```

No installation or network access is needed. This checks the 20 result tables in the original [study](../../projects/frontiers/cold-electrolyte/), recalculates the 11 standard-library tables in this directory, pins the eight NumPy outputs and runs 12 original and 27 manuscript tests. The standard-library tests check observations, exclusions, ranks, regression weights and the selected positions using stored outputs. They do not regenerate the random draws.

The ZIP also has a top-level `SHA256SUMS`. From the extracted root use `sha256sum -c SHA256SUMS --quiet` where GNU coreutils is available. [bundle.py](bundle.py) builds that inventory. The current repository ZIP itself is excluded. Historical links to other research projects and the optional chart builder in the earlier study refer to the full repository.

## 2. Repeat all numerical fits from the included inputs

```sh
python3 -m venv .venv
.venv/bin/python -m pip install numpy==2.3.5
.venv/bin/python -B manuscripts/cold-electrolyte/reproduce.py --tests --fits
```

If NumPy is already available, `python3 -B manuscripts/cold-electrolyte/reproduce.py --tests --fits` is sufficient. The replay sets numerical library thread counts to one. Computed tables are compared with the stored values at their recorded precision. Different random generators or numerical backends can cause differences. Inspect discrepancies before changing references.

## 3. Start with all three original releases

```sh
.venv/bin/python -B manuscripts/cold-electrolyte/reproduce.py --tests --download
```

This option fetches about **182 MB** from Zenodo into a temporary directory, checks the sizes and SHA-256 values, verifies the converted tables, reads the original CSVs independently, recomputes the fits and checks the stored notebook outputs. It includes step 2. The code reads notebook JSON and figure bytes as data. It executes no external notebook or pickled model. Network requests are only made with `--download`.

For an offline repeat, put these exact files in one directory. Keep the second archive’s spelling, and rename the third ZIP as indicated.

| Local filename | Bytes | SHA-256 |
|---|---:|---|
| [data.zip](https://zenodo.org/api/records/18429013/files/data.zip/content) | 138291719 | `913859490f6d4fc3c0c74b57bd96445fa25a3b55ba575f5936998fab1ba77612` |
| [Conductivtiy_experiment.csv](https://zenodo.org/api/records/7244939/files/Conductivtiy_experiment.csv/content) | 39235727 | `22b3445590b2d3a5c3ce48c9f784ca8af795dc66181eb0efc347efe31849c994` |
| [v0.1.2.zip](https://zenodo.org/api/records/20748573/files/TibMont/active-machine-learning-for-sodium-based-batteries-v0.1.2.zip/content) | 4529498 | `5c0fbca63edfcf4b50aba498daf0029297d429179d60b4437288236e62516166` |

```sh
.venv/bin/python -B manuscripts/cold-electrolyte/reproduce.py --tests --originals /path/to/inputs
```

## Files and independent calculations

| Question | Calculation and outputs |
|---|---|
| Which records were used? | [Measurement table](../../projects/frontiers/cold-electrolyte/data/curves.csv) · [Field key and licensing](../../projects/frontiers/cold-electrolyte/data/README.md) · [Source conversion](../../projects/frontiers/cold-electrolyte/extract.py) · [Independent raw check](../../projects/frontiers/cold-electrolyte/independent.py) |
| How do the cold observations compare? | [audit.py](audit.py) → [62 focal readings](focal.csv), [screen](screen.csv), [tolerance](tolerance.csv), [78 mass formulations](ranking.csv), [10 rules](rules.csv), [64 labellings](tradeoffs.csv), [cutoff intervals](thresholds.csv), [subsets by size](subsets.csv) |
| What survives uncertain identities? | [grouping.py](grouping.py) → [176 grouping results](grouping.csv) · [Independent enumeration](test_grouping.py) |
| What changes across curves? | [priority.py](priority.py) → [30 estimates](schemes.csv), [120 orders](triples.csv) · [support.py](support.py) → [633 curves](support.csv), [15 solvent comparisons](reversals.csv), [counts](context.csv) |
| Which measurements vanish? | [d3.py](d3.py) → [140 traced records by temperature](d3.csv) · [Independent QR script](checkfits.py) uses the original ZIP, scalar draws and a separate fit and threshold calculation |
| Does regression noise matter? | [factorial.py](factorial.py) → [12 survivor combinations](factorial.csv) · [setpoint.py](setpoint.py) → [360 single-temperature changes](setpoint.csv) · [averaged.py](averaged.py) → [580 fully averaged cases](averaged.csv) |
| What should a lab test? | [Prospective comparison](holdout.py) · [Planning](planning.py) → [36 hypothetical scenarios](planning.csv) · [Separate single-salt protocol](../../projects/frontiers/cold-electrolyte/experiment.md) |

**Units and signs.** `Y` and `R` identify two sources. A trace is a file block for Y and an experiment ID for R. Recipe IDs follow unique mass vectors. Model IDs use reported mmol. Except where explicitly labelled, conductivity is in mS/cm and temperatures are °C. The cutoff uses strictly less than 1.25. In `reversals.csv` the sign is changed minus original (B minus A). In the controlled sensitivity tables the sign is A minus B. In `grouping.csv` improvement means A minus B for low frequency and B minus A for conductivity. The shared positions use zero-based input order within a formulation and temperature.

**Regeneration.** Run from `manuscripts/cold-electrolyte/`. The scripts below overwrite only their own derived tables when passed `--write`. The default check never overwrites tables. Use a separate copy when changing inputs. The pinned tests and checksums intentionally detect changes to the released evidence.

```sh
for script in audit grouping planning; do python3 -B -S "$script.py" --write; done
python3 -B d3.py --archive /path/to/inputs/v0.1.2.zip --write
python3 -B priority.py ../../projects/frontiers/cold-electrolyte --write
for script in support factorial averaged setpoint; do python3 -B "$script.py" --write; done
```

## A reusable single-temperature check

```sh
python3 -B -S screen.py focal.csv --cut 1.25 > /tmp/cold-screen.csv
cmp screen.csv /tmp/cold-screen.csv
```

[screen.py](screen.py) runs on its own. Use one temperature and one defined exposure with the three columns in [focal.csv](focal.csv). Each reading ID must be unique within its recipe. The program rejects missing or nonpositive values. Log and investigate them separately. The output retains raw counts, extremes and the number below the chosen cutoff. A warning identifies a set to inspect. It cannot classify the underlying physical state.

## Rebuild the publication files

From the manuscript directory, use pdfLaTeX with the standard LaTeX, science, extra, graphics and recommended font packages. The committed vector figures suffice for `python3 -B build.py`. To regenerate plots and the PNG preview, install ReportLab 4.4.9, Poppler’s `pdftoppm` and Liberation Sans Regular and Bold. Optionally set `SANS_DIR` to their directory. The tested environment used TeX Live 2025/dev, pdfTeX 1.40.26 and Poppler 26.05.0.

```sh
python3 -B build.py --figures
python3 -B -S bundle.py
```

[build.py](build.py) runs two passes for each document with shell escape disabled. [figures.py](figures.py) draws the four figures from data. Sources are [article.tex](article.tex), [supplement.tex](supplement.tex) and [style.tex](style.tex). The draft has an inline reference list. A separate [BibTeX file](references.bib) includes both software versions and the two references for pilot statistics. PDF and compressed bytes can vary across font, TeX, plotting and compression versions. Check the underlying numeric content separately.
