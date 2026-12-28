# Source and reproduction

Rehm, M., Fischer, M., Rubio-Gomez, M., Schütte, M., Sauer, D. U. and Jossen, A. (2025). [Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries](https://doi.org/10.1016/j.jpowsour.2025.236290), Journal of Power Sources. [TUM data and documentation](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The CSV files are our extracts, interpolations and scenarios, with changes detailed below. The authors did not endorse these analyses.

Run in this folder with Python 3.11+ and its standard library. The derived data are included, so only the last two commands are needed to rerun the comparison offline.

```sh
python scripts/fetch.py /tmp/tum-battery
python scripts/extract.py /tmp/tum-battery
python scripts/compare.py
python -m unittest discover -s scripts
```

The first command downloads the 12 Basytec text files in EfficiencyMeasurements/6_25Cel (620 MB). Both download and extraction verify SHA-256. If the public endpoint moves, copy the listed files into the 6_25Cel subfolder of the chosen directory. Keep instrument serial numbers as strings.

## Measurement choices

- Use full pairs at 0.1, 0.2, 1/3, 0.5 and 2/3 per hour. CC scales current to nominal Ah and CP scales power to nominal Wh. Verify step totals divided by time against expected rates within 2%. Include only charge/discharge lines 34/35 and 53/54 for CC, 38/39 and 57/58 for CP. Exclude conditioning and subsequent partial window tests.
- For each step, use final Wh-Step and Ah-Step, reversing discharge signs. Independently integrate recorded voltage times current using right endpoints and elapsed step hours. Reject discrepancies above 0.5%. This checks parsing and integration, not sensor calibration. Peak temperature is the highest T1 in the pair.
- Use the second pair at each rate to reduce carryover from preceding conditions. Keep the first as sensitivity because changes in residual charge can bias apparent efficiency. Repeats share cells. Do not count them as independent replicates.
- Interpolate input and output Wh and charge hours linearly against discharge hours separately per cell and mode, without extrapolation. Take ratios per cell before averaging. This approximates operation between tested settings. It does not establish a continuous power curve. The four-cell minimum and maximum describe spread, not population confidence intervals.
- Nominal energy equals header capacity times header voltage. Output can exceed this label because actual voltage and capacity differ. Round-trip efficiency uses measured input energy as denominator. Cells per kWh is a continuous estimate based on mean output, before pack margins or integer constraints.

## Temperature and cycle boundaries

Use the same [Rehm et al. data](https://doi.org/10.14459/2024mp1762675) and attribution above. The additional 5_10Cel text traces require approximately 600 MB. Run after the 25 °C extraction.

```sh
python scripts/fetch.py /tmp/tum-battery --cold
python scripts/boundary.py /tmp/tum-battery
python scripts/climate.py
python -m unittest discover -s scripts
```

The boundary analysis checks both manifests and the order of each constant-current and constant-power block. It regenerates cold_cycles.csv, boundary.csv and boundary_summary.csv. The climate comparison runs offline on both cycle tables. It uses the same second-repeat power interpolation as the primary analysis at two and four hours. Temperature names refer to the chamber setting, not constant cell surface temperature.

The additional charge-balance calculation uses measured cumulative Wh-Step against Ah-Step from the start of the first constant-power charge. For positive excess net Ah in the first pair relative to the second, subtract the corresponding initial Wh using piecewise linear interpolation. Recompute the first efficiency using that reduced input. Negative excess is omitted from this one sensitivity only. No charge is removed from the original observations. The primary transfer test uses every pair.

Run `python scripts/audit.py` after the boundary analysis to regenerate cold_audit.csv and influence.csv offline. The audit is exploratory. It reports each high-energy sodium cell at the three higher power settings and recomputes the mean repeat gain and interpolated efficiencies with each cell left out in turn.

## Thermal warning and cumulative charge

Use the same credited source and both existing downloads. Add the 12 traces in 4_20Cel (about 620 MB, including four HAKADI files). Run from this folder.

```sh
python scripts/fetch.py /tmp/tum-battery --mild
python scripts/warning.py /tmp/tum-battery
python scripts/balance.py /tmp/tum-battery
python -m unittest discover -s scripts
```

The replay uses charge lines 34, 38, 53, 57 for the sweep and 110, 114 for later blocks with immediately following discharge steps. Index counts pairs within mode and block. Test 0 denotes development and 1 denotes test. The 432 rows include 160 previously analyzed sweep pairs. No interpolation enters the warning. The first sampled threshold crossing determines lead time. Balanced accuracy averages sensitivity and specificity. Empty rates have no denominator.

The balance check reads the uninterrupted region from the first line 108 pause through the last line 118 command. It integrates current using right endpoints, verifies negligible current outside selected steps, and compares against step totals and the cumulative Ah column. Expected maximum disagreement is under 0.006 Ah. The script rejects disagreement above or equal to 0.01 Ah. Use Python without optimization so assertions remain enabled.

## Reference discharges

Use Python 3.11+ with assertions enabled. The [Rehm et al. source and attribution](#source-and-reproduction) above cover all the additional extracts. With the original 25 °C, cold and mild downloads in place, run

```sh
python scripts/fetch.py /tmp/tum-battery --warm
python scripts/reference.py /tmp/tum-battery
python -m unittest discover -s scripts
```

The warm manifest adds only HAKADI at 30, 35 and 45 °C (12 files, approximately 650 MB). The mild manifest now includes the other two models at 20 °C. The complete input set is 48 files, approximately 2.5 GB. The script also reads the previously generated results/balance.csv to check agreement on all 12 previously audited records.

- Reference cycles use charge lines 22–23 followed by discharge 24–25 before the sequence and the same line numbers plus 100 afterward. Each occurs twice. Sum the magnitudes of final step Ah and Wh from the main discharge and the subsequent voltage hold. Check the main discharge current against half the nominal Ah per hour within 0.01 per hour. For each repeat compute 100 × (final / initial − 1) separately for charge delivered and energy delivered. Average the four cell percentages equally.
- In reference_cells.csv, suffixes 1 and 2 identify repeats. Start temperatures are the first T1 readings of the second main discharge before and after. Hold minutes describe the voltage hold on the preceding charge. Main-only capacity changes exclude the discharge hold. These additional diagnostics are exploratory.
- For the later load block use 110–111 and 114–115 in order twice per mode per group, across four groups. Use measured energy throughout. Verify the constant-current charge setting near 1C. The power-controlled steps can encounter current limiting. An initial check assuming all their average powers were within 2% of nominal failed on HAKADI 054 at 10 °C. We retain all records and report each cell's range of measured average charge power divided by nominal Wh in cp_min_per_h and cp_max_per_h.
- Net nominal is signed cumulative input minus output Ah divided by rated Ah. Excess Ah is max(0, 0.99 × input − 1.01 × output − 1.2 × rated Ah). These are stress assumptions. The earlier balance audit independently integrated the recorded current only for the 12 HAKADI files at 10–25 °C. Other records use the instrument step totals.
- The cell summary reports means, minima and maxima by chamber and model. The warm comparison is defined in [REFERENCE_PLAN.md](REFERENCE_PLAN.md). All serial identifiers should be read as strings.

## Energy ratio decomposition

Run `python scripts/energy.py` offline after the reference extraction. It regenerates energy_factors.csv and energy_contrasts.csv from reference_cells.csv. [S04](ENERGY.md) gives the identity, group weighting, order sensitivity and limitations. The inventory allowance is specific to HAKADI. Missing values in that sensitivity column for other models are intentional.

## Mode comparison under duration uncertainty

[S08](../../manuscripts/storage-control/) uses the same two cycle extracts as S06. From the repository root use the Python standard library.

~~~sh
python3 projects/stationary/scripts/storage_control.py
python3 projects/stationary/scripts/test_storage_control.py
~~~

Add --write to the first command to regenerate results/control_margin.csv. The time allowance applies independently to each mode. The scale scenarios perturb input and output separately after interpolation.

## Matching terminal energy

[S09](../../manuscripts/output-match/) verifies derived comparisons against the same two hash-pinned S08 extracts. From the repository root use the Python standard library.

~~~sh
python3 projects/stationary/scripts/output_match.py
python3 projects/stationary/scripts/test_output_match.py
~~~

Use --write on the first command to regenerate the output_match tables. The summary retains failures of the assumed shape constraints. No extrapolation beyond measured output is used.

## Stored energy between repeats

From this directory run the [inventory analysis](../../manuscripts/storage-inventory/) and independent tests. The last command requires the original 10 and 25 °C folders under the specified raw directory.

~~~sh
python3 scripts/inventory.py
python3 scripts/test_inventory.py
python3 scripts/inventory_extract.py /path/to/raw
~~~
