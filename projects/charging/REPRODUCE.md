# Reproduction

From this folder, with network access to raw.githubusercontent.com, run

```sh
python -m pip install numpy==2.3.5
python scripts/run.py
python scripts/noise.py
python -m unittest discover -s scripts
```

Tested on Python 3.12.14. Both scripts verify [five input hashes](inputs.sha256) in memory. The first regenerates the protocol and matched comparison tables and prints the permutation results (seed 281). Expect two single-reading mismatches, none for longer runs and 86 correct transfer pairs. The second regenerates expected accuracy under added error. Group indices are zero-based, in source order for discovery and lexicographic profile order for transfer.

## Second transfer and design

Run these additional commands in the same environment.

```sh
python scripts/replicate.py
python scripts/baselines.py
python scripts/design.py
```

The first uses replication.sha256, the second reuses inputs.sha256 and the last runs offline. Expect 19/31 and 26/31, then 86/120 for the test2 change rule and 93 pairs for the 65% design. Exact enumeration is intended for these small groups (maximum eight cells).

## Transport and resistive loss

Use Node.js 20 or newer with only its standard library. From projects/charging run

```sh
node scripts/transport.cjs
```

This verifies nine files offline. It reads [profile ranks](results/transport_ranks.csv), recomputes the rankings, all single omissions, the published grid, family ranges and numerical lower bounds, then compares them and the SVG to disk. It exercises constant and reordered currents, ties, exact allocations with synthetic labels, transport identities, agreement between bin and step peaks, and composite Simpson quadrature of the kernel moments. It also checks every grid point against the sampled analytical envelope. Add `--write` to regenerate these nine files.

