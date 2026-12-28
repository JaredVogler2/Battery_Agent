# Does the larger capacity rebound pay back the early deficit?

**F12 · Discharge throughput analysis · 28 December 2026**

[F12 overview](README.md) · [Pixel readings](throughput_pixels.csv) · [Recovery](throughput_totals.csv) · [Windows](throughput_windows.csv) · [Comparisons](throughput_comparison.csv) · [Two-cell accounting](throughput_pairs.csv)

**The plotted S1 trace rebounds by about 24% and finishes at more than twice G1's specific capacity. Yet it accumulates about 8% less discharge capacity from cycle 5 through 100.** The second finding is an estimate sensitive to the tracing and normalization assumptions. The late advantage is much clearer. This is an exploratory comparison of two published lithium-metal half-cell curves. It cannot measure full-cell energy, structural repair or lifetime beyond the plot.

## Measured comparison

Foss et al. report approximately 25% capacity restoration. We read the red PAA pH 3 traces in Figures 2a and 3a on their **absolute** axes. G1 contains 5 wt% FEC and S1 contains 10 wt% FEC. Salt concentration, other additives and solvents also differ. Both half-cell tests use Si-rich coatings and a lithium counterelectrode. The paper describes 25 °C, two C/20 formation cycles, then C/5 (716 mA per gram of Si) unless otherwise specified. We use cycles 5–100 inclusive, away from the early overlapping or steep strokes. The quantity summed is the plotted discharge capacity once per cycle.

| Estimate | G1 | S1 |
|---|---:|---:|
| Minimum in cycles 10–30, mAh/g Si | 1,911 | 1,274 |
| Maximum in cycles 31–60, mAh/g Si | 2,179 | 1,575 |
| Gain relative to minimum | 14.0% | 23.7% |
| Same gain relative to peak | 12.3% | 19.1% |
| Cycle 100, mAh/g Si | 402 | 916 |
| Cycles 5–56, Ah/g Si | 106.92 | 78.31 |
| Cycles 57–62, Ah/g Si | 9.16 | 9.09 |
| Cycles 63–100, Ah/g Si | 30.13 | 47.70 |
| Total, Ah/g Si | **146.21** | **135.11** |

The windows bracket the reported trough and recovery, without imposing a fitted trajectory. The gain estimates for S1 and G1 have overlapping conservative ranges, 15.3–32.7% and 8.0–20.5%, respectively. Peak-normalized gain uses a different denominator. The paper's discussion of a peak near 50 cycles should be read in light of the broad plateau. The center reading for S1 first attains the maximum in our window at cycle 36.

**Crossover.** The center curves first favor S1 at cycle 60. In the main stroke bounds G1 wins every cycle through 56 and S1 wins every cycle from 63. Across all three red thresholds and the additional one-pixel enlargement, S1 wins every cycle from 65 onward at equal Si mass. G1 still leads in the center cumulative totals at every stopping cycle. Conversely, ignoring early losses and counting only cycles $k$ through 100 favors S1 for every $k\ge24$ at center and $k\ge36$ in the main bounds.

A common calendar day is unavailable. At the nominal discharge current, integrating cycles 5–62 alone gives 6.76 equivalent discharge days for G1 versus 5.09 for S1. Charging, rests and earlier cycles are excluded. Summing at equal cycle count does not compare equal test time.

## Reading the graph and challenging the result

[Extraction and analysis](throughput.py) uses unresized 708 × 494 JPEGs and zero-based pixel centers. A dark-pixel check finds horizontal axis ticks near $x=94+6n$ every ten cycles and vertical ticks in rows 6–7, 51–52, 96–97, 141–142 and 185–186 for 4000 through zero. For each cycle use columns $94+6n$ and the next one for the center, keeping only columns through 694 at the right boundary. Search rows 50–179 to exclude the legend. A selected column has one contiguous stroke of two to nine pixels with red minus the larger of green and blue above 90. Save first and last red rows. Use the mean of the two column midpoints, or the last single midpoint for cycle 100.

With zero and full-scale rows $a=185.5$ and $b=6.5$, read $4000(a-y)/(a-b)$. For the main envelope include the adjacent columns on either side where visible and **all stroke pixel centers**. Allow each axis endpoint to vary independently by half a pixel. Both axis partial derivatives are positive, so take $a,b$ both low with the largest row for the lower bound, and both high with the smallest row for the upper bound. These choices allow aligned errors across cycles. For the recovery ratio use opposite limits in the two windows, possibly conservative. Calculations use rational arithmetic. The extra printed digits in the files document replay precision only.

* The main gap G1 minus S1 is 11.10 Ah/g, bracketed by **0.29 to 21.90**. Expanding every red envelope by one vertical pixel yields **−4.00 to 26.19**. [Changing the red threshold](throughput_thresholds.csv) to 60 or 120 moves the center gap by under 0.07 Ah/g but the 60 envelope alone allows −0.29. These are sensitivity sets on the plotted traces. They cannot account for smoothing, missing raw values, cell variability or labeling error.
* The center integrated ordering reverses if the S1 scaling factor divided by G1's exceeds 1.0822. Independent opposite ±3.95% scaling is enough. Under main stroke extremes the margin falls to ±0.103%. A common 73 wt% Si fraction for the buffered coating scales both results equally, to 106.73 and 98.63 Ah/g coating. This excludes foil and cell hardware.
* For an equal-area stress use the reported loading scale $0.905\pm0.12$ mg Si/cm² as hypothetical independent extremes. The integrated advantage ranges from −33.44 to +53.60 mAh/cm² with the main strokes. Even then S1 wins each cycle from 75 onward. Actual curve-specific loadings are unknown. In the comparison CSV, totals use the stated unit, end values use one thousandth of that unit, e.g. µAh/cm². The relative scale break-even column is the additional multiplier on S1 equating totals.

