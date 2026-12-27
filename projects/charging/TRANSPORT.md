# Does a lower diffusion peak predict longer cycle life?

**C03–C04 · 27 December 2026** · [Analysis plan](TRANSPORT_PLAN.md) · [Mathematical working paper](../../manuscripts/charge-transport/) · [Reproduction](REPRODUCE.md#transport-and-resistive-loss)

**Decision.** Reject peak surface rise as a standalone schedule ranking rule. In each of the two partitions with several cells per schedule it lost to a simple squared-current comparison. Keep the physical tradeoff as a model check. The measured order comparison is inconclusive.

## C03 · Observed life versus simulated stress

We used the four paired sets of current histories and life labels in the [Attia archive](https://github.com/petermattia/battery-parameter-spaces/tree/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/domhan_comparison). See [sources](SOURCES.md) for prior work on commercial LFP/graphite cells. Earlier project work had already used lifetimes in this archive. The [plan commit](https://github.com/JaredVogler2/Battery_Agent/commit/20a16cbccea8bbc180e479afa1509390b3326d82) preceded computation of the diffusion scores. This is a retrospective comparison.

Each current row has 80 rates in C. We interpret one column as one percentage point of nominal charge, giving duration $0.01/r_i$ hours at rate $r_i$. Time is the sum of those durations and the reference rate is $0.8/T$ for $T$ in hours. Adjacent equal rates form steps. The step from time $a$ to $b$ contributes

$$
\frac{r_i}{(0.8/T)\sqrt T}\left[\sqrt{\max(0,t-a)}-\sqrt{\max(0,t-b)}\right]
$$

to the normalized semi-infinite diffusion response at time $t$. The primary score $M$ is its largest step-end value. The benchmark $H$ is the time average of the squared rate divided by the squared reference rate. The [working paper](../../manuscripts/charge-transport/) gives the assumptions and a subsequent proof for step ends.

We paired rows within each file and grouped identical current rows before scoring. The 45 validation labels matched all five observations in each of nine groups of the separate final results file, using the first three rates to identify the group. This check does not establish trace identities in the other files. We retain the tabulated fourth rate here. Near ten minutes means 9.9–10.1 minutes inclusive. Each pair of distinct schedules in the same partition receives one point if the lower score has higher mean life, zero if reversed and half for equal life or a score difference within $10^{-9}$. Two pairs sharing a schedule are dependent.

| Partition | All records / profiles | Near ten minutes | Pairs | Peak $M$ | Resistive $H$ | Difference in points of accuracy | Difference after one profile removed |
|---|---:|---:|---:|---:|---:|---:|---:|
| train | 41 / 40 | 26 / 25 | 300 | 62.3% | 55.5% | +6.8 | +1.1 to +11.4 |
| test1 | 42 / 38 | 25 / 22 | 231 | 55.6% | 53.0% | +2.6 | −4.8 to +10.5 |
| test2 | 43 / 8 | 43 / 8 | 28 | 64.3% | 82.1% | −17.9 | −28.6 to +4.8 |
| validation | 45 / 9 | 45 / 9 | 36 | 38.9% | 95.8% | −56.9 | −66.1 to −48.2 |

Each of test2 and validation had to reach 65% accuracy, beat $H$ by five percentage points and retain a positive lead after every single omission. **Both failed all three criteria.** Replacing mean life by median life gives $M$ versus $H$ credits of 18 versus 21 out of 28 in test2 and 13.5 versus 31 out of 36 in validation. Peak C-rate earned 26/28 and 32.5/36 on mean life. End-of-charge response earned 15/28 and 10/36. The 80-bin maximum agreed with $M$ to numerical precision.

The other partitions complicate the interpretation. Including every duration raised the advantage of $M$ over $H$ to 17.1 and 16.5 percentage points in train and test1. Only one of 25 and two of 22 profiles near ten minutes respectively had repeat measurements. Across all durations 18 profiles occur in both files. The constant 4.8C profile also appears in test2. Validation shares no exact profile with these three files. Charge time, selection, production batch and temperature may confound comparisons. These files do not establish general superiority of any predictor. We report no pooled accuracy or confidence interval treating pairs as independent.

[Profiles](results/transport_profiles.csv) · [All comparisons](results/transport_rankings.csv) · [Omissions](results/transport_deletions.csv) · [Decision criteria](results/transport_gates.csv)

## C04 · Reordering equal amounts of charge

We enumerated the published policy space using [policies.py](https://github.com/petermattia/battery-parameter-spaces/blob/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/policies.py). Here each step delivers 20 percentage points and the analytical fourth rate is $0.2/(1/6-\sum_{i=1}^3 0.2/r_i)$. It agrees with the published rates within 0.000501C. Constant 4.8C is the excluded reference. At exactly ten minutes $H$ is the arithmetic mean of the four rates divided by 4.8. All permutations of a common multiset therefore have identical $H$.

For normalized step endpoints $t_i$, let $p_i=t_i-t_{i-1}$ and $k_i=1/(\sqrt{1-t_{i-1}}+\sqrt{1-t_i})$. Then $\sum p_i k_i=1$ by telescoping. The terminal value is $\sum p_i k_i q_i$ where $q_i$ is rate relative to the reference. Centering both factors and applying Cauchy–Schwarz gives a partition-specific check

$$
|F(1)-1|\le\sqrt{(H-1)\sum_i p_i(k_i-1)^2}.
$$

All 224 grid rows passed. Every row increased $H$. Of these, 220 lowered the terminal response and 220 lowered the peak. Four exceeded the reference peak. **Zero** had a lower terminal value and a higher peak than the reference, although 66 had a peak above their own final value. The lowest terminal ratio was 0.80628 and the lowest peak was 0.85775, on different schedules.

There were 61 repeated multisets comprising 194 schedules and 256 unordered within-family pairs. The terminal response range within a family spanned 0.00129 to 0.07006, with median 0.00999 in reference units. The 224 grid points are model calculations. Only nine have observations in the validation file.

[Policy calculations](results/transport_grid.csv) · [Permutation families](results/transport_families.csv) · [Counts](results/transport_counts.csv)

### What changed in the measured pair?

The [previous comparison](README.md) identified groups 2 and 3 in zero-based source order. Both have $H=1.00833$ with the published rates. Peak and terminal responses coincide in each, giving 0.95580 and 0.95057. Mean lives were 890 and 911.6 cycles. The difference of +21.6 cycles favored the lower modeled response, but **186 of 252** five-versus-five allocations of the ten labels produced an absolute gap at least that large under exchangeability. Removing one cell from each group gave differences from −71 to +103.75 cycles. This [exact comparison](results/transport_order.csv) is descriptive. Random allocation, equal exposure and comparable lots are unverified.

## What to test next

[Follow-up C06](RELAXATION.md) tested the slower voltage response. The first normal reading came 120 s after the interruption, leaving the instantaneous drop unresolved.

Validate the model against a measurement closer to transport than lifetime. Compare immediate voltage changes and slower relaxation after interruptions at common charge states. Separate instrument timing and ohmic drop from gradual changes. Compare a constant resistance baseline against a diffusion response with independently evaluated parameters. Whole-cell voltage alone cannot identify the graphite potential or lithium plating. Any later physical comparison of charge order needs replicated lots, randomized channels, measured temperature and input energy, and independent safety review.
