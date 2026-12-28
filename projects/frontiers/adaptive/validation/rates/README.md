# Can ordinary rate effects look like recovery?

F20 · Independent control study · [Sources and reproduction](sources.md) · [Parent design](../plan.md) · [Earlier two-current proposal](../../prototype/)

**Yes, under the same-start interpretation.** Two published capacity readings from a temperature-equilibrated polymer cell can fit a model in which an extra 25.6 percentage points of charge become available during the longer test. The measurements require no recovery episode. A second clock comparison would expose the ambiguity if the capacities persisted when start times changed.

The measurements are real. Moving the start times is a **conditional replay**. None of the three sources below establishes how *the same partially recovered state* responds to both rates at independently synchronized times. No operating or restart criterion follows from these data.

## What the cells actually did

| Evidence | Result from published figures | What it tests |
|---|---|---|
| [Lan et al.](https://doi.org/10.1002/advs.202400953), thermoresponsive electrolyte, LiFePO₄/Li, Fig. 4b | Five-cycle medians at 0.5 C and 1 C were **140.6 and 119.1 mAh/g**. The gap remains about 14.2–28.8 mAh/g under the image error assumptions. | Ordinary cycling in the chemistry used for F15. Rate, cycle order and charge history can all contribute. |
| Lan, Fig. 5e | At 0.5 C the 6 h recovery trace ends around 89.5 mAh/g. By 24 h the visible curve reaches at least 130.3 mAh/g including image stress. | Recovery at one rate. No matching 1 C series. |
| [Yang et al.](https://arxiv.org/abs/2203.09152), thermoresponsive hydrogel separator, aqueous lithium-ion cells, Figs. 5b and 6c | The 1 C medians bracket two 2 C blocks in cycle order. The first 2 C deficit is above **13.78 mAh/g** allowing monotone drift and image error. The ordinary separator gives over **12.48**. | A similar loss occurs without the thermal switch. The 0.5 C to 1 C contrast here is unresolved under the stated stress. The heating/cooling panel lacks a rate label. |
| [Zhang et al.](https://doi.org/10.1038/srep06272), LiFePO₄/Li, cellulose-supported polymer electrolyte, Fig. 6a | At each rate divide the 60 °C capacity by the 80 °C capacity. The result is **84.1% at 0.5 C and 58.5% at 1 C**. | A control for temperature and rate with the same electrode pair and voltage window. This electrolyte is different and the paper describes thermal equilibration, with no shutdown recovery comparison. |

For a concrete threshold, take 126 mAh/g, 90% of Lan’s rounded 140 mAh/g reference. All five 0.5 C points in Fig. 4b clear it and all five 1 C points fall short, even allowing the image stress. The same pass/fail change occurs between 6 h and 24 h in Fig. 5e. One binary result can therefore be ambiguous. The plotted 12 h endpoint and article text disagree on this threshold. [Audit and limitations](sources.md)

## Why a separate reference at each current can fail

Zhang’s methods specify a three-hour hold at the test temperature, 2.5–4.0 V, and 1 C = 150 mA/g. Here $a,b$ are the capacities at 60 and 80 °C at the slower rate. The corresponding faster values are $c,d$.

| Rate | 60 °C, mAh/g | 80 °C, mAh/g | 60/80, image stress interval |
|---|---:|---:|---:|
| 0.5 C | 115.35 | 137.16 | 80.48–87.87% |
| 1 C | 69.86 | 119.48 | 54.90–62.21% |

A pure temperature multiplier would require $a/b=c/d$. The smallest common absolute error allowance per capacity that permits equality is $(ad-bc)/(a+b+c+d)$, found by equating $(a-e)/(b+e)$ with $(c+e)/(d-e)$. It is **9.50 mAh/g** here. A common additive loss requires $|(d-c)-(b-a)|/4=6.95$ mAh/g. Independent image perturbations still leave at least 6.75 and 4.20 mAh/g respectively. Substituting the separate 80 °C voltage profiles from Fig. 5a also leaves a gap exceeding 21 percentage points. These are tests of two simple corrections. Cell and protocol uncertainty remain unbounded. [Calculations](interaction.csv)

## A clock check that can reject a false recovery

![Same-start and common-target comparisons for a stationary replay](timing.svg)

Measure inventory in percent of each rate’s own reference, which gives the common-inventory model credit for ordinary rate loss. Put $u=100a/b$, $v=100c/d$, $r_s=7500/b$, $r_f=15000/d$, and $g=u-v$. Assume a single continuous nondecreasing inventory $F$ independent of the current. A test stops when its cumulative demand first meets $F$.

**Start together.** At constant currents the plotted 60 °C capacities imply discharge durations of 1.538 and 0.466 h. Hold $F$ at $v$ until the fast stop, then increase it linearly to $u$ at the slow stop and keep it there. Both are first meetings. The minimum recovery speed cap this requires is $g/(a/75-c/150)=23.90$ points/h. A cap of 30 fits across the image intervals and both reference choices. At 25 the central verdict flips with the reference panel. This example can make stationary rate dependence look exactly like rising inventory.

**Align the times when demand would reach 70%.** At the fast stop, demand on the slower trace would already be $70-r_s(70-v)/r_f=64.98$ points. The inferred inventory at that instant is only 58.47. The slower test must already have stopped, contradicting its 84.10 reading. More generally a slower test reaching a common target implies that the faster one also reaches it. Before that target time the faster demand lies strictly below the slower demand wherever both are active. This direction needs no upper recovery speed bound.

**How far apart would the clocks need to be?** For exact readings $u>v>0$, let $D$ be slow minus fast actual stop time. A common inventory with positive speed cap $K$ exists for these two readings precisely when

$$D\ge g/K,\qquad D>g/r_s.$$

The first bound follows from the speed limit. The second keeps the slow demand strictly below $v$ at the fast stop, and holds automatically if the slower test starts later than that stop. A flat–linear–flat inventory through the two stops proves sufficiency. Equality in the second bound would create a premature meeting.

For an intermediate target $v<x<u$, subtract $(u-x)/r_s+(x-v)/r_f$ from the stop separation to obtain the separation of the two scheduled target times. Even with unlimited recovery speed, at $x=70$ the slow target must be **more than 7.14 min later** at central values. A conservative image bound is 4.57 min for Fig. 6a. At $K=50$ the central floor becomes 9.77 min. These are differences of two clocks. [All speed caps](clocks.csv)

With **reported stop times aligned** and independent signed charge errors $e_s,e_f$ added to the reports, the true stop difference becomes $e_s/r_s-e_f/r_f$. For errors below $g/2$ the strict condition would require $e_f(1-r_s/r_f)>g$, impossible. At exactly $g/2$ a constant common inventory at the midpoint fits. This gives an exact 12.81-point error threshold for this replay with fixed reference values and clocks. [Tests](test_rates.py) independently compare these boundaries to the [general solver](../inverse.py).

## An actual disturbance and a missing clock

In Lan supplemental Fig. S15 a single discharge trace crosses a retrospective 3.10 V line **three times**, near 6.94, 11.25 and 41.12 mAh/g. First and last downward crossings differ by 34.18 mAh/g. The trace continues to about 71.23 mAh/g. The 3.10 V line is an analysis example, distinct from the plotted terminal voltage. A voltage rebound alone cannot establish a restored charge inventory.

The shaded disturbance spans about 8.77 mAh/g. If its edges mark the caption’s five minutes exactly, that implies 105 mA/g or about **75 points/h** against a 140 mAh/g reference. The artwork could be schematic and the clock origin is unspecified. This cannot calibrate S11 or identify the actual current. [Pulse audit](pulse.csv)

For an independent validation, the missing data are paired current, voltage, temperature and start/end records at matched recovery ages, plus ordinary cycling and equilibrated controls at both rates. Fix the reference convention before looking at results. A slow pass and fast failure at the same target time outside the combined uncertainty rejects a common inventory. Agreement alone cannot establish one. The tests here use archived data only.

[Readings](readings.csv) · [Grouped capacities](groups.csv) · [Rate and return contrasts](contrasts.csv) · [Reproduction and source audit](sources.md)
