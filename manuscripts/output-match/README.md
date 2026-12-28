# Does the efficiency comparison survive matching delivered energy?

**S09 · 28 December 2026 · Exploratory secondary analysis**

[Calculation](../../projects/stationary/scripts/output_match.py) · [Continuous bounds](../../projects/stationary/results/output_match.csv) · [Cell comparisons](../../projects/stationary/results/output_match_cells.csv) · [Examples](../../projects/stationary/results/output_match_witnesses.csv) · [Duration gaps](../../projects/stationary/results/output_match_gaps.csv) · [Tests](../../projects/stationary/scripts/test_output_match.py)

## Abstract

For four samples of commercial cells we compare apparent terminal efficiency of constant-power (CP) and constant-current (CC) pairs at a common discharge energy per cell. Under the specified interpolation restrictions, three of four samples admit a target guaranteeing a positive CP margin on the second pair. Only HAIDI at 10 °C reaches 0.5 percentage points. For CY at 10 °C **each cell has some favorable target, yet there is no common output guaranteeing even a positive pooled CP margin**.

Repeat selection can reverse the sign. At 3.365 Wh per CY cell at 25 °C, every admissible interpolation favors CC on the first pair and CP on the second, on all four cells. Matching discharge energy also leaves duration differences. This evidence does not isolate a causal effect of control mode.

## Question and provenance

[S08](../storage-control/) found a positive guaranteed CP margin somewhere at equal discharge duration for each sample. We ask whether any common **output** allows a positive CP margin, a CP margin of at least 0.5 percentage points (pp), or a positive reverse margin. These questions, the use of the second pair as primary, and first-pair and mean-pair sensitivities were set before scoring S09. Earlier results were known. The fixed-output examples, individual-cell comparisons and duration-gap checks below are exploratory follow-ups.

