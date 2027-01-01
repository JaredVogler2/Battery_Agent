# What the cold readings establish

[Summary](README.md) · [Source map](SOURCES.md) · [Pairing checks](pairing.md) · [Equilibrium calculation](equilibrium.md) · [Proposed trial](experiment.md)

## Selection and units

The screen was exploratory. The solvent pair, temperature of emphasis, molality interval, gaps and thresholds were selected after viewing the data. None of the comparisons is a prospective significance test. The source investigators obtained the measurements. Our work starts from their archive.

Group by all five masses, with identical vectors assigned the same recipe number in order of first appearance. For the calculation let `w = g_EC + g_PC + g_EMC` and `n = 1000(g_LiPF6/151.904 + g_LiFSI/187.060)` in mmol. Solvent shares are by mass within `w`. Salt molality is `n/w` and LiFSI percentage is `100 n_LiFSI/n`. All conductivities below are in mS/cm. Repeated observations and distinct batches are different units of evidence.

- The [source extract](data/) contains 10,938 lithium measurements, 1,085 contiguous temperature blocks and 210 mass recipes. Restricting salt to 0.80–1.20 mol/kg retains 497 blocks from 78 recipes. No conductivity observation in this interval was discarded. Using the printed mmol instead retains 495 due to two inconsistent blocks of Y016. [Scope check](results/transfer.csv)
- For 30 wt% EMC use nominal PC shares 0, 7, 35, 63, 70 wt%, EC as the balance, and 0, 10, 50, 90 or 100 mol% LiFSI. Require all four percentages within one percentage point of target. Exactly one recipe qualifies per combination. In the ten focal recipes the [independent audit](independent.py) gives the same assignments with tolerances from 0.25 through five points. The salts in these ten range from 0.872 to 0.909 mol/kg. None of the paired differences exceeds 0.011 mol/kg. These are approximate matches.
- The [recipe table](results/recipes.csv) summarizes all 78 in-range recipes. [Solvent allocation](results/allocation.csv) shows the 25 comparisons at fixed nominal EMC. Each of these is one distinct nominal preparation vector. In the [trace table](results/classification.csv) the low and warm flag columns are coded 0 or 1. Columns headed `k` in [curves.csv](data/curves.csv) give the conductivity at the indicated °C.

## A repeated split at a fixed temperature

Sort a recipe's readings at a given temperature as `v₁ ≤ … ≤ vₙ`. The repeated gap is the largest `vᵢ₊₁/vᵢ` over `2 ≤ i ≤ n−2`. This is equivalent to trimming the extreme observation from each end before evaluating adjacent ratios. Each side of a retained gap had at least two original readings. This is a descriptive measure of separation. It cannot diagnose a phase transition or show that there are two statistical populations.

| Temperature | Smallest gap in original five | Largest gap in other 69 | Independent relative error tolerated in raw readings, conservative |
|---|---:|---:|---:|
| −30 °C | 3.043 | 1.634 | 15.4% |
| −20 °C | 2.026 | 1.429 | 8.7% |
| −10 °C | 1.625 | 1.289 | 5.7% |

The five winners are Y051–Y055. At 0 °C the five take ranks 1, 2, 3, 4 and 6. Including single extremes changes the result. At −20 °C **Y060**, the 7% PC and 10 mol% LiFSI recipe, has the largest untrimmed gap, 3.43. Its trimmed gap ranks 38th. A review should retain a separate warning about that isolated low value. [All ranks](results/gaps.csv) · [Margins](results/margins.csv)

There are only 2–14 blocks per recipe in the full archive. In an equal-size check, enumerate every four-observation subset of each of the 74 eligible recipes. Only the five controls can give a middle ratio of at least two at −20 °C. Their fractions of such subsets range from 15/70 to 9/15. A small study can easily miss the split. Subsets overlap and cannot count as new samples. [Enumeration](results/replicates.csv)

## Does the separation survive changing the question?

Remove the salt filter and use **absolute differences** in mS/cm between sorted neighbors after the same trim. Keep nonpositive readings because subtraction is defined even for them. Require at least four reported values per temperature. Across Y the same five are first through fifth at all three temperatures among **160 eligible recipes**. The −30 °C lead is fragile. [All 319 recipes and ten setpoints, including ineligible rows](results/absolute_gaps.csv)

| Temperature | Smallest of five gaps | Next Y gap | Largest R gap | Rank of weakest original after pooling |
|---|---:|---:|---:|---:|
| −30 °C | 0.74506 | 0.74428 | 0.73341 | 5/239 |
| −20 °C | 0.90916 | 0.83503 | 0.91787 | 6/240 |
| −10 °C | 1.03902 | 0.84518 | 1.32297 | 6/240 |

R065 from the other archive overtakes Y054 twice. R065 uses about 27/3/70 solvents and 1.714 mol/kg LiPF₆. All five −20 °C readings exceed the low threshold. A gap alone cannot diagnose a poor electrolyte. Conversely, retaining **ratios** and dropping the salt filter brings a new outlier. Y207, near 5.12 mol/kg, has a 10.71-fold trimmed gap at −20 °C among readings of only 0.002–0.030 mS/cm. All six −30 °C readings are negative. Ratios near zero can be misleading.

