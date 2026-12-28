# Discharge rate, energy retention and voltage at equal delivered charge

**Working paper · A46–A50 · 28 December 2026**

[Analysis plan at 3fd5243](https://github.com/JaredVogler2/Battery_Agent/blob/3fd5243/projects/ageing/RATE_VISIT_PLAN.md) · [Current and temperature supplement](thermal.md) · [Source, license and reproduction](../../projects/ageing/REPRODUCE.md#matched-discharge-rates)

## Abstract

In six Samsung 30T histories, nominal 2C discharge energy first fell below 80% of its own reference **75–113 cycle labels earlier** than 0.5C discharge energy. Observations were paired within 287 diagnostic visits. At the last visit of each history, 0.5C energy retention exceeded 2C retention by 1.58–4.34 percentage points. Only three of those final differences stay positive under independent ±24 mA and ±2 mV errors at every reading. A comparison using exactly 1.50 Ah of discharge provides a more consistent observation. In all six histories, the gap between mean 0.5C and 2C voltage increased by at least 95 mV even under the error model. A straight line in nominal discharge current overpredicts mean 1C voltage beyond the same allowances at 133 visits. These results concern the available energy under a specified diagnostic load. The fixed order of the checks prevents attributing the trends solely to current.

![Final energy retention gap and growth of voltage difference with measurement envelopes](rate-gaps.svg)

*Figure 1.* The error intervals are deterministic sensitivity bounds. Cases identify six separate histories, each with its own reference and final date. [Generator](figure.py) · [Panel A](../../projects/ageing/results/rates_retention.csv) · [Panel B](../../projects/ageing/results/rates_contrast.csv)

## 1. Question and prior work

The [1C study](../window-transfer/) found that energy and charge thresholds need not coincide. Does the difference arise solely because a faster discharge ends sooner, or does the voltage also change over the same delivered charge? Existing work addresses [usable versus mobile lithium capacity](https://scispace.com/papers/understanding-the-different-aging-trends-of-usable-capacity-4ivz00wbua?utm_source=chatgpt&utm_medium=tool), [resistive and capacitive contributions to losses](https://scispace.com/papers/an-efficient-and-chemistry-independent-analysis-to-quantify-4mc8d33jcq?utm_source=chatgpt&utm_medium=tool) and [multirate reference tests](https://scispace.com/papers/effects-of-temperature-and-mechanical-load-on-li-ion-battery-p1udd4sm9p63?utm_source=chatgpt&utm_medium=tool). These comparisons are based on abstract excerpts. Here we test fixed-charge voltage changes and interpolation across rates, quantify the effect of measurement uncertainty and keep the visit order explicit. We make no claim of priority or identification of a degradation mechanism.

## 2. Matching the schedules · A46

[Original 1C manifest](../../projects/ageing/duque.tsv) · [Additional files](../../projects/ageing/duque_rates.tsv) · [Archive reader](../../projects/ageing/scripts/duque_rates_source.py) · [Data extraction](../../projects/ageing/scripts/rate_extract.py) · [File audit](../../projects/ageing/results/rates_audit.csv) · [Matched schedules](../../projects/ageing/results/rates_visits.csv)

Use the authors' MATLAB discharge extracts from nine ZIPs. Match tests by case, schedule folder, chronological order and filename cycle. Check that each textual description ends in the same cycle label. The [test description](https://borealisdata.ca/api/access/datafile/646538) identifies the second initial 0.5C test as the capacity reference. Its prose mentions two 2C discharges, but Table I and complete extracted schedules have one. Discharges labeled b come later, following a drive block. We keep them out of the initial rate comparison.

| Accounting step | Result |
|---|---|
| All selected exports | 1,135 at 0.5C, 289 at 1C and 289 at 2C |
| Distinct current, voltage and elapsed-time arrays | 1,712. CC #2 a and a1 coincide despite different file hashes |
| Schedule folders | 291. BCNP1s folder 189 lacks 1C, NEGPulse 1120 lacks both higher rates and CC 1908 lacks 2C |
| Complete by labels | 288. CC folder 220 loses its second initial 0.5C measurement to an interruption |
| Primary comparisons | 287 triplets, 281 after removing six initial references |
| Complete temperature records within the screening range | 282 triplets. Maximum spread of three starting temperatures was 1.998 °C |

Use the last distinct pre-1C half-rate discharge. If the selected repeat is interrupted, omit that visit. Repeat separately using the earliest such discharge. Resolve ties in duplicate labels by keeping a. There are 564 b exports outside the comparison. Seven half-rate files have wall-clock discrepancies over 60 s, including four with negative elapsed increments and counter jumps. One other b trace has a repeated elapsed timestamp. Twenty-four b files contain zero current before discharge. Discard these records for integration comparisons. The 60 s wall discrepancy check accommodates minute-only timestamps. Eight timestamps with dates alone are read as midnight. No two distinct retained measurements overlap within case.

Currents are nominally 1.5, 3 and 6 A. Among eligible a, 1C and 2C tests the largest sampled deviations are 6.5, 6.0 and 6.4 mA. Terminal voltages are within 0.2 mV of 2.5 V. Use right-endpoint current magnitude $I_i$ and voltage $V_i$ over elapsed intervals $h_i$ in hours. Sum $h_i I_i$ for Ah and $h_i I_i V_i$ for Wh, starting with the first measured timestamp. Compare to first minus last counters and to trapezoids on current and instantaneous power. Right-endpoint discrepancies from counters were at most 0.00407 Ah and 0.01442 Wh. All 289 original 1C electrical traces and integrals match A42.

The median gaps between the end of one discharge and start of the next were 1.67 h and 1.69 h, including intervening charging. Three schedules had a gap over 4 h. BCNP1s #454 reached 75.14 h, CC2 #1879 reached 54.46 h and RESTPulse #223 reached 4.66 h. The **compact** sensitivity, added after inspecting times, excludes these three.

## 3. When does each diagnostic fall below 80%? · A47

[All events, dates, prior visits and confirmations](../../projects/ageing/results/rates_life.csv) · [Analysis](../../projects/ageing/scripts/rate_visits.py)

Normalize each rate and quantity by its first matched measurement. The event is the first of two successive retained measurements strictly below 80%. Report the 1C filename cycle of the corresponding visit for every rate. These labels include intervening tests. They are neither fast-charge counts nor continuous crossing times.

| History | Visits | 0.5C Wh / Ah event | 1C Wh / Ah event | 2C Wh / Ah event | 2C energy lead over 0.5C |
|---|---:|---:|---:|---:|---:|
| BCNP1s | 50 | 1204 / 1316 | 1091 / 1316 | 1091 / 1316 | 113 |
| BOOST | 52 | 1310 / 1423 | 1235 / 1385 | 1198 / 1423 | 112 |
| CC | 50 | 1348 / 1498 | 1273 / 1423 | 1235 / 1385 | 113 |
| CC2 | 51 | 1204 / 1354 | 1129 / 1279 | 1091 / 1279 | 113 |
| NEGPulse | 47 | 1048 / 1208 | 973 / 1048 | 973 / 1048 | 75 |
| RESTPulse | 37 | 785 / 785 | 710 / 785 | 673 / 748 | 112 |

Energy leads charge in 17 of 18 comparisons, with one tie and no censored primary pair. NEGPulse 0.5C charge falls to 79.47% at label 1085, recovers to 81.94% at 1133 and first qualifies at 1208, confirmed at 1245. A single low reading would give a different conclusion.

The 2C energy lead over 0.5C persists across all six cases using the second reference, the first half-rate measurement, complete temperature records, both valid repeats required, compact visits, counters or trapezoids. Requiring adjacent original folders also preserves the lead. The gap is sensitive to procedure. The first half-rate variant gives 112–263 labels. At CC2 #1054 the 2C counters give 79.9915% energy versus 80.0084% by right endpoints, shifting the first confirmed crossing by one visit. These are observed comparisons. The A45 error guarantee on the original 1C histories does not transfer automatically to these rate pairs.

## 4. Where did the energy difference arise? · A48

[Components in Wh](../../projects/ageing/results/rates_parts.csv) · [Normalized contributions](../../projects/ageing/results/rates_retention.csv)

Let $Q$ be total charge and $W(x)$ the work delivered by charge $x$, interpolating cumulative Wh linearly. For a single visit, compare the low and high rates through $x=\min(Q_L,Q_H)$. Their total difference equals $W_L(x)-W_H(x)$ plus the signed energy on the remaining tail. The mean change from the initial to final visit in the shared portion was +0.158 Wh. Individual changes in the tail ranged from −0.110 to +0.133 Wh. Both the common length and its voltage profile change with age.

A second decomposition explains **normalized retention**. For rate $r$ and visit $t$, write $E_{rt}=W_{rt}(Q_{rt})$ and $b_r=\min(Q_{r0},Q_{rt})$. Split the lost energy fraction into

$$
S_r=\frac{W_{r0}(b_r)-W_{rt}(b_r)}{E_{r0}},\qquad
T_r=\frac{E_{r0}-W_{r0}(b_r)-E_{rt}+W_{rt}(b_r)}{E_{r0}}.
$$

By subtraction, the low minus high retention difference equals $(S_H-S_L)+(T_H-T_L)$. The retained spans $b_r$ may differ by rate. This identity was added as an explanatory breakdown. The tail can be negative if the later discharge is longer.

| Final visit | Ah gap, points | Wh gap, points | Wh bounds | Shared contribution | Tail contribution |
|---|---:|---:|---|---:|---:|
| BCNP1s | −0.39 | 1.62 | −0.97 to 4.27 | 2.04 | −0.42 |
| BOOST | −0.56 | 1.58 | −0.99 to 4.20 | 2.17 | −0.59 |
| CC | 0.28 | 2.49 | −0.13 to 5.18 | 2.28 | 0.21 |
| CC2 | 0.96 | 3.62 | 1.00 to 6.30 | 2.75 | 0.87 |
| NEGPulse | 2.38 | 4.34 | 1.71 to 7.04 | 2.11 | 2.23 |
| RESTPulse | 1.62 | 3.50 | 0.78 to 6.29 | 2.02 | 1.48 |
| Equal-case mean | 0.71 | 2.86 | | 2.23 | 0.63 |

For bounds use the [A45 extrema](../window-transfer/order.md) at the observed discharge endpoints. Form each lower retention with a low numerator and high denominator and reverse for the upper bound. Subtract opposite endpoints between rates. Use ±24 mA and ±2 mV per reading as scenarios from the original four-cell protocol, extended to all six. They do not cover arbitrary missed samples or changed discharge controllers. The Wh gap is positive in 268 of 281 later visits but only 32 exclude zero in that direction. Only three of the six final Wh gaps exclude zero. All six Ah intervals include zero. The split into shared and tail contributions is nominal.

## 5. Fixed delivered charge and moving endpoints · A49

[Prefix bounds](../../projects/ageing/results/rates_prefix.csv) · [Algorithm](../../projects/ageing/scripts/charge_prefix.py) · [Visit contrasts](../../projects/ageing/results/rates_contrast.csv)

At $x=1.50$ Ah let $U_r=W_r(x)/x$ and $D=U_L-U_H$. Compare $D_t-D_0$ using the same $x$ in all four traces. This removes the change in the length of the averaging interval. Delivering equal Ah does not fix the starting state of charge or subsequent electrode stoichiometry.

**Bounding work.** With $a=0.024$ A and $e=0.002$ V, let $l_i=h_i(I_i-a)$ and $u_i=h_i(I_i+a)$. Verify positivity and require $x\le\sum l_i$. A possible final interval $k$ satisfies

$$
\sum_{i<k} l_i \le x \le \sum_{i\le k} u_i .
$$

Give every earlier interval its lower charge. The last interval contributes any amount from zero to $u_k$ because only part of it need be used. To minimize nominal work allocate the remaining Ah to the lowest voltage first, up to $u_i-l_i$ on earlier intervals and $u_k$ on the last. An exchange of charge from higher to lower voltage can only improve the minimum. Reverse the order for the maximum. Take extrema over $k$ and add the independent voltage uncertainty $\pm ex$ to work. This gives sharp bounds for the piecewise constant sampling model without assuming monotone voltage. A knot shared by two representations gives the same work. All 3,435 extracted prefix requests have guaranteed support.

Use opposite interval endpoints for each subtraction and expand contrast bounds by $10^{-7}$ V for numerical rounding. All 281 later visits have a larger nominal $D$ than the reference. In 238 the lower bound on growth exceeds zero. The six final increases span 114.68–179.67 mV, with the smallest lower bound 95.09 mV. Thus a change solely in discharge length cannot account for the difference. Case temperatures at the 1.50 Ah point were 6.44–8.31 °C higher at 2C than 0.5C on the six final tests. Heat, order and electrochemical history are plausible contributors.

| Delivered charge | Final mean growth | Later increases beyond errors | Mean absolute 1C prediction error | 1C line excluded |
|---|---:|---:|---:|---:|
| 0.75 Ah | 152.28 mV | 254 / 281 | 8.86 mV | 166 / 287 |
| 1.00 Ah | 146.39 mV | 250 / 281 | 9.67 mV | 159 / 287 |
| 1.50 Ah | 137.34 mV | 238 / 281 | 10.61 mV | 133 / 287 |

All six final increases remain positive under the error model at each prefix. At 1.50 Ah, removing the long between-test gaps changes mean final growth to 127.70 mV. The CC2 final growth changes from 179.67 to 121.80 mV when its last usable visit shifts back. Requiring valid temperatures and starting agreement within 2 °C gives 137.24 mV across six cases, using 282 visits including six references. The second reference and first half-rate variants give 133.16 and 137.16 mV. All retain six robust final increases.

## 6. Does linear interpolation work? · A50

[All summaries and case counts](../../projects/ageing/results/rates_summary.csv) · [Model checks including temperature](thermal.md)

For the nominal currents the chord predicts $U_1=(2U_L+U_H)/3$. Weight each case equally after averaging over visits. At 1.50 Ah the mean signed observation minus prediction is −10.59 mV and the maximum absolute difference is 39.47 mV. All 133 interval exclusions are overpredictions, none at the initial visit, five at the final visit. One exclusion is close. For NEGPulse #1395 the least possible overprediction is about 0.022 mV under the stated bounds. These counts concern a strict zero-error hypothesis. An engineering tolerance would require a separate decision.

The nominal model is also sensitive to procedure. At 273 primary visits with a distinct usable first half-rate repeat, the first minus second mean voltage at 1.50 Ah ranges from −74.34 to +9.33 mV. Using the first available half-rate test throughout, including single-test folders, yields 169 exclusions in 286 comparisons. A [broader current model](thermal.md) still fails at 112 primary visits.

**Decision.** Retain matched-charge and whole-discharge results separately when comparing rate performance. The fixed prefix reveals consistent voltage changes that the endpoint retention differences do not always resolve. The next controls are repeated 1C measurements bracketing each comparison, varying the test order independently and separately calibrating temperature and current. The present experiments do not identify an intrinsic resistance change, prove a benefit from changing a charge profile or show that 2C operation caused faster ageing.

## Data and terms

Josimar da Silva Duque, Phillip J. Kollmeyer and Mina Naguib, [Fifteen Minute Fast Charge Aging Dataset – Samsung 30T Cells](https://doi.org/10.5683/SP3/UYPYDJ), Borealis, 2023, v2.0 with 2025 update. [README](https://borealisdata.ca/api/access/datafile/880402) · [Description and original protocol](https://borealisdata.ca/api/access/datafile/646538). We use the catalog's [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) for duque_rates.tsv, rates_ CSVs, the adapted tables here and in the supplement, and Figure 1. The source README gives CC BY 4.0. Changes on 28 December 2026 include file identification, duplicate and clock screening, pairing, integrations, bounds, model comparisons and visualization. Preserve attribution, license links, notices and indications of changes. No endorsement by the data authors is implied.
