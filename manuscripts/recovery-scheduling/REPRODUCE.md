# Reproduce the recovery scheduling calculations

From the repository root or the root of the unpacked supplement, run

```sh
python3 -B manuscripts/recovery-scheduling/reproduce.py --tests
```

Use Python 3.11 or later with assertions enabled. The replay and all five test suites use the standard library and work offline. The script resolves paths relative to itself. Keep the directory tree intact. A successful run ends with

```text
28 tests passed in 5 suites.
PASS. Recovery scheduling calculations checked.
```

Omit `--tests` to run only the numerical checks. Use `--files` alone to print the files needed for the replay, one path per line relative to the repository root. The replay compares the calculated tables in memory with their archived versions. It writes no results. A missing file, changed input hash, inconsistent table or failed check causes a nonzero exit. Use the original files and remove `-O` or `PYTHONOPTIMIZE` before investigating any discrepancy.

## Reading the output

The target is a **100 mAh total interval** for the reference inventory 330 minutes after first cutoff. A recovery origin is the time of that cutoff on each specimen. The model assumes nondecreasing recovery at up to 0.5 Ah/h, independent of the subsequent probe. Each probe draws a hidden constant 680 ± 6.8 mA, with ±60 s start error. The only report arrives within 60 s of stopping, with ±30 s timestamp and ±10 mAh charge error. A missing report is informative only if delivery is reliable. The replay checks implications of these assumptions. Their physical validity needs separate experiments.

| Check | Expected result at ±32 mAh specimen mismatch |
|---|---|
| Historical constraints | At age 330 min the prior is 416.208588–1000.788 mAh. After trimming 32 mAh from each end the range is 448.208588–968.788 mAh. The width budget for resolving the specimen response is 100 − 2 × 32 = 36 mAh. |
| Common origin | 49 specimens with continuous commands, 50 with whole seconds, 68 with 30 s ticks and no finite solution with whole minutes. The latter two use ticks aligned with cutoff. |
| Decision deadline with 50 whole-second probes | 375173/2165 s past the target age. A deadline 1 ms earlier requires at least 51 disjoint command intervals. |
| Staggered origins | Even four fully sequential probes with continuous commands reach at most 847.069 mAh of the required 968.788 mAh upper endpoint. Five suffice on whole seconds. |
| Five-probe policy | Start the first pair at nominal ages 15,201 and 16,182 s. Use three further origins with gaps of 5,241, 5,371 and 5,295 s. Decide by 19,975.2 s after the last origin or 35,882.2 s after the first. |
| Span of the origins | The minimum within the specified class of interval policies is 263.7272153 min with continuous commands and 15,907 s with whole seconds. The successive general lower bounds are 196.8280341, 215.2425520 and 220.2430534 min. The unrestricted optimum remains open. |

Most supporting code is under [validation/cohort](../../projects/frontiers/adaptive/validation/cohort/). The runner uses `pathcheck/` for command coverage and indistinguishable histories, `pilot/` for the deadline witnesses and `span/` for the staggered calculations. The unit tests cover common-origin histories (7), the earlier lower bound (4), the clock policy (8), the stronger general bound (3) and the whole-second sequential thresholds (6).

The [clock policy](../../projects/frontiers/adaptive/validation/cohort/span/clock/policy.csv) has 2,592 rows. Select a row by the incoming trimmed upper endpoint using the open left and closed right bounds. Check the corresponding minimum lower endpoint before using a listed age. Inventory entries use 7,200 units per Ah and ages use seconds. The [independent arithmetic check](../../research/novelty/scheduling.py) works in the opposite direction for common-origin coverage and checks 16 groupings and 19,656 pairs of integer leads for the restricted result. The broader lower bounds have their own endpoint checks.

## How much mismatch is allowed?

[serial.py](serial.py) verifies the thresholds with exact rational arithmetic. With whole-second commands and unlimited time between sequential probes, the greatest permitted mismatches for budgets of 2, 3, 4, 5 and 6 are approximately **1.894, 22.843, 30.482, 33.114 and 33.632 mAh**, respectively. Use the exact fractions in [serial.csv](serial.csv) to evaluate a boundary. The last boundary is 23139/688 mAh. At equality, 228 specimens suffice at one origin and six suffice sequentially. Above it the command grid leaves a gap for every finite budget.

[common.csv](common.csv) compares the two counts. At 32 mAh they are 50 and 5. At 33.15 mAh they become 94 and 6. These are mathematical sensitivities. The source measurements do not establish such precise agreement between cells. The sequential thresholds allow longer waits than the four-group timing policy.

## Histories and timing stress test

The decoder runs 276 reproducible synthetic histories on each clock. In the whole-second runs, extending decisions made 33 additional packets usable and 15 histories still had a pending packet at the final decision. The replay checks 3,040 combinations of timing extremes on selected branches. The guarantee over all histories relies on the interval argument in the paper.