**Weighting early service.** Every main lower-gap prefix is positive. Hence every nonzero nonincreasing sequence of nonnegative cycle weights favors G1 by summation by parts. This fails under wider bounds. For weights $r^{n-5}$, however, **$0<r\le0.996$ favors G1 even in all six tracing scenarios** at equal Si normalization. To verify, subtract S1 upper from G1 lower for each cycle. These coefficients change sign once, positive to negative. Divide their polynomial by $r^j$ with $j$ the first negative coefficient index starting at zero. The positive terms then decrease strictly and the negative terms never increase. There is at most one crossing. [Integer sign checks](throughput_discount.csv) place the earliest crossing between 0.996236733 and 0.996236734. The weights describe a hypothetical preference for earlier capacity, without a claim about battery survival probabilities.

## A separated pair under a late-capacity constraint

Consider **accounting across two independent research cells** with fraction $x$ of the total Si assigned to S1. Add capacities at the same cycle count. This assumes linear scaling, independent operation, no current redistribution and no change in chemistry. It gives no predicted response for blended electrolytes or a common electrical connection.

Let $a,b$ be lower cycle-100 capacities for G1 and S1, and $Q,R$ their lower total capacities. At fixed Si mass set $h=0$. Alternatively assume a pure allocation costs one resource unit per gram of Si for either type and the separated pair costs $1+h$ for that amount. At fixed budget divide both pair outcomes by $1+h$. This can represent additional inactive mass relative to a common baseline, or cost, without assigning an actual hardware weight or price.

Require a cycle-100 floor $T$ in mAh per baseline gram. Since $Q>R$ and $a<T<b$, the attainable lower cumulative bound decreases in $x$. Its maximum among feasible pairs is at

$$
x=\frac{T(1+h)-a}{b-a},\qquad
Q_{pair}=\frac{(1-x)Q+xR}{1+h}.
$$

This interior calculation requires $0<x<1$. The same fractions cover every earlier included cycle because the cycle-100 lower ordinates are minima. At $T=650$ pure G1 fails the floor even at its upper stroke. Pure S1 passes.

| Accounting at zero added burden | G1 alone | S1 alone | Pair | S1 fraction |
|---|---:|---:|---:|---:|
| Center total, Ah/g Si | 146.21 | 135.11 | 140.86 | 48.2% |
| Main lower total, Ah/g Si | 140.56 | 129.81 | 134.25 | 58.7% |

The pair gives up some G1 throughput to meet the floor. It cannot beat the better unconstrained total. At center the pair gains 5.75 Ah/g over S1 and breaks even at 3.85% added burden after readjusting $x$. Let $U$ denote S1's upper total. Comparing against **the same S1 curve** in both choices, the conservative advantage is $[(1-x)(Q-U)-hU]/(1+h)$. Substitution gives the break-even burden

$$
h_* = \frac{(b-T)(Q-U)}{(b-a)U+T(Q-U)}.
$$

With the main strokes this leaves only **0.085%** burden tolerance and 0.12 Ah/g advantage at zero burden. For **a separate S1 comparator** allowed to vary independently, the guaranteed difference becomes $Q_{pair}-U=-6.02$ Ah/g even at zero burden. Wider tracing uncertainty alone can erase the matched advantage. [Sensitivity table](throughput_pairs.csv) includes floors 550 and 750 and burdens through 5%.

**Decision.** Retain late-cycle capacity as a separate endpoint. The integrated pair benefit is too sensitive to justify a physical segmentation claim. A discriminating follow-up needs replicated raw curves, per-electrode Si loading, full inactive mass and cost accounting, time and energy at matched operating conditions, and controls separating FEC from the other electrolyte changes.

## Provenance and replay

C. E. L. Foss et al., [Anodes for Li-ion batteries prepared from microcrystalline silicon and enabled by binder’s chemistry and pseudo-self-healing](https://doi.org/10.1038/s41598-020-70001-5), *Scientific Reports* (2020), [open article and figures](https://pmc.ncbi.nlm.nih.gov/articles/PMC7413325/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived pixel intervals from Figures 2a and 3a and new calculations. The source XML and images are excluded. Save the XML as `foss.xml` and the two original `41598_2020_70001_Fig{2,3}_HTML.jpg` files as `foss2.jpg` and `foss3.jpg`. SHA-256 checks precede extraction. The analysis is retrospective.

```sh
python3 -B throughput.py
python3 -B test_throughput.py
FOSS_SOURCE=/path/to/files python3 -B test_throughput.py
```

Offline checks use only the Python standard library. Source replay requires Pillow. Add `--write` to `throughput.py` to regenerate outputs.