Rehm, Fischer, Rubio-Gomez, Schütte, Sauer and Jossen published the [measurements](https://doi.org/10.14459/2024mp1762675) and [comparison](https://doi.org/10.1016/j.jpowsour.2025.236290). The [10 °C](../../projects/stationary/results/cold_cycles.csv) and [25 °C](../../projects/stationary/results/cycles.csv) extracts and derived comparisons use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [source replay and definitions](../../projects/stationary/REPRODUCE.md). Changes here include filtering, pairing, interpolation bounds, pooling and sensitivity calculations. The source authors have not endorsed this analysis.

HAIDI denotes LFP and CY denotes high-power sodium-ion (Na_HP). Use four cells per model and chamber, the same identifiers for both modes, five settings per mode and two consecutive pairs per setting. This gives 320 selected pairs. The CY identifiers recur across temperatures. HAIDI uses different samples across temperatures. Mode describes both charge and discharge. The time coordinate is discharge hours. Let $I,O$ be the input and output Wh of the entire pair and $D=I-O$. The mean sensitivity averages discharge time, input and output separately across repeats at each setting before fitting.

## Primary results

All eight curves per comparison must support a single target $o$ without extrapolation. The pooled efficiency in percent is $100o/(o+\bar D)$ for the mean loss per cell. For each direction we maximize the guaranteed difference over the entire common output interval. Each cell and mode may have its own admissible interpolation. Negative maxima mean every target allows a counterexample to the proposed advantage. The completions may change with the target.

| Model and chamber | Common Wh per cell | Best guaranteed CP minus CC, pp | Target Wh for that margin | Best guaranteed CC minus CP, pp |
|---|---:|---:|---:|---:|
| HAIDI 10 °C | 4.74625–5.87374 | 0.77885 | 4.90260 | −0.44261 |
| HAIDI 25 °C | 5.76397–5.96864 | 0.13701 | 5.83363 | −0.26195 |
| CY 10 °C | 2.94051–3.27732 | −0.00656 | 3.01788 | −0.43766 |
| CY 25 °C | 3.25762–3.41198 | 0.14853 | 3.29633 | −0.62447 |

All entries are rounded for display. The [summary](../../projects/stationary/results/output_match.csv) retains the candidate outputs and outward-rounded bounds. The small negative CY result at 10 °C excludes a guaranteed sign within this model. It cannot establish a practical difference between modes. At equal duration S08's best guaranteed CP margin there was about 0.16552 pp.

### Must the same four cells benefit?

The primary answers also hold if each individual cell has to meet the margin at the same output. Among the [tested knots](../../projects/stationary/results/output_match_cells.csv), HAIDI at 10 °C admits an output near 4.89780 Wh where every cell has a CP lower margin above 0.7158 pp. The corresponding positive witnesses at 25 °C are above 0.0952 pp near 5.83363 Wh for HAIDI and above 0.0919 pp near 3.36573 Wh for CY. At 10 °C the four CY cells individually have lower margins exceeding 0.109, 0.185, 0.243 and 0.150 pp at separately selected outputs for MJBRe012, MJBRe036, PJ001 and PJ003 respectively.

At equal output the pooled efficiency is the harmonic mean of cell efficiencies. If all four lower margins exceed a common nonnegative threshold, so does the pooled lower margin. Indeed adding $c\ge0$ to each entry raises the harmonic mean by at least $c$, since its derivative along that shift is the mean squared reciprocal divided by the squared mean reciprocal, at least one. Thus the pooled impossibility results apply also to simultaneous cellwise claims. The separate cell witnesses do not require an assumption that the four cells are statistically independent.

## Repeat sensitivity and examples selected after scoring

| Model and chamber | First pair best CP / best CC, pp | Mean pair best CP / best CC, pp |
|---|---:|---:|
| HAIDI 10 °C | Shape failure | Shape failure |
| HAIDI 25 °C | Shape failure | 0.09551 / −0.19226 |
| CY 10 °C | −0.73432 / 1.40389 | −0.44956 / 0.48547 |
| CY 25 °C | −0.75275 / 0.96548 | −0.39198 / 0.15663 |

The four cold HAIDI first-pair CC curves fail loss and input ordering and loss convexity. Averaging the pairs still fails loss convexity on all four. At 25 °C the first-pair HAIDI CC input decreases on cell 064. We skip each affected comparison entirely. The summary lists all failed checks with one-based segment or triple indices in order of increasing duration.

**CY at 25 °C, 3.365 Wh per cell.** The chord comparator interpolates input and output linearly in discharge hours. The bracket allows all admissible completions.

| Pair | Chord CP minus CC, pp | Sharp pooled interval, pp | With ±0.001 Wh per cell and mode, pp |
|---|---:|---:|---:|
| First | −0.73088 | [−0.94179, −0.43987] | [−0.96303, −0.40674] |
| Second | 0.34862 | [0.14406, 0.69470] | [0.12270, 0.73433] |
| Mean | −0.19242 | [−0.39953, 0.13137] | [−0.42174, 0.17232] |

Even with the output allowance, every cell favors CC by at least 0.03343 pp on the first pair and CP by at least 0.05685 pp on the second. This allowance concerns target mismatch. The recorded energy knots remain fixed.

**HAIDI at 10 °C, 5.23 Wh per cell.** On the second pair the pooled CP margin is 0.58395–0.84851 pp. All admissible CP durations lie between approximately 2.7211 and 2.8715 h, while CC spans 2.4898–2.7032 h. The durations do not overlap, even across different cells. The ±0.001 Wh sensitivity preserves both this separation and a lower margin above 0.5 pp on every cell.

### Can output and duration both match?

For each output, allow every cell and mode to choose any feasible duration. First minimize the largest within-cell absolute CP versus CC duration mismatch. Separately minimize the range of duration across all eight curves. Each column permits the output target to vary and each minimum may occur at a different target.

| Second pair | Smallest worst within-cell mismatch, min | Smallest range across all eight, min |
|---|---:|---:|
| HAIDI 10 °C | 0 | 0 |
| HAIDI 25 °C | 0 | 38.3994 |
| CY 10 °C | 0 | 35.4761 |
| CY 25 °C | 0.5325 | 72.2015 |

A zero indicates compatibility for at least one output and choice of interpolants. It says nothing about whether the efficiency-maximizing target also allows matching. A positive number excludes exact matching under the stated assumptions across the whole common output domain.

## Derivation

Follow [S06](../../projects/stationary/AUXILIARY.md). Between measured points require nondecreasing $O,I$, nonincreasing $D,O/t$, positive loss, concave $O$ and convex $D$. Check strictly increasing output and strictly decreasing loss at the measured knots before taking inverse secants. Interpolants obey weak inequalities. The conditions are restrictions on possible completions, with no claim that physical cells necessarily obey them.

### Inverting the shape bounds

Take adjacent measured points $a,b$ bracketing target output $o$. Let $L_{ij}(X)$ be the affine function of duration through values of $X$ at $i,j$. Use $J$ for the two neighboring pairs immediately left and right of $ab$, omitting missing neighbors. The possible times form an interval with endpoints

$$
t_+=L_{ab}(O)^{-1}(o),\qquad
t_-=\max\left\{\frac{t_a o}{O_a},
\max_{ij\in J}L_{ij}(O)^{-1}(o),
\max_{ij\in J}L_{ij}(D)^{-1}(I_b-o)\right\}.
$$

Concavity forces $O$ above its chord and below adjacent extended secants. Decreasing power supplies the first lower bound. The upper bound from power at $b$ follows from the chord. Convexity puts $D$ above its neighboring secants. These have negative slopes, so compatibility with $D\le I_b-o$ supplies the last lower bounds on time. At any such time the allowed losses are bounded by

$$
\max\{D_b,I_a-o,\max_{ij\in J}L_{ij}(D)(t)\}
\le D\le \min\{I_b-o,L_{ab}(D)(t)\}.
$$

These intervals are nonempty. The ordinary chord pair is feasible at $t_+$. At any earlier allowed time, the loss chord increases and still dominates the extended neighboring loss lines. All lower terms are bounded by $I_b-o$ by construction. Inserting any allowed point and connecting consecutively by straight lines respects every shape restriction. The smallest loss is attained at $t_+$ and the largest at $t_-$. If an output plateau occurs at the terminal knot, the nondecreasing input and nonincreasing loss force loss to be constant there. The code also handles the first recorded point separately.

Both loss extrema are nonincreasing in output. At independent output allowances, the lowest pooled efficiency chooses the lower endpoint on every cell and its highest allowed loss. The highest efficiency chooses the opposite endpoints. These choices are sharp since the pooled ratio increases with total output and decreases with total loss.

### Certifying all outputs

Between successive points of the union of measured output knots, minimum loss is a maximum of affine functions of output. Maximum loss is a minimum of affine functions, since the loss chord has negative slope and earliest time is a maximum of affine functions. These formulas agree at the measured endpoints. For mode $A$ against $B$, let $P$ be mean maximum loss of $A$, $Q$ mean minimum loss of $B$, and $R=Q-P$. The guaranteed margin is

$$
H(o)=\frac{100\,o R(o)}{(o+P(o))(o+Q(o))}.
$$

Convexity of $R$ places its maximum on the knot union. This decides the sign question exactly. On each knot interval $[l,h]$, an upper bound for the positive part of $H$ is

$$
\frac{100h\max(0,R(l),R(h))}{(l+P(h))(l+Q(h))}.
$$

For a tighter certificate replace $P,Q$ by the chords through their own endpoint values. Concavity lowers $P$ under this replacement, while convexity raises $Q$. Both changes increase the margin weakly. Clearing positive denominators against the largest observed knot margin gives a quadratic nonnegativity test. Check its endpoints and any interior minimum. All 18 eligible directional maxima pass on the original intervals without subdivision. This proves the displayed maxima for these data, including the negative ones. Convexity of $R$ alone would not establish the maximizing location for a ratio.

For the duration comparison, the shortest possible range of intervals $[l_i,h_i]$ is $\max(0,\max_i l_i-\min_j h_j)$. Apply this separately to each within-cell pair and take the maximum, or apply it once across all eight. Over a knot interval each expression is the maximum of affine functions of output. Minimize by intersecting consecutive lines of the upper envelope. The implementation checks the signs of the active slopes at each minimizer and re-evaluates the resulting interval gap.

## Verification and decision

~~~sh
python3 projects/stationary/scripts/output_match.py
python3 projects/stationary/scripts/test_output_match.py
~~~

Python standard library only. Both extract hashes are pinned by S08. The first command checks the saved CSV files byte for byte. Use --write to regenerate. Calculations use exact fractions of the source decimals with outward rounding of reported bounds. The tests include independent enumeration of feasible time-loss polygon vertices at 128 segment midpoints, a synthetic terminal plateau, shape failures, repeat reversals and duration checks. Display precision does not quantify instrument accuracy.

**Decision.** Retain the sign reversal as a reason to examine repeat order and starting inventory before attributing a difference to control mode. Changes in charge stored between pair boundaries can change apparent efficiency. Taking the mean across repeats does not by itself account for that mechanism. The pairs are sequential, measurements within cells are dependent, chamber labels do not fix cell temperatures, and the mode changes both charge and discharge. Results concern these samples and assumed interpolants. Pack-level gains and population or chemistry rankings remain untested. A useful independent comparison would counterbalance mode order and reconcile initial and final stored energy while recording both duration and delivered output.
