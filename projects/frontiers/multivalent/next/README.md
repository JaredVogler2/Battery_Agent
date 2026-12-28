# F08 · Can a magnesium barrier help forecast a calcium barrier?

28 December 2026 · Retrospective computational benchmark

**The apparent benefit of MACE-RELAX depends on a single source.** Given a reference magnesium barrier, add the MACE-RELAX calcium minus magnesium difference to estimate the calcium barrier. Across four equally weighted sources, this reduces mean absolute error from 500 to 409 meV versus copying magnesium. One source contributes one excellent prediction, within 8 meV. Give each pair equal weight, or restrict to similar hop lengths, and the advantage reverses. A constant correction learned from the other studies beats the raw difference in all three summaries.

**Even a perfectly chosen monotone recalibration has a limit.** On the seven similar-length pairs, every nondecreasing function of the predicted difference alone misses a reference difference by at least **544 meV** somewhere. Allow each of the four energy inputs per pair to move favorably by up to 50 meV and the limit remains **444 meV**. Two forms of vanadium pentoxide suffice to prove this. These are calculated single-hop barriers. The key lead for engineering is a paired challenge for screening models, with phase and filling explicitly controlled.

## What was tested

[F03](../README.md) found a filling-dependent reversal in cobalt spinel and an in-sample limit for additive corrections. Host terms in that analysis are undefined for a new host. Here we test the portable part of the model, the difference between tabulated MACE-RELAX barriers, and learn global corrections without the source being scored. The error here belongs to an ion **difference**. It cannot be compared directly to F03's single-barrier error.

The [analysis plan](PLAN.md) preceded transfer scoring. Source data were visible from earlier work. We have no independent registration or record of MACE training exposure. External here means different source keys from F03 in the same compilation. Original calculations may share authors or methods.

1. [Coverage](coverage.csv) starts with all 619 Devi records. Infer the moving species using the largest endpoint displacement, with each fractional difference wrapped independently and transformed by the initial lattice. Require at least 0.5 Å and a runner-up no larger than half that distance. Eleven records have unclear motion and seven have other species. Coordinate wrapping is a heuristic in skewed cells and matching species lists cannot rule out atom permutations.
2. Group the 601 eligible records by source key, crystal class, trimmed space-group label, XC label, other element counts and count of the inferred species in the reconstructed cell. Evaluate all two-ion combinations within Mg/Ca/Zn/Sr and within Li/Na/K/Rb. In 393 groups, 57 pair candidates give 54 unique comparisons after excluding three with multiple entries per species. All 54 have numerical predictions. [Pair data](pairs.csv) include the workbook row, record ID, endpoint distance, source, element counts, predictions and reference barriers. Suffix 1 means the first ion. Distances are stored to six decimal places before filtering.
3. Exclude all 16 pairs tagged `canepa2017odyssey` from analysis. Of 38 remaining comparisons, nine are Mg/Ca from four sources with 18 distinct records. All nine use GGA labels. Nominal analogues can differ in pathway, local coordination, electronic state or actual supercell. The preselected stricter criterion requires the longer estimated hop to be at most 1.10 times the shorter. This also drops **both** higher-loading Mg/Ca pairs, confounding geometric similarity with filling.
4. Set x to predicted second minus first barrier and y to the analogous reference difference. With a fixed first reference, the prediction error for the second is f(x) − y. Use f(x) = 0, x, b, x + b or ax + b with a ≥ 0. Fit each learned model separately by ion pair and subset. Omit the entire test source group. For both fitting and evaluation, each source receives equal weight and each pair within it an equal share. Minimize weighted absolute error, selecting the lower weighted median offset. For the free slope, try zero and all positive pairwise slopes, preferring smaller slopes on ties. Between successive residual-order crossings the minimized loss is linear, so a minimum occurs at one of these candidates. Blank cells indicate no training source.

## What changed outside the original source

[Signed errors](scores.csv) and [summary metrics](performance.csv) give the following mean absolute errors in meV, rounded here to one decimal.

| Test set | Pairs | Copy Mg | Raw difference | Constant | Raw + offset | Affine |
|---|---:|---:|---:|---:|---:|---:|
| Four sources equally weighted | 9 | 500.0 | 409.4 | 344.8 | 464.2 | 324.4 |
| Similar hops, three sources | 7 | 418.1 | 616.2 | 261.4 | 730.8 | 295.3 |
| Equal weight per pair | 9 | 470.6 | 502.3 | 371.3 | 526.7 | 360.7 |
| Exclude Zhang from scoring | 8 | 443.3 | 543.2 | 368.0 | 543.2 | 365.7 |

The last two rows are exploratory [weight and omission checks](influence.csv) with predictions fixed. Raw beats copying in two source groups and loses in two. For the Zhang ruthenate pair, x = 678 and y = 670. The model saves 662 meV there and loses 99.89 meV on average over the other three equally weighted sources. Consequently raw wins only if the Zhang pair gets more than 99.89/(662 + 99.89) ≈ 13.1% of the total weight when keeping the other three equal. The equal-pair row additionally changes their relative weights.

Raw favors the right ion in 7/9 pairs and 6/8 with |y| > 100 meV. Both wrong calls are large. For δ-V₂O₅, x = +1255 and y = −373. For Ti₂S₄, x = −738 and y = +395. Affine gets 8/9, which simply choosing Mg every time also achieves. Direction counts are unweighted. A zero product is counted as a tie.

