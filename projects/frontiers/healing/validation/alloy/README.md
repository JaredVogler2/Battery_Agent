# What a silicon cell can give back

F17 · 28 December 2026 · [Original design](../) · [Analysis plan](plan.md) · [Sources](sources.md) · [Mathematical checks](balance.md) · [Manufacturing test](sorting.md) · [Voltage test](pairing/)

**An extra 19 mAh/g appeared where the added lithium can supply at most 4.71 under the published feed weights.** This is a puzzle in an existing group of test cells. It can be explained without improved lithium recovery. Measuring first charge, composition and actual loading would distinguish explanations that the published discharge results leave open.

[US 12,308,382 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12308382) reports seven solid cells with a protected layered oxide positive, a sulfide electrolyte and silicon mixed with different amounts of a lithium–silicon alloy. It reports the first discharge on the positive side after the same voltage program. We read the table and drawings, recalculated the material balance, then tested the interpretation against separate experiments. No new cell was built.

![Added lithium cannot cover a discharge increase. At high alloy loading too little room remains under one mass convention.](balance.svg)

## What the published series says

Alloy mass is a percentage of silicon plus alloy on the negative side. Assume capacity in mAh per gram of positive active material. The last two columns are calculated room for new lithium if every Si atom can reach 3.75 Li atoms and all starting Li occupies that room. Use the dry mass convention for those columns.

| Alloy wt% | Measured first return | Room with named alloy | Room retaining all feed |
|---:|---:|---:|---:|
| 0 | 149 | 694.4 | 694.4 |
| 11.8 | 196 | 612.5 | 602.5 |
| 12.5 | 215 | 607.6 | 597.0 |
| 50.0 | 232 | 347.2 | 304.7 |
| 62.5 | 245 | 260.4 | 207.3 |
| 74.0 | 237 | 180.6 | 117.6 |
| 88.2 | 0 | 81.9 | 6.9 |

**Why two columns?** The patent names Li₁₅Si₄, which contains 48.10% Li by mass. Its stated starting weights give 53.99% and an atomic ratio of 4.748 Li per Si. Making only the named phase with all the silicon leaves **92.5 mg of input lithium unassigned per batch**. The disclosure does not locate that lithium. Neither interpretation has been verified by chemical assay. [Transcription](table1.csv) · [Calculation](basics.csv) · [All four weighing conventions and two Si endpoints](stocks.csv)

### At low loading, did silicon recover more lithium?

Possibly. Allow half a printed unit on each quantity. The rise from 11.8 to 12.5% is at least 18 mAh/g. At the largest common negative-to-positive active mass ratio in the solvent scenarios and full retention of the feed, additional lithium supplies at most **4.71 mAh/g**. Even substituting pure Li for the increment would supply only **8.72**. In the dry, named-alloy case the nominal increment supplies **2.52**.

* **Different incoming charge.** At the nominal dry loading the later cell could have accepted another 16.48 mAh/g on first charge. That alone can explain the change with identical unreturned inventory. [Concrete paths and three independent physical challenges](audit/)
* **Different cells.** If none of the other charge balance improves as alloy loading rises, all seven rows require at least ±6.65 mAh/g independent additive allowance or a heavy-to-light active loading ratio of at least 1.238 across cells. These are distinct alternatives at the most permissive shared loading ceiling and full feed retention. Actual variation was not reported. [Proof and witnesses](balance.md)
* **Changing access.** Lithium already present could become easier to use. A [matched elemental test](balance.md#how-to-separate-amount-from-starting-alloy) pairs 12.50% Li₁₅Si₄ with **11.7367% Li₁₇Si₄** in silicon. These ideal binary mixtures contain exactly the same elements in the same quantities. The second also nearly matches the alloy volume fraction in the original 11.8% control. This separates a change in lithium amount from a change in starting material. It cannot by itself identify which microscopic process changed.

### At high loading, where could charge have gone?

At 74%, the retained-feed column leaves 117.61 mAh/g for incoming lithium. A positive starting at 0.7 and ending at most at 1 Li per formula can accommodate **85.77** more than its starting inventory. Together they allow only **203.38** back without another destination for initial charge. The cell returned 237. At least **33.62 mAh/g** has to be reconciled in that model. The same balance can work if lithium goes into an inactive sink on first charge, some is outside the starting Si host, the negative can reach 4.053 Li per Si, or the active mass ratio is at least 0.24953. Assuming the named phase removes the discrepancy.

A separate [positive half-cell measurement](positive/) returned 64.93 mAh/g more than first charge. About 94% of that increment came below 3 V versus Li. Using that measured **difference** would increase the 74% discrepancy to **54.46** in the retained-feed case. The half-cell uses a liquid electrolyte. Its diffraction pattern differs despite the nominal formula match. There is no basis here to declare a new high-capacity phase.

The 88.2% zero may indicate a failed test. A small calculated room for incoming charge cannot predict zero discharge on its own.

## What to test

1. Obtain one elemental assay and mass balance per lot. Test the two matched pairs, the 11.8–12.5% comparison and the 74% challenge with separate positive and negative potentials and full first-charge histories.
2. Check whether a simple **two-recipe rule** can save negative mass across bounded lot variations. [One decision threshold and its accuracy requirements](sorting.md) address the stock calculation. The modeled energy difference is only about 1 Wh/kg. A few millivolts can erase it.
3. Rank cells by the voltage integral on the whole stack. The [next test](pairing/) uses actual electrode profiles and positive-loading limits. A first discharge spending extra initial lithium can look attractive even if the same energy cannot recur.

The analysis is retrospective. The surviving contributions are conditional bounds, a discriminatory experiment and a way to test manufacturing choices. The [patent comparison](../../../../../research/patents/international/silicon.md) documents direct predecessors for the compositions, preload formulas and cell structures. No claim of novelty, safety or legal clearance is made.
