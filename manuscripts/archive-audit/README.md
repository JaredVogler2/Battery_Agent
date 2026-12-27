# Repeated measurements and validation of sodium-ion discharge capacity estimates

**Methods note · working draft, 2026-12-27**
Research records A01–A03 · [Code and source attribution](../../projects/ageing/) · [Review status](../../research/README.md)

## Abstract

A model tested on a different file can still encounter measurements from a training cell. We audited the cycle-ageing inventory of a commercial sodium-ion dataset and quantified two forms of overlap under hypothetical file-level sampling. The 1,135 MATLAB paths represented 818 distinct published digests and 33 inferred cell identifiers. Under independent assignment with 80% training probability, an expected 42.83% of test paths have an identical digest in training. After removing duplicate files, a test record still has a 99.996% probability of sharing its cell identifier with training. We supply a deterministic three-fold index to evaluate generalization to unseen cells under represented protocols. In a 130-check-up pilot, a nearest-neighbor estimate from 15 minutes of voltage measurements yielded 42.86 mAh mean absolute error under matched record shuffling versus 50.00 mAh with the fixed serial split. The error difference depended on the estimator and split. A ridge model met internal average-error targets but failed a cold transfer comparison on a second dataset.

## Context and contribution

Bahrke et al. [1,2] released ageing measurements and investigated degradation modes. Prior battery work has established the usefulness of early measurements for estimating cycle life [3]. Grouped validation is an established method [4]. The contribution proposed here is a dataset-specific, checkable account of overlap and an accompanying split. We have not established priority, evaluated a lifetime model or audited the original authors' train/test practices.

## Methods

We pinned the publisher's checksum inventory, selected lowercase .mat entries in cycle_ageing, normalized optional underscores after MJBRe and grouped records by SHA3-512 digest. We required one All_Cells path per distinct digest, agreement on cell and protocol across copies, and no identifier assigned to multiple protocols. We rehashed one example selected for its three paths. For all other records we rely on the publisher's checksums.

Consider a uniformly sampled path conditional on its assignment to test. If a digest has m copies, the probability that at least one other copy is assigned to training is 1 − 0.2^(m−1). Average this probability over paths, weighting each digest by m. After deduplication use the number of distinct records per cell in place of m and weight by records. These probabilities describe independent Bernoulli assignment. A fixed-size random partition has a different sampling law.

## Results

| Collection | Paths | Distinct digests | Inferred cells |
|---|---:|---:|---:|
| All_Cells | 818 | 818 | 33 |
| Good_Cells | 317 | 251 | 9 |
| Combined | 1,135 | 818 | 33 |

There were 567 singletons, 185 doublets and 66 triplets. Each curated digest appeared in the full set. The curated groups have one serial per protocol, precluding estimates of within-protocol variation from those groups alone. A source organized for multiple analysis questions can therefore require deduplication before predictive modeling.

![Estimated overlap for alternative partitions](overlap.svg)

**Figure 1.** Probability of a training match conditional on test assignment. The first two bars address different kinds of matches. The final row uses the released grouped assignment and has zero overlap by inferred identifier.

After lexicographically sorting protocols and identifiers within each protocol, we assigned consecutive cells cyclically across three folds. Each fold contains 11 identifiers and all nine protocols. Record counts are 279, 280 and 259. Use cell-weighted results so longer follow-up does not silently dominate evaluation.

## A matched partial-discharge experiment

The hypothetical 80% training split above characterizes the full inventory. For a separate experiment we used three-fold evaluation on a balanced sample of four check-ups per serial. We chose records by sorted digest, checked the corresponding text exports against the manifest and verified each serial in its file header. Two check-ups missed prespecified duration or integration criteria. The remaining 130 span all 33 serials. The [analysis plan and amendment](../../projects/ageing/BENCHMARK_PLAN.md) record the selection, examples seen before scoring, and a separate evaluation restoring the short discharge.

