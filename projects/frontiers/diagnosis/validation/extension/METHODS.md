# F16 extension · Charge accounting with unknown intermediate inventory

[Results](README.md) · [Study log](PLAN.md) · [Later tests](FOLLOWUP.md) · [Replay](SOURCES.md)

## Model and assumptions

At checkpoints $0,\ldots,n$ the unknown stored charge $x_i$ lies in $[0,C]$ mAh. Terminal charge is positive inward. An external conductance of $g$ mS consumes $gJ_i$ mAh over a voltage-time exposure $J_i$ in V h. For step $i$ from $i-1$ to $i$ consider

$$
x_i=x_{i-1}+a_i-gJ_i-p_i,\qquad
A_i^-\le a_i\le A_i^+,\quad 0\le J_i^-\le J_i\le J_i^+,\quad
0\le p_i\le P_i.
$$

A known time pattern can be tested by multiplying each exposure by the corresponding nominal conductance and interpreting $g$ as an unknown dimensionless multiplier. For the primary exclusion test $P_i=+\infty$. For the secondary finite-loss test $P_i=0.01Q_{c,i}+H_i$ mAh, where $Q_{c,i}$ is the measured positive input in mAh and $H_i$ the measured duration in hours. The $H_i$ term permits a one mA ordinary side current. A separate one mA allowance applies to the measurement itself.

The bounds are sharp for a **scalar store constrained only at the given checkpoints**, with arbitrary independent choices within each interval. They are necessary for a more restrictive continuous model satisfying the same allowances. No voltage–state relation or same-charge endpoint is imposed. The model must include all electrochemical, capacitive and temporarily inaccessible charge able to return to the measured circuit within its capacity bound. Unrecorded inward current, inventory reactivation outside that bound or a meter that excludes the bypass current can invalidate the test. Nonnegative consumption in gaps is harmless to the upper test. It must fit within $P_i$ for the lower test. Balancing, thermal effects, side reactions and errors of synchronization can all produce apparent extra consumption. A constant nameplate value does not independently verify $C$.

## Sharp compatibility interval

At fixed $g\ge0$ the allowable inventory increments fill the interval

$$
L_i=A_i^- -P_i-gJ_i^+,\qquad U_i=A_i^+-gJ_i^- .
$$

Let $[l_i,h_i]$ be the reachable store interval after step $i$. Starting at $[0,C]$, add the increment interval and intersect with $[0,C]$. On a nonempty prefix this gives

$$
l_i=\max(0,l_{i-1}+L_i),\qquad h_i=\min(C,h_{i-1}+U_i).
$$

Stop if $l_i>h_i$. This is exact because every point of the sum of two intervals is the sum of a point in each interval. Before the first conflict, $l_i$ is the larger of zero and the largest suffix sum of $L$ ending at $i$. Likewise $h_i$ equals $C$ plus the smaller of zero and the smallest suffix sum of $U$. Since the untrimmed lower endpoint never exceeds the untrimmed upper endpoint, a first conflict occurs precisely when a suffix sum of $L$ exceeds $C$ or a suffix sum of $U$ is below $-C$.

Write $b_{ij}=\sum_{k=i+1}^{j}b_k$. For the entire history, intersect the inequalities

$$
A^-_{ij}-P_{ij}-gJ^+_{ij}\le C,
\qquad A^+_{ij}-gJ^-_{ij}\ge -C,\qquad 0\le i<j\le n.
$$

For positive denominators the lower and upper endpoints are therefore

$$
g_{\min}=\max\left(0,\max_{i<j}\frac{A^-_{ij}-P_{ij}-C}{J^+_{ij}}\right),\qquad
g_{\max}=\min_{i<j}\frac{C+A^+_{ij}}{J^-_{ij}}.
$$

Where exposure is zero, check the undivided inequality. It may disprove the model for every multiplier. In the files `inf` and `-inf` record unbounded or impossible directions. If the lower bound exceeds the upper, no constant $g$ works. If ordinary losses have no upper limit, take the lower endpoint as zero. A negative upper endpoint is a model failure even with unrestricted nonnegative losses. It never counts as an exclusion success.

For a fixed threshold, [`update`](intervals.py) uses one pair of endpoints and constant memory. With unrestricted losses and a feasible prefix, $l_i=0$ and the upper update alone suffices. A rejection of a constant $g$ by that test also rejects any draw at least $g$ throughout the same exposure. The reported first crossing is the first **retained checkpoint** whose prefix excludes the threshold. Intermediate checkpoints defined by the final sample of a run can require confirmation that the run ended. The result is an elapsed-data requirement, without a claim of zero processing delay. Rejection persists for a load assumed active from the beginning. A load beginning later requires a separate history.

