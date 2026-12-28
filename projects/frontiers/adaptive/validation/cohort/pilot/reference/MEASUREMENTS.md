# Source, units and verification

[Measured result](README.md) · [Access declaration](PLAN.md) · [Conditional deadline](AUDIT.md)

## Primary records

1. Karsten Propp, Monica Marinescu, Daniel J. Auger et al., [Multi-temperature state-dependent equivalent circuit discharge model for lithium-sulfur batteries](https://doi.org/10.1016/j.jpowsour.2016.07.090), *Journal of Power Sources* 328 (2016) 289–299. [Cranfield full text](https://dspace.lib.cranfield.ac.uk/bitstreams/989adfab-8556-4403-ac4c-f8d560d3dd28/download). Read sections 5–6, Figure 4, Table 1 and the discussion of the low plateau. The authors report precycled OXIS Energy 3.4 Ah long-life pouches, Maccor 4000, a controlled chamber, four temperatures, mixed 290, 1,450 and 2,900 mA tests, ten-minute rests and a 1.5 V termination. The work identifies an equivalent circuit. It already discusses the weak dependence of resting voltage on state in this regime. We are testing achievable charge discrimination under explicit observation masks, without re-fitting the model.
2. Daniel J. Auger, Abbas Fotouhi and Stefano Longo, [Parameter identification data from 'Multi-temperature state-dependent equivalent circuit discharge model'](https://doi.org/10.17862/cranfield.rd.3507737), Cranfield University, [repository](https://dspace.lib.cranfield.ac.uk/handle/1826/22391), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We used the eight MAT files named in [manifest.csv](manifest.csv), retaining their original filenames, bitstream URLs, byte counts and SHA-256. Transformations comprise sign convention, pulse and rest indexing, charge integration, interpolation, differences, comparison statistics and a new plot. The authors did not perform this analysis. No endorsement is implied.
3. Comparator only. [Zhang et al.](https://doi.org/10.1016/j.electacta.2016.10.032), [six prior constraints and audit](../../../physical/sources.md). The experiments involve a different protocol and some common authorship across the cited studies. Check [prior pulse and second-discharge analysis](../../../physical/), including [Knap et al.](https://doi.org/10.1149/07401.0095ecst) and [Maurer et al.](https://doi.org/10.3390/wevj9020034). The parent [Capkova](../) analysis estimates clock variability on other records. The present charge contrasts are derived from different data.

We also reviewed [Knap et al., reference performance testing](https://doi.org/10.1149/2.0121809jes) and [Gohari et al., ageing](https://doi.org/10.3390/su13169473). The former describes 15-minute rests followed by discharge, but its Figure 1 panels do not resolve the 1 C then 0.2 C sequence over varied rest durations required here. Its nominal-cycle resets are another possible control on starting history. The latter examines cycling and storage ageing. We found no verified multi-specimen, discharge-after-cutoff replication of the Zhang schedule among the material reviewed. The screening is selective.

## Access order and corrections

The preliminary check covered Cell 1 at 30 °C and saw broadly similar late recovery voltages despite intervening discharge. We wrote [PLAN.md](PLAN.md) before retrieving the other seven files. This local chronology is not an independently time-stamped registration. The exact pulse program and observed first file informed the check. The full manuscript and its Table 1 were checked after inspecting the files. The registration's ancillary 2.9/3.4 ratio anticipated that 2.9 might represent a rated Ah value. **The paper reports 3.4 Ah pouches. The 2.9 is a pulse current in amperes.** We kept the numerical scaled cuts in [limits.csv](limits.csv) as sensitivity only. They have no rating interpretation. The checks using entire piecewise linear segments, maximum index differences of one or two, charge counting against Table 1 and the plot's particular witness are exploratory.

## What was computed

* Use the column vectors `t, I, V` in source order, seconds, A and V. Require strictly increasing finite clocks, unidirectional recorded current and zero idle samples. Change sign to discharge-positive. Take contiguous runs exceeding 0.05 A. Check proximity within 0.01 A to the three stated current levels, durations near 30 s for nonterminal runs and idle spans within 0.1 s of 600 s. The last loaded sample is 1.50003815 V in all eight records. As stored, there is no observed sample below 1.5 V. The final high pulse is abbreviated and lasts at least 13 s. The physical cutoff instant has not been independently confirmed. All pulses qualify for the five-second control.
* From the final idle reading preceding each high pulse measure remaining mAh to file end. The final idle readings after termination carry zero current. The trapezoid estimate is `sum[(i_n+i_(n+1))*(t_(n+1)-t_n)] / 7.2` in mAh. Also store left- and right-step sums. Under the conditional assumption that current lies between adjacent readings throughout every sample interval, pointwise min/max rectangles bound the integral. These bounds include uncertain transitions and small within-step changes. They exclude unrecorded spikes, current bias and clock errors. Endpoint gaps between two remaining-charge intervals $[l_i,h_i]$ can range from $\max(0,l_1-h_2,l_2-h_1)$ to $\max(h_1-l_2,h_2-l_1)$. [Whole files](totals.csv) · [465 remaining-charge records](windows.csv).
* For cross-cell comparisons at each temperature, define the index as position among high pulses, starting at one. The last rest voltage is the final idle reading. The full rest vector uses linear interpolation from the first idle timestamp after the middle pulse at offsets 0, 1, …, 599 s. The `loaded` vector appends the next pulse sampled from its first active timestamp at 0, 1, …, 5 s. This extra information is acquired *after* the target window begins. It estimates remaining charge from the same origin, including those first five seconds. The `curve` sensitivity uses the last voltage and the maximum difference of the piecewise linear curves on the common 0–599.98 s domain, tested at every knot of both curves and the endpoint. The `curve_load` version adds the continuous 0–5 s high-pulse segments. It tests interpolation between data, with no claim of a bound on the unrecorded waveform.
* Let $v_1,v_2$ be two observation vectors. The least symmetric independent component error permitting a common record is $\|v_1-v_2\|_\infty/2$ by the triangle inequality and the midpoint construction. For the continuous piecewise linear check the same argument uses the pointwise midpoint. Observation tolerances are on **supplied features**, not a generative error model on sampled raw data. [radii.csv](radii.csv) stores 15,795 half-distances rounded to integer nV for replay. A missing pulse count allows all cross-cell pairs at the same temperature. Matching counts forces the diagonal. An index gap of two allows two reports each wrong by one.
* At any given tolerance, [cases.csv](cases.csv) lists the number of compatible pairs and the largest observed charge separation, plus both transition bounds for that witness and the largest lower bound over all compatible pairs. Empty comparisons have blank gaps. The maximum has a direct implication. Any estimator without cell identity or extra features must give the same answer at a common record. Its absolute error in one world is at least half the separation. The contradiction is sharp for the pair. This **lower bound** on ambiguity does not include all possible batteries or even same-cell alternative histories. [limits.csv](limits.csv) inverts the test at a requested separation by taking the smallest half-distance among pairs with a strictly larger charge gap. No interpolation between temperature arms. No statistical independence across overlapping windows.

## Integration cross-check

[capacity_check.csv](capacity_check.csv) compares the two totals, including an exploratory reconstruction using one second per row. For instance, in Cell 1 at 30 °C the first nonzero current occurs at 10.032 s, and the last sample of this pulse is at 39.990 s. The next idle value is at 40.002 s. There are 31 active records within roughly 30 s. The difference between counting and integrating accrues at many transitions. In one file (Cell 1 at 50 °C) neither method reproduces Table 1 to 0.01 Ah rounding. This is an agreement check, not evidence of the original calculation or a diagnosis of sensor error.

## Reproduce

Run from this directory. Python 3.12.14 standard library suffices for the supplied results, independent mathematical checks and SVG. The pulse analysis reads derived tables. The graph solver reads the parent deadline table only for comparison. Source-specific checks use the surrounding repository.

~~~sh
python3 -B test_reference.py
~~~

For optional replay with NumPy 2.3.5 and SciPy 1.17.0, provide an external directory. The downloader only requests missing files, one at a time, from the pinned archive and verifies their SHA-256. The eight files total less than 5 MB.

~~~sh
export F20_MIXED=/path/to/external/cache
python3 -B extract.py "$F20_MIXED" --download
python3 -B test_reference.py
~~~

To regenerate, use a separate copy and add `--write` to the corresponding commands below. The default verifies the committed values. Scripts do not write to the archive.

~~~sh
python3 -B extract.py "$F20_MIXED"
python3 -B matching.py
python3 -B illustrate.py
python3 -B audit.py
python3 -B adversary.py
python3 -B bracket.py
python3 -B boxes.py
~~~
