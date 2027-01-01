# What the original measurements and fitted curves establish

This is a secondary analysis. The source investigators measured the formulations and fitted temperature curves. The possible contribution is the comparison of the unusually low readings across five matched salt shares and the test of what a single fitted curve can conceal.

## Measurement sources

* [Fischer et al., released data](https://doi.org/10.5281/zenodo.18429013), `data.zip`. The file `data/Li/README.md` attributes the lithium raw measurements to J. Mater. Chem. A 2024, 12, 19123–19136, which identifies [Yan et al.](https://doi.org/10.1039/D3TA06249J). The later paper [Fischer et al.](https://doi.org/10.1039/D6DD00149A) concerns sodium electrolyte optimization and includes a comparison with the lithium data. The lithium data are a reuse of earlier work. The lithium table has conductivity, inverse temperature and amounts of five species in mmol and g. No timestamps, batch IDs, measurement IDs or phase labels are present. Contiguous temperature blocks are an analytical convention. Ascending file order cannot establish a physical heating sequence.
* [Fischer et al., version 0.1.1](https://doi.org/10.5281/zenodo.19184274), under `notebooks/`. Cell numbers below count all notebook cells, starting from zero. In `1_Train_workflow_Li.ipynb`, cells 3, 6, 8, 10 and 12 give the input, filtering, features, curve fit and final cutoff. The saved outputs report 10,938 observations, zero filtered by the cluster screen, 41 nonpositive observations removed and one fit removed. In `figure_3.ipynb`, cell 5 sets the lithium reference to 333.15 K and cell 8 passes `multiplier=1000` to the Li conductivity panel with a color bar labeled mS/cm. In `figures_si.ipynb`, cell 50 computes `beta_Li = 1000/(273.15+T)`. Thus the conductivity scale in the original table is S/cm and inverse temperature has the 1000/T(K) scale. Compute the solvent fractions by weight independently from the gram columns. The authors' modeling features use mole amounts.
* One metadata conflict outside the high-EC comparison matters to total counts. Raw data rows 4531–4550, starting at one and excluding the header, pair 2.5715 g LiFSI with 16.928454813566464 mmol. This implies 151.904 g/mol, matching the LiPF6 value elsewhere in this release. The other 9,038 positive LiFSI records imply 187.060 g/mol. These 20 rows share a mass tuple with another 100 readings. There are 210 exact mass tuples and 211 mmol tuples. The disputed rows have 1.23363 mol/kg by the listed amounts or 1.02157 mol/kg using standard masses as in the rest of the file. Keep both treatments explicit. No correction is needed for any of the ten focal formulations.
* [Rahmanian et al., Scientific Data](https://doi.org/10.1038/s41597-023-01936-3), [open full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC9852460/) and [source data](https://doi.org/10.5281/zenodo.7244939). The Methods and Table 1 specify formulation quantities in g, EIS conductivity in S/cm, a chamber spanning −30 to 60 °C at 10 °C intervals and a two-hour equilibration at each setpoint. The running number in `experimentID` distinguishes repeats. These details apply to this particular dataset. Several authors overlap with Yan et al. It is a different collection and comparison domain, with no repeat of the five high-EC salt pairs.

## Independent check of the single fitted curves

The [LECA v0.0.2 release](https://doi.org/10.5281/zenodo.20703019) by Martin and Fischer gives the algorithm at `LECA-0.0.2/LECA/prep.py`, lines 856–1050, function `direct_sample_arrhenius`. Our independent implementation reads only raw and processed data and reconstructs the fit by vectorized least squares in `replay.py`. To run it with NumPy installed use `python3 -B replay.py /path/to/data.zip`. The script needs only the data archive. It never executes external code from the supplied archives.

Using reported mmol, write p = LiPF6, f = LiFSI, e = EC, m = EMC and c = PC. Match raw and processed rows by the following four coordinates in order.

| Feature | Value |
|---|---|
| x_LiSalt | (p + f) / (p + f + e + m + c) |
| x_LiPF6 | p / (p + f) |
| x_EC | e / (e + m) |
| x_PC | c / (e + m + c) |

The fit uses every distinct temperature with surviving measurements. Across 211 pre-cutoff groups, 200 use ten points from −30 to 60 °C in steps of ten, six lack −30 and five add 25, 26, 27 and 70 °C. **All ten focal groups use exactly the ten regular temperatures.** For each composition the source samples one reading per temperature independently, 200 times. Temperature-by-temperature sampling need not preserve the original contiguous blocks. Each draw fits a quadratic to log10 conductivity versus inverse temperature. Coefficient averages describe one smooth curve for the whole recipe. The software first fits at 0 °C then shifts to 60 °C. Direct fitting at 60 °C gives the same result. To recover the archived curve in mS/cm from the saved S0, S1, S2, undo the notebook's salt normalization.

```text
d = 1000 / (273.15 + T_C) - 1000 / 333.15
k_fit = 1000 * x_LiSalt * 10 ** (S0 - S1*d - S2*d*d)
```

`log(MAE arrh fit)` equals the natural logarithm of the average over the 200 fits of the within-draw mean absolute residual in log10 conductivity. It is an in-sample fit measure. The archive's separate “Mean Absolute (Relative) Error” field uses ratios of log quantities. Interpreting it as a fractional raw conductivity error would be misleading. Using NumPy 2.3.5, default_rng(42), groups in feature order and readings in source order, the independent reconstruction matched all 210 surviving rows of `data/Li/processed/arrhenius_df.csv` within 4.18 × 10⁻¹⁴ in all three coefficients and log error. One group failed the log error cutoff > −2.5.

The table uses zero-based row numbers of the archived processed file, nominal salt shares, errors ranked largest first among the 210 retained rows, and mS/cm at −20 °C. The last column is the absolute distance to the closest raw reading for the same recipe at that temperature.

| EC/PC/EMC solvent wt% | LiFSI mol% of salt | Row | log error | Rank | Fit | Nearest gap |
|---|---:|---:|---:|---:|---:|---:|
| 70/0/30 | 0 | 70 | −2.834076 | 3 | 1.126451 | 0.253749 |
| 70/0/30 | 10 | 71 | −3.007992 | 8 | 0.996682 | 0.110917 |
| 70/0/30 | 50 | 73 | −2.682823 | 1 | 1.298099 | 0.412020 |
| 70/0/30 | 90 | 75 | −2.818706 | 2 | 1.374563 | 0.368645 |
| 70/0/30 | 100 | 77 | −2.932148 | 6 | 1.700316 | 0.609999 |
| 63/7/30 | 0 | 72 | −5.167311 | 139 | 1.985447 | 0.027679 |
| 63/7/30 | 10 | 74 | −3.228993 | 12 | 1.606104 | 0.361238 |
| 63/7/30 | 50 | 76 | −5.080750 | 122 | 2.026999 | 0.002171 |
| 63/7/30 | 90 | 78 | −5.188317 | 146 | 2.416897 | 0.006151 |
| 63/7/30 | 100 | 79 | −5.073017 | 120 | 2.432132 | 0.014948 |

For all five 70/0/30 formulations the fitted value lies between separated readings, with every raw observation at least 0.11 mS/cm away. The 100% LiFSI example gives 1.700316, between 0.999014 and 2.310315. A smooth summary can miss both observed outcomes even where its mean trend is useful. Four PC substitutions have gaps below 0.028, with a clear exception at 10% LiFSI. A gap also depends on sample count, so it is descriptive. The rankings are derived from the same observations and provide no external replication.

## Literature constraints

* [Ding et al., J. Electrochem. Soc. (1999)](https://doi.org/10.1149/1.1392579) already showed carbon-dependent reductions of supercooling in less concentrated LiPF6 with 1:1 by weight EC/EMC. They linked indications of precipitation from conductivity measurements to DSC. Replication should include actual electrode and separator contact, opposite temperature directions and calorimetry.
* [Ding et al., J. Electrochem. Soc. (2001)](https://doi.org/10.1149/1.1403730) already fitted conductivity surfaces versus temperature, LiPF6 and EC/EMC content. [Ding et al., J. Phys. Chem. C (2017)](https://doi.org/10.1021/acs.jpcc.7b03306) mapped EC/PC/EMC liquid range and conductivity using LiPF6 with CsPF6. [Li et al., ACS Appl. Mater. Interfaces (2017)](https://doi.org/10.1021/acsami.7b04099) tested 1:1:8 EC/PC/EMC by weight with 1 M LiPF6 plus 0.05 M CsPF6 in cells. PC addition and the ternary family already have a substantial experimental history.
* [Self and Bergstrom (2024)](https://doi.org/10.1021/acs.jpclett.3c03169) treat EC/EMC/LiPF6 with liquidus calculations. Their model cannot establish the effect of PC or FSI. [Cheong et al.](https://doi.org/10.1002/adma.202512268) report ionic conductivity in a different frozen EC electrolyte with LiTFSI. A conductivity curve alone cannot identify the solid fraction or prove a freezing mechanism.
* Primary materials checked include the archived data, notebooks and library, the Rahmanian methods and the Self and Bergstrom article. Some other publications were accessible only through abstracts or bibliographic records, including the Yan and Fischer journal articles. No full-text priority or patent clearance is implied.