[`solve`](intervals.py) enumerates the intervals to find extremal values and witnesses. The witness `i-j` denotes the interval from checkpoint $i$ to checkpoint $j$, equivalent to `steps[i:j]` in Python. The cost is quadratic in the number of checkpoints. Independent recurrence checks compute the minimum necessary capacity for fixed $g$ as the largest of zero, all sums of $L$ and all sums of $-U$. [Results](limits.csv) also include the smallest extra inward-current allowance that could remove the 10 mS exclusion. It is

$$
\max\left(0,\max_{i<j}\frac{10J^-_{ij}-A^+_{ij}-C}{H_{ij}}\right)
$$

in mA, assuming the extra allowance grows in proportion to elapsed time. A single missed charging event of unknown size has a different effect.

## Measurement construction

### CALCE

Use the frozen selection in [books.csv](books.csv). In [extract.py](extract.py), join `Channel_` sheets in workbook order, remove only adjacent repeats with identical values in the ten fields used for the audit and identify discontinuities in the data-point counter, decreasing cumulative capacity counters or test time, and nonpositive voltages. Preserve audit data for split files. Require one usable uninterrupted block under those rules for scoring. The wall clock is a second check. The primary clock is `Test_Time(s)`.

A run is a consecutive block of equal `Cycle_Index` and `Step_Index`. Its signed throughput is the change in cumulative charge minus cumulative discharge from the preceding sample through the last sample of the run, using the first observed sample as the earliest possible origin. Require absolute magnitude at least 10 mAh to nominate a boundary. Merge successive significant runs of the same sign, retaining the last sample as a checkpoint. Add the first and final samples. Every elapsed interval inside the file counts, including rests, resistance steps and partial edges. The instrument cycle number alone can encompass multiple charge and discharge pairs.

For each checkpoint interval let $q=Q_c-Q_d$ be the difference of the two counter increases in mAh and $H$ elapsed hours. Set

$$
A^\pm=q\pm\{0.001(Q_c+Q_d)+H\},\qquad
J^\pm=\widehat J\pm\{\tfrac12\sum_k\Delta t_k |V_k-V_{k-1}|+0.003H\}.
$$

Here $\Delta t$ is in hours and $\widehat J$ uses trapezoids. If the actual signal stays between adjacent endpoint values, integrating the minimum or maximum of the two gives the trapezoid minus or plus this interpolation term. The 3 mV allowance is additional. No certification of such an interpolation assumption is available. The interval model allows gain and offset signs to vary, a conservative relaxation if biases are fixed.

[Study sensitivities](study.py) include point readings, different capacity caps, a 3 mA offset, using integrated current instead of counters, and enlarging the charge interval to enclose either counters or the adjacent-current envelope before adding the same error allowance. A separate voltage sensitivity expands the interval to include exposures between 2.3 and 4.35 V over the entire elapsed time. [Combined stress](compare.py) takes that envelope, the current enclosure, 3 mA offset and the 150% cap together. The current trapezoid can misallocate area at a current step or over a sparsely sampled taper. It is an alternative calculation, without independent metrological status.

The direct pair score uses adjacent positive and negative combined legs with all increments through both leg ends, no endpoint matching and no negative-score clipping. It includes elapsed rests in its denominator. This differs from F16, which had timestamps for the two legs only and tested a terminal-voltage guard. The `central` flag removes the first and last observed pair in each file. The simple `whole` comparison preserves the same uncertainty allowances but retains only the beginning and end constraints. The `first_to_any` comparison uses a fixed first-charge endpoint and a running minimum over subsequent discharge endpoints. `best_single` uses the most informative single discharge interval.

### Cui

The [earlier protocol](../METHODS.md) integrates the two observed legs, excluding the gap. [Separate replay](cui_source.py) verifies the earlier totals and computes the two exposure widths, elapsed charge hours, charge exposure and absolute current throughput per leg. If $q$ is net input, $W$ the integrated absolute current and $w$ the half-width of the adjacent-current integral, all in mAh, the declared uncertainty is

$$
A^\pm=q\pm (0.001W+1.001w+H).
$$

