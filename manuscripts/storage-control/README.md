# Does an apparent efficiency advantage survive a duration mismatch?

**S08 · 28 December 2026 · Exploratory secondary analysis**

[Calculations](../../projects/stationary/scripts/storage_control.py) · [40 comparisons](../../projects/stationary/results/control_margin.csv) · [Verification](../../projects/stationary/scripts/test_storage_control.py) · [S06 shape restrictions](../../projects/stationary/AUXILIARY.md)

## Abstract

An efficiency comparison between constant-power (CP) and constant-current (CC) tests depends on how closely their discharge durations match and what is assumed between measured settings. We bound the largest CP minus CC margin that survives every interpolant satisfying a specified set of shape restrictions. We allow each duration to differ independently from a common target.

In four-cell samples of CY high-power sodium-ion cells, some target retains a positive CP margin at both 10 and 25 °C with a three-minute allowance. **Neither sample retains a guaranteed advantage anywhere with a five-minute allowance.** HAIDI lithium iron phosphate (LFP) retains a positive margin at both temperatures with five minutes. A separate hypothetical 0.1% scale allowance on each of four energy readings eliminates all four five-minute guarantees. The margins describe measured apparent energy ratios under model assumptions. They do not establish a causal benefit of any control mode.

## Data and comparison

Rehm, Fischer, Rubio-Gomez, Schütte, Sauer and Jossen published the [source measurements](https://doi.org/10.14459/2024mp1762675) and [electrical performance comparison](https://doi.org/10.1016/j.jpowsour.2025.236290). We reuse the [10 °C](../../projects/stationary/results/cold_cycles.csv) and [25 °C](../../projects/stationary/results/cycles.csv) extracts under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include filtering by model and pair, shape-constrained interpolation, pooling, sensitivity scenarios and continuous optimization. See the [source replay and measurement definitions](../../projects/stationary/REPRODUCE.md). The original authors have not endorsed these results.

Use CY (Na_HP) and HAIDI (LFP), four cells of each at each chamber setting. The same four identifiers occur in both modes within each comparison. The CY identifiers recur across temperatures. The two HAIDI samples have different identifiers. Each mode comprises the entire charge/discharge pair. We select the second pair at each of five settings using actual discharge hours, charge input Wh and discharge output Wh. This gives 160 pairs in 32 curves. Earlier results were known before selecting this analysis. [S06](../../projects/stationary/AUXILIARY.md) examined CP across models with auxiliary demand. Here we compare modes **within** each sample without auxiliaries and check both modes against the same shape assumptions. HAKADI is outside this model following S06's input-order failure.

For four equal-count cells write $I_i$ and $O_i$ for input and output and $D_i=I_i-O_i$. We use

$$
\eta=100\,\frac{\sum_i O_i}{\sum_i I_i}
=100\,\frac{\sum_i O_i}{\sum_i O_i+\sum_i D_i}.
$$

This is a pooled terminal-energy ratio in percent. The denominator weights cells differently from an average of four ratios. Differences below are percentage points (pp). The quantity $D$ includes any change in stored energy between pair boundaries.

## Sharp bound at a given target

Assume that for each cell and mode, as discharge duration increases, $O$ and $I$ are nondecreasing while $D$ and $O/t$ are nonincreasing. Also require positive loss, concave output and convex loss. All 32 measured sequences satisfy these restrictions, with strictly increasing output and strictly decreasing loss. They are assumptions between measurements. Curves may differ freely across cells and modes subject to the recorded knots and these conditions.

For an interior time $t$ between measured points $a,b$, let $L_{ab}(X)$ be the corresponding chord at $t$. Use $u,v$ for the preceding and following points and omit terms involving absent neighbors. The lowest efficiency uses the chord for both output and loss by concavity and convexity. To maximize efficiency, define

$$
O_0=\min(O_b,t O_a/t_a,L_{ua}(O),L_{bv}(O)),\qquad
D_0=\max(D_b,L_{ua}(D),L_{bv}(D)).
$$

The extrapolated adjacent secants follow from the slope restrictions. The power inequality supplies $t O_a/t_a$. Enforcing $I_a\le O+D\le I_b$ gives the simultaneous extrema

$$
O_+=\min(O_0,I_b-D_0),\qquad D_-=\max(D_0,I_a-O_0).
$$

If $O_0+D_0$ exceeds the upper limit, reduce output to meet it. If the sum is below the lower limit, raise loss instead. A feasible chord pair ensures neither adjustment can cross its opposite chord bound. The remaining power inequality $O/t\ge O_b/t_b$ follows from the chord and decreasing endpoint power. Inserting the new point and connecting consecutive observations by lines satisfies every restriction, including power since each interpolated line has nonnegative intercept. Both efficiency extrema are therefore attainable. They can be pooled directly since $\eta$ increases with every output and decreases with every loss.

Write $\eta^-_A$ and $\eta^+_B$ for the pooled lower and upper efficiencies of modes $A,B$. Specify a target duration $t\in[2+d,8-d]$ hours. Each realized duration may independently lie in $[t-d,t+d]$. A five-minute allowance permits a ten-minute difference between modes. All admissible efficiencies increase weakly with duration, so both pointwise envelopes do too. The adverse durations are $t-d$ for $A$ and $t+d$ for $B$.

As a separate sensitivity multiply the two pooled inputs and two pooled outputs by four independent factors in $[1-s,1+s]$ **after** fitting the curves. Set $k=(1-s)/(1+s)$. The sharp lower bound on $A$ minus $B$ at a fixed target and its best value over targets are

$$
m(t;d,s)=\underbrace{k\eta^-_A(t-d)}_{f(t)}
-\underbrace{\eta^+_B(t+d)/k}_{g(t)},\qquad
H(d,s)=\max_{2+d\le t\le8-d}m(t;d,s).
$$

The durations, cellwise insertions and scale choices can all be realized together for any single target. Different targets may use different adverse completions. If $H<0$, every target admits a counterexample to the proposed advantage. This does not imply that one common completion reverses the ranking everywhere.

## Results

The four-hour chord baseline interpolates both modes linearly with no mismatch or scale uncertainty. The next column uses the shape bound at that same target. The last three columns maximize the lower bound over the entire eligible duration interval.

| Model and chamber | Four-hour chord | Four-hour bound | Best exact match | Best ±5 min | Best ±5 min and ±0.1% scale |
|---|---:|---:|---:|---:|---:|
| HAIDI 10 °C | 0.47825 | 0.15310 | 0.47991 | 0.35177 | −0.02572 |
| HAIDI 25 °C | 0.12523 | −0.20511 | 0.17211 | 0.09990 | −0.28781 |
| CY 10 °C | 0.19518 | −0.17070 | 0.16552 | −0.03883 | −0.41655 |
| CY 25 °C | 0.09283 | −0.17228 | 0.05792 | −0.00414 | −0.39096 |

The displayed optimized values are rounded feasible lower witnesses. Each exact optimum lies within 0.00001 pp above its unrounded witness. The [CSV](../../projects/stationary/results/control_margin.csv) also covers 1, 3, 10, 15 and 20 minutes. Testing CC minus CP at exact match gives negative optimized lower bounds in all four samples, ranging from −0.47521 to −0.09357 pp. A guaranteed CC advantage cannot be obtained by reversing the comparison and choosing a new duration.

At 10 °C for HAIDI, a feasible exact-match witness near 2.757 h gives at least 0.479908 pp. With five minutes of mismatch a witness near 4.902 h gives at least 0.351773 pp. The outer intervals containing every maximizing target are 2.7237–2.7900 and 4.8276–4.9068 h respectively. These disjoint intervals demonstrate that the optimizing region changes. At exact duration with the 0.1% scale stress, HAIDI at 10 °C retains 0.109046 pp at a witness near 2.724 h. The other three samples lose their guarantees even at exact duration under this scale stress.

### How much mismatch removes every positive guarantee?

Because the first mode's pooled chord efficiency strictly increases, the lower bound strictly decreases with $d$ on the shrinking domain. Its maximum is continuous by rescaling that compact interval to a fixed one. Each positive-to-negative change therefore has a unique zero. For these samples the following brackets have positive margin at their left endpoints and nonpositive margin at their right endpoints.

| CP minus CC | Per-energy scale allowance | Critical mismatch per mode, minutes |
|---|---:|---:|
| HAIDI 10 °C | 0 | 19.4078–19.4079 |
| HAIDI 25 °C | 0 | 11.7349–11.7350 |
| CY 10 °C | 0 | 3.9663–3.9664 |
| CY 25 °C | 0 | 4.5379–4.5380 |
| HAIDI 10 °C | 0.1% | 3.9588–3.9589 |

This precision concerns the mathematical boundaries conditional on the decimal extracts. It does not quantify the uncertainty of the underlying measurements.

## Verification

The Python standard library suffices. Run from the repository root.

~~~sh
python3 projects/stationary/scripts/storage_control.py
python3 projects/stationary/scripts/test_storage_control.py
~~~

The first command verifies both input hashes and regenerates the CSV in memory for byte comparison. Use --write to save it. All source decimals and subsequent arithmetic in the bound calculation are exact rationals.

1. Split at the measurement times and all pairwise intersections of the candidate lines defining each output cap and loss floor. Between cuts both pooled energies are affine. Their ratio gives the efficiency.
2. Since $f,g$ are nondecreasing, $f(r)-g(l)$ is an upper bound for any target in $[l,r]$. Bisect the interval with the largest remaining bound until every bound is within 0.000009999 pp of the best observed witness. Round the exported bounds outward. The column witness_h is an exact fraction of an hour. Insert both adverse completions there and check every shape constraint again.
3. Retain all intervals whose upper bound is at least the final witness minus $10^{-10}$ pp. The optimizer columns enclose their union. The full span can contain nonoptimal points. The calculation certifies a value interval and does not require uniqueness of the optimizer.
4. For the sign test, split at the two modes' shifted cuts. Clearing positive denominators reduces the sign to a quadratic on each piece. Check both endpoints and any interior concave vertex. Bisect the mismatch in units of 0.0001 minute. The zero-mismatch rows report the critical brackets when a positive margin exists.
5. The tests construct independent feasible polygons at the 128 measured-interval midpoints and enumerate their vertices. A separate quadratic Bernstein calculation checks every continuous upper bound and both ends of every mismatch bracket. An independent floating-point calculation supplied the cold LFP reference values used in the tests.

## Interpretation and next comparison

The 0.1% scale factors and duration errors are illustrative assumptions. A single shared energy factor cancels in a ratio. The scale scenario does not model errors in the fitted knots or infer instrument accuracy. Temperatures are chamber labels. Sequential pairs share cells and can differ in starting and ending inventory. The comparison changes the full charge and discharge mode together and matches duration, leaving delivered energy, charge time, inventory and temperature history free to vary. The apparent differences cannot be assigned to discharge control alone.

**Decision.** Treat duration matching, common calibration and stored-energy accounting as prerequisites for interpreting small mode contrasts in these samples. A follow-up comparison should use independent lots, counterbalanced order, matched useful output and inventory checks. The calculation provides no pack-level efficiency estimate, chemistry-wide ranking or operating recommendation.
