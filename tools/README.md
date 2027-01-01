# Reproduce a research milestone

The [cold-electrolyte paper](../manuscripts/cold-electrolyte/REPRODUCE.md) runs offline with `python3 -B -S manuscripts/cold-electrolyte/reproduce.py --tests`. The full repository check includes `--fits` using NumPy. A separate `--download` option retrieves three versioned deposits and verifies the inputs and independent regressions.

The [cold electrolyte and flow-battery opportunities](../projects/frontiers/advances/) are covered by `--all`. For these studies alone use `python3 -B projects/frontiers/verify.py --only electrolyte flow advances` for the standard-library checks. Run `python3 -B projects/frontiers/flow-inventory/lp_check.py` for the SciPy check of volumes, starting fractions and discharge limits. The [paired-assay worksheet](../projects/frontiers/flow-inventory/ASSAY.md) has a Node.js cross-check at `python3 -B projects/frontiers/flow-inventory/check_sheet.py`. [Raw conductivity replay](../projects/frontiers/cold-electrolyte/REPRODUCE.md) · [Flow data](../projects/frontiers/flow-inventory/SOURCES.md) · [Grant search](../research/patents/solutions/)

[Repository review and independent checks](../research/novelty/) · [Finite impedance proofs](../manuscripts/contact-band/) · [Sodium archive replay](../research/novelty/ageing_station/REPLAY.md)

The [tungsten-treated cathode paper](../manuscripts/tungsten-balance/REPRODUCE.md) runs within --all or separately with `python3 -B manuscripts/tungsten-balance/reproduce.py --tests`. The full suite also checks the [related model archive](../projects/frontiers/oxygen/validation/redox/tungsten/models.md) using stored predictions.

The [recovery scheduling article](../manuscripts/recovery-scheduling/REPRODUCE.md) runs within --all or separately with `python3 -B manuscripts/recovery-scheduling/reproduce.py --tests`. The offline replay checks the exact mismatch thresholds, both scheduling comparisons and the archived timing data.

Four rounds of [five battery studies](../projects/frontiers/round-four.md) and [patent integrity checks](../research/patents/) run within --all or separately with `python3 -B projects/frontiers/verify.py`. Source replays and the bulk patent search are optional and documented in each study.