This includes the variation of charge magnitude under the interpolation allowance. $Q_c=(W+q)/2$ for the side budget. Voltage uncertainty follows the same rule as for CALCE. Zero enters the multiplier exposure on ordinary cycles. On bypass cycles multiply the leg's voltage interval by its assigned conductance. A ±5% resistance sensitivity multiplies the lower and upper exposures by $1/1.05$ and $1/0.95$ respectively. This relaxes any coupling across legs. In a separate sensitivity add 25 or 100 mAh ordinary allowance per full cycle in equal halves.

Use 120% of the nominal 2,700 or 2,400 mAh as the primary inventory cap. The same chemistry grouping sets the cap on the unlabelled analysis. Only the two complete-sequence multiplier grids use the supplied conductances to construct the candidate load. [One grid](schedule.csv) enforces checks at cycle ends only. Combining the two increments removes within-cycle inventory constraints. The other grid includes charge endpoints too. All 55 sequences accept the nominal multiplier under unbounded consumption with cycle endpoints alone, compared with 53 using both legs. With the consumption ceiling 54 versus 38 accept. The differences show why nominal consistency must be audited when refining a checkpoint grid.

The [zero-load sensitivity](blind.csv) reports the least fraction of positive measured throughput needed to allow zero beyond a one mA side current. For positive charge denominators it equals the positive part of the maximum of $(A^-_{ij}-H_{ij}-C)/Q_{c,ij}$ over intervals. Require the unrestricted zero test to pass first. A positive numerator at zero charge is an infinite requirement. [Comparison](blind_summary.csv) uses percentages and preserves infeasibility separately.

## Time-varying loss and minimum event count

Suppose some unaccounted load may range freely from zero to $b$ mS. Its charge consumption can then be any number in $[0,bJ_i^+]$. Use $L_i=A_i^- -P_i-bJ_i^+$ and $U_i=A_i^+$ above. When the upper inventory condition is feasible, the smallest such $b$ is exactly the same expression as $g_{\min}$ above. Its meaning differs. A lower limit on the historical peak does not imply a constant load and cannot locate it. [Prefix calculation](thresholds.py) takes only observations up to each checkpoint when evaluating this expression.

To test how many cycles require an exception, allow each cycle either ceiling $b$ or a larger ceiling $B=110$ mS on **both** its legs. The instantaneous extra loss may fall anywhere from zero to that ceiling, including different values in charge and discharge. Every feasible path has the same upper inventory endpoint after each step since $U_i$ is independent of the ceiling. This makes an exact [dynamic program](events.py) possible.

1. Start at the full range $[0,C]$ and zero exceptions.
2. For each feasible count at the previous cycle, propagate its interval through both legs with the ordinary ceiling. Also propagate it with the larger ceiling and increase the count by one.
3. For each new count drop empty intervals. The rest have a common upper endpoint, so their union is exactly the one with the smallest lower endpoint. Retain that interval. The smallest feasible count is necessary and attainable in this model. If all counts are impossible report conflict.

This takes quadratic time and linear storage in the number of cycles. For a forced position, hold that one cycle at $b$ and grant $B$ to every other cycle. Impossibility means that every feasible assignment needs excess consumption there. Conversely a feasible test gives an explicit alternative without a large event there. Forced positions refer to **all** explanations under these bounds, including ones with more events than the minimum.

The individual-cycle comparison restarts with $[0,C]$ at the beginning of each cycle. All observed discharge phases have negative net charge. Here the only isolated positive lower bounds come from the charge interval alone, when $A^- -P>C$. A single high charge input already requires loss under this cap, without proving the loss was an electrical shunt.

## Numerical checks

The offline suite enumerates possible integer states and masks on small random cases. Fixed integer inputs give integer interval endpoints, so lattice enumeration detects the same nonemptiness as continuous propagation on those examples. Other tests check rational interval extrema, synthetic continuous histories, the effect of merging steps and removal of all cell labels and slot values from the numerical input.

An optional [independent optimization verification](verify_lp.py) introduces one bounded variable per inventory checkpoint. It solves the two signed inequalities directly, with a scalar load in a linear program or a binary ceiling flag per cycle in a mixed-integer program. Of 236 LP checks, 12 correctly returned infeasible. The maximum difference for finite optima was below $5.0\times10^{-10}$ in the corresponding units. All 55 minimum counts at 11 mS agreed. Tests use a $10^{-6}$ solver tolerance on these comparisons. The bound formulas are analytic. Evaluations use binary64 arithmetic on rounded derived inputs, without directed rounding.
