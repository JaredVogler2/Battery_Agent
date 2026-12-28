# How closely must a discharge start be matched to compare voltage loss with age?

**Working paper · A60-A65 · 28 December 2026**

[Initial comparison plan](https://github.com/JaredVogler2/Battery_Agent/blob/53652d4/projects/ageing/SODIUM_RATE_PLAN.md) · [Follow-up after observing one exception](https://github.com/JaredVogler2/Battery_Agent/blob/bb9a9f4/projects/ageing/SODIUM_COUNTER_PLAN.md) · [Reproduce](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/REPRODUCE.md#sodium-rate-and-registration-tests) · [Source](https://doi.org/10.14459/2026mp1840745)

## Abstract

A faster discharge can supply less energy because it ends earlier or because it delivers the same amount of charge at a lower voltage. In six Samsung 30T histories the second difference grew with age. We tested its direction in 33 commercial sodium-ion cells using a different rate pair and conditioning schedule. Compare the first 0.50 Ah at C/20 and C/2 between the first and last supported check-ups. The mean voltage gap grew in 30 cells. With independent ±1% current gain per trace and ±2 mV per reading, **14 increases and one decrease** survive. The latter occurs on the only trace with a repeated sample identifier and a backward step-counter transition above 1 mAh.

The equally weighted mean change was +53.22 mV, with lower bound +29.68 mV. Let each trace independently skip up to $H$ of charge at the top before measuring the same 0.50 Ah. The positive lower bound on the average disappears at approximately **9.45 mAh**. We derive the extrema for arbitrary piecewise constant recorded voltages and verify the critical shifts independently on the endpoint traces. The result gives a sensitivity to alignment. It does not measure starting charge error.

![Observed voltage gap changes with meter bounds, the exceptional history and sensitivity to charge registration](gaps.pdf){width=99%}

*Figure 1.* A shows the last three digits of each serial. Intervals are deterministic sensitivity bounds. B compares the initial, preceding and final eligible check-ups of MJBRe021 as the amount of charge included in the mean grows. Lines join sampled window summaries. C varies the C/2 repeat used in the equal-cell mean. [Figure code](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/sodium-rates/figure.py) · [Endpoints](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/results/sodium_rate_final.csv) · [Nearby windows](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/results/sodium_rate_nearby.csv) · [Thresholds](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/results/sodium_rate_registration.csv)

\clearpage

## 1. Data, prior work and measurement

[Bahrke et al.](https://doi.org/10.1039/D6EB00020G) reported differences in sodium-ion cell ageing, including coulombic efficiency, heating and postmortem evidence of sodium plating in selected cells. We use their repeated check-ups. We do not identify a plating event or associate a serial with a photographed cell. The [earlier sodium analysis](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/window-transfer/README.md) compared capacity and energy within each reference discharge. [A49](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/manuscripts/rate-visits/README.md) tested 0.5C versus 2C in Samsung cells over 1.50 Ah. All six final increases exceeded 95 mV under ±24 mA per sample and ±2 mV. Here we test the direction of that result in another archive. Chemistry, currents, error assumptions, capacity, rest and test order all change. These results cannot rank the chemistries.

### A60. Pairing and support

Verify the 818 original cycling exports from 33 serials against their SHA3-512 digests. Each visit normally contains two C/2 discharges (program line 17 before the hold), further conditioning and intermittent tests, a C/20 charge (54), a short pause and a C/20 discharge (56). Nominal currents are 0.625 A and 0.0625 A. The faster diagnostic follows a constant-current and voltage-hold charge and about 30 minutes of rest. The slow diagnostic follows a slow charge to 3.8 V and about 10 minutes of rest. The two starting states can therefore differ substantially.

Use elapsed time $h_i$ in hours for each interval, current magnitude $I_i$ in A, and terminal voltage $V_i$ at its right endpoint. Accumulate charge $q=\sum h_i I_i$ and work $W=\sum h_i I_i V_i$. For the slow charge traverse the positive increments in reverse order with their original interval voltages. Thus all paths begin at their high-voltage end. A zero-duration reading contributes zero work. Interpolate cumulative work linearly in recorded charge. The average voltage on a charge window equals its delivered work divided by its width.

The [extractor](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/scripts/sodium_rate_extract.py) checks metadata, sequence, direction, monotone clocks, agreement of elapsed clocks to 1 s, median current to 1%, endpoint voltage to 20 mV and integrated Ah and Wh against step counters to 0.5%. We also flag gaps above 21 s, extending the A39 reference check. Keep every trace slot in the [audit](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/results/sodium_rate_audit.csv).

- Of 3,272 expected slots, five are incomplete across three files. Two completed charges have 30 s gaps and two slow discharges have reverse current over positive time. A starting current of the wrong sign over zero time alone does not trigger that rule.
- Require all four traces to pass and apply the A39 paired reference exclusions, which also covered the following voltage holds. This leaves 786 visits. Separate checks relax the paired exclusions or require only the two discharges used in the primary contrast.
- Require coverage even at the smallest gain on every selected trace. At width 0.50 Ah, 759 visits qualify, giving 726 later comparisons against each serial's earliest supported visit. Seven serials finish earlier than their last raw export, five earlier than their last otherwise clean visit. Longer windows can change which visit supplies the endpoint. No terminal or missing measurements are imputed.

### A61. Exact moving-window calculation

For width $X$ in true Ah, permit independent voltage errors bounded by $e=0.002$ V at every interval and a constant gain $g\in[0.99,1.01]$ multiplying all recorded currents in one trace. Permit a skipped charge $z\in[0,H]$ separately on every trace. These are deterministic assumptions. The recorded clocks, voltage history and terminal events are held fixed.

In recorded coordinates set $p=z/g$ and $u=X/g$. The corrected voltage without voltage error is

$$
A(p,u)=\frac{W(p+u)-W(p)}{u},\qquad
\frac X{1.01}\le u\le\frac X{0.99},\qquad
0\le p\le(H/X)u .
$$

The gain cancels from the ratio for a specified recorded window. The two extremal voltage errors are attained by applying a common sign throughout the window. Require $(X+H)/0.99$ to be covered before calculating bounds.

**Vertex rule.** Partition the trapezoid by the lines $p=q_i$ and $p+u=q_j$ for every recorded knot. On each resulting polygon the numerator is affine and the denominator affine and strictly positive. At any convex combination of vertices the ratio is a weighted average of their ratios, with weights proportional to the original convex weights times each vertex denominator. Hence an extremum occurs at a vertex. Evaluate the corners, the boundary intersections with each knot line and the interior intersections between the two knot families. The rule includes partial first and last intervals. When $H=0$ it reduces to a line search over widths and knots.

At fixed $u$ the derivative in $p$ away from knots is $(V(p+u)-V(p))/u$. If all candidate end voltages lie below all start voltages or the reverse holds, the two sloping-coordinate limits $p=0$ and $p=Hu/X$ suffice. The [implementation](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/scripts/shift_window.py) tests this shortcut before falling back to the full rule. The [window table](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/results/sodium_rate_windows.csv) retains the gain and skipped charge at each extremum. The nominal column always uses $g=1,z=0$. The [synthetic tests](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/scripts/test_sodium_rate.py) independently intersect lines in the original $(g,z)$ coordinates and integrate clipped increments on nonmonotone examples.

## 2. Results

Denote mean slow discharge, medium discharge and reversed slow charge voltage by $S,M,C$. Take the second medium discharge by default. Write $G=S-M$ and $\Delta$ for last supported minus first supported. For each signed combination, combine all coefficients of the same trace before taking upper and lower bounds. Expand tabulated endpoints by $10^{-7}$ V for rounding. Different traces permit independent extrema. Each serial receives equal weight. For the pooled later comparisons first average within the serial. Separate observations within a serial share their reference.

| Width, Ah | Supported visits | Nominal increases, of 33 | Positive / negative / unresolved | Mean change, mV | Mean bounds, mV |
|---:|---:|---:|---:|---:|---:|
| 0.25 | 781 | 30 | 18 / 1 / 14 | 68.62 | 53.10 to 84.15 |
| 0.50 | 759 | 30 | 14 / 1 / 18 | 53.22 | 29.68 to 76.78 |
| 0.75 | 734 | 28 | 13 / 1 / 19 | 40.50 | 8.70 to 72.38 |

The planned requirement of a strictly positive lower bound in every history **fails**. For the 726 later 0.50 Ah comparisons, 634 nominal increases become 173 clear increases and one clear decrease under the meter allowances. Their equal-serial mean is +24.53 mV, bounded by +1.79 to +47.28 mV. These repeated observations have no interpretation as independent treatment replicates.

[Scoring](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/scripts/sodium_rate.py) · [All visits](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/results/sodium_rate_visits.csv) · [Eligibility and censoring](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/results/sodium_rate_screen.csv) · [Summary](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/results/sodium_rate_summary.csv)


### Which cells show the change?

Group by the ageing protocol in the archive. The first two fields in each label give the cycling range in percent and the last gives the cycling rate (C2 denotes C/2). All rows use the same 0.50 Ah diagnostic comparison with zero displacement. A plus or minus counts an interval strictly on one side of zero.

| Protocol | Cells | Nominal up | Clear + | Clear - | Mean change, mV |
|---|---:|---:|---:|---:|---:|
| 00_100_1C | 4 | 4 | 4 | 0 | 140.79 |
| 00_100_2C | 4 | 4 | 1 | 0 | 57.97 |
| 00_100_C2 | 4 | 4 | 4 | 0 | 178.36 |
| 00_20_1C | 4 | 3 | 0 | 0 | -1.46 |
| 20_40_1C | 3 | 3 | 0 | 0 | 9.13 |
| 20_80_1C | 4 | 3 | 2 | 1 | 11.44 |
| 40_60_1C | 3 | 2 | 0 | 0 | 6.06 |
| 60_80_1C | 3 | 3 | 2 | 0 | 23.88 |
| 80_100_1C | 4 | 4 | 1 | 0 | 22.64 |

Nine of the fourteen clear increases come from twelve full-range histories. The histories and endpoints differ. These comparisons cannot estimate the effect of assigning a cell to a protocol.

Matching the instrument channel to the first eligible visit leaves 28 comparable serials, with 11 clear increases and one clear decrease. Their mean change is +44.40 mV (20.87 to 67.96). Requiring each discharge's initial case temperature to stay within 2 °C of its first value preserves the primary endpoint summary. Requiring only the two discharge traces with the A39 filter also preserves it. Retaining all otherwise eligible four-trace visits without A39 yields 29 nominal increases, 14 clear increases and one clear decrease, mean +53.72 mV.

### A62. A second gap that shares a voltage reading

Define $H_s=C-S$ and $K=C-M$. With no displacement the following changes occur at 0.50 Ah.

| Contrast | Nominal up | Clear + | Clear - | Mean change, mV | Mean bounds, mV |
|---|---:|---:|---:|---:|---:|
| $G$ | 30 | 14 | 1 | 53.22 | 29.68 to 76.78 |
| $H_s$ | 33 | 12 | 0 | 40.73 | 17.82 to 63.64 |
| $K=G+H_s$ | 31 | 18 | 0 | 93.94 | 70.61 to 117.31 |
| $G-H_s$ | 25 | 4 | 1 | 12.49 | -33.96 to 58.96 |

The slow discharge cancels from $K$ and has coefficient two in $G-H_s$. Adding widths of separate error intervals would lose the cancellation. Neither component is clearly larger in the mean. Charge and discharge paths can have different internal states at the same measured charge coordinate.

### A61 and A63. How far can the starting points move?

Compare the same two visits under each repeat choice. For either repeat, minimize the final gap across both medium discharges and subtract the maximum initial gap, then reverse these choices for the upper bound. Equivalently the first-repeat gap equals the second-repeat gap minus the first medium voltage plus the second. Shared terms cancel before introducing errors.

| Per-trace allowance, mAh | Pairs supported | Second, clear + / - | Second, mean lower bound, mV | First, mean lower bound, mV | Either, mean lower bound, mV | $K$ with second, mean lower bound, mV |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 33 | 14 / 1 | 29.68 | 32.98 | 27.21 | 70.61 |
| 10 | 33 | 7 / 0 | -1.71 | 1.59 | -4.17 | 40.24 |
| 25 | 32 | 5 / 0 | -51.13 | -47.27 | -53.21 | -11.58 |
| 50 | 32 | 4 / 0 | -126.86 | -123.00 | -128.94 | -85.48 |

At zero displacement the first repeat yields 15 clear increases, no clear decrease and mean +56.51 mV. Allowing either yields 14 clear increases and no clear decrease. At 25 and 50 mAh one original pair lacks coverage. Selecting first and last visits with enough coverage for all four rows instead keeps 33 pairs and still gives four clear increases at 50 mAh. A new choice of visits changes the comparison.

## 3. Follow-up after seeing the exception

### A64. One local counter reversal

Across 11,875,545 adjacent transitions in 3,267 complete targeted traces, including flagged traces, only one had an adjacent repeated sample number or a backward move above 1 mAh in the direction-adjusted step counter. Both occurred together in the final slow discharge for MJBRe021, file 9494. Its overall discrepancy between integrated charge and the step maximum was 0.208%, within the initial 0.5% check.

| Zero-based trace row | Sample | State | Step magnitude, mAh | Current, mA | Voltage, V |
|---:|---:|---:|---:|---:|---:|
| 560 | 33674 | 1 | 96.701 | -62.499 | 3.606723 |
| 561 | 33674 | 4 | 94.874 | -0.009 | 3.543601 |

The time difference is 0.25685 s. Voltage falls 63.12 mV and the counter moves back 1.828 mAh. The calculation integrates recorded current against time, independently of that counter. The anomaly identifies a record for review. It cannot tell us why the voltage changed or whether any time is missing.

The [nearby windows](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/results/sodium_rate_nearby.csv) show the contrast. At 0.095 Ah the initial, preceding and last gaps were 64.65, 75.14 and 76.40 mV. At 0.50 Ah they were 65.10, 78.18 and 17.86 mV. From the preceding to final visit, $S$ fell 62.93 mV, $M$ fell 2.61 mV and $C$ fell 0.87 mV. While $G$ shrank by 60.32 mV, $H_s$ grew by 62.06 mV. Their sum changed by only +1.74 mV.

\newpage

MJBRe021 supplies the sole clear decrease at all three widths. Excluding adjacent repeated IDs or reversals above 1 mAh changes only this endpoint at 0.50 Ah. Against file 7709, the change of -47.24 mV (-69.96 to -24.52) in 9494 becomes +13.08 mV (-9.44 to 35.60) in 9386. The 33-cell mean is now +55.04 mV, with 31 nominal increases and 14 clear increases. The pre-specified criterion still fails. The primary result remains visible because this screen followed inspection.

### A65. Critical displacement

On fixed pairs the feasible sets are nested in $H$. The minimum equal-cell mean change cannot increase with $H$. [Bisect](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/scripts/sodium_registration.py) until the last positive and first nonpositive bounds are within 0.0001 mAh, or stop when even one required trace loses support. Use original traces without the summary-table rounding pad (a 0.0004 mV difference in the lower bound for a four-term change). The common cap is 23.4242 mAh for the primary comparison, 28.7113 mAh with exact gain.

| Condition for $G$, ±2 mV throughout | Second, mAh | First, mAh | Either, mAh |
|---|---:|---:|---:|
| Primary, ±1% gain | 9.4528 | 10.5111 | 8.6635 |
| Primary, exact gain | 14.6017 | 15.6775 | 13.7957 |
| Counter screen, ±1% gain | 10.0567 | 11.1558 | 9.2660 |

Values are approximate bracket midpoints. The [complete brackets](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/results/sodium_rate_registration.csv) include signs at both ends. In the main case the lower bound reaches zero between 9.452738 and 9.452828 mAh, about 0.76% of rated capacity (1.25 Ah). This is how much independent adjustment the reported trend can withstand under this model. We cannot infer the actual displacement from these records. The allowance cannot restore an unobserved part of a curve above its recorded start.

An additional exploratory calculation applies the same test to $K$. With ±1% gain the main threshold is about 23.3722 mAh using the second repeat and 22.5535 mAh with either repeat. With the first repeat the lower bound remains positive at the support limit. The greater tolerance accompanies a different contrast involving a charge path.

**Independent numerical check.** The [second implementation](https://github.com/JaredVogler2/Battery_Agent/blob/6eee1029820ac7af1e3ef63ccd5b8cec7a264560/projects/ageing/scripts/check_registration.py) reads 268 selected raw traces. Every required window has $p\le0.030$, $0.495\le p+u\le0.540$ and $u\le0.506$ in Ah. For each trace the minimum start voltage exceeds the maximum end voltage by at least 0.605 V. Since voltages are positive, $[W(0.495)-W(0.030)]/0.506$ bounds the window mean below. Even that value exceeds the maximum end voltage by at least 0.0301 V. The derivative with respect to $p$ is therefore negative. So is the derivative with respect to $u$ at fixed $p$, equal to $(V(p+u)-A)/u$ between knots. Continuity carries the ordering across knots. The minimum occurs at largest skip and smallest gain, the maximum at zero skip and largest gain. Direct clipped-interval integrations at these corners agree at all 42 crossing endpoints within $2\times10^{-9}$ mV. The arithmetic uses floating point. The bracket width reflects numerical resolution, far finer than the physical evidence.

## 4. Decision and replication

The universal increase seen in six lithium-ion histories failed the transfer test. A positive average survives the meter scenario at fixed starting points, with marked differences between histories. The two useful replication targets are the sensitivity to starting charge and the effect of a local discontinuity missed by an end-of-step check.

Match the top charge and rest procedure before each discharge, alternate the order across comparable cells, repeat both rates and record interruptions. Use independent clocks and current measurements to bound the mismatch in charge. Fix windows, exclusions and the number of independent cells before collecting follow-up data. Recheck changes against the actual calibration limits. A shift of the existing voltage curve cannot model how a different physical preparation changes the curve itself.

## Source and reuse

Julius Bahrke et al., Technical University of Munich, 2026, [original data](https://doi.org/10.14459/2026mp1840745) and [article](https://doi.org/10.1039/D6EB00020G). The derived data tables and figure retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include trace selection, current integration, reversed charge coordinates, error bounds, endpoint comparisons, local audits, numerical thresholds and visualization. The original exports are external.
