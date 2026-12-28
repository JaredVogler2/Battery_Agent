# Can the charge history rule out a sustained battery bypass?

**F16 extension · 28 December 2026 · Independent ordinary cycling records and a retrospective resistor challenge**

[Plan and decisions](PLAN.md) · [Secondary questions](FOLLOWUP.md) · [Mathematics and measurements](METHODS.md) · [Sources, literature and replay](SOURCES.md) · [Software](intervals.py) · [Tests](test_extension.py)

A battery cannot deliver more charge than it held plus what came in. That constraint can rule out a large load even when the state of charge is unknown at both ends of a test. A short experiment can still be ambiguous. A change in the stored charge may look exactly like current lost through a resistor.

On **48 of 50 held-out CALCE files** the recorded charge history ruled out a constant external bypass of 10 mS or larger during the test under the specified capacity and meter allowances. At 3.7 V this means 37 mA, equivalent to a 100 Ω parallel resistor. Using only the beginning and end of the file ruled it out in 42. A simpler check starting at the end of the first charge and checking successive discharge endpoints also reached **48**. The useful measurement was the charge available *after* that initial charge.

A separate, retrospective test found evidence for a large extra loss in **52 of 55** histories known to contain alternating external resistors and **0 of 63** ordinary CALCE histories. This required an additional cap on ordinary consumption. Most signals came very late. The two laboratories are completely confounded with the history labels, and 17 of 55 assigned resistor sequences failed a more specific physical consistency check. These observations do not validate an early warning system.

![The left plot shows 48 histories excluding 10 mS using multiple checkpoints, compared with 42 using the whole record. The right plot shows 18 histories requiring an extra load above 11 mS by cycle 27 and 52 by cycle 28.](inventory.svg)

## 1 · What the software measures

[Earlier work](../) estimated the external conductance as missing charge divided by the integrated voltage over a charge–discharge pair. Its result depended on how much charge remained at cutoff. Here the software keeps a range for the possible stored charge after each recorded leg. For a proposed sustained load, it credits the largest possible input, debits the smallest possible bypass loss and never lets the stored charge exceed a stated maximum. If even that optimistic trajectory would go below zero, the proposed load cannot have persisted.

For an interval from checkpoint $i$ to $j$, let $A^+_{ij}$ be the maximum net terminal input in mAh, $J^-_{ij}$ the minimum integrated voltage in V h and $C$ the inventory cap in mAh. The sharp upper limit for a constant conductance under this checkpoint model is

$$
U=\min_{i<j}\frac{C+A^+_{ij}}{J^-_{ij}}.
$$

Zero must itself be feasible. Otherwise report a model conflict. The calculation allows unknown initial charge, different endpoints and arbitrarily large nonnegative additional consumption. It assumes no uncounted input, no regeneration outside the charge store and an adequate inventory cap. It cannot exclude a short intermittent loss or identify its cause. [Proof and lower bounds](METHODS.md)

The [one-pass test](intervals.py) needs one stored number per proposed conductance. The retrospective calculation also returns the interval responsible for the tightest bound. Both take previously recorded data. No hardware was operated.

## 2 · Independent ordinary cycling challenge