To rebuild the ranks and the exact two-group comparison as well, use the exact files from the [original archive](https://github.com/petermattia/battery-parameter-spaces/tree/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491) with unmodified line endings and byte order marks. The following example fetches only the ten data files from the pinned commit. It requires curl in a POSIX shell.

```sh
archive=$(mktemp -d)
revision=ec9508f9d2d6098f6e9a46dfaf79a222e65d7491
mkdir -p "$archive/domhan_comparison" "$archive/Validation"
for path in policies_all.csv Validation/final_results.csv \
  domhan_comparison/IvsSOC_train.csv domhan_comparison/y_train.csv \
  domhan_comparison/IvsSOC_test1.csv domhan_comparison/y_test1.csv \
  domhan_comparison/IvsSOC_test2.csv domhan_comparison/y_test2.csv \
  domhan_comparison/IvsSOC_validation.csv domhan_comparison/y_validation.csv
do
  curl -fsSL "https://raw.githubusercontent.com/petermattia/battery-parameter-spaces/$revision/$path" -o "$archive/$path" || exit 1
done
node scripts/transport.cjs --source "$archive"
```

The source mode checks Git blob IDs embedded in [the script](scripts/transport.cjs), 171 paired rows, all nine validation groups, 224 policy rows and all eleven output files. Add `--write` to this command for a full rebuild. Keep the source directory outside the public repository. Expected results include 95 within-file profiles, 186 of 252 allocations, both required ranking comparisons failing, and seven numerical bounds. The initial analysis ran in V8 using archive contents and object IDs from GitHub. File reads and writes used an in-memory adapter. Native Node filesystem and hash calls still need a separate local run.

### Field guide

- `profile` is a sequence of rate × number of one-percentage-point bins. The validation `group` and grid `index` start at zero and refer to different source files. Mean and median ranks equal one plus the number of strictly shorter-lived profiles in the same file. Group totals and cell-level labels are unnecessary for rechecking the ranking.
- `step`, `bin`, `terminal` and `heating` are ratios to the constant-current reference. `bound` limits absolute terminal deviation. `peak_floor` is a lower limit on the peak at that resistive cost. `peak_slack` is the peak minus that floor. `peak_rate` and `last_rate` use C, `inverse_min` uses reciprocal minutes.
- `accuracy` is a fraction, `pp` denotes percentage points and `ties` counts pairs earning half credit. `all_times` includes every profile in that file. `median` retains the primary time window. Allocation extremes include ties. Omission limits are sensitivity ranges.
- `drop_pct` is a percentage. Both loss floors and `grid_min_excess_H` are fractions above one. Blank minima indicate no qualifying policy. Read scaled moments as integers to preserve all digits. The script uses exact integer arithmetic for rounding each witness and floating point for the schedule comparisons.

## Rest voltage

From projects/charging with Node.js 20 or later, run the standard-library offline check.

```sh
node scripts/relaxation.cjs
```

It regenerates eight outputs in memory from [signed errors](results/relaxation_errors.csv). The errors are predicted minus observed mV, rounded to seven decimal places for deterministic aggregation. That precision supports rechecking the calculations and says nothing about instrument accuracy. The script checks a synthetic pulse solution, a known decay time, median handling, cohort counts and exact allocation counts. To repeat the timing audit and fit the models, including the check that removes both rests with invalid timestamps, fetch the two raw files outside this project.

```sh
archive=$(mktemp -d)
revision=ec9508f9d2d6098f6e9a46dfaf79a222e65d7491
folder="Validation/Overpotential analysis"
mkdir -p "$archive/$folder"
for channel in 15 16
do
  name="2019-01-14-GITT_CH$channel.csv"
  curl -fsSL "https://raw.githubusercontent.com/petermattia/battery-parameter-spaces/$revision/Validation/Overpotential%20analysis/$name" -o "$archive/$folder/$name" || exit 1
done
node scripts/relaxation.cjs --source "$archive"
```

Use a POSIX shell and curl for this example. The [script](scripts/relaxation.cjs) checks the original Git blob IDs, then verifies eleven files. Use the optional `--write` flag to regenerate files instead of comparing. The first analysis used V8 with GitHub source contents and blob IDs, plus an in-memory adapter. Native Node filesystem and hash operations await local verification.

Expect 72 candidate rests, 69 eligible, and 34 common conditions. Each error row identifies the early window (minutes), test channel, nominal end state (%), nominal rate (C) and exponential time constant (seconds). In the audit, times are seconds, pulse charge uses Ah, previous current uses A and invalid row IDs use the original Data_Point value. Matched rows use both state and rate. The first rate in each state is 3.6C. In the allocation table, `asClose` counts assignments with total absolute voltage disagreement at or below that of the actual pairing. No random seed is needed.

## Pulse charge audit

From projects/charging, Node.js 20 or later runs the offline C07–C08 checks with its standard library.

```sh
node scripts/particles.cjs
```

This compares nine regenerated outputs to disk, including the figure. It uses derived charge positions, timing, voltage differences, forecast errors and the calibration grid. Self-tests check the sphere roots, superposition, scaling and an exact decay example. To repeat integration, voltage extraction and fitting, use the exact five files from the [earlier archive](https://github.com/petermattia/battery-parameter-spaces/tree/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491). If you already have that checkout, pass its root to `--source`. The POSIX example below requires curl and downloads the five files into a separate temporary directory.

```sh
archive=$(mktemp -d)
revision=ec9508f9d2d6098f6e9a46dfaf79a222e65d7491
base="https://raw.githubusercontent.com/petermattia/battery-parameter-spaces/$revision/Validation/Overpotential%20analysis"
folder="$archive/Validation/Overpotential analysis"
mkdir -p "$folder/slow gitt"
for channel in 15 16
do
  name="2019-01-14-GITT_CH$channel.csv"
  curl -fsSL "$base/$name" -o "$folder/$name" || exit 1
done
for channel in 14 15 16
do
  name="2019-01-18_gitt_slow_CH$channel.csv"
  curl -fsSL "$base/slow%20gitt/$name" -o "$folder/slow gitt/$name" || exit 1
done
node scripts/particles.cjs --source "$archive"
```

The [script](scripts/particles.cjs) checks the Git object IDs of the raw files and verifies 17 outputs. Use `--write` with the same command to replace derived files. Expect 180 rests, 105 slow positions flagged, 78 comparisons with two different available references, 69 fast calibration cases and 107 slow forecasts. The original run used V8, GitHub contents and object IDs with an in-memory adapter. The local filesystem and native Node hash calls remain to be verified separately.

### Interpretation of the particle tables

- [Positions](results/particle_positions.csv) preserve the original channel, charge block label, pulse position, rate, net charge by right and left integrals and register change. The bin is the nearest multiple of 20 percentage points relative to the first pulse start. The flag is 1 for absolute label discrepancy above 5 points. Missing time values are in seconds. The eligibility field refers to C07. C08 only needs the hour endpoint.
- [Timing](results/particle_audit.csv) and [counts](results/particle_counts.csv) include the first return and the interval from the previous rest end to the next pulse onset. A clock discrepancy of 90 s in fast CH15 concerns the final rest, which is excluded from voltage scoring. [Voltage ranges](results/particle_ranges.csv) show full-block voltage extrema and hour coverage.
- [Reference levels](results/particle_refs.csv) and [paired differences](results/particle_comparisons.csv) use mV. Distances in the [comparison summary](results/particle_voltage.csv) are absolute values. Unchanged, missing or unmatched observations have blank paired fields.
- [Forecast errors](results/particle_errors.csv) are prediction minus observation in mV. Numeric suffixes 15 and 16 identify single-channel calibration. A blank adjusted value means no matching charge reference. Mean and maximum errors in the [decisions](results/particle_gates.csv) are absolute. Gain is one minus the ratio of MAEs. Omissions change scoring only. Seven decimal places in the derived tables support recomputation and carry no claim of sensor precision.

## Aged cells and forecast limits

From projects/charging, use Node.js 20 or newer without extra dependencies. Run these checks offline against the tracked evidence.

```sh
node scripts/aged.cjs
node scripts/recovery.cjs
node scripts/ambiguity.cjs
```

The first checks six derived tables using the April audit, positions, forecast errors and the January particle counts. The second proves both sides of the mathematical bracket and compares three tables, using BigInt arithmetic for the certificate. The third verifies 1,806 saved curves, tests early and hour feasibility independently by clipping the two-amplitude triangle, and checks the summary and figure. To repeat the full vertex search on the centered inputs, run `node scripts/ambiguity.cjs --solve`.

### Rebuild from the original files

First run the [pulse charge audit](#pulse-charge-audit) source commands in the same shell. Keep its temporary archive folder. The next commands add four files from a separate publication repository under their original paths. Verify Git blob identities with the built-in source checks. The pulse audit supplies the saved calibration and count tables used by C09.

```sh
test -n "$archive" && test -d "$archive/Validation/Overpotential analysis" || exit 1
revision=0068fd0136bcd65884f5cd94b2b967c1ba73a668
folder=figures/SI/cell_char
base="https://raw.githubusercontent.com/chueh-ermon/battery-fast-charging-optimization/$revision/$folder"
mkdir -p "$archive/$folder/unused"
for name in 2019-04-19-GITT_aged_CH34.csv unused/2019-04-19-GITT_aged_CH33.csv \
  unused/2019-04-19-GITT_aged_CH33_Metadata.csv unused/2019-04-19-GITT_aged_CH34_Metadata.csv
do
  curl -fsSL "$base/$name" -o "$archive/$folder/$name" || exit 1
done
node scripts/aged.cjs --source "$archive"
node scripts/recovery.cjs
node scripts/ambiguity.cjs --source "$archive"
```

Source mode checks 11 C09 outputs, 3 exact-example files and 5 empirical C10 outputs. Append `--write` to the corresponding commands to replace derived files. The first analysis used V8 and in-memory file adapters. We checked source object IDs against GitHub's pinned trees. Native Node filesystem and hashing calls await local verification.

### Read the evidence

- [April forecasts](results/aged_errors.csv) store predicted minus observed mV. The last column is blank where no eligible January reference at the same rate and nominal block exists. The detailed comparison and file selection appear in [C09](AGED.md).
- The [certificate](results/recovery_certificate.csv) gives the normalized minimax bracket. Polynomial numerators are exact decimal integers. Read them as strings or BigInt. In [the nodes](results/recovery_nodes.csv) only the x coordinates define the exact construction. Printed amplitudes, times and sample values are rounded for display.
- [Centered measurements](results/ambiguity_samples.csv) use seconds and mV relative to the measured ten-minute value. The zero-based row index after the header is the ID in [cases](results/ambiguity_cases.csv) and [curve coefficients](results/ambiguity_witnesses.csv). For a curve evaluate `d + m*exp(-t/a) + n*exp(-t/b)`. Each feasible case has two rows marking its lower and upper forecasts. The two fitted curves can use different time constants.
- The per-reading tolerance and gap are in mV. The pairs column counts feasible choices among 78 time-constant pairs. A blank gap means the search found no fit. The compatible field checks whether some feasible pair also agrees with the hour measurement. The additional short_gap field excludes times longer than 3600 s. The [summary](results/ambiguity_summary.csv) contains overlapping groups. Upper refers to the 100-point January charge bin. Do not sum across groups. Theoretical and empirical assumptions are detailed in the [working paper](../../manuscripts/voltage-recovery/).

## Voltage timing

Run from `projects/charging` with Node.js 20 or later. The default commands read the saved evidence, validate the mathematics and regenerate downstream results in memory.

```sh
node scripts/timing_bounds.cjs
node scripts/timing.cjs
```

The following optional checks repeat the numerical search and rebuild the intermediate measurements. For the latter use the two pinned source folders described [above](#aged-cells-and-forecast-limits), including both April metadata files. Use the same archive root and run the C10 source check first.

```sh
node scripts/timing_bounds.cjs --search
node scripts/ambiguity.cjs --source "$archive"
node scripts/timing.cjs --source "$archive"
```

Append `--write` only when intentionally replacing results. Use the bounds command before the empirical command. Only `--search --write` replaces the numerical candidates and only `--source "$archive" --write` replaces the later observations. Floating-point pivots and rounding can vary by runtime. Compare certified intervals and decisions before accepting any changes. The default integer proof does not rerun the optimizer.

- [Candidates](results/timing_candidates.json) use integer scale $10^{12}$. The fixed array stores tolerance in microvolts, minute of extra reading (0 means none), baseline difference, predictor coefficients and pairs of node and signed mass. The dense array gives the cutoff minute, scaled lower endpoint p, baseline and pairs of integer exponent and scaled signed mass. See [the derivation](../../manuscripts/voltage-timing/).
- [Fixed schedule limits](results/timing_limits.csv) report residual bounds lo and hi in scaled units, sum of absolute weights l1, subdivision leaf counts and outward-rounded error brackets in mV. [Continuous limits](results/timing_density.csv) give numerator bounds before normalization, the common divisor for baseline and signed masses and the lower error bound in mV. A second calculation checks minute 46 using linear interpolation and a curvature bound.
- [Later observations](results/timing_samples.csv) join to [C10 samples](results/ambiguity_samples.csv) by zero-based data row. For index k, dtk is the timestamp minus 120k seconds in **milliseconds**. vk is the measured voltage minus the ten-minute reference in **mV**. C10 supplies the observed endpoint. Blanks indicate missing times outside ±0.1 second. The source check repeats the match to the C10 file, position, early samples and target.
- [Comparison](results/timing_summary.csv) uses the same 247 complete rests or all available rests per time. File groups and charge bins overlap. The id field identifies a largest absolute error. The within count and fraction use 1 mV. Bias is forecast minus measured endpoint. The estimate method is the model-based estimator. Violations apply only to it.
- [Individual errors](results/timing_errors.csv) and [decisions](results/timing_gates.csv) concern the first qualifying time at ±0.1 mV. [Allowance failures](results/timing_violations.csv) cover all schedules. The [amplitude and shape checks](results/timing_caps.csv) use actual times and list time indices in the pair and triple columns. The [figure](results/timing.svg) uses the certified upper limits and complete-cohort errors.
- The first run used V8 with in-memory file adapters and GitHub object IDs from pinned trees. Source matching was checked against those IDs. Native Node file operations and independent local digest computation remain to be verified.

## Model compatibility

Use Node.js 20 or later in `projects/charging`. Start with the [timing source steps](#voltage-timing) to recover the centered voltages and logged timestamps from the two original archives. For an offline proof check the two committed sample tables suffice.

```sh
node scripts/compatibility.cjs
node scripts/calibration.cjs
```

The first command verifies curves, signed contrasts and the four-reading example, including the recorded deviations from exact intervals. The second checks the C15 bounds and C16 parameter argument. Both compare regenerated tables with committed results. No package installation is required.

```sh
node scripts/compatibility.cjs --search
node scripts/calibration.cjs --search
```

The optional searches also compare newly generated numerical evidence. For C14 a linear program starts from a finite grid of decay factors and adds neighbors around active nodes for six refinements. A fallback to a coarser pass is available if a pivot fails. All original searches completed at full depth. Allow several minutes. Floating-point solver paths can differ by runtime. The integer checks of saved candidates are independent of the search. Use `--write` to replace derived results intentionally. Regeneration of the evidence files requires both `--search` and `--write`. Run compatibility before calibration.

- [Fit evidence](results/compatibility_evidence.json) uses the zero-based row order in [early](results/ambiguity_samples.csv) and [later](results/timing_samples.csv) observations. Each record stores four models in order of cap 200, 302, 400 and 0 (unrestricted). Divide the baseline b and each term's second entry by 10⁷ to obtain mV. Divide its first entry by 10¹⁵ to obtain a decay factor per 0.0001 s. Each entry of a gives an index k in units of 120 seconds and a signed coefficient scaled by 10¹². Weights precede the polynomial and timing corrections.
- [Individual checks](results/compatibility_cases.csv) give the direct lower and upper error bounds in mV, proposed total initial amplitude, and tighter bounds shared across nested models. Columns u50 through u500 indicate fit, excluded or open at the indicated microvolt tolerance. [Grouped results](results/compatibility_groups.csv) give counts for all files combined and separately. [Four observations](results/compatibility_four.csv) retain the centered voltages in mV and a lower bound using only those times. The [figure](results/compatibility.svg) uses these model checks at ±0.1 mV.
- [Calibration evidence](results/calibration_evidence.json) stores the same fixed-schedule integer format as C11 with optional amplitude in mV (default 200). It includes two additional C14-format checks on January ID 167 and April ID 203. The [schedule limits](results/calibration_limits.csv) contain 75 planned comparisons and 100 exploratory comparisons at four further combinations. Minute zero denotes only the first five readings.
- In the [joint checks](results/calibration_joint.csv), shape_id and shape_cap identify the tolerance floor that justifies the lower edge of the band. In the single_high row this is the preceding band's capped test. The cap_id record rules out the stated cap up through the ceiling. Except for uv in microvolts and minute in minutes, physical entries are mV. The [paper](../../manuscripts/voltage-compatibility/) explains the split into cases and the constant-signal argument.
- Original verification used V8 with in-memory file adapters. The checks use previously extracted observations, with a separate C12 source rerun against pinned GitHub objects. Native Node file and digest operations still need independent verification.

## Temperature and current history

Run in `projects/charging` with Node.js 20 or later. First verify [C14 support](#model-compatibility), which shares the integer polynomial, signed contrast and curve routines with this study.

```sh
node scripts/history_sign.cjs
node scripts/temperature.cjs
```

For a source rebuild, use the two pinned archives and the [timing instructions](#voltage-timing) first. The initial command below checks the raw voltage and temperature alignment, step integration and current history. The second repeats the numerical search, which can take several minutes.

```sh
node scripts/history_sign.cjs --source "$archive"
node scripts/temperature.cjs --search
```

Append `--write` to intentionally regenerate derived outputs. The raw extraction and numerical search replace their respective evidence only when combined with `--write`. Run the history command before the temperature command. Numerical search results can vary by floating-point implementation. The proof checks use the saved candidates with integer arithmetic. The initial verification used V8 with in-memory adapters. Native Node file operations and independent local hashing remain to be verified.

### History evidence

- [Step summaries](results/history_steps.json) give file order, zero-based block b, source step k, row count n, current sign, duration and preceding gap in 0.0001 s ticks. The id field joins to the zero-based C10 observation row for eligible rests. The bad count identifies invalid internal times. For each current interval use the last sample, the preceding sample, or the lesser. The first interval uses the first sample. The step charge totals right, left and lower are decimal integer strings in units of 10⁻¹⁴ A s. Fields r2, l2 and w2 are twice the respective forward first moments in 10⁻¹⁸ A s². Read as BigInt. The [clock audit](results/history_issues.csv) records anomalies through the final analyzed rest.
- [Sign tests](results/history_signs.csv) mark nonnegative cumulative charge as positive, a sign certified by its second integral as integrated, and a negative sign for sufficiently long time constants as negative_long. The envelope is open when the lesser current cannot certify nonnegativity. Net and minimum charge are in mAh from the file origin. The area column gives a conservative minimum of the second integral in mAh s. Columns ending in gaps include nonnegative gaps at zero current.
- [Thermal samples](results/history_temperature.csv) give z1 through z30 in 10⁻⁷ °C relative to 30 °C. A blank follows the C12 missing-time convention. [Pulse context](results/history_context.csv) includes the preceding discharge magnitude, intervening charge, measured pulse, timestamp deviation and temperature range. The four C14 exceptions have special equal to one. [Peer summaries](results/history_peers.csv) exclude the target row and group by bin, by file and position, or by position and bin.
- [Initial bounds](results/history_initial.csv) and [joint bounds](results/temperature_joint.csv) report required initial sums of negative mode magnitudes in mV. Fraction multiplies the elapsed age before rounding down. The joint positive and negative columns refer to the temperature coefficient's sign. See [the paper](../../manuscripts/voltage-mechanisms/) for the distinction between hidden initial contributions and measured voltage.

### Temperature evidence

[Candidates](results/temperature_evidence.json) use the [C14 format](#model-compatibility) with an extra integer alpha in 10⁻⁶ mV/°C. The [comparison table](results/temperature_limits.csv) gives per-sample temperature error allowance, absolute coefficient limit in mV/°C, lower and upper voltage errors, and one example coefficient. The zero-based example index selects a curve in the corresponding fits array. The pos and neg indices select one or two contrasts establishing the lower bound for each sign of the coefficient. A second index of −1 means one line suffices. The free rows cover all real coefficients. The [figure](results/temperature.svg) compares the primary bounds with C14 and shows the offset sensitivity checks.

## Response and temperature lag

Run from `projects/charging` with Node.js 20 or later, after the C14 and C17 checks. The [paper](../../manuscripts/voltage-response/) explains the inequalities, controls and scope.

```sh
node scripts/response.cjs
node scripts/lag.cjs
```

Add `--search` to either command to repeat the numerical nomination of candidates and compare them to disk. C20 uses the C14 program with extra bounded voltage drops. It tries trial ratios between verified limits, using fractions 0.50, 0.35 and 0.65 of the interval in rotation, up to ten times. C21–C22 use selected C17 and C20 contrasts plus additional probes where coverage was weakest. These probes include extreme numerical coefficients. Only integer checks determine the claims. Add `--write` to replace outputs intentionally. Replacing the evidence files also requires `--search`. Solver paths can vary by runtime. The original checks used V8 with in-memory adapters. Native Node file operations still need independent verification.

- [Static evidence](results/response_evidence.json) uses C14's decay and contrast format. Each group gives a lower-bound contrast a and upper-bound latent terms that can come from different searches. The [summary](results/response_summary.csv) gives outward bracket endpoints, tolerance uv in microvolts and a scale factor for the latent values. For ratio one we use existing C14 curves. The [example knots](results/response_knots.csv) show centered voltage in mV, latent value after scaling and slope from the previous observation. These are rounded displays. Verify using the evidence and the original measurements.
- [Lag evidence](results/lag_evidence.json) contains zero-based contrast pools. In numerical probes q and alpha use thousandths of retention and mV/°C respectively, and r is 10,000 times a trial ratio. For decreasing contrasts, index is zero-based and selects the first of two adjacent samples. The [interval proof](results/lag_partitions.csv) uses first and second to index the pool for each ID. A second value of −1 means a single inequality excludes the interval. [Summary](results/lag_summary.csv) lists the partition counts for both coefficient signs combined.
- [Joint bounds](results/lag_joint.csv) use either the static upper example or [one filtered example](results/lag_example.csv) in ordinary units. The [figure](results/response.svg) uses the static and joint summaries. Blank fields in the static summary identify linear cases.

## Nonlinear interfaces and powder percentiles

Run from the repository root with Node.js 20+, Python 3.11+, NumPy and SciPy.

~~~sh
node projects/charging/scripts/nonlinear.cjs
OPENBLAS_NUM_THREADS=1 python3 projects/charging/scripts/check_nonlinear.py
python3 projects/charging/scripts/quantiles.py
python3 projects/charging/tests/test_quantiles.py
~~~

The first three commands verify the tables by default and accept `--write` for regeneration. The [C32–C34 model](../../manuscripts/nonlinear-interface/) includes the C31 comparison, refinement and a second numerical method. The [C35 paper](../../manuscripts/particle-quantiles/) includes source attribution, the optional XML check and how to interpret each interval. The last two commands require only the standard library.

## Powder area and reconstructed volume fractions

From the repository root run the standard-library checks below. The area analysis reuses the C35 inputs. The curve analysis reuses the traced volume distribution. The two scripts compare the CSV results by default. Use --write for regeneration.

~~~sh
python3 projects/charging/scripts/area_moment.py
python3 projects/charging/tests/test_area_moment.py
python3 projects/charging/scripts/powder_curve.py
python3 projects/charging/tests/test_powder_curve.py
~~~

The [C36 paper](../../manuscripts/area-moment/) explains the moment bounds. For the optional raw C37 extraction follow the [figure source and hash](../../manuscripts/powder-curve/) and use PyMuPDF 1.26.6 and NumPy.

~~~sh
python3 projects/charging/scripts/powder_curve.py --pdf /path/to/PMC13658891.1.pdf
~~~

### Numerical powder channels

Run `python3 projects/charging/tests/test_channel_order.py` for the synthetic extrema and aggregate checks. The [C38 methods note](../../manuscripts/channel-order/#reproduction) gives the source, checksum, permission limits and optional openpyxl replay. The original workbook stays outside the checkout.

### Diffusivity and size ordering

Run `python3 projects/charging/tests/test_diffusivity_order.py` for the C39 analytical cases and checks against C38. For a full proof replay use the same unmodified source workbook as C38 and openpyxl 3.1.5.

~~~sh
python3 projects/charging/scripts/diffusivity_order.py --workbook /path/to/41467_2025_65068_MOESM5_ESM.xlsx
~~~

The [paper](../../manuscripts/diffusivity-order/) gives the source and hash, mathematical certificate and assumptions. The program verifies the threshold by rational bounds, checks the 1,981-point sweep against a direct series at the reported lengths, and compares the aggregate CSV. Use --write only to regenerate that table.

### Diffusivity uncertainty and distributed paths

Run the following offline Python checks on C40–C42. The step-response examples use only the standard library. See [within-channel uncertainty](../../manuscripts/diffusivity-bins/), [time distributions](../../manuscripts/path-spread/) and [size moments](../../manuscripts/size-moments/).

~~~sh
python3 projects/charging/tests/test_diffusivity_bins.py
python3 projects/charging/tests/test_path_spread.py
python3 projects/charging/tests/test_size_moments.py
~~~

Replay both workbook-based certificates with the original C38 file and openpyxl outside Git. The code checks SHA-256 before analysis.

~~~sh
python3 projects/charging/scripts/diffusivity_bins.py --workbook /path/to/41467_2025_65068_MOESM5_ESM.xlsx
python3 projects/charging/scripts/size_moments.py --workbook /path/to/41467_2025_65068_MOESM5_ESM.xlsx
~~~

Use --write on either analysis to replace the aggregate CSV. The synthetic CSV is reproduced by `python3 projects/charging/scripts/path_spread.py`, with the same option to regenerate it.

## Two uptake readings

Use standard Python from the repository root. The [C43 study](../../manuscripts/uptake-timing/) reuses the synthetic C41 mixtures. The proof and replay need no measured powder properties.

~~~sh
python3 projects/charging/scripts/uptake_timing.py
python3 projects/charging/tests/test_uptake_timing.py
~~~

Add --write to the first command to regenerate results/uptake_timing.csv. The rational time proposals use dimensionless z. The reported tolerances are fractions of the normalized step. The tests include independent series checks and certificate replay.

## Unknown amplitude and baseline

The [C44 proof](../../manuscripts/uptake-amplitude/) and examples use the C41 spherical mixtures and C43 timing proposals. Run from the root with Python 3.11+.

~~~sh
python3 projects/charging/scripts/uptake_amplitude.py
python3 projects/charging/tests/test_uptake_amplitude.py
~~~

Use --write on the first command to replace results/uptake_amplitude.csv. The tolerance columns use fractions of the reference step and allow reading error under each competing model. The free-offset examples include a zero-time reading.

## Finite duration and calibration

[C45](../../manuscripts/uptake-horizon/) extends the amplitude calculation to finite durations. Run from the repository root with Python 3.11+.

~~~sh
python3 projects/charging/scripts/uptake_horizon.py
python3 projects/charging/tests/test_uptake_horizon.py
~~~

Add --write to the first command to regenerate results/uptake_horizon.csv. The 84 rows cover 60 fixed horizons and paired brackets for 12 tolerance crossings. The horizon and the diffusion times use the same reference unit. Time zero enters the free-baseline comparison. The methods paper includes the error convention, short-time proof and numerical certificate details.

## Delayed diffusion observations

[C46](../../manuscripts/uptake-delay/) compares a known reference to a free-gain, free-baseline fit with a specified first reading. Use the Python standard library from the root.

~~~sh
python3 projects/charging/scripts/uptake_delay.py
python3 projects/charging/tests/test_uptake_delay.py
~~~

The first command checks 176 intervals. Use --write to regenerate results/uptake_delay.csv. The start and finish columns measure elapsed time since the original step. The tolerance columns allow the same independent absolute error under both competing explanations.

## Uncertain step onset

[C47–C49](../../manuscripts/uptake-onset/) use the standard library and C46's existing table. From the repository root run the following.

~~~sh
python3 projects/charging/scripts/uptake_onset.py
python3 projects/charging/tests/test_uptake_onset.py
python3 projects/charging/scripts/uptake_five.py
python3 projects/charging/tests/test_uptake_five.py
~~~

Add --write to either script to rebuild its CSV. Times are relative to the fixed reference unit. The onset script checks both model classes over independent start ages. The known-delay comparator fixes the absolute end time. The five-reading example bounds every fixed four-reading schedule by covering the complement of each of five bins.

## Gradual starts

The [C50–C53 paper](../../manuscripts/uptake-ramp/) and [plan](RAMP_PLAN.md) document the models. From this directory set WORKBOOK to the absolute path of the [C38 input](../../manuscripts/channel-order/#reproduction). Only the final two commands need that file and openpyxl. Omit --check to rebuild the selected table.

~~~sh
python3 tests/test_uptake_ramp.py
python3 scripts/uptake_ramp.py --check
python3 scripts/uptake_ramp.py --workbook "$WORKBOOK" --check
python3 scripts/ramp_rounding.py "$WORKBOOK" --check
~~~

## NMC811 particle size and high-rate performance

Use the original [Li workbook](../../manuscripts/facet-kinetics/) for all three analyses. Set WORKBOOK to its absolute path. From this directory run the following commands with openpyxl. The optional linear program uses SciPy and NumPy.

~~~sh
python3 scripts/channel_design.py "$WORKBOOK"
python3 scripts/facet_capacity.py --workbook "$WORKBOOK"
python3 scripts/size_response.py "$WORKBOOK"
python3 tests/test_channel_design.py
LI_FACET_WORKBOOK="$WORKBOOK" python3 tests/test_facet_capacity.py
python3 tests/test_size_response.py
~~~

See [the five-reading bound](../../manuscripts/channel-design/) and [the capacity variation study](../../manuscripts/size-response/) for the different roles of the size data. Add --write to an analysis command to rebuild its aggregate outputs.

## C60–64 · Cross-rate fits and individual particles

Use the [Li workbook](../../manuscripts/rate-scaling/) as WORKBOOK. Download the [Roehrich and Sepunaru supplement](../../manuscripts/particle-kinetics/) as PB_TABLE_S1. Source checks require openpyxl and PyMuPDF respectively. The optimization checks use NumPy and SciPy.

~~~sh
python3 scripts/rate_collapse.py "$WORKBOOK"
python3 scripts/scaling_bounds.py "$WORKBOOK"
LI_FACET_WORKBOOK="$WORKBOOK" python3 tests/test_rate_scaling.py
python3 scripts/particle_kinetics.py --supplement "$PB_TABLE_S1"
PB_TABLE_S1="$PB_TABLE_S1" python3 tests/test_particle_kinetics.py
~~~

Omit the two environment variables for offline unit tests. Use --write on an analysis command to rebuild its aggregate files.

## C65–72 · Optical measurements

Download the [Niu et al. workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls) and set NIU_WORKBOOK to its path. Use Python 3.11+, NumPy, SciPy, xlrd, mpmath and SymPy. The tests below also check all source-derived tables. Unset NIU_WORKBOOK for offline checks.

~~~sh
export NIU_WORKBOOK=/tmp/niu.xls
python3 tests/test_optical_relaxation.py
python3 tests/test_optical_depth.py
python3 tests/test_optical_controls.py
python3 tests/test_contact_phase.py
~~~

See [amplitude and phase](../../manuscripts/optical-relaxation/), [depth](../../manuscripts/optical-depth/), [bias and contact](../../manuscripts/optical-controls/) and [contact phases](../../manuscripts/optical-controls/phase.md) for individual calculation commands.

## C73–80 · Particle resistance

Use the same [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls), the [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf) and the [review file](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM2_ESM.pdf). Store the originals outside Git. Use Python 3.11+, NumPy, SciPy, xlrd 2.0.1 and PyMuPDF 1.26.6. From this project directory run

~~~sh
export NIU_WORKBOOK=/tmp/niu.xls
export NIU_SUPPLEMENT=/tmp/niusi.pdf
export NIU_REVIEW=/tmp/niu-public-review.pdf
python3 tests/test_contact_matching.py
python3 tests/test_contact_storage.py
python3 tests/test_contact_diffusion.py
python3 tests/test_contact_provenance.py
~~~

Unset the three variables for offline tests. The [passive circuit](../../manuscripts/contact-identification/bounds.md), [diffusion](../../manuscripts/contact-diffusion/) and [source](../../manuscripts/contact-provenance/) studies give the individual script commands and checks. The four programs reproduce 16 aggregate files.

## C81–90 · Commercial impedance and pulses

Use the [TUM archive](https://doi.org/10.14459/2024mp1762675) by Rehm et al. ([paper](https://doi.org/10.1016/j.jpowsour.2025.236290), CC BY 4.0). Save all three GEIS_RDC MATLAB files (3.26 GB total) in one directory outside Git. The [reader](scripts/rehm_impedance.py) checks SHA-256 and the table layout. No MATLAB installation is needed. Python 3.12, NumPy, SciPy 1.17.0 and h5py 3.16.0 were used. Different numerical solver versions may choose slightly different weights. The stored rational certificates can be checked offline.

From projects/charging run

~~~sh
export REHM_GEIS=/path/to/GEIS_RDC
export OPENBLAS_NUM_THREADS=1
python3 -B tests/test_impedance_pulses.py -v
python3 -B tests/test_pulse_kinetics.py -v
python3 -B tests/test_impedance_extrapolation.py -v
~~~

These tests reproduce all 17 tables, with a shared source pass for pulse and kinetic estimates. Unset REHM_GEIS for the offline checks. For targeted replay use

~~~sh
python3 -B scripts/impedance_pulses.py "$REHM_GEIS"
python3 -B scripts/pulse_kinetics.py "$REHM_GEIS"
python3 -B scripts/impedance_extrapolation.py --root "$REHM_GEIS"
~~~

Only use the write flag to regenerate. The [pulse](../../manuscripts/impedance-pulses/), [frequency](../../manuscripts/impedance-extrapolation/) and [kinetic](../../manuscripts/pulse-kinetics/) studies document the selections and error assumptions.

## C91–94 · Rest history and charge comparison

Use the same three files and environment as C81–90. From projects/charging run

~~~sh
python3 -B tests/test_pulse_history.py -v
python3 -B scripts/pulse_history.py "$REHM_GEIS"
~~~

The optional test replays all five tables so the second command is only needed for direct inspection. Omit REHM_GEIS for ten offline tests. The script checks the stored CSVs by default. Add --write to regenerate. Read the [study](../../manuscripts/pulse-history/) for units and screens. In pulse_history_primary.csv, max_step is the maximum rest sample interval in seconds and stress_mV is the signed margin under the higher current and polarization allowances. Compare it to 5 mV. The matched table uses the original timing selection before the additional rest gap screen. For the screened match also restrict max_step to at most 61 in both temperatures, then pair by model, cell and soc.

## C95–100 · Voltage forecasts during rest

From projects/charging the following commands check the [exact example](../../manuscripts/rest-forecast/bounds.md), the 60 scenario designs and offline tests. The first needs only standard Python 3.11+. The others use NumPy and SciPy.

~~~sh
python3 -B scripts/rest_certificate.py
python3 -B scripts/rest_forecast.py
python3 -B tests/test_rest_forecast.py -v
~~~

For all 12 tables set REHM_GEIS as in C81–90 and install h5py. Use the 118 HPPC files from the [A123 instructions](../ageing/REPRODUCE.md#a123-checks). The commands below assume these are under /tmp/borealis-csv. Verify the [Mönikes measurements](monikes.sha256) too.

~~~sh
export A123_ROOT=/tmp/borealis-csv MONIKES_ROOT=/tmp/monikes-hppc
mkdir -p "$MONIKES_ROOT"
ref=a13c42d6191927a813bdb9e4ea525579c1c8a130
base="https://raw.githubusercontent.com/MaxMax-embedded/hakadi_soidum_ion_18650/$ref/Measurement_Data/HPPC_Test"
while read -r hash file; do
    curl -fL "$base/$file" -o "$MONIKES_ROOT/$file" || exit 1
done < monikes.sha256
sha256sum --check <(sed "s|  |  $MONIKES_ROOT/|" monikes.sha256)
python3 -B tests/test_rest_forecast.py -v
~~~

The download example uses Bash. With all three variables set the optional test reads the primary sources, verifies checksums and checks all tables. To regenerate use scripts/rest_forecast.py with --a123 "$A123_ROOT" --monikes "$MONIKES_ROOT" --write and scripts/rest_diffusion.py with the same flags plus --rehm "$REHM_GEIS". See [forecast](../../manuscripts/rest-forecast/) and [duration comparisons](../../manuscripts/rest-diffusion/). Keep [A123 attribution and license](../ageing/A123_DATA.md) with derived data.

Times in columns L, T of the forecast scores and rest, ahead of diffusion scores are milliseconds. T in the diffusion temperature table is degrees Celsius. Voltage errors are in mV. The diffusion columns nominal, ten, duration and offset correspond to nominal timestamps, actual prior timestamps with fixed 10 s pulse, recorded duration and the additional A123 time-origin correction. Bias means prediction minus observation. The file-level and pulse-level counters use strict wins. The nearest anchor, past and target readings break ties toward earlier timestamps. Missing targets produce blank errors. See the paper for the 63 extended A123 protocol exclusions before grouping.

For C101 run `python3 -B scripts/rest_four.py` from projects/charging with Python 3.11+ and no additional packages. The [four-reading proof](../../manuscripts/rest-forecast/four.md) gives the interval covering and the equations used to obtain the candidates. The script verifies the rational candidates without fitting or loading measurements.

The exploratory [timestamp check](../../manuscripts/rest-forecast/rounded.md) reuses A123_ROOT and MONIKES_ROOT. From the repository root run the following commands. The comparison uses the three- and four-reading coefficients as given, without optimization at the observed times.

~~~sh
python3 -B manuscripts/rest-forecast/rounded.py > /tmp/rest-rounded.txt
diff -u manuscripts/rest-forecast/rounded.txt /tmp/rest-rounded.txt
~~~
