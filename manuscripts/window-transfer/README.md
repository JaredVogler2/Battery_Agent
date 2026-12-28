# Does capacity track usable discharge energy across cell histories?

**Working paper · A39–A43 and A45 · 28 December 2026**

[Sodium plan at eb58a917](https://github.com/JaredVogler2/Battery_Agent/blob/eb58a917/projects/ageing/SODIUM_WINDOW_PLAN.md) · [1C plan at bdba5ca0](https://github.com/JaredVogler2/Battery_Agent/blob/bdba5ca0/projects/ageing/ENDPOINT_PLAN.md) · [Meter analysis](order.md) · [Moving cutoffs on LFP](../cutoff-sensitivity/) · [Reproduction](../../projects/ageing/REPRODUCE.md#discharge-windows-and-threshold-order)

## Abstract

All six Samsung 30T histories in an open fast-charge ageing archive fell below 80% of their initial measured 1C energy before falling below 80% of measured capacity. The gap between confirmed events spans 75–225 recorded cycle labels. Under a test allowing each current and voltage reading to vary by 24 mA and 2 mV, respectively, four cases retain a strict energy lead and two admit ties. None permits capacity to cross first. In 33 sodium-ion histories only ten cells reached both confirmed events under the primary definition. Energy led in three. Adding the low-voltage hold changed that count to five. These observations reject the use of capacity alone as an interchangeable energy endpoint across the archives. They leave open the cause of the divergence.

![Observed events by cycle label and robust sodium voltage reversals](crossings.svg)

*Figure 1.* A uses the first of two consecutive checks below 80% of the corresponding first recorded value. The lines span discrete cycle labels. B counts visits where both repeats meet the voltage test, each against its own baseline. [Figure code](figure.py) · [Samsung events](../../projects/ageing/results/duque_life.csv) · [Meter analysis](../../projects/ageing/results/duque_order.csv) · [Paired sodium counts](../../projects/ageing/results/sodium_window_agreement.csv)

## 1. Question and methods

[Dubarry, Harris and Wittman](https://scispace.com/papers/a-mechanistic-investigation-of-the-relationship-between-b2bwciv02ccw?utm_source=chatgpt&utm_medium=tool) address energy versus capacity retention mechanistically. [Chen et al.](https://doi.org/10.1109/ITEC55900.2023.10186914) study state-of-health estimation during constant current operation. Our [earlier result](../capacity-energy/) found coincident 80% crossings in three A123 cells but opposite signs of voltage change under different averaging conventions. We ask which observations repeat in two other archives with distinct cells, conditioning and diagnostic schedules. This is a retrospective analysis. Prior-work screening is incomplete.

Take positive discharge magnitude $I$, elapsed time in hours, $Q=\sum I_i\Delta t_i$, $W=\sum V_i I_i\Delta t_i$ and mean voltage $U=W/Q$. All refer to the same recorded span. For initial values indexed by zero,

$$
100(W/W_0-Q/Q_0)=100(Q/Q_0)(U/U_0-1).
$$

With 82% charge remaining, a 3% loss of mean voltage gives 79.54% retained energy. That arithmetic does not say why mean voltage changed. Define the event as the first reading below 0.8 followed by another below 0.8. Exactly 0.8 breaks the run. The event becomes known only on the second visit. Files report isolated lows, previous observations, confirmation dates and the last observation for censored histories. Require identical confirmed visits and absolute retention differences at most two percentage points throughout for agreement.

For the voltage test, compare each later full-discharge mean with the first eligible one, then compare means over the shorter delivered Ah of the two, interpolating work linearly in charge. A reversal requires a shorter later discharge with higher full mean and lower matched mean. We also count the opposite voltage signs regardless of length. Use right endpoints. Under independent current multipliers in $[0.99,1.01]$ per file, require the later trace to stay shorter. Check both signs against independent bounded voltage errors at fixed samples using the [A38 prefix minimum](../capacity-energy/). Both signs require margins above twice the per-reading allowance. Use equal weights per serial for frequencies, with raw counts shown separately. A frequent result requires two robust reversals on at least half of serials and a mean frequency of at least 20% at ±1 mV. Repeated visits share baselines and are dependent.

[Window and event code](../../projects/ageing/scripts/voltage_windows.py) · [Tests](../../projects/ageing/scripts/test_windows.py)

## 2. Sodium ion · A39–A41

[Audit](../../projects/ageing/results/sodium_window_audit.csv) · [Extraction](../../projects/ageing/scripts/sodium_extract.py) · [Comparisons](../../projects/ageing/results/sodium_window_comparisons.csv) · [Frequencies](../../projects/ageing/results/sodium_window_frequency.csv) · [Life](../../projects/ageing/results/sodium_window_life.csv)

Bahrke et al. supply 818 cycling check-ups on 33 serials across nine protocols. Pair the two reference discharges at each check. Use the second as primary. Match like repeats and original test-start dates. Each serial stays in its own protocol. Treat the first eligible check as a reference with potentially unknown prior history. Median step-17 discharge currents across 1,636 traces ranged from 0.624990 to 0.625007 A, final voltages from 1.4946 to 1.4986 V. Reconstruct both steps on their own clocks from zero. All 2.0 and 2.5 V thresholds had observed crossings. Include the first sample at or below each threshold.

### Selection and voltage results

We required monotone delivered charge to define a unique work prefix. In 35 step-18 holds across 25 visits the integrated path went backward by a total of 9.58–30.99 mAh per affected trace. This is the sum of backward increments under right-endpoint sampling. Sparse samples near a control transition can distort it. We cannot infer the physical charge returned. All constant-current paths passed monotonicity. Three traces across two of those same visits also failed the 0.5% step discrepancy rule relative to full Ah or Wh counters. Remove both repeats at those 25 visits for a common cohort, leaving 793 checks including 33 baselines. The monotonicity implementation and additional gap sensitivity were chosen during the quality audit.

| Second repeat, 760 comparisons | Full up, matched down¹ | Opposite signs² | Robust at 1 / 2 / 5 mV | Equal-serial % at 1 mV | Serials with ≥2 at 1 mV | Final Ah / Wh retention³ |
|---|---:|---:|---:|---:|---:|---:|
| CC to about 1.5 V | 34 | 84 | 2 / 0 / 0 | 0.22 | 1 | 79.79 / 78.60% |
| CC plus voltage hold | 43 | 81 | 0 / 0 / 0 | 0 | 0 | 81.37 / 79.47% |
| CC to 2.0 V | 98 | 86 | 57 / 48 / 39 | 6.01 | 4 | 79.01 / 78.07% |
| CC to 2.5 V | 182 | 29 | 149 / 135 / 99 | 16.38 | 7 | 77.08 / 76.51% |

¹ Includes the shortening condition. ² Full down and matched up. No voltage ties within $10^{-6}$ mV. ³ Equal-weight mean at each serial's last usable visit, with unequal follow-up.

The first repeat gives 55, 22, 91 and 172 nominal reversals in the same row order and 5, 0, 59 and 136 at ±1 mV. Neither repeat passes the frequency criterion at any endpoint. Changing from the CC endpoint to 2.5 V flips the sign of the full-mean change at 224 visits and the matched sign at 71 in repeat two. Only four nominal reversals coincide. The 126 visits passing the error test in both repeats at 2.5 V illustrate sensitivity to the chosen discharge window. These early endpoints truncate recorded paths. They do not represent physical operation at a different cutoff.

### Repeat and selection sensitivity

- At the CC endpoint both repeats show the nominal reversal on 28 visits. No visit passes the 1 mV test in both repeats. Requiring starting temperature within 2 °C retains all 760 second-repeat comparisons. Requiring the same channel retains 711 in 27 serials. Both variants retain the same two robust cases.
- The earlier A16 whole-file filter additionally changes which check supplies the reference. MJBRe081 lacks two eligible visits. In 725 comparisons on the remaining 32 cells, five reversals persist at 1 mV. Dropping step gaps over 15 s within each repeat leaves two such reversals in 758 second-repeat comparisons. Allowing nonmonotone holds for CC-only analysis leaves two in 783.
- All retained CC and extended endpoints fail the two-part agreement criterion at the cohort level. See the primary paired sample below. Counters give the same confirmed event visits, with one fewer extended second-repeat difference above two points. Including CC checks with rejected holds adds a second-repeat Wh-only event. This is a censoring sensitivity.

| Definition | Both censored | Same check | Wh earlier | Ah earlier | Visits over 2 points | Largest absolute gap, points |
|---|---:|---:|---:|---:|---:|---:|
| CC first | 23 | 8 | 2 | 0 | 54 | 6.00 |
| CC second | 23 | 7 | 3 | 0 | 46 | 5.87 |
| Extended first | 23 | 4 | 6 | 0 | 104 | 8.16 |
| Extended second | 23 | 5 | 5 | 0 | 87 | 7.94 |

For MJBRe085 in repeat two, both CC events agree. With the hold included, Wh first crosses on 6 June 2024 and Ah on 13 July 2024. A low-voltage tail can add proportionally more charge than energy. The change in normalized retention also depends on the original tail. Baseline selection, cutoff, age and thermal history could all contribute. In the 2.5 V truncation two of eleven uncensored cells instead show Ah first.

## 3. Samsung 30T · A42–A43

[Source manifest](../../projects/ageing/duque.tsv) · [Audit](../../projects/ageing/results/duque_audit.csv) · [Extraction](../../projects/ageing/scripts/duque_extract.py) · [Comparisons](../../projects/ageing/results/duque_comparisons.csv) · [Frequencies](../../projects/ageing/results/duque_frequency.csv) · [Integration agreement](../../projects/ageing/results/duque_agreement.csv) · [Life](../../projects/ageing/results/duque_life.csv)

The [source README](https://borealisdata.ca/api/access/datafile/880402) describes drive discharges and fast charging interrupted by diagnostic tests. Use all 289 author-extracted 1C discharges across nine archives. The six case labels identify separate histories. Within each case, order by the first timestamp, check non-overlap and match the filename cycle number to the textual description. The cycle number differs by 1–4 from the folder label. Thirteen files also carry an unused MATLAB label. BOOST #1498 and #1573 have wall timestamps rounded to minutes, with discrepancy up to 42.001 s. All other wall-clock discrepancies are below 1 s. Use elapsed time throughout, starting at the first sample.

All files contain a contiguous negative-current interval with magnitude 2.9951–3.0060 A, ending at 2.4999–2.5000 V. Sample intervals span 0.003–1.008 s. Difference counters from first to last to remove initial offsets. No reversals of those counters occurred. Maximum absolute discrepancies were 0.00357 Ah and 0.01292 Wh with right endpoints, below the planned 0.015 Ah and 0.054 Wh. Trapezoids apply separately to current and instantaneous power. Both methods use linear interpolation between cumulative work knots.

| Case | Later checks | Nominal reversals | Wh event → confirmation | Ah event → confirmation | Label gap | Largest gap, points |
|---|---:|---:|---:|---:|---:|---:|
| BCNP1s | 49 | 1 | 1091 → 1129 | 1316 → 1354 | 225 | 8.16 |
| BOOST | 51 | 3 | 1235 → 1273 | 1385 → 1423 | 150 | 8.15 |
| CC | 51 | 3 | 1273 → 1310 | 1423 → 1460 | 150 | 8.60 |
| CC2 | 50 | 2 | 1129 → 1166 | 1279 → 1316 | 150 | 6.66 |
| NEGPulse | 46 | 2 | 973 → 1010 | 1048 → 1085 | 75 | 5.23 |
| RESTPulse | 36 | 2 | 710 → 748 | 785 → 823 | 75 | 4.03 |

Every later discharge was shorter, with a lower mean voltage on matched charge. Full mean voltage rose on 13 of 283 discharges, a 4.62% equal-case frequency, with the same 13 using trapezoids. No opposite cases, ties or reversals surviving the ±1% and ±1 mV or ±2 mV tests occurred. The A38 pattern fails the transfer test here.

All six cases fail both retention criteria. At 123 later visits the gap exceeded two percentage points. In CC the last recorded Ah retention was 68.13%, versus 59.53% for energy. Counters give the same primary events. Resetting the baseline to the second file changes the observed gaps to 37–198 labels and leaves just one nominal voltage reversal in 277 comparisons. First-reference measurements matter.

The chamber setting was nominally 25 °C. BCNP1s #4 reports −203.9 °C at its minimum. BCNP1s #1316 and CC #1385 lack finite temperatures. BOOST #1460 and CC #1498 include subzero values. Remove these five files in a sensitivity excluding missing or outside 5–50 °C readings, including a changed BCNP1s reference. Twelve nominal reversals remain in 278 comparisons. The observed energy lead holds for all six cases with both reference choices and the temperature restriction, using both integrations or counters. These checks do not validate the thermal measurements.

## 4. Interpretation and decision

The [joint error test](order.md) after seeing A43 establishes a strict lead in four cases under the stated bounds. In two cases, allowing meter errors to vary between visits permits equal event labels. These are conditional measurement guarantees. They concern the recorded 1C test endpoints. Irregular visits cannot resolve the physical crossing date. Cycle labels include intervening procedures. A difference of 150 labels cannot be converted directly into fast charges, years of service or vehicle range.

Use separate Wh and Ah outcomes when evaluating a battery for a specified load and cutoff. The comparison does not identify a superior chemistry or charge profile. One plausible contribution is increased polarization under load. A shift in starting charge, accessible stoichiometry or temperature may mimic it. Next pair the archived 0.5C, 1C and 2C checks by visit and test whether a larger current predicts a larger normalized voltage penalty within the same cell. Control diagnostic order and temperature before interpreting the difference as polarization. Seek an independent instrument and replicated histories for a causal test.

## Data, changes and reuse

- Julius Bahrke et al., [commercial sodium-ion ageing data](https://doi.org/10.14459/2026mp1840745), Technical University of Munich, 2026, [article](https://doi.org/10.1039/D6EB00020G). The sodium tables and sodium_window CSVs adapt the source under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Josimar da Silva Duque, Phillip J. Kollmeyer and Mina Naguib, [Fifteen Minute Fast Charge Aging Dataset – Samsung 30T Cells](https://doi.org/10.5683/SP3/UYPYDJ), Borealis, 2023, v2.0 with the 2025 extension. The README says CC BY 4.0. Use the catalog's [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) for duque.tsv, all duque CSVs, adapted tables here and in [A45](order.md), and Figure 1.
- Changes on 28 December 2026 include indexing, checksums, screening, integration, endpoint selection, mathematical error bounds, event comparisons and visualization. Preserve source attribution, license links, notices and indications of changes when sharing. No endorsement implied. The original files remain external.
