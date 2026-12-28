# Can a magnesium or calcium transport ranking survive a change of filling?

[Read the F08 follow-up](next/) · [All five follow-ups](../round-two.md)

F03 · 28 December 2026 · Computational reanalysis

**Result.** In a cobalt oxide spinel the published migration barriers favor calcium at low filling and magnesium at high filling. Even allowing each barrier to move by 50 meV and the hop prefactors to differ tenfold, this reversal survives at 298.15 K. A matched chromium spinel favors calcium at high filling but is inconclusive at low filling under the same allowances.

The combination of host, moving ion and filling also exposes a limitation of a particular screening strategy. Adding any collection of one- and two-factor terms to the workbook's MACE-RELAX barrier still leaves at least **145.875 meV** of error on some entry. Discarding that column and fitting only these terms lowers the best attainable maximum error to **98.875 meV**. Both numbers are exact for the tabulated calculations, including all 17 entries in the selected panel. These are in-sample approximation limits. Treat them as benchmarks for computational screening. No experimental ion mobility, cell capacity or improved material is established.

## Matched comparisons

The [input table](inputs.csv) joins structure records with the original workbook. Filter 619 calculated barriers to the Canepa et al. 2017 source tag, SPINEL, GGA, Fd-3m and reconstructed cells with one or seven Mg, Ca or Zn atoms per 16 identical transition metal and 32 oxygen atoms. Verify the counts at both ends of the hop. Co and Cr have both fillings for Mg and Ca. Keep Zn as an additional divalent comparison and the incomplete Ni series as a check. The selection is exploratory. It is based on observed coverage and contrasts.

Here the lean and rich labels mean the dilute-ion and dilute-vacancy cases represented by these structures. The composition counts come from the dataset's reconstructed geometries. They do not establish that the original calculations used identical supercells or that stable solid solutions span the interval.

| Host | Filling | Mg barrier | Ca barrier | Ca minus Mg | MACE-RELAX Ca minus Mg |
|---|---|---:|---:|---:|---:|
| Co | Lean | 698 | 413 | −285 | +20 |
| Co | Rich | 520 | 760 | +240 | +18 |
| Cr | Lean | 616 | 613 | −3 | −355 |
| Cr | Rich | 636 | 367 | −269 | +19 |

All entries in meV. The reference is the migration energy from density functional theory with the nudged elastic band method (DFT-NEB). MACE-RELAX is a machine-learned interatomic potential calculation with endpoint relaxation as described in the source paper. Neither column is a measurement. The contributing calculations can differ in geometry, charge ordering, convergence and treatment of correlation. The dataset supplies a common label for the exchange-correlation approximation, with limited calculation metadata.

## A conditional test of the ordering

For a specific hop with rate $\nu\exp[-E/(k_BT)]$, bound the ratio of prefactors in either direction by $P$ and the absolute barrier error per label by $u$. The lower-barrier hop is guaranteed faster for every permitted perturbation precisely when

$$
 |E_{\rm Ca}-E_{\rm Mg}|-2u-k_BT\ln P > 0 .
$$

At 298.15 K, $P=10$ and $u=50$ meV, the margins on the cobalt host are 125.84 meV lean and 80.84 meV rich. The chromium margins are −156.16 and 109.84 meV. At $u=100$ meV the rich cobalt comparison loses its guarantee. [All 108 scenarios](rankings.csv) cover 273.15, 298.15 and 333.15 K with $P=1,10,100$ and $u=0,50,100$ meV. These are assumptions for sensitivity, without a measured error distribution.

The comparison concerns an elementary hop. Vacancy populations, path connectivity, correlation, thermodynamic factors, phase stability, transport across surfaces and metallic conductivity all affect the useful rate of a particle. A fast hop alone does not qualify a cathode.

## Why an additive correction has an error floor

Let $E_{ihn}$ and $M_{ihn}$ be the reference and MACE-RELAX values for ion $i$, host $h$ and filling $n$. Consider the predictions

$$
 \widehat E_{ihn}=gM_{ihn}+A_{ih}+B_{in}+D_{hn}.
$$

All terms on individual factors and any constant can be absorbed in these arbitrary pair terms. The gain $g$ is a single fixed scalar. The model permits a different base barrier for every ion–host pair. It excludes an unrestricted joint correction involving all three factors. It places no such restriction on the underlying potential itself.

Write $R=E-gM$ and $d_{ih}=R_{ih7}-R_{ih1}$. Every pairwise fit to $R$ predicts changes of the form $a_i-b_h$. Thus $C_i=d_{i,\rm Co}-d_{i,\rm Cr}$ would be constant across ions. The [actual contrasts](contrasts.csv) for Mg, Ca, Zn are $(−198,593,−137)$ meV for the references and $(302,−74,229)$ meV for the relaxed model. For nonnegative gain the Ca minus Mg spread is therefore $791+376g$ meV. A worst error of $r$ can change that spread by at most $8r$, by the triangle inequality over the eight entries. Hence

$$
 r\ge(791+376g)/8\quad{\rm meV},\qquad g\ge0 .
$$

On Co and Cr alone this is sharp. Shift each $C_i$ to the midpoint between the smallest and largest by adding one quarter of the needed change with alternating signs to its four barriers. The fitted contrasts are then identical, which suffices for the additive change representation. Zn lies between the extremes. The spread of reference contrasts has opposite sign to that of the relaxed predictions when evaluated as Ca minus Mg. Consequently **any positive global gain worsens the achievable maximum error relative to the optimum at zero gain**. This statement covers the full selected panel because the zero-gain lower bound is attained there too. Negative gains and nonlinear or three-factor models are outside the claim.

