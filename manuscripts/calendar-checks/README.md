# Available energy and capacity retention after storage in commercial sodium-ion cells

**Secondary analysis · working draft · 2026-12-27**

[A05 protocol](../../projects/ageing/CALENDAR_PLAN.md) · [A06 protocol](../../projects/ageing/ARRIVAL_PLAN.md) · [Data and reproduction](../../projects/ageing/REPRODUCE.md) · [Review status](../../research/README.md)

## Abstract

How much energy is ready to use when a stored cell returns to service? A full capacity check after recharging answers a different question. We paired initial and final records of 35 sodium-ion cells across eight nominal storage conditions. Cells with nine intermediate records retained 1.21 percentage points less charge on average than cells with no intermediate records, weighting conditions equally. Restricting comparison to the same change of test equipment left five conditions and a 0.38-point gap. Before recharging, two cells returned less than 1% of their final full-discharge energy. Both had unusually short logged rests. Removing them reversed the sign of the mean between-group difference in available energy. The archive supports reporting the two endpoints separately. It cannot establish whether periodic checks accelerate ageing or why two cells arrived nearly empty.

## Background

Bahrke et al. [1,2] studied layered-oxide and hard-carbon sodium-ion cells and highlighted cell variability, low coulombic efficiency and possible sodium plating during checks. Their §2.4.3 describes three regularly checked cells per condition, with checks approximately every 60 days. Their degradation-mode analysis selected cells by check-up efficiency. We found additional files labeled NoCU in the release. We treat these as an observational comparison. The paper does not establish randomized assignment to the two histories.

There is reason to examine the measurement process itself. In lithium-ion studies, additional characterization increased measured capacity in one calendar-ageing experiment [3], while the effect varied by test component in a cycling experiment [4]. Results for these chemistries and protocols cannot determine the direction of change in the present data.

## Methods

We matched serials across the archive's initial and final calendar folders. For 22 cells labeled CU10, the manifest lists a text record in each of folders 1 through 9. Thirteen labeled NoCU have none. This classifies published records. It cannot establish that no intervention occurred. Elapsed time between test starts was 625.04–634.78 days, including time spent in tests. Storage labels are 25 or 45 °C. The five or three nominal state-of-charge targets agree with the source paper and the final test-plan labels. In all 37 canonical initial records, the final logged charge step divided by the second constant-current discharge magnitude reproduced the target within 0.002 percentage points. The targets do not describe average charge during storage.

**Capacity retention.** The source protocol uses a 0.5C reference discharge to 1.5 V with a voltage hold after charging to 3.8 V. We summed returned mAh on steps 17 and 18 for the second repetition, consistent with the paper's choice of repetition. For cell i, retention is 100 × final mAh / initial mAh. We compared mean retention for CU10 minus NoCU within each condition, then averaged the eight differences equally. We required both repetitions at each visit, positive elapsed time, average main current within 2% of nominal and integrated charge within 0.5% of the recorded value. All 35 pairs passed.

**Available energy.** We used signed Wh from the first discharge on return, steps 11 and 12, divided by that visit's second full discharge Wh and multiplied by 100. A separate energy retention ratio compares the second full discharge Wh at final and initial visits. These ratios have different denominators. Neither gives a self-discharge rate. For each selected step we independently summed −I Δt and −V I Δt using recorded right endpoints. Maximum discrepancies relative to the visit's full reference were 0.141% or less for charge and 0.231% or less for energy. This checks arithmetic using shared sensors.

A05 followed inspection of first-discharge differences. A06 followed inspection of three opening traces, including cell 043. The equipment and four-hour subsets are exploratory checks prompted by metadata. The ranges below describe sensitivity to the observed data. Small and unequal groups, repeated instrumentation and incomplete histories preclude a population or causal interpretation.

## Results

![Paired charge retention and pre-recharge energy for all 35 serials grouped by storage condition and check history](calendar.svg)

**Figure 1.** Each row is one cell. Left, returned charge on the second full cycle relative to its baseline. Right, returned energy before the first recharge relative to a full discharge at that final visit. Rings flag the two brief recorded rests. [Figure code](figure.py) · [Individual capacity records](../../projects/ageing/results/calendar_pairs.csv) · [Individual energy records](../../projects/ageing/results/arrival_cells.csv)

