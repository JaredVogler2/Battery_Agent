# What happens when a voltage error changes where a discharge ends?

**Working note · A44 · 28 December 2026**

[Analysis plan](https://github.com/JaredVogler2/Battery_Agent/blob/bdba5ca0/projects/ageing/ENDPOINT_PLAN.md) · [A38](../capacity-energy/) · [Source and audit](../../projects/ageing/A123_DATA.md) · [Code](../../projects/ageing/scripts/cutoff.py) · [10,560 comparisons](../../projects/ageing/results/cutoff_cases.csv) · [Counts by serial](../../projects/ageing/results/cutoff_summary.csv) · [Reproduction](../../projects/ageing/REPRODUCE.md#discharge-windows-and-threshold-order)

A38 found 88 of 220 later discharges where the full mean voltage rose but the mean over matched Ah fell even with ±1 mV per sample and ±1% current gain per trace. That result holds at the **recorded endpoint**. None of the 220 comparisons guarantees observing a perturbed 2.500 V crossing before the record ends. Moving the threshold to 2.510 V restores complete support and the count of 88 under the same errors. At 3.000 V only 18 comparisons survive.

## Why a fixed endpoint can mislead

Take one Ah per sample. Initial voltages are 3.45, 2.6905 and 2.50 V. Later voltages are 3.50 and 2.50 V. At 2.690 V the full means are 2.88017 and 3.00000 V. On two Ah, the means are 3.07025 and 3.00000 V. These opposite signs survive ±1 mV at fixed endpoints. But subtracting just 1 mV from the second initial sample ends that discharge on the second sample. Equal delivered charges make opposite signs impossible.

## Calculation

Keep both recorded repeats from the 113 clean paired visits in [A34](../capacity-energy/). Match the three cells to their own cycle-zero repeats. Check that every active sample increases cumulative Ah. Use the A34 right-endpoint rule, including the first sample at or below $c$. We test the sampled path only. For the fixed comparator choose the nominal index then allow all voltages to vary at those indices without rechecking the stop. For the moving comparator let $l_i=v_i-e$, $u_i=v_i+e$, where errors may vary independently. A first crossing at $j$ is possible precisely if

$$
l_j\le c<\min_{i<j}u_i.
$$

There may be no crossing if $\min_i u_i>c$. Mark the whole comparison unsupported in that case, without extrapolation. The stop comparisons use microvolt resolution after verifying input precision. For each feasible $j$, constrain all earlier samples to exceed $c$ and the stopping sample to be at most $c$. Earlier lower and upper bounds are $\max(l_i,c)$ and $u_i$. At the stop they are $l_j$ and $\min(u_j,c)$. Earlier lower bounds equal to $c$ are infima. Integrate both vectors on the same logged Ah grid. Positivity of delivered charge increments makes these simultaneous work bounds valid at any prefix.

For any pair of stops write $Q,q$ for earlier and later logged Ah, $M_i^\pm$ for bounded full means and $P_i^\pm(x)$ for prefix means at logged charge $x$. Indices 0 and 1 indicate earlier and later. With independent constant gain multipliers in $[1-p,1+p]$, let $b=(1+p)/(1-p)$. Full means cancel gain. Require $M_1^--M_0^+>0$. For the matched sign require the applicable margin to be positive.

| Condition | Matched margin |
|---|---|
| $bq<Q$ | $\min_{q/b\le x\le bq} P_0^-(x)-M_1^+$ |
| $bQ<q$ | $M_0^--\max_{Q/b\le x\le bQ} P_1^+(x)$ |
| Otherwise | Equal true charges possible, strict reversal fails |

On each interpolation segment prefix work is affine in Ah. Mean voltage there is monotone or constant, so checking both ends and every enclosed knot suffices. Voltage uncertainty is included once. Take both minima over all stop pairs, allowing different witnesses for the two signs. A negative margin defeats the guarantee. Treat margins within $10^{-12}$ V of zero as unresolved because an open endpoint could matter. No such cases occurred. All certified cases have shorter later discharges.

## Results

Each column counts traces, except the final column which counts visits with both repeats certified out of 110. Entries separated by a slash compare fixed and moving stops. Current gain is ±1% unless marked zero.

| Cutoff, V | Exact | 1 mV, zero gain | 1 mV | 5 mV | Both repeats, moving 1 mV |
|---|---:|---:|---:|---:|---:|
| 2.50 | 117 | 107 / — | 88 / — | 35 / — | — |
| 2.51 | 117 | 107 / 107 | 88 / 88 | 35 / 35 | 42 |
| 2.55 | 114 | 106 / 105 | 87 / 86 | 25 / 21 | 41 |
| 2.60 | 114 | 102 / 102 | 84 / 84 | 11 / 5 | 40 |
| 2.75 | 104 | 92 / 91 | 74 / 73 | 0 / 0 | 33 |
| 3.00 | 76 | 35 / 30 | 23 / 18 | 0 / 0 | 2 |

Dashes denote 220 unsupported traces per moving-index scenario. The 226 records including baselines have minima of 2.4995–2.5000 V. Under ±1 mV at 3.00 V, 115 comparisons have multiple feasible stopping combinations. Even the nominal first-passage index changes the comparison as $c$ changes. Thus the count difference between thresholds cannot all be attributed to meter uncertainty. Report the endpoint convention, its support and error model together. A different physical stop might change thermal history, conditioning of the second repeat and future ageing. A controller test would require denser sampling around the cutoff, independent voltage logging and a separate experiment.

The cutoff CSVs and table adapt the 2023 [Anselma, Kollmeyer, Lempert and Zhao A123 data](https://doi.org/10.5683/SP3/23MFNE), version 1.1, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes on 28 December 2026 include truncation, bounded integration, classification and aggregation. Preserve attribution, terms and change notices. No endorsement implied.