Control comparisons also vary. Raw versus copy-first error in meV was 214 vs 422 for Mg/Zn, 448 vs 425 for Ca/Zn, 209 vs 126 for Li/Na, 75 vs 260 for Li/K and 38 vs 215 for Na/K. Li/K has a single source. No eligible Sr or Rb pairs survived. Some comparisons share records across ion pairs. Small, selected samples and method differences preclude population accuracy claims.

## Sharp limit on repair by a monotone function

For each pair let all four underlying numbers vary independently by ±u meV. Then x and y each vary by ±2u. The smallest achievable maximum absolute error r, optimizing the perturbations **and** a single nondecreasing f, is

```
r = max( {0} ∪ { (yᵢ − yⱼ)/2 − 2u  for all i,j with xᵢ + 2u ≤ xⱼ − 2u } ).
```

The surviving order forces the two predictions to stay ordered, proving necessity. For sufficiency, require f(xᵢ + 2u) ≥ yᵢ − 2u − r and f(xᵢ − 2u) ≤ yᵢ + 2u + r. At sorted endpoints use the largest lower constraint reached so far, starting from the smallest of all lower constraints. The formula ensures every upper constraint holds, including at tied endpoints. Interpolate linearly between endpoints. The continuous function reaches an acceptable value in each interval, and each pair can choose its own adjusted inputs. This uses distinct records within a panel. There is no restriction on slope or host physics. The algebra permits signed perturbations even near zero barrier. Independent linear programs clipping individual barriers to nonnegative values reproduce the nine-pair results at the tested radii.

| Pair in order of predicted difference | x (meV) | y (meV) | Hop length ratio |
|---|---:|---:|---:|
| Mn₂S₄ | 294 | 436 | 1.015 |
| Dilute α-V₂O₅ | 560 | 715 | 1.003 |
| Higher-loading α-V₂O₅ | 1006 | 771 | 1.295 |
| Dilute δ-V₂O₅ | 1255 | −373 | 1.000 |

The higher-loading α and dilute δ pair force (771 + 373)/2 = 572 meV on all nine. Dilute α and δ force (715 + 373)/2 = 544 on the stricter subset. Their x gap of 695 meV preserves order through u = 173.75 meV. At u = 100 both panels still have a 344 meV floor. The Mn₂S₄ and δ reversal keeps the floor positive until u = 809/4 = 202.25 meV, where both panels first permit zero error. Excluding the entire Gautam source leaves a 205.5 meV floor at u = 0 from Mn₂S₄ versus Cr₂S₄. The [grid and source omissions](limits.csv) are exploratory. Radii describe best-case sensitivity, with no assigned probability. Models using phase, loading, individual barriers or unrestricted nonmonotone functions fall outside this bound.

## Decisive next check

Reconstruct dilute α and δ hops for both ions, independently verify the sites, charge compensation and phase, and run matched converged DFT nudged elastic band calculations and the frozen MACE protocol for all four. Report directional barriers, endpoint energies, magnetic settings, convergence and unstable relaxations. Reversed x order or elimination of the opposite y order removes this two-phase witness. A mismatch in hop identity would undermine the physical interpretation immediately. Test Ti₂S₄ as a separate wrong-direction case. For a prospective screen freeze the constant and affine fits before obtaining new labels, sample additional phase pairs at fixed filling, and require improvement over a constant on both pair- and source-weighted error and on wrong-direction calls. A successful prospective test would warrant further validation of transport networks, defect concentrations and kinetics. The current result supports a potential benchmark paper. Material novelty, patentability and experimental performance remain open.

## Data and reproduction

- Reshma Devi, Avaneesh Balasubramanian, Keith T. Butler and Gopalakrishnan Sai Gautam, [A literature-derived dataset of migration barriers for quantifying ionic transport in battery materials](https://doi.org/10.1038/s41597-025-06196-x), 2025. [Pinned source](https://github.com/sai-mat-group/migration-barrier-dataset/tree/9e85526f75bd836f1ca1bc6ee12e923ed25c4785) · [Zenodo](https://doi.org/10.5281/zenodo.17240095). Data and adaptations here under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We inferred motion, joined tables, selected pairs, converted eV to meV and computed contrasts and bounds. No endorsement implied.
- All numbers come from the compilation. Its source keys refer to [Gautam et al. on V₂O₅](https://doi.org/10.1039/C5CC04947D), [Liu et al. on sulfide spinels](https://scispace.com/papers/evaluation-of-sulfur-spinel-compounds-for-multivalent-2whoneyblp), Smeu et al. on Chevrel phases (J. Power Sources 306, 431–436, 2016), and [Zhang et al. on layered materials](https://scispace.com/papers/computational-screening-of-layered-materials-for-multivalent-46f11szxmg). Phase-dependent mobility and [limitations of MACE-RELAX](https://arxiv.org/abs/2508.06436) are prior work. The comparison here concerns transfer of paired differences and a quantitative limit on their recalibration.

From this directory run Python 3.11+ with NumPy and SciPy for tests. The optional source check needs openpyxl and both pinned files from the [F03 download instructions](../README.md#sources-and-reproduction). The extractor reuses F03's SHA-256 pins and checks the joined targets.

```sh
python3 -B transfer.py
python3 -B test_next.py -v
# Optional, after populating ION_DATA_DIR
python3 -B transfer.py --source "$ION_DATA_DIR"
```

Add `--write` to the last command to regenerate all six CSVs. [Tests](test_next.py) cover holdouts, uniqueness, saved scores and linear programs for the affine and monotone optima.
