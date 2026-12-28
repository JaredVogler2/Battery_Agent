# Where did the lithium go in two preloaded silicon cells?

F17 · 28 December 2026 · [Original puzzle](../) · [Exploration log](PLAN.md) · [Proof and assay](balance.md) · [Rate reversals](rates.md) · [Source audit and patent claims](evidence.md)

**Two preloaded solid cells delivered almost exactly the same capacity on cycle 10. By cycle 100 one gave more than twice as much.** We reconstructed both directions of current in [Jun et al.](https://doi.org/10.1038/s41467-025-66851-0), Supplementary Fig. 40. From the end of discharge 10 to the end of discharge 100, the PVDF cell accumulated **72.64 mAh/g more input minus output** than the cell with conducting binder PPMA11. That is about as much charge as a dense 3.88 µm Li layer at their target positive loading. The authors describe a nominal 4 µm preload.

Both a permanently consumed and a retained lithium explanation fit these terminal records. **Even an exact residual measurement on cycle 100 alone can leave the entire 72.64 unresolved for this interval.** We constructed explicit competing histories and calculated what two sampling times would need to resolve. This is a candidate experiment using existing electrodes. The capacity gain belongs to the cited investigators. Our results are calculations on their measurements.

![Differences between preloaded full cells and two rival allocations of the accumulated imbalance](contrast.svg)

## A strong comparison inside one experiment

The solid cells paired silicon with LiNi₀.₇₀Co₀.₁₅Mn₀.₁₅O₂ (NCM) through Li₆PS₅Cl at 5 MPa and 30 °C. PPMA11 is a conducting polymer binder. The PVDF and PPMA formulations also differ in binder mass fraction and processing. Compare *within* each preload state to hold the nominal voltage window fixed. The primary comparison uses the two preloaded cells, both 2.00–4.25 V. Cycling after formation was at 0.5 C. Numbers below are mAh per gram of NCM. The first two columns of numbers give discharge. W sums charge less discharge on cycles 11–100.

| Si electrode | Cycle 10 | Cycle 100 | W | Discharge decline | Decline minus W |
|---|---:|---:|---:|---:|---:|
| Preloaded PVDF | 132.39 | 50.94 | 81.76 | 81.45 | −0.30 |
| Preloaded PPMA11 | 132.13 | 114.66 | 9.12 | 17.46 | **8.34** |
| Unloaded PVDF | 54.57 | 37.44 | 20.26 | 17.13 | −3.13 |
| Unloaded PPMA11 | 93.84 | 76.09 | 14.93 | 17.76 | 2.83 |

* **One mechanism already fails.** Under the [balance assumptions](balance.md), the charged-state inventory of the preloaded PPMA11 cell must fall by at least **8.34**. Assigning the entire 17.46 decline to extra lithium left after discharge at unchanged charged inventory would require negative loss. Even with ±0.05 percentage points on every efficiency the bound is **2.84** to displayed precision. It vanishes at ±0.10 points. Declining charged inventory can reflect limited access, resistance or changing electrode endpoints.
* **An early screen gives the opposite ranking.** Within each binder calculate the difference in cumulative input less output, preloaded minus unloaded. At cycle 10 the differences are −64.45 for PVDF and −35.58 for PPMA11. By cycle 100 they are −2.96 and −41.38. After formation the ranking switches on cycle **33** in these records. The corresponding single-cycle discharge gains switch on cycle **46**. The unpreloaded cells reached 4.29 V, 40 mV higher. These comparisons describe whole protocols. The apparent interaction of preload with binder cannot be attributed to chemistry alone.
* **First efficiency can improve while total unreturned inventory increases.** In both formulations the preload cuts first electrical input less output by about 21. A nominal dose of 74.95 then leaves **53–54 more** in stock plus sinks after discharge, assuming equal loading and complete initial accounting. Even in the authors' separate PPMA half-cell controls the return rises by 36.22 mAh/g Si yet falls by 0.131 mAh/cm². [Mass and voltage checks](evidence.md)

[All four arms](arms.csv) · [Differences and sign changes](binder.csv) · [Uncertainty sweep](assay.csv)

## What could distinguish the two explanations?

Measure residual reduced lithium independently after discharges 10 and 100 in **both** preloaded arms. At ±0.05 percentage points per efficiency and ±2% mass scaling per arm, the extra unreturned charge lies in **61.51–83.69**. If the observed difference in residual growth is zero, ±6 mAh/g per reading plus up to 5 additional error on the whole contrast would still force a majority into the permanent sink. Larger observed residual growth can reverse that conclusion. These are required accuracies under a model. The cited studies do not establish them. [Falsification criteria and assay controls](balance.md#assay-decision)

For the original [Matsuyama comparison](../audit/), measure first input and actual preload as well as first return. If the input difference is at most 5, the [illustrative error budget](balance.md#the-patent-pair) requires much tighter residual assays than the binder comparison. Neither this binder comparison nor the [six-cell first-charge control](evidence.md#the-first-cycle) supplies the missing patent measurements.

A second test shows **electrical evidence of release from a previous cycle**. After high-rate cycling, [Li et al.](https://doi.org/10.1038/s41467-025-67985-x) report seven solid-cell traces whose first lower-rate discharge exceeds its charge by **18.10–34.51** under the supported capacity convention. A simple forecast works closely there and fails on several independent return steps in [Zhang et al.](https://doi.org/10.1038/s41467-025-56366-z). [Transfer test, ambiguity and negative controls](rates.md)

**Decision.** Prioritize the matched preloaded comparison for independent inventory measurements. One trace per condition, sparse pressure controls and no matching quantitative post-cycle assays limit the conclusion. The conditional bounds and conflicts between methods merit replication. No direct demonstration of reduced chemical loss, new material performance or patentability follows.

## Reproduce

Run here with Python 3.10+ and the standard library. The optional workbook replay needs `openpyxl`. The three source files total about 13.3 MB. Remove `--download` for a local cache using the names in [sources.csv](sources.csv). With `--write`, replay replaces [statistics.json](statistics.json). Otherwise it verifies every aggregate against the pinned inputs. Tests also check regeneration of the CSVs, diagram and an independent enumeration.

~~~sh
python3 -B test_retention.py
python3 -B study.py
python3 -B figure.py
python3 -B replay.py /tmp/f17-retention --download
~~~
