# How much standby power changes the storage comparison?

**27 December 2026 · S05 and S06 · Exploratory secondary analysis**  
[Original comparison](README.md) · [Source and attribution](REPRODUCE.md) · [Analysis](scripts/auxiliary.cjs) · [Run checks](../../tools/README.md#energy-comparisons)

**Measure both usable energy and auxiliary demand.** In a four-hour, 25 °C comparison, the high-power sodium-ion model and LFP are nearly tied on input energy before auxiliaries. Under one daily discharge, a continuous hypothetical 1 mW per installed cell shifts the difference by about 3.07 Wh per delivered kWh against sodium. Smaller cells require more copies. The comparison changes with duty and the assumptions used between measured points.

![Range of modeled CY minus LFP input at 10 °C with a six-hour range from minus 7.97 to plus 9.56 Wh per delivered kWh](results/auxiliary.svg)

**Figure 1.** Negative values favor CY. The blue region connects [pointwise bounds](results/auxiliary_curve.csv) every 0.05 h, with a different admissible curve allowed at each target. Its width reflects a lack of observations between settings. It is separate from statistical sampling uncertainty. The orange line uses linear interpolation in discharge hours. The assumed continuous auxiliary draw is 1.71 mW per cell.

## Data and accounting

Rehm et al. published the [measurements](https://doi.org/10.14459/2024mp1762675) and [comparison](https://doi.org/10.1016/j.jpowsour.2025.236290). The [25 °C](results/cycles.csv) and [10 °C](results/cold_cycles.csv) extracts each cover 240 charge/discharge pairs, with four cells per model, five rates, two modes and two repeats. Na_HP denotes CY, Na_HE denotes HAKADI and LFP denotes HAIDI. We reuse the public extracts and report new interpolations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We inspected the earlier outcomes before choosing these checks.

For one charge/discharge pair per day, scale a representative copy of each group to deliver 1 kWh. Let $I$ and $O$ be the group's mean input and output in Wh per cell at the target duration. A common continuously metered external load $p$ mW per installed cell adds $0.024p$ Wh to daily input. Required input in Wh per delivered kWh is

$$
C(p)=1000\,\frac{I+0.024p}{O}.
$$

This ratio pools energies across equal counts of each sampled cell. Averaging the cells' efficiencies before inversion answers a different question. At four hours, 25 °C, constant power (CP), second pair and hours interpolation, that choice changes the zero-load difference from −0.00470 to +0.00274 Wh/kWh. The effects here are too small to rank the two models at zero load. For pooled energies the CY minus LFP difference is approximately $-0.00470+3.06647p$ at 25 °C and $-1.37193+3.09821p$ at 10 °C. See [all fixed durations](results/auxiliary_margins.csv).

## S05 · Two interpolation rules

Interpolate each cell's $I,O$ separately in duration or its reciprocal. With sodium means $(i,s)$ and LFP means $(j,l)$, all cases have $l>s$. Sodium needs less total input if

$$
p < p_*=\frac{js-il}{0.024(l-s)}.
$$

A negative cutoff indicates no sodium advantage at any nonnegative load for that duration. We maximize the cutoff over 2–8 h without extrapolating. Each comparison uses all four cells per model or removes one from each of the two groups in all 16 combinations.

| CY vs LFP at constant power, repeat 2 | Full sample maximum mW/cell | Duration at maximum | Range after paired omissions | Omissions with an advantage somewhere at 1 mW |
|---|---:|---:|---:|---:|
| 25 °C, hours | 0.77649 | 2 h | 0.3571–1.3978 | 3/16 |
| 10 °C, hours | 0.83360 | 8 h | 0.6016–1.3164 | 4/16 |
| 25 °C, reciprocal hours | 1.10321 | 2 h | 0.6412–1.7095 | 11/16 |
| 10 °C, reciprocal hours | 0.70263 | 4.855 h | 0.4244–1.2496 | 2/16 |

Across the 272 CP cases, 1.71 mW/cell removes all modeled sodium advantages. The highest crossover is 1.709514 mW at 25 °C and 2 h with reciprocal duration and cells MJBRe036 and 064 omitted. HAKADI never wins even at zero load, and neither sodium model wins in any full-sample first-pair CP case. Constant current (CC) gives a counterexample to transferring the cutoff across duties. At 10 °C, repeat 2, hours interpolation, the full CY comparison reaches 1.986 mW at 4.500 h. See [summary](results/auxiliary_summary.csv) and [all 544 CP and CC comparisons](results/auxiliary.csv).

**Continuous check.** Split at every observed duration. Inputs and outputs are affine in the chosen coordinate on each interval. At the largest endpoint cutoff define $F(a,b)=(i_a+0.024p)l_b-(j_a+0.024p)s_b$. The quadratic numerator of the difference has Bernstein coefficients $F(a,a)$, $(F(a,b)+F(b,a))/2$ and $F(b,b)$ for interval endpoints $a,b$. Nonnegative coefficients certify no larger interior cutoff. All intervals pass within $10^{-10}$ Wh² tolerance. This is a numerical check.

## S06 · What can curves through the same data change?

For CP and CY versus LFP, the measured input $I$ and output $O$ increase with duration, loss $D=I-O$ decreases, and average discharge power $O/t$ decreases. Adjacent slopes of $O$ decrease and those of $D$ increase. These checks pass for all 32 cell-by-temperature-by-repeat curves. We assume those inequalities hold weakly between observations too. HAKADI violates input monotonicity on 15 of 32 adjacent comparisons at 10 °C, so this analysis covers only CY and LFP.

| Temperature | Repeat | Largest possible crossover, full sample | At hours | Largest including paired omissions |
|---|---:|---:|---:|---:|
| 25 °C | 1 | No positive crossover | — | No positive crossover |
| 25 °C | 2 | 1.88062 | 2.108 | 2.48865 |
| 10 °C | 1 | 2.99707 | 5.993 | 3.76845 |
| 10 °C | 2 | 4.41060 | 5.980 | 4.96579 |

These mW/cell maxima in [68 comparisons](results/auxiliary_shapes.csv) quantify how much the choice of interpolant matters. At six hours, 10 °C, second pair and 1.71 mW/cell, two [explicit completions](results/auxiliary_witnesses.csv) reproduce all observations yet give CY minus LFP input differences of **−7.968 and +9.563 Wh/kWh**. Both use nonnegative loss. Linear interpolation gives +4.279 Wh/kWh. No common winner follows from the measured points and shape restrictions.

### Derivation and verification

Between observations $a,b$, write $L_{ab}(X)$ for the line through the measured values of $X$ evaluated at the target time $t$. Let $u,v$ be the preceding and following neighbors. Drop terms with absent neighbors. Concavity of output and convexity of loss bound the largest possible output and smallest possible loss by extrapolating the adjacent secants. Monotonicity and decreasing power add the other terms.

$$
O_0=\min\{O_b,tO_a/t_a,L_{ua}(O),L_{bv}(O)\},\qquad
D_0=\max\{D_b,L_{ua}(D),L_{bv}(D)\}.
$$

Since $I_a\le O+D\le I_b$, use $O_+=\min(O_0,I_b-D_0)$ and $D_-=\max(D_0,I_a-O_0)$. These are jointly feasible. When $O_0+D_0$ is too high, reduce output until the sum is $I_b$. When it is too low, raise loss until the sum is $I_a$. The chord pair $O_-=L_{ab}(O)$ and $D_+=L_{ab}(D)$ is feasible, so these corrections cannot cross the opposite bounds. Inserting either extreme at $t$ and connecting consecutive points linearly respects the shape conditions. The input cost increases with loss and decreases with output for $p\ge0$.

Choose minimum input cost for every CY cell and maximum for every LFP cell, then pool energies. The numerator and denominator in the group cost are monotone in the same favorable directions, so these independent choices attain the pointwise extremes. For the opposite difference, reverse the choices. The verifier splits at every measurement and intersection of candidate lines. It applies the S05 quadratic check to every subinterval at the largest nonnegative endpoint cutoff, or at zero if all are negative. It checks the shapes again after inserting the maximizing points and both six-hour examples. Reported zero maxima denote no positive crossover.

## Next measurement and limits

Prioritize a matched six-hour CP comparison at 10 °C on independent cells. Measure actual charge and discharge Wh, initial and final inventory and the portion of standby demand that scales with installed cell count. Include a two-hour check at 25 °C. Predefine sensor uncertainties and repeatability limits before ranking models. If the measured differences overlap the uncertainty, retain both candidates.

Repeated pairs share cells, the first pair can change inventory, and samples at the two temperatures only partly overlap. Omissions measure sensitivity. The counts do not estimate population probabilities. The auxiliary loads are hypothetical. A common site load at equal useful output cancels. Other duties rescale the load term by auxiliary hours per discharge. Real packs require integer cell counts, conversion losses, capacity margins, self-discharge, aging and unequal standby loads. The bounds do not establish pack efficiency or a chemistry-wide advantage.