| Storage | Target | CU10 / NoCU cells | CU10 retained | NoCU retained | Difference in points | Difference in available energy fraction, points |
|---|---:|---:|---:|---:|---:|---:|
| 25 °C | 10% | 3 / 2 | 98.69% | 99.61% | −0.93 | +0.43 |
| 25 °C | 30% | 3 / 2 | 98.45% | 99.13% | −0.68 | +5.75 |
| 25 °C | 50% | 3 / 2 | 94.41% | 95.92% | −1.51 | −0.76 |
| 25 °C | 70% | 3 / 2 | 91.60% | 97.72% | −6.12 | +19.00 |
| 25 °C | 90% | 3 / 2 | 93.35% | 96.26% | −2.91 | −11.46 |
| 45 °C | 10% | 3 / 1 | 98.79% | 99.01% | −0.22 | +1.30 |
| 45 °C | 50% | 2 / 1 | 97.09% | 94.21% | +2.88 | +2.48 |
| 45 °C | 90% | 2 / 1 | 96.02% | 96.24% | −0.22 | +3.71 |

### Sensitivity of the capacity comparison

Seven of eight retention differences were negative. Removing one condition at a time gave means from −1.80 to −0.51 points. The first repetition gave −1.69 points. Changing repetition shifted the result by 0.48 points, below the one-point criterion, with no sign reversal. Within the final visit the second discharge returned on average 1.95 mAh more than the first in CU10 and 3.49 mAh less in NoCU. All differences in group mean elapsed times were within 5.33 days, passing the 30-day filter. Substitution of four alternate initial exports left the result unchanged.

Every matched cell began on test-channel prefix 1164. At follow-up, all CU10 cells and five NoCU cells used 921. Eight NoCU cells still used 1164. At 25 °C and 30%, 50% or 70% nominal charge, history and final tester were completely confounded. Restricting to the shared 1164 → 921 transition removed those three conditions, leaving one NoCU cell per retained condition. The resulting −0.38 points ranged from −1.19 to +0.58 when dropping one condition. The restriction changes which cells and conditions contribute. It cannot correct the full comparison for equipment bias. The manufacturing-date header also changed for cells that changed tester, sometimes to a date after the initial test. Lot identity remains uncertain.

### Sensitivity of the energy comparison

Cells 017 and 043 supplied 0.00309 Wh and approximately zero Wh before recharge. Their second full discharges supplied 3.446 and 3.311 Wh, respectively, or 100.39% and 98.58% of baseline Wh. Cell 043's signed arrival total was −0.000023 Wh. The two opening steps disagree in sign with right-endpoint integration at this tiny scale. We retain the signed records and treat the direction as unresolved. At the wider 5% threshold, cell 070 also qualified, returning 4.28% at a nominal 10% target.

The two cells below 1% had recorded pauses of about 104 seconds on tester 1164. The other 33 logged four hours. Both short records began a day later than the other NoCU files on that tester. A prior discharge, test restart or missing history could change the interpretation. The archive alone cannot identify the cause.

| Comparison | Conditions | Available fraction difference | Final full energy retention difference |
|---|---:|---:|---:|
| All cells | 8 | +2.56 points | −1.46 points |
| Shared tester transition | 5 | −0.79 points | −0.41 points |
| Four-hour rest only | 8 | −2.24 points | −1.22 points |

For nominal targets of 50–90%, the corresponding available-fraction differences were +2.59, −1.90 and −3.11 points. In the 25 °C, 70% group the estimate shifted from +19.00 to −9.51 points when removing cell 043. The shift illustrates how one questionable start can dominate a five-cell comparison.

## Decision and next experiment

Record available Wh before any recharge and capacity after standardized conditioning as separate outcomes. Retain instrument event logs, wiring history and continuous measurements of storage voltage. Before changing the check-up schedule, randomize matched cells across check histories and channels, balance elapsed time and temperature, and include a group with charge restoration alone. This would help separate repeated cycling from differences in time spent at high charge. The archive does not justify a storage recommendation, an assignment of plating to individual cells or an estimate of product lifetime.

## Sources and status

1. J. Bahrke et al. (2026), [Calendar and cycle ageing of commercial sodium-ion cells with layered oxide cathodes](https://doi.org/10.1039/D6EB00020G), §§2.4, 3.2 and 3.4, Fig. 10.
2. J. Bahrke et al. (2026), [TUM ageing data](https://doi.org/10.14459/2026mp1840745), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Pairing, calculations, chart and limitations are our analysis. No author endorsement is implied.
3. A. Krupp et al. (2021), [calendar ageing and periodic characterization of lithium-ion cells](https://doi.org/10.1016/j.est.2021.103506).
4. J. P. Christophersen et al. (2006), [reference performance testing and lithium-ion degradation](https://doi.org/10.1149/1.2201473), [related laboratory report](https://doi.org/10.2172/911229).

This is a computational reanalysis. A second implementation using step endpoints and cumulative-counter checks agreed with the reported aggregate differences to CSV precision. The same measurement files underlie both implementations. Before submission, verify history labels and instrumentation with the source team, check publication overlap, and review authorship, funding, competing interests, data rights and assistance disclosures. No submission has been made.