The [sensitivity table](sensitivity.csv) also gives the tight floor $\max(0,r-u)$ under independent changes up to $u$ in each reference label at the given gain. The triangle inequality gives necessity. Moving each reference toward the optimal fit by up to $u$ gives attainability. For $g=1$ and $u=50$ meV this leaves 95.875 meV. Converting that energy into a rate factor gives about 41.75 at 298.15 K only if the same prefactor is used on both sides. Precision reflects arithmetic on stored values.

## Does the incomplete nickel series change the conclusion?

For each pair with both fillings, an error of at most $r$ per label requires $|a_i-b_h-d_{ih}|\le 2r$. This is sufficient since the free ion–host term centers the two errors. A single known filling can always be matched by that term. Use a directed graph with an edge from host to ion of weight $d_{ih}+2r$ and a reverse edge of weight $-d_{ih}+2r$. Each edge bounds the potential at its destination minus that at its source. A negative cycle precludes a fit. Otherwise shortest distances from a common source give feasible potentials by the triangle inequality.

Using exact rational arithmetic, no negative cycle occurs at the bound for $g=0,0.5,1$ across the 17 records. An independent linear program fits the original labels and confirms the radii. For the missing rich Ca–Ni case, the shortest distance from Ni to Ca bounds $a_{\rm Ca}-b_{\rm Ni}$ from above and the negative reverse distance bounds it from below. Both extremes are attainable by taking distances from the corresponding node. Add the lean residual and allow another $\pm2r$ to obtain the [compatible completion interval](completion.csv) for $E-gM$.

At zero gain, a new rich Ca–Ni reference would have to lie between −83 and 567 meV to preserve the current optimum. The physical nonnegative portion is **0 to 567 meV**. This is a model consistency threshold, not a prediction that this phase exists. A comparable value above 567 meV would tighten the error floor. At gain one, the analogous upper threshold is 142 meV for the **difference** between reference and relaxed barriers.

## What would change the interpretation?

First independently recompute the eight Co/Cr paths with matched supercell convergence, spin and charge order, structural relaxation and a second electronic structure approximation. Check metastability, competing phases and actual low-energy site occupancy before testing transport. A reversal of the predicted cobalt ordering or loss of the spinel phase would rule out using this pair as proposed. If the phases persist, test variable-temperature hopping at matched loadings with independent probes of occupancy and local dynamics. Include intermediate fillings to test for ordering barriers. Check the missing rich Ca–Ni structure for stability first. Do not assign its barrier from the interval above.

The candidate contribution is a matched, falsifiable calibration limit and a missing-entry test. Concentration-dependent mobility, spinel screening, factorial contrasts and difference constraints are established topics. The finding is scoped to this numerical panel. The Zn and Ni checks share source calculations and provide no independent experimental replication.

## Sources and reproduction

- Reshma Devi, Avaneesh Balasubramanian, Keith T. Butler and Gopalakrishnan Sai Gautam, [A literature-derived dataset of migration barriers for quantifying ionic transport in battery materials](https://doi.org/10.1038/s41597-025-06196-x), 2025. [Pinned data](https://github.com/sai-mat-group/migration-barrier-dataset/tree/9e85526f75bd836f1ca1bc6ee12e923ed25c4785) · [Zenodo](https://doi.org/10.5281/zenodo.17240095) · [Preprint](https://arxiv.org/abs/2508.06459). Data and adaptations here under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We filtered, joined, converted eV to meV, calculated contrasts and bounds, and tabulated sensitivity. No endorsement implied.
- The eight reference records cite Canepa et al., [Odyssey of Multivalent Cathode Materials](https://doi.org/10.1021/acs.chemrev.6b00614), 2017. The actual numerical inputs come from the compiled files. See also [Liu et al. on spinels](https://scispace.com/papers/spinel-compounds-as-multivalent-battery-cathodes-a-29wo30wtbl) and [Chen et al. on Mg in chromium spinel](https://scispace.com/papers/first-principles-study-of-the-voltage-profile-and-mobility-wlucjt27wz).
- Devi, Butler and Sai Gautam, [Leveraging transfer learning for accurate estimation of ionic migration barriers in solids](https://scispace.com/papers/leveraging-transfer-learning-for-accurate-estimation-of-7s3dk8o1dz0w), [preprint section 6.4.3](https://arxiv.org/abs/2508.06436). The paper already reports limitations of MACE-RELAX. The present result tests additive corrections.

From this directory, Python 3.11+ verifies tables. The tests use NumPy and SciPy. The optional source check needs openpyxl. The script checks both source SHA-256 hashes before extraction and compares the result with the stored inputs.

~~~sh
python3 -B spinel.py
python3 -B test_spinel.py -v

export ION_DATA_DIR=$(mktemp -d)
base=https://raw.githubusercontent.com/sai-mat-group/migration-barrier-dataset
revision=9e85526f75bd836f1ca1bc6ee12e923ed25c4785
for f in EM-COMPLETE-DATASET.json TABULATION-GIT-HUB.xlsx; do
    curl -fsSL "$base/$revision/$f" -o "$ION_DATA_DIR/$f" || exit 1
done
python3 -B spinel.py --source "$ION_DATA_DIR"
python3 -B test_spinel.py -v
~~~

Use the --write option on [spinel.py](spinel.py) to regenerate calculated CSVs. [Tests](test_spinel.py) include an independent linear program for all 17 labels and the missing-entry limits.
