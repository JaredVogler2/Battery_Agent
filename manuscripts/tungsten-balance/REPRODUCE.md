# Reproducing the cathode wash comparison

[Article](article.pdf) · [Supplementary Information](supplement.pdf) · [Source checks](source-audit.md) · [Literature](literature.md) · [Calculator for a new trial](trial.md)

Extract the entire ZIP. Use the folder containing `START-HERE.txt`, or the root of the Git repository. Keep the subdirectories intact. Python 3.11+ with the standard library is sufficient for the archived calculations.

~~~sh
python3 -B -S manuscripts/tungsten-balance/reproduce.py --tests
~~~

A successful run reports **19 passing tests** and ends with `PASS. Cathode mass balance checked.` The script makes no downloads and compares tables in memory. Run without `--tests` for just the calculations, or with `--files` alone to list the portable replay subset. Do not disable assertions.

## What is being reproduced?

1. The script checks four input digests, including the [plot coordinates](../../projects/frontiers/oxygen/validation/redox/wash_anchors.csv) and [Table S2 transcription](../../projects/frontiers/oxygen/validation/redox/wash_icp.csv). The endpoint coordinates estimate capacity from an image. They are not raw cell records.
2. The [original calculations](../../projects/frontiers/oxygen/validation/redox/wash.py) reconstruct [capacity and energy ranges](../../projects/frontiers/oxygen/validation/redox/wash_bracket.csv), [differences](../../projects/frontiers/oxygen/validation/redox/wash_effect.csv), [tracer choices](../../projects/frontiers/oxygen/validation/redox/wash_chemistry.csv), [single-salt ceilings](../../projects/frontiers/oxygen/validation/redox/wash_null.csv), [other material losses](../../projects/frontiers/oxygen/validation/redox/wash_stress.csv), [assay limits](../../projects/frontiers/oxygen/validation/redox/wash_assay.csv) and [filtrate targets](../../projects/frontiers/oxygen/validation/redox/wash_solution.csv). For the paper use the rows with five pixels and obscured positions omitted. The narrow comparison uses three pixels.
3. [balance.py](balance.py) computes the [loss limits](bounds.csv) and [error thresholds](frontier.csv) using rational arithmetic before decimal display. At the printed ratios the lithium tungstate ceiling is 2.0952%. Allowing dry lithium and tungsten oxides gives 2.3931%. Adding anhydrous hydroxide and carbonate gives 3.1690%. The wide graph readings require 7.07965% loss for equal charge. All percentages refer to the dry powder immediately before washing.
4. [test_balance.py](test_balance.py) checks seven candidate residue species using a separate mass convention and enumerates limiting compositions. [test_readings.py](test_readings.py) independently sums the energy envelopes and checks elemental normalization. [test_trial.py](test_trial.py) includes all 64 corners of the six-input calculation. The three example lots are synthetic. See [trial.md](trial.md) for instructions and output interpretation.

## Optional original-source comparison

Obtain the three files in the [source audit](source-audit.md) without renaming them. This step requires PyMuPDF and NumPy and checks exact SHA-256 digests, the experimental description, elemental ratios, archived coloured-line support and a fresh extraction of all 15 endpoint estimates. The PDFs and XML are not redistributed.

~~~sh
python3 -B manuscripts/tungsten-balance/reproduce.py --tests --originals /path/to/originals
~~~

The primary horizontal reading estimates 12.60745% loss, compared with 12.65823% from the median positions of coloured pixels in the embedded images. The two checks reuse the same figures. The actual recovery remains unknown.

## Rebuilding the review files

From the unpacked ZIP root on Linux, check `sha256sum -c SHA256SUMS` before rebuilding. The following commands replace generated files. Use a working copy.

~~~sh
python3 -B manuscripts/tungsten-balance/balance.py --write
python3 -B manuscripts/tungsten-balance/build.py --figures
python3 -B manuscripts/tungsten-balance/bundle.py
~~~

The plots use the archived discharge ranges and recomputed mass limits. Omit `--figures` for a PDF-only build with the provided plots. Both documents use the packages in [style.tex](style.tex). The build used Linux, Python 3.12.14, PyMuPDF 1.26.6, NumPy 2.3.5, Matplotlib 3.10.8 and pdfTeX 1.40.26 from TeX Live 2025/dev. Different toolchains may change PDF bytes. The [archive builder](bundle.py) writes fixed timestamps and an internal SHA-256 manifest.

This archive covers the paper and the proposed trial. The GitHub project separately retains [earlier solid-state model calculations](https://github.com/JaredVogler2/Battery_Agent/blob/main/projects/frontiers/oxygen/validation/redox/tungsten/models.md). No learned-potential calculation enters a mass or energy bound in the paper.
