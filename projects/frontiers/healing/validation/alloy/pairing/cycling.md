# What can fifty discharges establish without all fifty voltage curves?

[Main results](README.md) · [Reading positions](cycle.py) · [Original sources](sources.md) · [Kitaba et al.](https://doi.org/10.1021/acsami.5c11621) · [Supplement](https://doi.org/10.1021/acsami.5c11621.s001)

**The FG cell has a demonstrable cumulative energy advantage over one of its two controls under the nominal mass accounting.** It also loses too much output over fifty discharges to support 300 Wh/kg on average. The first conclusion compares observed cells. The second tests an external target. Neither estimates a population mean.

## The comparison

The authors studied partially fluorinated graphene (FG) with Si and Li₆PS₅Cl. The three tested NMC811 full-cell variants use the same nominal amount of Si and positive active material. Cycle 1–2 is at C/20, then C/10. Measure the centers of 150 circles in [Fig. S21](points.csv) and check against the independent axis in [Fig. 7b](counterparts.csv). Both graphs show the same series. Their maximum discrepancy after conversion at 22.93 mg/cm² is 0.0352 mAh/cm². The source describes 36%, 9% and 40% retention. Those numbers match cycle 50 divided by **cycle 3**, the first C/10 test. The corresponding cycle 1 ratios differ substantially.

| Negative | Nominal negative film mg/cm² | Charge over 50 mAh/cm² | Cycle 50 / cycle 3 | Cycle 50 / cycle 1 |
|---|---:|---:|---:|---:|
| Plain Si | 2.108 | 48.60 | 35.83% | 22.64% |
| Si and sulfide | 3.514 | 41.55 | 8.94% | 6.62% |
| Si, sulfide and FG | 3.820 | 79.77 | 40.00% | 28.80% |

The [series totals](cycles.csv) refer to areal discharge. They do not imply a round-trip efficiency. The cell masses are computed from the recipe and nominal disc area. In the strictest comparison use only both coatings, including $22.93/0.75$ mg/cm² for the positive. Adding the same positive inert mass to both devices reduces the mass penalty of FG because that negative is heavier. We also check the actual test pellet recipe of 100 mg on a 10 mm disc and a separate projection with foil and an extended solid sheet.

## Conservative comparison on energy

For electrodes A and B denote cumulative discharge through a chosen cycle by $Q_A,Q_B$ in mAh/cm² and full dry masses on the same area by $M_A,M_B$. For voltages within $[V_l,V_h]$, the ratio of cumulative specific energies satisfies

$$
R\ge \frac{V_l Q_A^- M_B}{V_h Q_B^+ M_A}.
$$

Equality can be approached with extreme constant potentials if only the limits are known. The actual discharge profiles have more structure. Choose $V_l=2.4$ and $V_h=4.2$ V, the reported operating limits. On the S21 plot the span of four mAh/cm² is 493 vertical pixels. Allow every FG point to move down four pixels and every other one up four.

| Relative to Si and sulfide | First cumulative win | Lower ratio at cycle 50 | Extra FG mass to erase lower bound |
|---|---:|---:|---:|
| Count both films | 47 | 1.0252 | 0.867 mg/cm² |
| Also count the nominal test separator | 45 | 1.0324 | 5.246 mg/cm² |
| Use the hypothetical thin stack | 46 | 1.0266 | 1.147 mg/cm² |

For the first row $Q_A^-=78.150$ and $Q_B^+=43.172$. The threshold for the ratio of capacity-weighted mean voltages to give A the lead is 0.5574. The operating limits alone guarantee at least 0.5714. With independent symmetric relative mass allowances $u$ the worst ratio is multiplied by $(1-u)/(1+u)$. The guarantee disappears at $(R-1)/(R+1)=1.2444\%$ using the displayed lower bound before rounding. [Per-cycle calculations](duty.csv) · [Exact crossing rules](thresholds.csv)

Five pixels of total vertical error still leave a lower ratio of 1.0104 in the films-only case. The fifth pixel accommodates independently moving both ordinate ticks by one pixel plus four on the point, since the interpolated quantity is monotone in both ticks for interior points. A uniform allowance of 5.71 pixels consumes almost all the advantage. A **negative allowed error** in the output table means no guaranteed ordering even at zero error. Relative to plain Si the lower ratio is only 0.845 with four pixels. These endpoints do not prove a loss either. The mass and voltage assumptions matter more here than one more digit of precision in reading a graph.

## Absolute energy check

Across fifty full discharges even the largest five-pixel upper reading totals only 81.8013 mAh/cm². At the 4.2 V ceiling this permits 22.905 mg/cm² for a 300 Wh/kg average. At nominal 25.0385 mg/cm² just for NMC and Si, the upper bound is **274.43 Wh/kg**. Counting both films gives at most 199.79. Including the pellet gives at most 42.49. With 5% lighter active masses alone the result remains below 289. These are gross discharge bounds at this schedule. [Other horizons](lifetime.csv)

This evidence comes from one published series with nominal masses and no independent cycler logs. Unreported electrode weight differences, load changes or truncated records could alter the comparison. To verify it directly, use paired dry weights and the simultaneous $I,V,t$ record for every discharge including formation. Compare cumulative discharge energy over a fixed schedule, report charge energy separately, and log failed cells, cell voltage, temperature, pressure, and individual electrode potentials. A small, preselected set of voltage curves cannot supply data on all cycles.

## Can separate half-cells predict the full-cell ranking?

The failure mode matters to the [design model](methods.md). Reconstruct the first NMC811 composite return against In–Li in Fig. S20a and the three negatives after 6 mAh/cm² in Fig. S12. Take the maximum common discharge down to a 2.4 V terminal limit. Keep all three negatives at their measured loadings. The independent test in [compare.py](compare.py) merges both knot sequences and finds a linear crossing on the first limiting segment.

Use the 22.93 mg/cm² active loading from Figs. 7b and S21. With unchanged half-cell profiles, calculated FG energy 9.504 mWh/cm² is 2.10% below the 9.708 obtained from Fig. 7a. Mean absolute voltage error over common discharge is 52 mV. This seemingly good match hides a large state discrepancy. The actual positive supplied only 184.95 mAh/g or 4.241 mAh/cm², short of both the 195.9 mAh/g NMC half-cell input and the 6 mAh/cm² negative test. It also hides a ranking reversal.

| Negative | Estimated mAh/g | Fig. 7b first mAh/g | Estimated Wh/kg positive | Fig. 7d–f C/20 Wh/kg positive | Energy error |
|---|---:|---:|---:|---:|---:|
| Plain Si | 124.87 | 104.9 | 410.57 | 320.38 | +28.15% |
| Si and sulfide | 126.53 | 112.2 | **417.41** | 372.27 | +12.13% |
| Si, sulfide and FG | 125.99 | 132.5 | 414.48 | **420.24** | −1.37% |

The d–f plots are rate comparisons. Assigning them the same area loading is an explicit transfer assumption. The FG values of 126.94 in panel a, 132.5 in b, and approximately 127.3 read from f are distinct observations. Use the left comparison for charge and the right one for energy. Do not treat the difference across panels as precision or variance.

[tests.csv](tests.csv) and [transfer.csv](transfer.csv) also show two alternatives to unchanged curves on each side. Skip a leading amount equal to the missing charge or multiply the charge axis by the full-to-half input ratio. These guesses do not reproduce a partial lithiation experiment. Shifting both profiles drops the FG estimate to 7.827 mWh/cm². Thus neither a good fit on FG alone nor matching integrated input can justify transporting the half-cell potential curves to another architecture.