For each check-up, we predicted total charge returned in its first reference discharge including the constant-voltage hold, using the first 15 whole-minute voltage readings under load. The target is a quantity measurable during the same check-up. We calculated mean absolute error per cell and averaged equally over cells. Within each of 100 record partitions, permuting the three fold assignments within each protocol kept training and evaluation counts fixed by protocol. Models saw no cell identifiers. The [supplement](../../projects/ageing/REPRODUCE.md) details preprocessing and additional cutoffs.

![Split sensitivity of nearest-neighbor and ridge estimates](errors.svg)

**Figure 2.** Fixed serial folds, alternative serial folds matched on check-up count and protocol, and record permutations. The latter two rows per estimator show partition sensitivity. They are not confidence intervals.

In the record permutations, an average of 96.6% of test records shared a serial with training. Mean nearest-neighbor error was 14.3% lower than under fixed serial folds. The difference retained its sign in each leave-one-cell-out summary of paired errors. The ridge difference was 3.0% (53.17 versus 54.81 mAh). A deliberately contaminated control exposed 35 eligible test twins to the nearest-neighbor model within their evaluation folds. Its error fell to 34.17 mAh over all 130 records. The additional training rows could also influence test records without a twin.

In exploratory sensitivity analyses, using the mean of 100 alternative serial partitions as the comparator gave 11.0% lower nearest-neighbor error after record shuffling when protocol and check-up counts were matched. Matching protocol cell counts alone yielded 9.0%. Thus the fixed comparison met the 10% decision threshold, but its magnitude was sensitive to assignment. For the ridge estimator, the 95th percentile individual absolute error reached 185.48 mAh despite a 54.81 mAh cell-weighted average.

## Transfer and practical limits

We tested the ridge fit on 24 reference discharges of four other serials from Rehm et al. [5,6]. The same cells recur at 10, 20 and 25 °C. Absolute errors averaged 57.18, 34.40 and 29.27 mAh, respectively. Errors were negative for all 24 predictions when defined as estimate minus measurement. At 10 °C the training median had only 21.09 mAh error. The model failed the [specified requirement](../../projects/ageing/TRANSFER_PLAN.md) to beat that comparator at every setting. The second archive covers a narrow capacity range and was used previously for a different analysis. This stress test cannot establish performance on degraded cells outside the original study.

The estimators and split choices affect apparent accuracy. We cannot identify the cause of the measured differences from these comparisons alone. Channel assignment, batches and serial identity may be confounded. Each observed channel string in the primary sample mapped to only one serial. Repeated checks in a small number of cells limit inference. The pilot estimates present capacity and provides no evidence of remaining useful life. A future-cycle forecast would also require a validated chronological time axis and censoring policy.

Before submission, compare earlier dataset-specific splits, check all prior-art claims against full texts and replicate on an independently maintained corpus with a wider capacity distribution. A trial of shortened check-ups must assess failure to detect weak cells, state restoration and actual throughput. The [full analysis](../../projects/ageing/BENCHMARK.md) records negative results. No external review or human authorship determination has occurred. Contributions, funding, conflicts, permissions and AI assistance require review before submission.

## References

1. Bahrke et al. [TUM ageing data](https://doi.org/10.14459/2026mp1840745) (2026).
2. Bahrke et al. [Calendar and cycle ageing of commercial sodium-ion cells with layered oxide cathodes](https://doi.org/10.1039/D6EB00020G), EES Batteries (2026).
3. Severson et al. [Data-driven prediction of battery cycle life before capacity degradation](https://doi.org/10.1038/s41560-019-0356-8), Nature Energy (2019).
4. [Scikit-learn grouped cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data).
5. Rehm et al. [TUM electrical performance measurements](https://doi.org/10.14459/2024mp1762675).
6. Rehm et al. [Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries](https://doi.org/10.1016/j.jpowsour.2025.236290), Journal of Power Sources (2025).