The [rest forecast checks](../projects/charging/REPRODUCE.md#c95100--voltage-forecasts-during-rest) include rational bounds for two, three and four readings with --all. For the optional raw replay set A123_ROOT, MONIKES_ROOT and REHM_GEIS.

The [rest history tests](../projects/charging/REPRODUCE.md) run with --all. Set REHM_GEIS for the optional raw comparison.

For the full offline check, use Python 3.11+ with NumPy and SciPy plus Node.js 20 or later. From the repository root run `python3 tools/verify.py --all`. This includes the default Python checks, 26 JavaScript analyses, independent linear programs, spectral comparisons, powder percentile and area bounds, curve reconstruction, size channel bounds and checks on diffusivity, time distributions, [two-reading discrimination](../manuscripts/uptake-timing/), [amplitude uncertainty](../manuscripts/uptake-amplitude/) and size moments. The [multi-rate study](../projects/ageing/REPRODUCE.md#matched-discharge-rates) includes an independent check of 36 temperature bounds using linear programs. The C38–C40 and C42 source replay separately requires the [original workbook](../manuscripts/channel-order/#reproduction).

The [NMC811 studies](../projects/charging/REPRODUCE.md#nmc811-particle-size-and-high-rate-performance) add offline design and rate checks with --all. A separate optional linear program needs the original workbook. [Sodium inventory](../manuscripts/sodium-inventory/) includes default checks and a separate raw replay.

The [gradual ramp certificates](../manuscripts/uptake-ramp/) for the two-time example run with --all. The [powder replay](../projects/charging/REPRODUCE.md#gradual-starts) additionally needs the original Li workbook. The [inventory study](../manuscripts/storage-inventory/) and [sodium profiles](../manuscripts/sodium-profiles/) supply default offline tests and separate source checks.

The [uncertain start study](../manuscripts/uptake-onset/) checks four- and five-reading certificates with --all. Default verification also checks [fixed-output storage](../manuscripts/output-match/) and [sodium throughput bounds](../manuscripts/sodium-throughput/). Replaying the latter against the original Data S1 workbook requires its external ZIP.

The [sodium-ion rate tests](../projects/ageing/REPRODUCE.md#sodium-rate-and-registration-tests) add a figure, window geometry, repeat selection and audit checks. Default verification includes the [two sodium materials studies](../manuscripts/sodium-comparison/) and the [storage mode tests](../manuscripts/storage-control/). The [delayed uptake calculation](../manuscripts/uptake-delay/) runs with --all. Source replay of the Zhang supplement requires pypdf and Pillow. Original workbooks and raw instrument files stay outside the repository.

For just the default Python checks, install NumPy as described in the charging guide and run `python tools/verify.py`. This runs project tests, checks the claim register and relative Markdown file paths and regenerates the archive, calendar, voltage, pulse, LFP plateau, rest timing, [paired discharge](../manuscripts/capacity-energy/), [energy threshold](../manuscripts/window-transfer/) and [discharge rate](../manuscripts/rate-visits/) figures. The suite includes [offline order and cutoff checks](../projects/ageing/REPRODUCE.md#discharge-windows-and-threshold-order). The default tests also recompute the forecast and rate comparisons from the extracted tables, including [within-rest measurements and the A123 ageing challenge](../projects/ageing/REPRODUCE.md#voltage-during-rest). The optional [MATLAB comparison](../projects/ageing/A123_DATA.md#format-check) uses SciPy and three external initial files. The command does not validate external URLs, patent status, source licenses, scientific novelty or the raw experiments.

To rebuild results from primary inputs, follow the individual instructions for [charging](../projects/charging/REPRODUCE.md), [stationary storage](../projects/stationary/REPRODUCE.md) and [ageing](../projects/ageing/README.md). Follow the [capacity benchmark steps](../projects/ageing/REPRODUCE.md) for the second study. Run `python manuscripts/archive-audit/figure.py` and inspect `git diff` after a rebuild.

For a local snapshot of **tracked public material** use `git archive --format=zip --output=../battery-review.zip HEAD` then `sha256sum ../battery-review.zip`. Record the commit and checksum together. An archive is a reproducibility aid. It does not establish priority, protect a design or grant redistribution rights.

Run the independent JavaScript checks from the repository root with Node.js 20 or later. The default Python command omits them. The `--all` option includes them.

```sh
node projects/ageing/scripts/history.cjs
node projects/charging/scripts/transport.cjs
node projects/charging/scripts/relaxation.cjs
node projects/charging/scripts/particles.cjs
node projects/charging/scripts/aged.cjs
node projects/charging/scripts/recovery.cjs
node projects/charging/scripts/ambiguity.cjs
node projects/charging/scripts/timing_bounds.cjs
node projects/charging/scripts/timing.cjs
node projects/charging/scripts/compatibility.cjs
node projects/charging/scripts/calibration.cjs
node projects/charging/scripts/history_sign.cjs
node projects/charging/scripts/temperature.cjs
node projects/charging/scripts/response.cjs
node projects/charging/scripts/lag.cjs
```

See the [transport guide](../projects/charging/REPRODUCE.md#transport-and-resistive-loss) for raw input checks and the exact allocation comparison.

The [rest voltage guide](../projects/charging/REPRODUCE.md#rest-voltage) covers pulse timing, the source-based fits and the derived forecasts.

Use the [pulse audit guide](../projects/charging/REPRODUCE.md#pulse-charge-audit) to reproduce C07–C08 from five historical files.

The [aged-cell and voltage forecast guide](../projects/charging/REPRODUCE.md#aged-cells-and-forecast-limits) covers C09–C10, including the exact bound, curve checks and the full search.

The [voltage timing guide](../projects/charging/REPRODUCE.md#voltage-timing) covers the C11–C13 integer proofs, numerical search, historical comparisons and amplitude checks.

The [model compatibility guide](../projects/charging/REPRODUCE.md#model-compatibility) covers the C14–C16 evidence for each rest and the joint limits on fixed-schedule forecasts.

The [temperature and current guide](../projects/charging/REPRODUCE.md#temperature-and-current-history) covers the C17–C19 current reconstructions, initial-state assumptions, thermal search and uncertainty checks.

The [response and lag guide](../projects/charging/REPRODUCE.md#response-and-temperature-lag) covers the C20–C22 slope and temperature filter bounds.

The [shared-window analysis](../manuscripts/shared-windows/) adds a figure, observed-temperature checks and synthetic trace tests. The full suite recomputes the linked bounds, visit influence, independent voltage projections and coefficient limits. [Raw replays](../projects/ageing/REPRODUCE.md#shared-windows-and-temperature-audit) need the original Samsung files. The [uptake horizon](../manuscripts/uptake-horizon/) certificates run under --all. The [sodium loading checks](../manuscripts/sodium-loading/) use the standard library by default. Replaying the PDF coordinates separately needs the original supplement and pypdf.

## Energy comparisons

From the repository root, use Node.js 18 or later with its standard library. Run these separately from the Python checks.

```sh
node projects/charging/scripts/transport.cjs
node projects/charging/scripts/resistance.cjs
node projects/charging/scripts/certificate.cjs
node projects/stationary/scripts/auxiliary.cjs
node projects/materials/scripts/inventory.cjs
```

The commands compare generated results with committed files. The last four accept `--write` to regenerate their own outputs. Inspect `git diff` after writing. They share [CSV and artifact checks](evidence.cjs).

- [C23 and C24](../manuscripts/resistance-bound/) use the [C05 grid](../projects/charging/REPRODUCE.md#transport-and-resistive-loss) and a standalone integer certificate. The latter needs no grid or optimizer to prove the four bounds.
- [S05 and S06](../projects/stationary/AUXILIARY.md) use two committed 240-row extracts. [Rebuild the measurement tables](../projects/stationary/REPRODUCE.md) separately to audit the raw data.
- [M01 and M02](../projects/materials/) use literature values transcribed from the linked abstracts. The script checks charge closure and sensitivity to alternative mass assumptions. It cannot verify unreported loadings or the full methods.

On 27 December 2026 we evaluated the JavaScript in V8 against files read through GitHub, with an in-memory file interface. We checked the 224 policy rows against the pinned upstream table. The later native run below verified Node.js and the Python suite. Raw trace extraction was outside that run.

## Finite particles and storage measurements

Use Node.js 18 or later from the root with no package installation.

```sh
node projects/charging/scripts/transport.cjs
node projects/charging/scripts/sphere.cjs
node projects/charging/scripts/sphere_proof.cjs
node projects/charging/scripts/sphere_pde.cjs
node projects/stationary/scripts/auxiliary.cjs
node projects/stationary/scripts/measurement.cjs
```

Each command compares regenerated outputs to disk by default. To regenerate, append `--write` to the individual research scripts and review the diff. Regenerate the sphere summary before checking the finite-volume comparisons. The proof verifier is independent of the summary and PDE solver.

- [C25–C27](../manuscripts/sphere-limits/) use the [pinned grid](../projects/charging/REPRODUCE.md#transport-and-resistive-loss). The 224 planar peaks provide a cross-check with C05. The scenario table gives quadrature brackets in floating point. Separate integer calculations verify two exclusion ranges, the peak-current bracket and the near-limit energy case.
- [S07](../projects/stationary/MEASUREMENT.md) uses the same [cold extract](../projects/stationary/results/cold_cycles.csv) and per-cell bounds as S06. The extra seven-hour values are constructed examples. Labels in the interval table refer to the error allowed on each new input or output measurement.

The 27 December 2026 check ran the JavaScript in V8 with an in-memory file interface against GitHub content. Native Node.js and Python checks were subsequently completed using the committed extracts.

## Particle populations and changing diffusivity

The [C28–C31 paper](../manuscripts/particle-populations/) uses controlled mathematical examples. From the root, run the following checks in sequence. The first three use only Node.js. The final independent time-grid check uses NumPy and SciPy with HiGHS.

```sh
node projects/charging/scripts/sphere.cjs
node projects/charging/scripts/population.cjs
node projects/charging/scripts/diffusivity.cjs
python3 projects/charging/scripts/check_interface.py
```

Run with `--write` on an individual command to regenerate its tables and figures. The Python comparison reads both Node analyses. Check the CSV diffs, solver residuals and figure after any change. The first change value in each Python refinement sequence is a zero placeholder. In the time-order comparison, `matched` means the first ceiling's attainable solution passes the switch check. `bracket` means the two ceilings give separate lower and upper tests. Ten-decimal outputs can obscure a small residual gap.

The full offline suite ran natively on 27 December 2026 with Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Node.js 24.22.3. This run also rechecked the previously V8-only results against the committed files. It used the local extracts and did not reacquire original experimental data.

The full suite includes offline checks of [cross-rate scaling](../manuscripts/rate-scaling/), [particle impedance](../manuscripts/particle-kinetics/) and [sodium polarization](../manuscripts/sodium-polarization/). Those notes give the separate source replays. LI_FACET_WORKBOOK and PB_TABLE_S1 enable additional raw-data tests.

[Optical measurement tests](../projects/charging/REPRODUCE.md#c6572--optical-measurements) run in the full suite. Set NIU_WORKBOOK for source checks with xlrd, SymPy and mpmath.

[Particle resistance tests](../projects/charging/REPRODUCE.md#c7380--particle-resistance) run in the full suite. For source checks use NIU_WORKBOOK and, for the plot comparison, NIU_SUPPLEMENT and NIU_REVIEW with xlrd and PyMuPDF.

[Impedance and pulse tests](../projects/charging/REPRODUCE.md#c8190--commercial-impedance-and-pulses) use the full suite. For source replay, set REHM_GEIS to the folder containing the three original MATLAB files and install h5py.