The University of Maryland [CALCE CS2 collection](https://calce.umd.edu/battery-data) describes ordinary ageing tests with no deliberate external bypass reported. It does not establish that the cells had no internal defects. From all 13 Arbin-tested CS2 cells, we selected five dated workbooks per cell before reading waveforms. Three cells formed a pilot group for understanding the instruments. Ten entire cells were reserved for transfer. Two pilot files had counter or clock restarts, one also had negative voltages. Both were retained as abstentions. The analysis used 63 files, 6,801 checkpoint intervals and about 8,236 recorded hours. No history crosses a file boundary.

The primary cap is **1,320 mAh**, 120% of the cells' 1,100 mAh rating. Charge uncertainty per interval is ±0.1% of counter throughput plus 1 mA over time. Between samples the voltage can take any value between its two readings with a further ±3 mV. These are explicit stress assumptions, without an independent calibration certificate.

| Comparison on 50 transfer files | Median upper limit, mS | Files excluding ≥10 mS |
|---|---:|---:|
| Best single discharge leg | 50.90 | 4 |
| Entire file, two endpoints | 3.12 | 42 |
| First charge end to final discharge end | 1.99 | 47 |
| First charge end to any discharge end | 1.72 | 48 |
| **All checkpoint intervals** | **1.72** | **48** |
| All intervals, combined wider uncertainty | 7.79 | 34 |

The first two-endpoint versus all-interval comparison was planned. The anchored alternatives and combined stress are later controls. The all-interval method tightened the simpler first-to-any bound by at most 0.059 mS on these 63 usable files. The median time of the first 10 mS exclusion was **13.26 hours** among the 48 successful transfer files, measured to the recorded checkpoint. A result about a prior interval cannot guarantee that the load stays absent.

[All limits](limits.csv) · [Sensitivities](other_limits.csv) · [Study totals](summary.csv) · [Comparators](comparison_summary.csv) · [Per file](comparisons.csv)

### Where a single pair misleads

Across the 50 transfer files, 32 of 2,746 adjacent charge–discharge pairs had a simple imbalance above or equal to 10 mS. Thirty-one occurred in histories that excluded such a *sustained* draw. Dropping the first and last pair in each file left 20 alerts in 2,646 pairs. Ten occur on cell 9 under changing discharge rates. All ten others occur on the second pair of the high-voltage partial-cycle files for cells 24 and 25. The experiment changes from an initial deep discharge to a much higher cutoff. A large positive change of stored charge can then be mistaken for a leak. These are protocol controls, not verified short-free labels.

| CALCE programme, including pilots | Usable / selected files | Single-pair alerts / pairs | Files excluding ≥10 mS |
|---|---:|---:|---:|
| Fixed 0.5C discharge | 10/10 | 3/333 | 10 |
| Fixed 1C discharge | 20/20 | 5/784 | 20 |
| Alternating rates | 10/10 | 62/330 | 9 |
| Varying cutoff | 5/5 | 5/115 | 4 |
| Lower-voltage partial cycles | 8/10 | 0/808 | 8 |
| Upper-voltage partial cycles | 10/10 | 10/1,010 | 10 |

[Pairs](pairs.csv) · [Clock and counter audit](integrity.csv). The two inconclusive files have bounds of 11.01 and 19.26 mS. Keeping only transfer files with no wall-clock jump above two seconds relative to test time and no material counter disagreement with the adjacent-current envelope gives 42 exclusions in 43 files. Using the rated capacity as an exact upper bound makes five transfer histories infeasible even with **zero** bypass. Combining a 150% cap, ±3 mA offset, wider current allowance and broad voltage range gives only 34 exclusions. The instrument needs a defensible inventory limit and a complete record of inward current.

## 3 · What if leakage comes and goes?

The upper test alone can never prove a leak. An unlimited ordinary sink can always absorb the same charge. For a separate hypothesis, allow ordinary consumption up to 1% of measured incoming charge **plus** 1 mA over time. This must cover unaccounted ordinary losses, including gaps. With that assumption a surplus that cannot fit into the store requires some additional loss. We can bound the smallest possible historical **peak** of an equivalent parallel conductance without assigning a particular cycle or using an equilibrium voltage model.

We replayed [Cui et al.](https://doi.org/10.5281/zenodo.7703318) in the supplied order, using 55 cells with all 28 distinct records. Cells 30 and 45 lack distinct slots. The same workbooks were studied in [F16](../). Every sequence alternates ordinary cycles with deliberately connected parallel resistors, in order of increasing nominal conductance. We used the two leg integrals in each cycle. Estimation uses the chronological sequence with the resistor assignments removed. The assignments are later compared with the conclusions. Inter-file continuity and unrecorded consumption remain unverified.

**First the consistency check failed.** With arbitrary ordinary consumption, the exact nominal schedule fits 53 of 55 sequences at the primary inventory cap. Allowing ±5% uncertainty in the resistance raises this to 55. With consumption capped, the exact nominal schedule fits only **38/55**. Fourteen of the 17 conflicts are in the NCM811 dynamic stress group. In eight sequences the estimated minimum historical peak exceeds the largest nominal bypass seen so far at some checkpoint. These conflicts limit physical interpretation of the apparent separation below. [Schedule audit](schedule_summary.csv) · [Individual limits](schedule.csv) · [Peak histories](peaks.csv)

### Could ordinary consumption explain everything?

For a separate pre-specified check, ignore the resistor assignments and allow ordinary losses equal to a fraction of incoming charge plus 1 mA over measured time. How large would this fraction have to be to avoid needing **any** additional load? It was zero on all 63 CALCE histories. For the 55 Cui sequences the median minimum was **8.12%**. The 1% allowance failed on all 55, and even 2% failed on 54. This checks the loss budget over a whole sequence, with different inventory caps by cell family. A mismatch also admits missing records, meter error or an inadequate capacity bound as explanations. [Loss budgets](blind.csv) · [Sensitivity by group](blind_summary.csv)

### A retrospective comparison at 11 mS

An 11 mS threshold lies between the 100 Ω and 50 Ω cases even with ±5% resistor variation. Every complete Cui sequence includes four nominally larger events, in cycles 22, 24, 26 and 28. These comparisons were added after inspecting the original results.

| History rule | Ordinary CALCE files above threshold /63 | Alternating Cui sequences above threshold /55 |
|---|---:|---:|
| Any individual pair imbalance above 11 mS | 29 | 55 |
| Entire record imbalance above 11 mS | 0 | 29 |
| Any isolated cycle requiring a peak above 11 mS | 0 | 26 |
| **Inventory history requiring a peak above 11 mS** | **0** | **52** |

[Fixed comparisons](screen_comparison.csv) · [Cutoff sensitivity](cutoffs.csv). Even choosing the largest ordinary full-file imbalance, 8.72 mS, as an optimistic in-sample cutoff gave 42 of 55. At 5.5 mS the simple whole-record rule caught all 55 with one ordinary alert. This is a limited tradeoff. Cell type, record duration, laboratory, order, inventory cap and presence of the resistor sequence all differ together. Timing and protocol cannot be separated from the aggregate labels by this comparison.

**The result is late and poorly localized.** Only three sequences crossed 11 mS by the end of cycle 26. Fifteen more crossed during the charge of cycle 27, which is itself ordinary. The remaining 34 first crossed in the final cycle. A history flag is evidence about accumulated loss. Treating it as an alert for the current cycle would misidentify at least those 15.

Under a relaxed model allowing up to 110 mS in exceptional cycles and up to 11 mS elsewhere, a dynamic program finds the minimum number of exceptions. All 55 actual sets of exceptional positions can explain the records **if their effective losses are free to vary within those limits**. The records require at least **58 exceptional cycles in total** out of the 220 actually labelled. Only 26 specific positions are unavoidable in every feasible allocation, all in cycle 28. At a 5.5 mS ceiling two actual sets of positions fail the analogous test. A 150% inventory cap reduces the number of histories requiring over 11 mS from 52 to seven. An extra 100 mAh loss allowance per cycle reduces it to 35. [Event counts](event_summary.csv) · [Locations](events.csv)

A separate same-laboratory check treats each of the 1,593 distinct Cui files individually with free initial inventory. The bounded-loss rule requires a positive extra sink on **35/284** stronger bypasses, **0/513** weaker ones and **0/796** ordinary records. All 35 are the final 10 Ω case. This sensitivity is very limited. [Isolated checks](isolated_summary.csv) · [Flags](isolated_flags.csv)

## Decision

Retain the **one-sided exclusion test** for auditing complete laboratory histories with known inventory and sensor limits. Start with the simple first-charge anchor as the practical comparator. Keep the intermittent test as a check on measurement assumptions. The lower-bound model fails too often to diagnose damage. A decisive validation would place ordinary and randomized bypass episodes on the same instrument, independently measure branch current, and account for every gap, balancing current, capacity limit and temperature history. It must score both timing and missed events on cells held out from calibration.

Run `python3 -B test_extension.py` for the offline replay. An independent solver checked 236 linear programmes and all 55 integer counts at 11 mS. [Methods](METHODS.md) · [Raw replay, sources and prior work](SOURCES.md).