For a 10 s processing allowance and ±60 s planning errors on first cutoffs, rounding the padded gaps up to minutes gives 90, 92 and 91 min. In 20 recorded cycles from one series, 8 of 16 overlapping windows fit this 273-minute plan with equal duration forecasts, and 10 of 15 fit using the previous duration. This second replay uses offline differences from each archived cycle's own predecessor. A live campaign cannot rely on a prior overlapping test having finished. These are timing checks on one record. They cannot estimate a laboratory success rate or validate a gain in throughput.

## Optional checks against local originals

The standard replay verifies SHA-256 fingerprints of two archived CSV inputs after normalizing line endings. To check either extraction independently, supply the directory containing the corresponding original file. The options can be combined with each other or `--tests`. Neither option downloads data.

```sh
python3 -B manuscripts/recovery-scheduling/reproduce.py --zhang /path/to/pdf-directory
python3 -B manuscripts/recovery-scheduling/reproduce.py --capkova /path/to/trace-directory
```

- **Published figure markers.** Save the [Imperial manuscript](https://spiral.imperial.ac.uk/server/api/core/bitstreams/9e3b0e66-4b24-4ff0-bc78-e72236fc49db/content) as `zh.pdf`. Only this option needs PyMuPDF, tested with 1.26.6. [T. Zhang, M. Marinescu, S. Walus and G. J. Offer (2016)](https://doi.org/10.1016/j.electacta.2016.10.032) supplied the experimental data behind [zhang.csv](../../projects/frontiers/adaptive/validation/physical/zhang.csv). The replay uses five 3.4 A readings from Fig. 4 at 10, 20, 30, 60 and 120 min, plus the 0.68 A reading after 300 min from Fig. 3. The latter uses total minus first discharge, 858.788 mAh. Assumed digitization allowances are ±5 and ±110 mAh, respectively. The PDF hash and extracted table matched during preparation.
- **Timing series.** Use the unchanged file `VZ1_035_021_CVUT_D_0001_v1.txt` from V. Knap, K. Bouzek and M. Carda, [Dataset for “Experimental Study on Cycle Aging of 3.4 Ah Lithium-Sulfur Pouch Cells: Temperature and Current Investigation”](https://doi.org/10.5281/zenodo.16527416), version 1, Zenodo (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original archive notice reads “© 2025 Dominika Capkova”. The extraction measures elapsed time from a falling crossing below 2.44 V to the first recorded voltage at or below 1.50 V. We used [times.csv](../../projects/frontiers/adaptive/validation/cohort/pilot/times.csv) to compute timing margins on overlapping windows. The raw voltage file was unavailable during this preparation, so that extraction remains to be rerun.

The original file fingerprints are in [extract.py](../../projects/frontiers/adaptive/validation/physical/extract.py) and [records.py](../../projects/frontiers/adaptive/validation/cohort/pilot/records.py). Other editions of a PDF or edited line endings in a raw trace can change the fingerprint.

## Try a counterexample

The [pilot protocol](../../projects/frontiers/adaptive/validation/cohort/pilot/validation.md) describes how a laboratory could try to reject the model. Run the log checker with no argument for the historical observations, then try the synthetic example.

~~~sh
cd projects/frontiers/adaptive/validation/cohort/pilot
python3 -B gate.py
python3 -B gate.py example.csv
~~~

The historical points alone permit zero mismatch without concavity. The synthetic pair requires at least 35.8333 mAh and fails the proposed 32 mAh assumption. The log checker assumes independently calibrated error bounds. Return to the root before running the commands below.

## Rebuild the paper and the archive

The following commands **replace the corresponding generated files**. Run them in a working copy. For a downloaded archive, check the original files with `sha256sum -c SHA256SUMS` at its root first.

~~~sh
python3 -B manuscripts/recovery-scheduling/serial.py --write
python3 -B manuscripts/recovery-scheduling/build.py --figures
python3 -B manuscripts/recovery-scheduling/bundle.py
~~~

The first step regenerates both count tables with exact arithmetic. The second generates both figure PDFs and their [timeline](figures/timeline.csv) and [sensitivity](figures/sensitivity.csv) tables, then runs pdfLaTeX twice per document. Omit `--figures` to use the supplied plots without installing Matplotlib. The PDFs use the packages in [style.tex](style.tex). This build used Python 3.12.14, Matplotlib 3.10.8, NumPy 2.3.5 and pdfTeX 1.40.26 with TeX Live 2025/dev on Linux. Other toolchains can produce different PDF bytes.

The [archive builder](bundle.py) preserves the repository layout, adds proof notes and directs links to omitted background files to GitHub. It includes a file manifest with SHA-256 digests and excludes the invitation and author planning notes. It can also run in the extracted archive. Use the original full project for revision history and related studies.
