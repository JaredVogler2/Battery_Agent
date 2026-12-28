# Evidence and scope

- [Attia et al., Nature (2020)](https://doi.org/10.1038/s41586-020-1994-5) established closed-loop fast-charge optimization. See the [publication repository](https://github.com/chueh-ermon/battery-fast-charging-optimization). The experimental schedules and lifetime measurements are prior work.
- We use [the authors’ earlier archive](https://github.com/petermattia/battery-parameter-spaces/tree/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491). Its policies.py specifies the step constraint. Validation/electrochem/save_validation_electrochem_data.m sorts cells and exports ten extra cycles. We verified that each nonzero trace length minus ten matches the corresponding final_results entry. Never use trace length as a predictor.
- [Severson et al., Nature Energy (2019)](https://doi.org/10.1038/s41560-019-0356-8) provides context on early life prediction. For transfer we follow the row pairing in the archive's domhan_comparison/pybnn/run_domhan.py for the three test2 files. Cell serial numbers and exact cycle indexing are unavailable in those files. Separate files do not prove independent production lots.
- The threshold sensitivity, early ranking test and noise calculation are retrospective analyses here. No claim of scientific priority or broad chemistry transfer.

The second transfer uses the same pinned archive under domhan_comparison. [Six additional hashes](replication.sha256) identify the train and test1 current profiles, discharge capacities and life vectors. We assume corresponding rows across files of each split, as in the archive's modeling convention. The filenames describe original dataset partitions. Neither split fitted our fixed rules. Serial numbers, batch independence and cell identities across files remain unverified.

### Transport comparison

For C03–C05 the [reproduction guide](REPRODUCE.md#transport-and-resistive-loss) lists the ten files in the pinned archive. The [script](scripts/transport.cjs) records their Git object IDs. We use raw tabulated lifetimes in the paired y files and in Validation/final_results.csv. The policy grid itself supplies no measured lifetimes to this analysis. The script exports within-file ranks, model calculations and comparisons. We found no general dataset redistribution license in the earlier archive. Consult the source authors about reuse and verify permissions before external distribution.

The archive already contains [comparisons of summed, squared and peak rates with estimated lifetimes](https://github.com/petermattia/battery-parameter-spaces/blob/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/data/correlations.py), [step definitions](https://github.com/petermattia/battery-parameter-spaces/blob/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/figures/SI/I_vs_SOC/IvSOC_function.py) and [pulse overpotential analysis](https://github.com/petermattia/battery-parameter-spaces/blob/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/Validation/Overpotential%20analysis/gitt.py). The time-weighted squared current in our four-step, equal-charge, fixed-time calculation is proportional to the sum of rates. Prior work thus includes that ranking. The [working paper](../../manuscripts/charge-transport/) covers the ideal model, its mathematical precedents and the additional comparisons.

C06 uses the two January 14, 2019 pulse records from the same pinned archive. [Reproduction instructions](REPRODUCE.md#rest-voltage) give both file paths and [the script](scripts/relaxation.cjs) gives their object IDs. The 20%, 40%, 60% and 80% nominal state labels follow the authors’ gitt.py. Treat each file as a test channel with repeated observations. Cell identities, sampling accuracy and independent calibration remain unverified. The [analysis](RELAXATION.md) uses a one-hour reference. No equilibrium voltage or isolated electrode potential is assumed.

### Charge accounting and finite-particle comparison

C07–C08 use the January 14 files above and three January 18 files from the [slow pulse directory](https://github.com/petermattia/battery-parameter-spaces/tree/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/Validation/Overpotential%20analysis/slow%20gitt). The [reproduction guide](REPRODUCE.md#pulse-charge-audit) lists paths and the [script](scripts/particles.cjs) embeds the five Git object IDs. Observations were taken from the predecessor archive, with its nominal labels retained. The [later repository](https://github.com/chueh-ermon/battery-fast-charging-optimization/tree/0068fd0136bcd65884f5cd94b2b967c1ba73a668) had no byte-identical January 18 files in the checked tree. The finding concerns a specific sequence in the earlier data. We cannot establish the authors' purpose for those records or which later analyses may have used other versions.

See the [working data note](../../manuscripts/pulse-accounting/) for the charge discrepancy and the [model comparison](PARTICLES.md) for the literature on sphere relaxation and extrapolation. Historical pulses, including the high-voltage observations, are unsuitable as instructions. Verify source rights and obtain expert review before external submission.

### April pulse records

For C09 use the April 19, 2019 files in [the publication repository](https://github.com/chueh-ermon/battery-fast-charging-optimization/tree/0068fd0136bcd65884f5cd94b2b967c1ba73a668/figures/SI/cell_char) accompanying [Attia et al.](https://doi.org/10.1038/s41586-020-1994-5). Both metadata files are in unused, along with the CH33 data. The [figure script](https://github.com/chueh-ermon/battery-fast-charging-optimization/blob/0068fd0136bcd65884f5cd94b2b967c1ba73a668/figures/SI/cell_char/cell_char.py) uses the top-level 2019 CSVs. No exclusion reason or general reuse license was identified in this inspection. Verify rights before any redistribution.

The [source reader](scripts/aged.cjs) pins all four April objects and uses the [January reader](scripts/particles.cjs). The [timing audit](results/aged_timing.csv) documents differing end times. C10 uses derived centered voltage changes from all seven measurement files. No raw source files are included. See the [reproduction guide](REPRODUCE.md#aged-cells-and-forecast-limits) for the separate archive revisions.

### Intermediate readings and timing limits

C11–C13 use the January and April sources pinned above. The [later observations](results/timing_samples.csv) store time deviations and voltage changes for the same 248 eligible rests used in C10. The [working paper](../../manuscripts/voltage-timing/) identifies the mathematical and battery literature consulted. The hypothetical reading tolerances and amplitude cap are analysis assumptions. Instrument calibration and initial charge are unverified.

### Whole-curve compatibility

C14–C16 use the C10 and C12 observations from the same seven files. The [reproduction guide](REPRODUCE.md#model-compatibility) links each fit to the source row. The [working paper](../../manuscripts/voltage-compatibility/) distinguishes planned checks from the exploratory four-reading calculation and the joint parameter argument. The 60-point bin describes reconstructed charge input, with actual starting inventory unknown.

### Temperature and current history

C17–C19 use the same seven measurement files listed above, with the Temperature field at C12 observation times and Step_Time and Current from the first logged step. The [step summaries](results/history_steps.json) retain charge and first moments needed for the input test. The [working paper](../../manuscripts/voltage-mechanisms/) discusses distinct cell formats in the prior literature. No transfer of temperature calibration, cell identity or entropic coefficient is assumed.

### Voltage response and temperature lag

C20–C22 reuse the same C14 observations, temperature readings and C17 numerical contrasts. The [working paper](../../manuscripts/voltage-response/) distinguishes model bounds from prior electrode-level observations. The results use no new cell measurements.

### Rest forecasts and duration comparisons

For C95–100 see [source notes](../../manuscripts/rest-forecast/#data-and-rights), the [Mönikes checksums](monikes.sha256), the [A123 notices](../ageing/A123_DATA.md) and [Rehm data](../../manuscripts/rest-diffusion/#sampling-and-sources). The HAKADI label appears in two archives. The cell identified as 2 belongs to Mönikes. The three MRe serials belong to Rehm et al.
