# Where does the additional sodium charge appear over 200 cycles?

**M05 · 28 December 2026 · Exploratory reanalysis of open full-cell measurements**

[Code](../../projects/materials/scripts/sodium_comparison.py) · [Tests](../../projects/materials/tests/test_sodium_comparison.py) · [Earlier mass-balance study](../sodium-loading/) · [Pouch-cell study](core.md)

## Finding

Wu and colleagues report improved discharge capacity after adding sodium ferrate to an oxide cathode paired with hard carbon. Their first full-cell profiles show **28.90 mAh/g more discharge for 64.63 mAh/g more charge**. Both increments fit within a nominal allowance of 89.32 mAh/g for the added sodium.

A different question arises over successive cycles. If all net external charge through each charge endpoint measures sodium withdrawn from a fixed stock, and the treatment does not increase access to the original stock, can that same allowance account for the entire trajectory? In the authors' cycling series the reconstructed difference first exceeds the allowance at cycle 83 and reaches **110.46 mAh/g at cycle 200**. Opposing shifts of just over 0.05009 percentage points in the reported coulombic efficiencies can erase the excess. The result identifies a measurement requirement for this explanation. It does not establish a material deficit or a violation of charge conservation.

## Source and prior work

Di Wu, Yan Wu and colleagues, [*Discovering high-efficiency cathode presodiation additives for Na-ion batteries via high-throughput screening*](https://doi.org/10.1126/sciadv.aed4045), *Science Advances* 12, eaed4045 (15 May 2026). We inspected the [full paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13178537/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13178537.1/sciadv.aed4045_sm.pdf) and [numerical Data S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13178537.1/sciadv.aed4045_data_s1.zip). The authors report the additive chemistry, first-cycle compensation, energy comparisons and cycling results. Their Supplementary Texts 4–5 discuss energy normalization and first-charge loading constraints. Here we test a cumulative charge balance and its sensitivity to efficiency errors using their exported series.

We use the O3 sodium nickel iron manganese oxide (NFM) arm with and without sodium ferrate ($\mathrm{Na_4FeO_4}$, NFO). The 15-part addition and active-material normalization matter.

- The experimental recipe in Supplementary Text 4, PDF p. 55, gives 85 parts cathode active material, 10 carbon, 5 binder and 15 added NFO in this comparison. The additive mass per gram of NFM is $15/85$. Treating the label as 15% of the final mixture would give a different dose.
- Figure 4D specifies active-material capacity, and the methods distinguish the reversible active materials from the additive. We interpret the capacities in 4A, 4D and 4F per gram of NFM, excluding the sacrificial additive. We lack individual weighed masses. The methods on p. 10 describe a reversible negative-to-positive capacity ratio of approximately 1.45 and a different first-charge ratio. The 4E energy columns use both electrodes and vary additive accounting.
- Supplementary Table S9 (p. 61) gives 506 mAh/g theoretical and 451 mAh/g measured at 4.5 V for NFO. The paper reports 426 mAh/g below 4 V (p. 9). These are separate additive measurements. We give the inventory hypothesis the more generous four-Na limit, independent of measured conversion.

For nominal $M=4(22.98977)+55.845+4(15.999)$ g/mol, at most one electron per added Na gives

$$
P=\frac{15}{85}\frac{4\times96485.33212}{3.6 M}
  =89.32335\ \mathrm{mAh/g\ NFM}.
$$

This bounds charge credited to the added Na alone. Electrolyte oxidation and other side reactions need not respect that bound on external current.

## Keep the measured series separate

[Reconstructed first-cycle profiles](../../projects/materials/results/comparison_profiles.csv) use sheet `Fig4`. Split each trace at its unique capacity reset, preserving the two original branches. The table uses the last capacity on each branch in mAh/g.

| Panel and columns | Cell | Initial charge | Initial discharge |
|---|---|---:|---:|
| 4A, A–B | Na-metal control | 158.2086 | 148.2083 |
| 4A, C–D | Na-metal with NFO | 238.9612 | 151.8904 |
| 4D, Q–R | Hard-carbon control | 162.2308 | 109.4327 |
| 4D, S–T | Hard carbon with NFO | 226.8596 | 138.3358 |

The 4A charge gain is 80.75 mAh/g. The control charge ends at 4.00 V and the NFO charge at 4.05 V. Page 6 gives 148 and 239 mAh/g as the initial charges. The first of those numbers instead matches the workbook's control **discharge** to the nearest integer. Using the prose alone gives a 91 mAh/g increment and changes the budget test.

In 4D the 0.1 C full-cell charges both end at 4.0001 V and the discharges end near 1.20 V. The control charge begins at a recorded −0.2557 V. We retain its reported capacity origin without assigning a physical cause. Integrating the two piecewise-linear discharge curves yields 319.35 and 384.03 mWh per reported gram. Of the 64.67 mWh/g difference, 12.35 occurs over the common 109.4327 mAh/g and 52.32 (80.9%) beyond that point. Mean discharge voltage falls from 2.918 to 2.776 V. These are profile integrals on the assumed NFM basis, distinct from the two-electrode energy values of 163.02 and 186.73 Wh/kg in 4E when counting the additive.

The abstract gives initial discharges of 109.4 and 141.3 mAh/g. The introduction gives 111.2 and 141.3. The 4F cycling columns start at 107.8518 and 141.4522. The 4E capacities agree with 4F at cycles 1, 4, 20, 50 and 100 within 0.005 mAh/g. The caption distinguishes formation from later 0.33 C cycling and describes 2–4 V operation for 4F. We do not splice the 4D profiles into 4F or infer cell identity, repeat counts or uncertainties from the differences.

## An endpoint budget without counting each discharge as new sodium

In `Fig4`, columns AB–AD and AE–AG contain cycle, capacity and coulombic efficiency for the two histories. We read capacity as discharge $D_n$ and efficiency $e_n$ in percent as same-cycle discharge divided by charge times 100. Then $C_n=100D_n/e_n$. The source provides no corresponding absolute charge logs in these columns. At the end of charge $n$ the net external charge since the starting state is

$$
Z_n=C_n+\sum_{i<n}(C_i-D_i)
   =D_n+\sum_{i\le n}(C_i-D_i).
$$

We retain efficiencies above 100% (three control and two NFO entries). They can reduce cumulative net charge. Interpreting every positive increment as irreversible sodium loss would require additional evidence.

The conditional test assumes a common initial native stock per gram of host, one net withdrawn sodium per net electron through the external circuit, and no larger withdrawal from the native stock in the treated cell at a matched charge endpoint. Then $Z_{1,n}-Z_{0,n}\le P$ because the additional stock contains at most $P$. This comparison places no constraint on gross throughput of sodium repeatedly cycled. Varying cutoffs, newly accessible native inventory, parasitic current, differences in initial states or inconsistent integration can defeat the interpretation.

| Cycle | Additional discharge | Additional cumulative charge minus discharge | Difference at end of charge |
|---:|---:|---:|---:|
| 1 | 33.60 | 34.29 | 67.89 |
| 20 | 35.54 | 39.29 | 74.83 |
| 50 | 40.35 | 42.28 | 82.63 |
| 100 | 43.79 | 48.68 | 92.47 |
| 200 | 37.70 | 72.76 | 110.46 |

All columns are in mAh/g NFM, rounded independently. The [200-cycle record](../../projects/materials/results/comparison_cycles.csv) exceeds the four-Na allowance in every cycle from 83 onward. Even the alternate interpretation of 15% by final mixture mass would supply only 105.09 mAh/g at full conversion. The test depends on the source's active-mass basis and matching by cycle number.

## What calibration would change this decision?

At fixed reported discharge, every term of $Z_n$ decreases with its efficiency. For an independent error bound $b$ percentage points per reported efficiency, the smallest possible difference at **every** endpoint is achieved by adding $b$ to all NFO efficiencies and subtracting $b$ from all controls. This one correction works simultaneously across cycles. It proves both the worst case and attainability within that error box. We impose no clipping at 100%.

[Threshold search and sensitivity](../../projects/materials/results/comparison_sensitivity.csv) give the following.

| Bound per reading, percentage points | First exceedance | Largest excess, mAh/g |
|---:|---:|---:|
| 0 | 83 | 21.140 |
| 0.005 | 88 | 19.028 |
| 0.025 | 121 | 10.579 |
| 0.050 | 198 | 0.040 |
| 0.060 | None | −4.166 |

At 0.050094 percentage points cycle 199 still exceeds the limit. At 0.050095 every endpoint passes. This bracket is numerical for the exported data. The analysis does not measure meter uncertainty or establish that independent efficiency shifts can occur while all discharge measurements remain fixed.

**Capacity calibration.** After the favorable efficiency shift, also permit each arm's capacities to vary by a constant factor $1\pm r$ across all cycles while retaining the same sodium dose per gram of host. All calculated endpoints are positive, so scaling down the treated arm and up the control is most favorable at every cycle. The least relative allowance is

$$
r_* = \max_n \frac{\max(0,Z_{1,n}-Z_{0,n}-P)}{Z_{1,n}+Z_{0,n}}.
$$

With unchanged efficiencies this is 4.205% per arm, set by cycle 200. With 0.025 percentage points of efficiency allowance it falls to 2.113%. A common multiplicative calibration across both arms would give a different test. These conditional sensitivities concern readout errors. A change in physical dose calls for recalculating $P$.

**Decision.** The initial discharge gain is compatible with the nominal additive dose. The reported 200-cycle series fails the stronger stock-only interpretation on its face, but small systematic differences in efficiency can reverse that test. Obtain paired unrounded absolute charge and discharge logs, the averaging method, host and additive weights and independent sodium or side-current measurements before attributing the excess to a physical mechanism.

## Replay and attribution

Run from the repository root with Python 3 and the standard library. The tests run offline. The second check uses the original 3.52 MB ZIP. Append `--write` to regenerate the three derived tables.

~~~sh
python3 projects/materials/tests/test_sodium_comparison.py
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC13178537.1/sciadv.aed4045_data_s1.zip -o /tmp/wu-data-s1.zip
python3 projects/materials/scripts/sodium_comparison.py --source /tmp/wu-data-s1.zip
~~~

Data S1, Wu et al. (2026), [PMC13178537.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13178537/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We recomputed charge, integrated profiles, transformed the series to cumulative balances and varied the efficiencies. No original workbook or figures are bundled. Inspected 28 December 2026.

| Source | SHA-256 |
|---|---|
| Data S1 ZIP | `9e27a643ed50ed4d7b19076c53eef91251c21e61fe2149a8e927ab417f348af4` |
| aed4045_data_s1.xlsx | `ae91ee1829ce442b90b6ed4c02cb1fb922864249b2412f443a0be8cd26d2ffaf` |
| [Main PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC13178537.1/PMC13178537.1.pdf) | `f2431b6048377e8b7df55ea6ebca0f406cd279d0909f9b3e37ef9a18291bd82b` |
| Supplement PDF | `d62602eb47e8f8456f5012c259462a24e266306ab16e94f8102b60c5103437b0` |
