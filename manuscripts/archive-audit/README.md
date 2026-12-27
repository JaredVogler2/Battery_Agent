# How file organization can compromise evaluation of sodium-ion lifetime models

**Methods note · working draft, 2026-12-27**
Research record A01 · [Code and source attribution](../../projects/ageing/) · [Review status](../../research/README.md)

## Abstract

A model tested on a different file can still encounter measurements from a training cell. We audited the cycle-ageing inventory of a commercial sodium-ion dataset and quantified two forms of overlap under hypothetical file-level sampling. The 1,135 MATLAB paths represented 818 distinct published digests and 33 inferred cell identifiers. Under independent assignment with 80% training probability, an expected 42.83% of test paths have an identical digest in training. After removing duplicate files, a test record still has a 99.996% probability of sharing its cell identifier with training. We supply a deterministic three-fold index to evaluate generalization to unseen cells under represented protocols.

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

## Limits and next validation

Overlap creates an opportunity for memorization. Its influence on error depends on the estimator and features. No error inflation has been measured. Serial labels may conceal reuse or aliases. Shared batches, channels and repeated protocols remain possible sources of dependence. The suggested split targets unseen cells from represented conditions. Predicting the future of an already observed cell calls for a chronological evaluation instead.

Before submission, verify identifier semantics, compare existing dataset-specific splits, run a predeclared baseline with and without grouping, and replicate the audit on an independently maintained corpus. Determine whether a standalone note or supplementary data resource is justified. The work has received no external review. Human authorship, contributions, funding, conflicts, permissions and AI-use disclosures remain to be completed before submission.

## References

1. Bahrke et al. [TUM ageing data](https://doi.org/10.14459/2026mp1840745) (2026).
2. Bahrke et al. [Calendar and cycle ageing of commercial sodium-ion cells with layered oxide cathodes](https://doi.org/10.1039/D6EB00020G), EES Batteries (2026).
3. Severson et al. [Data-driven prediction of battery cycle life before capacity degradation](https://doi.org/10.1038/s41560-019-0356-8), Nature Energy (2019).
4. [Scikit-learn grouped cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data).
