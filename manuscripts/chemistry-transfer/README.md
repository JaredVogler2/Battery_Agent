# Can a two-rate energy estimate transfer to a second sodium-ion cell and to LFP?

**Working paper · A24–A27 · 27 December 2026**

[Plan at fa6f631](https://github.com/JaredVogler2/Battery_Agent/blob/fa6f631ae86179df63c0833ee1dffd77f31839e5/projects/ageing/CHEMISTRY_TRANSFER_PLAN.md) · [Original comparison](../rate-change/) · [Transfer script](../../projects/ageing/scripts/chemistry.py) · [Tests](../../projects/ageing/scripts/test_chemistry.py)

The [earlier two-rate estimate](../rate-change/) failed on both new models. For lithium iron phosphate (LFP), identical voltage readings at different stages of discharge make large errors unavoidable in a fixed voltage lookup. In 22 of 24 files any such lookup misses at least one reading by more than 0.25 Wh. Accounting for previously delivered energy greatly reduced errors in some of the same tests. It also exposed failures at low temperature.

## 1. What changed

The [A20 comparison](../rate-change/) passed on four CY high-power sodium-ion cells. We fixed the A24 and A25 criteria before downloading 48 additional open-circuit test exports from the same [Rehm et al. archive](https://doi.org/10.14459/2024mp1762675). We examined two other commercial 18650 models, the **HAKADI** 1.5 Ah high-energy sodium-ion cell and the **HAIDI** 1.8 Ah lithium iron phosphate cell. The [source README](https://dataserv.ub.tum.de/public.php/dav/files/m1762675/Corresponding%20Data%20for%20Rehm%20(2025)/README.txt) identifies these as SIB-HE and LIB-HE. Its statement about four cells per model needs clarification. The two models each have four records per chamber and 24 distinct serial labels across chambers, including changes in naming format. We use model plus recorded serial within temperature. We cannot infer independent lots, the number of physical cells across temperatures or isolated temperature effects.

[Steger et al.](https://doi.org/10.3390/en15217902) studied current-dependent discharge energy with open-circuit voltage and internal resistance. [Zhang et al.](https://doi.org/10.3390/en16135239) included temperature, hysteresis and terminal-voltage prediction for LFP under frequency regulation. [Yehia et al.](https://doi.org/10.1109/VPPC63154.2024.10755409) report sodium-ion hysteresis varying with relaxation and temperature. Our question is narrower. How well does a fixed scaling of an earlier discharge curve work on a defined future sequence of pulses and rests? We have not benchmarked the full published models.

## 2. Measurement and fixed decision

Use [A18–A19](../intermittent-energy/)'s endpoint and step groups. After each approximately one-hour pause preceding a nominal 1C discharge pulse, predict net energy from that pulse through the final taper. Include the first and last predictions. Compare against two earlier measurements on that same cell at the same chamber temperature. Interpolate remaining energy against voltage on the C/20 discharge and separately on the rested 0.1C pulses. Average exact ties and clamp beyond endpoints. The CY-specific calendar lookup is inapplicable to these models. The 1C outcomes overlap within each file.

Let $S(v)$ be the earlier C/20 curve and $r$ the ratio of full C/2 energy, including the voltage hold, to full C/20 energy. Test $rS(v)$ and $[1+(1-0.05)(r-1)/(0.5-0.05)]S(v)$. Neither uses any outcomes from the 1C sequence. Use the same criteria at 20, 30 and 35 °C separately. Require all four records, mean absolute error (MAE) below 0.10 Wh, ≥20% lower MAE than **both** earlier curves and no overestimate above 0.25 Wh. A method must pass all three primary temperatures for a given model. Average errors within each serial and then equally across serials. Individual errors determine extremes. The same absolute limits are more stringent relative to full energy for larger cells.

We compared file sizes against the server listings, fixed SHA-256 digests, checked metadata and verified the A18 and A20 pause, sign, sequence and meter requirements. We used a 1% tolerance around nominal current for the C/2 and C/20 steps and the median main currents in each pulse sequence. The numerical tolerance supplements the planned current check. [Manifest](../../projects/ageing/chemistry.tsv) · [Tests and start times](../../projects/ageing/results/chemistry_tests.csv) · [Conditioning references](../../projects/ageing/results/chemistry_reference.csv) · [Pulses and interpolation brackets](../../projects/ageing/results/chemistry_inputs.csv)

One HAIDI file, MRe013 at 45 °C, contains a repeated header in the middle of a row. Its first 29,753,344 bytes match the prefix of the following 44,420,685 bytes exactly. We retained the original digest, verified equality before using the complete suffix, and marked that temperature descriptive only. The parser rejects conflicting prefixes. No primary test used a repaired file.

## 3. A24 and A25 · The comparison fails on both models

Each primary row includes 84 predictions on four serials. Entries under methods are MAE in Wh. The last two numeric columns refer to extrapolation. Relative MAE divides each serial's MAE by its full C/20 energy before averaging.

| Model | °C | C/20 | 0.1C pulses | Ratio | Extrapolation | Relative MAE | Largest overestimate, Wh |
|---|---:|---:|---:|---:|---:|---:|---:|
| HAKADI | 20 | 0.2358 | 0.1881 | 0.2113 | 0.1840 | 4.02% | 0.461 |
| HAKADI | 30 | 0.1686 | 0.1350 | 0.1257 | 0.0787 | 1.66% | 0.372 |
| HAKADI | 35 | 0.1390 | 0.1138 | 0.1001 | 0.0586 | 1.22% | 0.320 |
| HAIDI | 20 | 1.0883 | 0.3806 | 0.9419 | 0.8072 | 13.30% | 1.983 |
| HAIDI | 30 | 1.0140 | 0.3268 | 0.9359 | 0.8523 | 13.99% | 2.137 |
| HAIDI | 35 | 0.9855 | 0.3388 | 0.9196 | 0.8475 | 13.91% | 2.163 |

For HAKADI, extrapolation beat both earlier curves on all four serials at 30 and 35 °C. At each temperature four overestimates exceeded 0.25 Wh. At 20 °C all 84 predictions were high. For HAIDI, the earlier 0.1C pulses gave lower MAE than extrapolation on every primary serial. Neither fixed scaling passed at any temperature on either model, including the secondary 10, 25 and 45 °C comparisons. Removing the first and last forecasts of every series never produced a pass. [Individual predictions](../../projects/ageing/results/chemistry_predictions.csv) · [Cell scores](../../projects/ageing/results/chemistry_cells.csv) · [All temperatures, bias and endpoint checks](../../projects/ageing/results/chemistry_summary.csv)

An independent calculation from cumulative energy differences on HAKADI 009 and HAIDI MRe037 at 35 °C reproduced their respective extrapolation MAEs of 0.04940 and 0.84169 Wh to five decimal places. These counters share instrumentation with the step totals.

The unscaled C/20 curve overestimated every one of 499 HAKADI and 504 HAIDI forecasts. The 0.1C pulse curve overestimated 499 and 470 respectively. The largest suffix integration discrepancy was 0.03104% of series totals. Three HAKADI 1C series finished above 1.7 V instead of near 1.5 V, including 024 at 30 °C. Each of these final groups delivered less than 0.0006 Wh. All were retained. HAIDI terminal voltages were within 0.001 V of 2 V. The common method and instrument permit checks of transfer between records but cannot establish field accuracy.

## 4. A26 · What can any fixed voltage lookup recover?

This analysis was motivated by the observed plateau and is exploratory. Compare observations **within the same 1C series**, allowing even a distinct lookup for every file. A constant calibration factor per cell is permitted. No pulse index, elapsed time or current history is available to the lookup.

![Equal rested voltage on pulses 3 and 8 with 1.49 Wh difference in remaining energy](plateau.svg)

**Figure 1.** HAIDI 024, 20 °C. Pulses 3 and 8 were preceded by identical readings of 3.32621427273823 V at recorded temperatures of 20.59305 and 20.60826 °C. The remaining energies were 5.35904 and 3.86762 Wh. The digit count reflects the export, with no claim about physical resolution. [Plot source](figure.py)

For recorded energy $w_i$, let $B_i$ be the possible observed inputs for decision $i$. It is a single voltage for the exact test. In a sensitivity test it is an interval centered on that voltage or a voltage–temperature rectangle. Hold the actual delivered energies fixed. The best achievable worst absolute error, even allowing an arbitrary function fitted after seeing all outcomes, is

$$
e_*=\frac12\max_{i,j:\ B_i\cap B_j\ne\varnothing}|w_i-w_j|.
$$

Every common input must have one output, so the triangle inequality forces this bound. Choosing the midpoint of the largest and smallest possible energies at each input attains it. This is an in-sample limit with no generalization assumption. If the estimate must be nondecreasing in voltage, take the maximum positive difference $w_i-w_j$ for which the low voltage endpoint of $i$ is no greater than the high endpoint of $j$ and their temperature intervals overlap. Again divide by two. For each temperature, the running maximum of $w_i-e_*$ over applicable intervals whose left endpoint has been reached satisfies every upper constraint by this pairwise inequality. Before the first interval a constant below the other estimates suffices.

| HAIDI inputs | Sequences with bound above 0.25 Wh | Median bound, Wh | Largest bound, Wh |
|---|---:|---:|---:|
| Recorded voltage alone | 22 / 24 | 0.30337 | 0.74571 |
| Recorded voltage, monotone | 22 / 24 | 0.45317 | 0.75058 |
| Voltage ±0.1 mV | 24 / 24 | 0.45529 | 0.75359 |
| Voltage ±1 mV | 24 / 24 | 0.75321 | 0.76579 |
| Recorded voltage and exact recorded temperature | 2 / 24 | 0 | 0.29993 |
| Recorded voltage and temperature ±0.1 °C | 22 / 24 | 0.30337 | 0.74571 |

All 24 HAIDI sequences had exact voltage ties between unequal energies. The 22 above 0.25 Wh include **all 12 primary files**. Dropping both endpoints retained the same 22. Excluding the file with a repeated prefix leaves 22 of 23. None of the HAKADI sequences forced a positive bound even at ±5 mV. Four HAIDI files even have a pair with identical recorded voltage and temperature. A zero bound only means the recorded inputs could be memorized. Adding exact temperature can turn individual records into unique identifiers. No accuracy with unfamiliar data follows. The 0.25 Wh comparison here concerns **absolute** error, unlike the one-sided overestimate criterion of A24 and A25. [Proof implementation](../../projects/ageing/scripts/plateau.py) · [Worst pairs](../../projects/ageing/results/plateau_bounds.csv) · [2,304 cases summarized](../../projects/ageing/results/plateau_summary.csv)

## 5. A27 · Does a known starting point help?

After observing the outcomes we tested a standard energy balance on all three models. Suppose the initial high state is identifiable and metering is continuous. Estimate total 1C discharge energy $H$ using an earlier full test. Before pulse $j$ subtract only the energy of **completed** pulses.

$$
\widehat W_j=H-\sum_{k<j} E_k .
$$

Take $H$ from the earlier C/20, C/2 including its hold, or 0.1C pulse sequence. For the two-rate estimate use $H=W_{C/20}+(19/9)(W_{C/2}-W_{C/20})$. No clipping was applied. We retain negative predictions. The alternative A20 estimate scales the remaining C/20 curve at the current voltage, without using delivered Wh.

| Cell model | °C | A20 voltage | C/20 total | C/2 total | 0.1C total | Two-rate total |
|---|---:|---:|---:|---:|---:|---:|
| HAIDI | 10 | 0.6999 | 0.4504 | **0.0512** | 0.4119 | 0.6087 |
| HAIDI | 20 | 0.8072 | 0.3065 | **0.0889** | 0.2739 | 0.1529 |
| HAIDI | 25 | 0.8219 | 0.2636 | 0.1127 | 0.2341 | **0.0550** |
| HAIDI | 30 | 0.8523 | 0.2359 | 0.1188 | 0.2073 | **0.0114** |
| HAIDI | 35 | 0.8475 | 0.2165 | 0.1171 | 0.1896 | **0.0066** |
| HAIDI | 45 | 0.7766 | 0.1972 | 0.1191 | 0.1702 | **0.0323** |
| HAKADI | 35 | 0.0586 | 0.1864 | 0.1038 | 0.1565 | **0.0182** |
| CY | 35 | **0.0275** | 0.1164 | 0.0414 | 0.1084 | 0.0420 |

Entries are MAE in Wh. The two-rate total beat the A20 voltage estimate on every HAIDI record. At 10 °C it produced ten negative forecasts and a mean error nearly twelve times that of the C/2 total. For CY, voltage scaling beat the two-rate total on average at all six temperatures. For HAKADI the two-rate total lost at 45 °C. No switching policy has been evaluated.

**Why the low errors need care.** Under exact accounting the error is $H-\sum_k E_k$ for every forecast in one sequence. Repeated forecasts supply just one full-energy comparison per file. The 1,499 forecasts comprise 72 sequences with repeated CY serials. Within each sequence the meter, starting point and prescribed future load are shared. If the already delivered energy alone has up to 1% proportional error, add 1% of its magnitude to each absolute error for the adverse case. This raises HAIDI's 35 °C worst two-rate error from 0.01233 to 0.07017 Wh. The calculation leaves prior calibration and recorded outcomes fixed. Unknown initial charge, resets, sensor drift and changed loads remain open problems. [Budget script](../../projects/ageing/scripts/energy_budget.py) · [Predictions](../../projects/ageing/results/energy_budget_predictions.csv) · [All 18 comparisons by model and temperature](../../projects/ageing/results/energy_budget_summary.csv)

## Decision and reproduction

Retain the original A20 finding for the specific CY histories. Reject general transfer to the two other models under the frozen criteria. Test the history-based comparison prospectively from known and uncertain starting states with independently metered loads, measured voltage resolution, varied rest durations and changed schedules. Compare with a current-dependent resistance model and a hysteresis-aware model. These results supply no reserve or safety guarantee.

[Reproduction guide](../../projects/ageing/REPRODUCE.md#additional-cell-models) · [Scope and prior work](../../research/prior-work.md)

M. Rehm, M. Fischer, M. Rubio-Gomez, M. Schütte, D. U. Sauer and A. Jossen, [Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries](https://doi.org/10.1016/j.jpowsour.2025.236290), 2025. [TUM measurements](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We identified repeated bytes, extracted measurements and calculated the forecasts, bounds, errors and figure.