The [15 matched pairs](results/backgrounds.csv) give another check on the engineering question. Replace one tenth of the initial EC mass by PC at fixed EMC using the same salt bands, nominal shares and matching rule. Weight the five salt-specific changes in mean conductivity equally. The rows have different absolute doses and salt loadings, so a causal interaction cannot be inferred.

| Solvent mass shares EC/PC/EMC | Low counts at −20 °C | Mean change, mS/cm |
|---|---:|---:|
| 70/0/30 → 63/7/30 | 21/36 → 1/26 | +0.71224 |
| 50/0/50 → 45/5/50 | 0/27 → 0/27 | +0.00904 |
| 30/0/70 → 27/3/70 | 0/45 → 0/50 | +0.00229 |

The two lower-EC series have no low observations to remove. That limits the case for PC as a general conductivity enhancer. With LiPF₆ alone, Y079 (45/5/50) gave medians of 2.430, 8.043 and 15.661 mS/cm at −20, 20 and 60 °C versus 2.017, 7.655 and 15.834 for Y061 (63/7/30). If the application permits more EMC, keep this close alternative in the test.

## Calibration and correspondence

A multiplicative perturbation by factors in `[1−e, 1+e]` keeps each sorted value between those multiples of its former value even if ranks reorder. Each gap therefore stays between `G/q` and `Gq` where `q = (1+e)/(1−e)`. If the smallest target gap is `A` and the largest other gap is `B`, separation is guaranteed for `q² < A/B`. This is a sufficient deterministic tolerance on these values. It is independent of probability or sample size. Reassignment to a different recipe or a change of salt interval is outside that calculation.

Dividing by the 40 °C reading cancels a constant scale factor across a block. With the stored pairing, −20 °C gives a minimum of about 2.103 for the five versus a maximum of about 1.416 elsewhere. Even if the matching to warm readings is arbitrary within each recipe, let `D = max(k40)/min(k40)`. Its normalized gap lies in `[G/D, GD]` by the same order-statistic bound. The weakest original lower bound is **1.83745** and strongest competitor upper bound **1.51671**. With additional independent relative perturbations of both numerator and denominator, require `q⁴ < 1.83745/1.51671`. **2.39%** per reading still preserves this ranking. This challenges constant scale drift. Temperature-dependent bias, thermal history and sample preparation remain credible alternatives. [Arbitrary pairing bounds](results/normalization.csv)

## Where the mean change comes from

For each salt share, let `p` be the frequency below the −20 °C cutoff, `L` the low mean and `H` the other mean. Use subscripts A and B for original and substituted. Split the observed change relative to A's subgroup means.

```text
mean_B − mean_A = (p_A − p_B)(H_A − L_A) + residual
residual = (1 − p_B)(H_B − H_A) + p_B(L_B − L_A)
```

Set the last product to zero when B has no low observation. [Equal-weight contrasts](results/contrasts.csv) give **+0.71224 = +0.74639 − 0.03415** mS/cm, allowing for rounding. Comparing only higher readings gives −0.02451 mS/cm. The split is an accounting identity with A as reference. It cannot establish why readings changed. Removing the highest B and lowest A value in each pair still leaves positive mean changes of 0.373–0.906 mS/cm. No deletion was used in the primary counts.

**Why a designer might care.** For an illustrative separator with thickness 25 µm and MacMullin number 4, `ΔV = j L N / κ`. At 2.5 mA/cm², conductivity of 1.25 mS/cm gives 20 mV of separator drop. At 0.85 and 2.20 mS/cm the corresponding values are 29.4 and 11.4 mV. This illustration came after observing the gap. It excludes interfaces, electrodes and concentration gradients. A phase change may itself alter pore occupancy. There is no measured cell-power improvement here.

## Strong counterarguments

1. Y051–Y055 occupy CSV records 2702–3061 consecutively. Their 7% counterparts occupy 3062–3221 and 3882–3981. These ranges count the header. File position and treatment are confounded in these pairs. File order does not prove chronological order.
2. Within-recipe sample coefficients of variation at 20 °C are 2.10–7.13% for A and 0.85–1.69% for B, with the same direction in every pair. At 60 °C they are 2.16–4.68% and 0.41–1.67%. This cautions against a purely cold chemical explanation.
3. The 7% mixture gives the largest median at −20 °C in each of the five 30% EMC sets. In the 10% LiFSI set it loses to several alternatives on harmonic mean because of the poor observation. Substitution changes the warm medians by −3.72% to +0.61% at 20 °C and −3.77% to +0.43% at 60 °C. The salts, ratios and applications limit generality.
4. A second archive covers at most 40.47 wt% EC in scope. Its failed warm shortcut is a transfer warning. The primary high-EC substitution still needs an independent repeat. No evidence here establishes cell safety, lifetime, ionic transference number, solvent compatibility or patentability.
