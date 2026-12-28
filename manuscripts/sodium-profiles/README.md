# Can four energy readings capture the benefit of sodium compensation?

**M09–10 · 28 December 2026 · Exploratory test against 200 discharge profiles from a second study**

[Analysis](../../projects/materials/scripts/sodium_profiles.py) · [Offline tests](../../projects/materials/tests/test_sodium_profiles.py) · [Sparse energy study M07–08](../sodium-throughput/)

## What changed

M08 bounded cumulative discharge energy from cycling capacities and four energy readings. Its simplest assumption was that the mean voltage of every intervening discharge stays between the means at the two neighboring readings. A second study lets us check all 93 omitted cycles per arm.

**The pointwise assumption fails in the exported data.** The two largest departures in the authors' average-voltage series are 0.34 and 0.20 mV, small enough to leave both cumulative totals inside the predicted ranges. Across the aligned 97 discharges, reconstruction from the full voltage profiles gives **56.40% more energy per combined active mass** in the presodiated arm. Including the original sodium oxalate mass alongside those active materials reduces the comparison to **45.78%**. These are cumulative outputs on stated material bases, without charging energy, packaging or a lifetime extrapolation.

## Evidence and independence

Nan Qin, Yifan Li and colleagues, [*Integrating dry-processing and pre-sodiation enables high-energy sodium ion batteries*](https://doi.org/10.1038/s41467-025-66492-3), *Nature Communications* 16, 11474 (2025). We inspected the [article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12748663/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM1_ESM.pdf) and [Source Data workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx). Figure 7 and the methods on PDF pp. 9–11 describe sodium vanadium phosphate (NVP) positive electrodes and hard carbon (HC) negative electrodes in dry-processed full cells, with and without sodium oxalate. The study reports 0.2 C cycling after 0.1 C precycling and defines 1 C as 100 mA/g. The methods describe three tests and a single cell shown in the graphs. Each trajectory therefore represents one reported history. Supplementary Table 14 gives negative-to-positive capacity ratios of 1.17 and 1.14 and positive electrode thicknesses of 410 and 425 µm, respectively. These differences limit attribution of the energy difference to the additive alone.

Qin et al. supplied both voltage profiles and cycling summaries. We test their numerical alignment, separate energy over the shared discharge window, and challenge M08's assumption by withholding energy observations. The observations come from a different team and additive than Wu et al. in M08. The two data series within Qin's workbook share provenance. The check is retrospective, with no independent test set for optimizing the observation times.

## M09 · Match the cycles before comparing energy

The Source Data sheets use different cycle indices. Sheet `Figure 7e` provides discharge capacity in B and E against the cycle numbers in A and D. In `Figure 7f`, 100 pairs of capacity and voltage columns per arm start at A and GT. A blank row in each pair separates charge from a new capacity origin at discharge. We retain all discharge points, including repeated capacity coordinates. In `Figure 7g` we take mean voltages from B and D and energies from G and I only where corresponding labels in A, C, F and H exist. The extra unlabeled values are excluded.

We integrated each discharge as a piecewise-linear voltage curve using the reported capacity coordinates. Equal successive capacities contribute zero work. The 200 branches have 2,586,756 points, with increments of 0 or 0.01 mAh/g. Mean voltage is work divided by the endpoint capacity. We read the capacity basis as NVP using the Figure 7 caption, active-material convention and Supplementary Table 14 conversions. One mWh/g equals one Wh/kg.

For each arm, compare every nonnegative integer shift retaining at least 90 profiles. Match profile endpoints to 7e by the smallest maximum absolute capacity difference. Independently match integrated means to 7g by the same criterion in volts. Write $f$ for the 7f index.

| Arm | 7e index | Capacity matches | Next-best maximum gap, mAh/g | 7g index | Matched means | Maximum gap, mV | Next-best maximum gap, mV |
|---|---:|---:|---:|---:|---:|---:|---:|
| Control | $f+5$ | 100/100 | 1.54 | $f+3$ | 98 | 0.322 | 6.085 |
| Oxalate | $f+3$ | 100/100 | 0.63 | $f$ | 100 | 0.209 | 1.928 |

[Alignment audit](../../projects/materials/results/profiles_alignment.csv). Every matched endpoint capacity agrees at the exported precision. The offsets identify numerical correspondences without proving file chronology or individual cell identity. Using the 7e cycle number minus three as working index $k$, we select $k=4,\ldots,100$ to reproduce M08's 97-cycle spacing. This is 7e cycles 7–103, control 7f profiles 2–98 and treated profiles 4–100. The shift by three is an indexing convention based on the common early capacity transition and the first treated 7f trace. No exact precycle count is needed for the comparison.

### How much came from extra capacity?

For each $k$ the control delivered less charge per gram of NVP. Split the treated voltage integral at that control endpoint. Over the 97 cycles the total work increases from 16,288.74 to 25,291.34 Wh/kg NVP. The treated work up to the control endpoints is 18,111.92 Wh/kg. Consequently 1,823.18 Wh/kg of the gain lies on common capacity intervals and **7,179.42 Wh/kg (79.75%)** lies beyond them. This partitions observed work by delivered charge. It cannot assign that charge to particular sodium atoms or distinguish sodium inventory from changes in polarization and accessible capacity.

[Work integration](../../projects/materials/results/profiles_work.csv). Using left or right samples throughout in place of trapezoids changes each cumulative work by less than 0.47 Wh/kg NVP. This is a quadrature check only.

### Which electrode mass?

Supplementary Table 14, printed p. 51, gives the following **cycle-test** masses. The separate rate-test columns and Table 15 pouch simulation are excluded.

| Arm | NVP, mg | HC, mg | Oxalate, mg | Overall positive, mg | Overall negative, mg |
|---|---:|---:|---:|---:|---:|
| Control | 59.49 | 31.94 | 0 | 72.72 | 33.62 |
| Oxalate | 61.43 | 32.30 | 6.83 | 75.09 | 34.00 |

Multiply work per kg NVP by NVP mass divided by each chosen total. For overall electrodes we take both tabulated totals directly, counting the additive once. Both positive electrodes imply about 81.8% NVP, even though only one includes oxalate. We avoid inferring the control's other constituents from the treated recipe. The charged and discharged cells need not retain the original additive mass.

| Reference mass | Control cumulative Wh/kg | Oxalate cumulative Wh/kg | Gain | Predicted range using four checkpoints |
|---|---:|---:|---:|---:|
| NVP | 16,288.74 | 25,291.34 | 55.27% | 54.37–56.48% |
| NVP + HC | 10,598.46 | 16,575.77 | 56.40% | 55.49–57.61% |
| NVP + HC + initial oxalate | 10,598.46 | 15,449.95 | 45.78% | 44.93–46.91% |
| Both overall electrodes | 9,112.44 | 14,241.88 | 56.29% | 55.39–57.51% |

[All denominators and sensitivities](../../projects/materials/results/profiles_gains.csv). As a cross-check, the ratio of 7g energy to 7e capacity times 7g mean voltage, $E/(Q\bar V)$, lies within 0.0000012 of 0.65 for controls and 0.66 for treated cells. Table 14 instead gives 0.650662 and 0.655393 for NVP divided by combined active mass. With the apparent rounded factors removed, 7g and integrated energies agree within 0.019 Wh/kg NVP per matched discharge. Summing the original 7g energies gives a 57.66% gain. The `reported` method keeps those energies directly for the active basis and removes the inferred factors before converting to other denominators. We cannot determine why the factors differ.

## M10 · What the missing cycles reveal

Keep every discharge capacity $Q_k$ and only the energies at $k=4,20,50,100$. Compute $V_k=E_k/Q_k$ on the NVP basis. For missing $k$ between observed $a,b$, predict the interval

$$
Q_k\min(V_a,V_b) \le E_k \le Q_k\max(V_a,V_b).
$$

Sum these endpoints and the four measured energies per arm. Compare opposite cumulative endpoints to bound relative gain. The [withheld-cycle audit](../../projects/materials/results/profiles_anchors.csv) records individual violations, even if they cancel or have little weight in the total. The [gain table](../../projects/materials/results/profiles_gains.csv) gives the common fractional excursion needed to erase the worst-case cumulative advantage using the formula in [M08](../sodium-throughput/).

- **Integrated profiles** violate the bracket at control $k=5,19$ and treated $k=21$. Left and right quadrature give the same three failures. The largest relative excursion is 0.00766% with trapezoidal integration and 0.00767% with right endpoints.
- **Reported mean voltages** violate it at control $k=19$ and treated $k=21$. The control falls 0.34 mV below its next checkpoint. The treated cell rises 0.20 mV above its preceding checkpoint. Using 7g energies and 7e capacities also flags these two indices.
- **Cumulative work** falls inside the predicted ranges for both arms in all five calculations. Individual coverage and cumulative accuracy are different tests.

### Could finite display precision explain the failures?

We tested two separate hypothetical rounding models. Neither describes instrument accuracy. For 7g mean voltages, allow ±0.005 mV independently at every point. Each arm still has one unavoidable miss. For the profiles, allow ±0.005 mAh/g in capacity and ±0.00005 V in voltage. Hold the initial capacity at zero and require nondecreasing capacity within every discharge. Both arms then admit simultaneous choices with **no misses**.

For the latter calculation, mean voltage is a capacity-weighted average of successive voltage midpoints. Its minimum or maximum over voltage boxes takes all voltages to the same lower or upper side. For fixed voltages the numerator and denominator are linear in the capacity coordinates, with positive denominator. A ratio on any segment lies between its endpoint ratios, so an extreme is attained at a vertex. Adjacent distinct capacity levels have touching or disjoint boxes. Within a block of identical capacities a vertex has a lower prefix and upper suffix. We evaluate the cuts of each block, including the cases of all lower and all upper. Interior blocks affect only the numerator. We handle the last block separately because it changes the denominator as well. Connectedness gives the full interval between extrema.

Let each resulting interval be $[L_k,U_k]$. All anchor boxes are separated in decreasing order. A missing point between chosen anchor values $v_a>v_b$ fits exactly when $v_a\ge L_k$ and $v_b\le U_k$. Intersect these constraints at **each shared anchor**. The [rounding results](../../projects/materials/results/profiles_rounding.csv) report the narrowest remaining width or negative shortfall. In both arms $k=20$ is limiting. Voltage-only shortfalls are 0.33 and 0.19 mV. Profile boxes leave 0.322 and 0.395 mV of minimum width.

**Sensitivity to cycle indexing.** We repeated the test at the original 7e labels 4, 20, 50 and 100 over 7e cycles 4–100, applying the inferred 7g offsets of −2 and −3. This [summary-only comparison](../../projects/materials/results/profiles_index.csv) includes two early control cycles lacking corresponding 7f traces. The control average voltages miss the bracket at cycles 17, 19, 21 and 49 and the treated averages at 5 and 99. All six misses survive the average-voltage rounding allowance. Both cumulative 7g totals remain inside their ranges. Their ratio gives a 58.25% gain compared with 57.66% using the primary window on the same published basis. Timing affects the individual failures more than the aggregate conclusion here.

**Decision.** Retain the sparse calculation as a sensitivity analysis. Exact pointwise bracketing is too strong for the reported values. The small deviations seen here do not establish a universal allowance for Wu's cells or any other chemistry. Obtain independent cells with synchronized unrounded discharge records, explicit mass ledgers and replicate identifiers before estimating transfer error. Test the same four indices on those histories. A change of rate, temperature or protocol inside an interval requires separate evaluation.

## Reproduction and reuse

The source article is credited to Qin et al. under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). The repository includes our analysis and aggregate calculations only. No source workbook, figures, individual traces or adapted source files are distributed. Consult the publisher's terms for reuse.

Python 3.10+ and the standard library suffice. The first command works offline. The workbook is 135,929,374 bytes. The script pins its SHA-256 to `c508eb4ecb3bfb0666223d036f25d073aceab8c18e5321cd4c232ee063a6324d` and compares all six CSVs byte for byte. Add `--write` to regenerate them.

~~~sh
python3 -B projects/materials/tests/test_sodium_profiles.py
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx -o /tmp/qin.xlsx
python3 -B projects/materials/scripts/sodium_profiles.py --source /tmp/qin.xlsx
~~~
