# Conductivity data and attribution

[Sources and methods](../SOURCES.md) · [Replay](../REPRODUCE.md) · [Extractor](../extract.py)

## Y records and published fits

Mirko Fischer, Robert Tobias Hinz, Christian Wölke, Isidora Cekic-Laskovic, Martin Winter and Andreas Heuer (2026). [Data for the paper “Unlocking a shortcut”](https://doi.org/10.5281/zenodo.18429013), versioned Zenodo deposit 18429013, `data.zip`. Original lithium measurements credited to [Peng Yan et al., J. Mater. Chem. A 12, 19123–19136 (2024)](https://doi.org/10.1039/D3TA06249J). Zenodo designates the data MIT. [License notice](MIT.md).

- [curves.csv](curves.csv), Y rows. All 10,938 readings in `data/Li/raw/hts_data.csv` from the archive. Pivoted 1,085 contiguous blocks into rows. Scaled conductivity from S/cm by 1000. Converted inverse temperature to °C via `1000/beta − 273.15` and checked the maximum rounding error against 0.000001 °C. No imputation. Values at 25, 26, 27 and 70 °C occur in only 22 traces. All 41 nonpositive observations are retained.
- [published_fits.csv](published_fits.csv) reproduces `data/Li/processed/arrhenius_df.csv`, including its original unnamed index column. [Formula and feature map](../SOURCES.md).
- [sodium_scope.csv](sodium_scope.csv) is a separate input quality check. In each of the three `data/Na/raw/hts_data_gen*.csv` files take the median conductivity at each temperature by the four masses, divide the −30 value by the −20 value and then take the median across the 24 recipes, including signed values. The first two generations give 1.0025 and 1.0079 versus 0.5609 in the third. The source [training notebook](https://doi.org/10.5281/zenodo.19184274), `2_Train_workflow_Na.ipynb` cell 9 counting from zero, removes −30 °C. We leave sodium outside the lithium study. These ratios alone cannot diagnose a recording error.

## R records

Fuzhan Rahmanian, Monika Vogler, Christian Wölke, Peng Yan, Stefan Fuchs, Martin Winter, Isidora Cekic-Laskovic and Helge Sören Stein (2022). [Dataset of 5035 Conductivity Experiments for Lithium-Ion Battery Electrolyte Formulations at Various Temperatures](https://doi.org/10.5281/zenodo.7244939). Zenodo 7244939, `Conductivtiy_experiment.csv`, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All R records and analyses derived from them are attributed under those terms. Changes include retaining experiment identity, component masses, temperatures and EIS conductivity, unit conversion, pivoting to 504 experiments, grouping and calculations. The 5,035 original EIS readings include five missing −30 °C points. The original data include extra spectral and metadata columns only available in the deposit. The source authors have not endorsed this analysis.

## Field key

- `trace` is the source letter plus a sequential block number. `recipe` is a source-specific sequential identifier for each unique numeric five-mass vector at first appearance. `experiment_id` is reported for R only. `first_record` and `last_record` count CSV records including the header and any units rows.
- Component columns give reported g and, where provided in the Y input table, mmol. R has only LiPF₆, so its LiFSI mass is set to zero. Y016 contains two disputed blocks with a LiFSI mass-to-mmol inconsistency. Both values are retained. [Details](../SOURCES.md)
- `k-30` through `k70` give conductivity in mS/cm at the named °C. Blank means absent. All source hashes and checks are in [extract.py](../extract.py). The compact table includes the entire conductivity record from the two cited inputs.

The analyses describe the data in these releases. Original authorship of the measurements stays with the laboratory teams.
