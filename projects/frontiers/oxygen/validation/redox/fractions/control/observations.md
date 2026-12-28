# What can the measurements actually decide?

[Decision](README.md) · [Kinetic assumptions](bound.md) · [Patent records and source checks](claims.md)

Evidence levels differ. The published papers provide measured curves and one source workbook. The patent examples below are reported numerical observations without raw traces, independent replication, randomization or lot-level uncertainty here. All rule choices were made with access to the outcomes. The replay uses only earlier readings in each prediction. It is a retrospective challenge.

## Does a flat Li trace justify stopping?

The [replay](replay.csv) compares the last-pair bound, the same bound subject to the prefix checks, a fitted pseudo-second-order curve (PSO), and observations against a fixed final reading H. The three-sample bound is also reported where equally spaced data exist. The [summary](summary.csv) records first qualifying times among sampled points strictly before H, with blanks for none. For the PSO comparator regress t/F(t) on t using all positive times observed so far, requiring positive slope and nonnegative intercept. Divide the latest measured value by the fitted value at H. Ratios above one are preserved. Two observations fit any line exactly. For held-out observations use independent endpoint boxes to stress the denominator. The error widths below are deliberately chosen stress levels, not measured confidence intervals.

| Quantity | °C | H, min | Error ± | First observed ≥95%, central / lower | PSO | Last pair | Pair after veto |
|---|---:|---:|---:|---|---:|---:|---:|
| Dissolved Li, mM | 70 | 60 | 1 | — / — | 45 | — | — |
| Dissolved Li, mM | 90 | 60 | 1 | 30 / 30 | 30 | 20 | — |
| Li uptake, mg/g | 160 | 240 | 0.1 | 20 / 20 | 60 | — | — |
| Li uptake, mg/g | 200 | 240 | 0.1 | 20 / 20 | 60 | 120 | 120 |
| Li uptake, mg/g | 220 | 240 | 0.1 | 40 / 80 | 80 | — | — |

* **Hartmann et al.**, [JES 169, 070516 (2022)](https://doi.org/10.1149/1945-7111/ac7ef0). [Previous extraction, credit and conditions](../evidence.md), [Fig. 2 values](../hartmann_kinetics.csv). One phosphate buffer contact on a Li-rich oxide. Treat solution concentration as proportional to release, assuming representative aliquots, constant liquid per powder and negligible evaporative loss. T = 2600 mM is a scale assumption from nominal 1.14 Li per roughly 89 g/mol at 200 g/L. The [90 °C veto](bound.md) holds over a much wider range. At 70 °C PSO predicts 98.14% at 45 min with transformed R² = 0.988. The reading is 94.30%. Omitting the disputed 5 min point gives 96.12% predicted, still high. Even at ±1 mM, the observed ratio spans 92.94–95.67%, so that particular failure is nominal only. The 90 °C last-pair failure is much larger, 96.94% versus 78.70–80.68%. The guard rejects later genuinely high readings too. Flags show a conflict between kinetics and readings under the chosen bounds, without identifying the source of error.
* **Panpan Xu et al.**, [Nature Communications (2024)](https://doi.org/10.1038/s41467-024-53731-2), [index](https://scispace.com/papers/proton-exchange-induced-reactivity-in-layered-oxides-for-6l2r5ebgnvhv), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Reformatted Fig. 6a,c source data](xu.csv), equations 7–8. Hydrothermal **relithiation** of Li-deficient NCM in LiOH measures the opposite direction of transfer. This is a shape challenge only. The authors already report near completion in 60 min. Their uptake is per degraded positive material mass. The workbook's t/q column agrees with the uptake values within printed rounding. It adds no independent validation. The stress cap of 100 mg/g is deliberately loose. With a hypothetical 10 mg/g cap the 220 °C pair can qualify at 120 min. No such ceiling is established here. At 200 °C the 80 min central value exceeds the 240 min value even allowing ±0.10 at both times. The full trace then violates the monotone model despite the earlier guarded 120 min pass. A high R² in t/q space does not identify surface chemistry. Indeed q = q∞t/(θ+t) exactly equals a mixture of irreversible first-order curves with rate density θ exp(−θk), θ > 0.
* **Pritzl et al.**, [JES 166, A4056–A4066 (2019)](https://doi.org/10.1149/2.1351915JES), [index](https://scispace.com/papers/editors-choice-washing-of-nickel-rich-cathode-materials-for-25ujs2w3tj), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Figs. 1–2 and accompanying text. Two 20 min room-temperature washes under Ar, 20 g NCM851005 per 100 mL with 65 °C vacuum drying for 4 h between. Slurry pH rose from about 11.3 to 12.2 and 11.1 to 11.6. Equal temperature and one fixed conversion from hydroxide activity to titrated mass would predict a final ratio 10^0.6 = **3.98**. Filtrate LiOH-equivalent amounts 4.6 ± 0.35 and 2.8 ± 0.15 mg/g instead give **1.64**. Even stressing pH by ±0.10 gives a lower ratio 2.51 above the adverse one-SD titration ratio 1.87 (three repeats). The first wash also released 6.4 ± 0.2 mg/g Li₂CO₃, the second had none detected. Carbonate, activity coefficients, drying, slurry versus filtrate and sampling can all matter. This [simple proxy test](pH.csv) does not invalidate calibrated pH control.

## Which wash setting improved a measured cell result?

### Water and time interact in a nickel-rich cathode

Hong and Jang, [US20260062317A1](https://patents.justia.com/patent/20260062317), Examples and Evaluation Examples 1–7, Tables 1–2. [Reported values and recipe coding](hong.csv), [contrasts](hong_effects.csv). A nominal Ni-rich Ni/Co/Mn precursor (appears 93/4/3, malformed Co subscript in the text), Li/TM ≈ 1.05, 750 °C first firing, water wash, 190 °C drying for 12 h. For the four comparisons below the product receives another Li per 100 non-Li metals as LiOH and 680 °C for 16 h. Li metal half cells, 25 °C initial charge/discharge at 0.2C, 4.3–3.0 V with a constant-voltage step, followed by 50 cycles at 1C and 45 °C. The patent already attributes harm to excess water and identifies intermediate surface area and pore limits.

| Example | Water g/g | min | Titrated Li wt% | BET after wash m²/g | Pore volume cm³/g | First q mAh/g | Retention % | Conditional q₅₀* |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E1 | .5 | 5 | .115 | 1.2 | .06 | 216.5 | 95 | 205.675 |
| E3 | .5 | 30 | .109 | 1.4 | .08 | 215.2 | 96 | 206.592 |
| C1 | 1 | 5 | .088 | 2.1 | .17 | 210.5 | 89 | 187.345 |
| C2 | 1 | 30 | .083 | 2.5 | .23 | 209.8 | 87 | 182.526 |

Use q₅₀* = q × retention/100 only if “initial discharge capacity” in Evaluation Example 7 means the Table 2 initial q. If it refers to the start of the hot 1C run, that denominator is missing. The **retention** interaction is directly 3 percentage points, with [1,5] from half-unit printed rounding. The interaction in residual Li is −0.001 percentage point [−0.003,+0.001]. The decrease in residual Li alone hardly discriminates the two timing responses. Washing to ≤0.10 wt% by borrowing a threshold from another grade would select the lower-performing pair here. The application's own claim 11 instead specifies about 0.10–0.20 wt%.

The **derived** q₅₀* time contrasts are +0.917 and −4.819 mAh/g. The first spans zero after rounding. Their difference +5.736 spans [+1.2925,+10.1795] under independent adverse ±0.05 mAh/g and ±0.5 percentage point rounding. Replacing E1 with E2 gives +5.926. E2 repeats the same nominal second Li dose in the text despite an “except” clause. Do not count this as a verified replicate. The Table 1 discussion cites nonexistent C5 and groups C4 inconsistently. Use the individual C4 recipe and later discussion for the coated comparison. This ambiguity does not assign C4 to the main four rows.

To translate a contrast to delivered energy per input mass, each q₅₀* needs a factor proportional to dry yield × mean voltage × actual retention denominator / initial q. If each factor differs independently by ±δ from a common factor, an adverse positive contrast P−N after rounding becomes P−N−δ(P+N). Its sign survives only for δ below (P−N)/(P+N). The interaction tolerates **0.1653%**. The reduced-water advantage tolerates **4.10% at 5 min** and **5.62% at 30 min**. These thresholds are deterministic and do not cover uncontrolled formulation or replication error. The source provides neither energy nor process yield here.

C3 has the same reported intermediate metrics as E1 and omits the extra Li at second firing. Retention falls from 95 to 90%. E4/C4 change both dose and time while adding coating precursors and five Li per hundred metals. Treat as separate. An endpoint alone cannot specify the post-treatment.

### Why an Al threshold fails to transfer

Nakayama et al., [US20210066715A1](https://patents.justia.com/patent/20210066715), [Table 1](nakayama.csv), [rule comparison](al_gates.csv). Nominal Li₁.₀₁₅Ni₀.₉Co₀.₀₅Al₀.₀₅O₂. E8 washes E1 fired powder for 50 min at 20 °C with 1200 g/L water loading, filter press to about 5% adhering water and vacuum dries at 150 °C for 10 h. The controls change one wash variable at a time. Coin cells with Li counterelectrode charged at 0.1 mA/cm² to 4.3 V, 1 h rest then discharge to 3 V. Cathode resistance is fitted by impedance at 4.1 V relative to E1 = 100. Avoid inferring practical loading. The stated 75 mg pellet including additives, 11 mm diameter and 100 µm thickness would imply about 7.9 g/cm³.

| Duration | Example | Surface Li wt% | Al probe g/L | First q mAh/g | Relative R |
|---:|---|---:|---:|---:|---:|
| 10 | E24 | .11 | .55 | 198 | 109 |
| 20 | E22 | .08 | .57 | 199 | 107 |
| 50 | E8 | .03 | .59 | 200 | 97 |
| 120 | E23 | .03 | .42 | 196 | 106 |
| 180 | E25 | .02 | .32 | 196 | 95 |

The **three product assays differ**. Surface Li titrates alkali in 10 g made up to 100 mL to a second neutralization point as if all counted as Li. Al maintenance compares Al/(Ni+Co) before and after an extra 30-minute wash at 0.75 water/powder by mass, 20 °C, followed by filtration and redrying. Examples describe molar ratios, claims use mass ratios. The Al probe separately takes 45 g in 36 mL water at 20 °C for 15 min and measures filtrate Al by ICP. None directly measures instantaneous Al removal during manufacture.

Combine >98% Al maintenance, ≤0.10% surface Li and ≤1.3 g/L Al as a baseline screen. This is our combination of thresholds, not a prescribed chronological controller. Its first passing duration is 20 min. Calibrate a second lower Al cutoff midway between the largest-q qualifying duration and its nearest lower qualifying Al reading, 0.58 g/L. The first hit moves to 50 min, +1 mAh/g (rounding intervals touch) and −10 relative resistance units. A fixed 50 min or ≤0.06% Li also gets this answer. Printed Al rounding of ±0.005 g/L leaves only another 0.005 g/L margin at both readings.

Across water dose, in order of increasing water, both screens first accept E19 (201,103) before E8 (200,97). Across temperature the baseline first accepts E16 at 5 °C (197,100), the new one E14 at 15 °C (201,102). Applying the patent's 10–40 °C range already excludes E16. In independent-setting checks with the same E8 wash and **different firing**, the added floor rejects E11 (201,97) and E12 (200,92), both at least as good as E8 on each reported outcome. The tradeoff depends on the value of resistance relative to capacity. There is no demonstrated incremental benefit.

**Material-balance challenge.** Nominal Al inventory is 14.030 g/kg. If E8's probe represents 0.8 L/kg homogeneous liquid, its 0.59 g/L would contain 0.472 g/kg Al, or 3.364%. If this same removal fraction a applied to the maintenance assay and the remaining fraction of Ni+Co were g, the maintenance ratio would be (1−a)/g. Even using 0.585 g/L and 98.5% as adverse print limits around 0.59 and 99%, reconciliation needs at least **1.86% Ni+Co loss** or, with no Ni+Co loss, removal in the other test at most **45.0%** of that inferred from the probe. [Calculation](al_balance.csv). This is a conditional inconsistency of *equating the tests*. Liquid hold, differences in time and liquid loading, redistribution on drying, changing composition or analytical biases can break that equation. It is no evidence that Ni and Co did dissolve by that amount.

### The W probe is also process-specific

Goshima et al., [US12100832B2](https://patents.justia.com/patent/12100832). [Tables 1 and 4](goshima.csv), [screen](w_transfer.csv). The authors already specify the W and B doses and separate extraction ratios. At 5 mol% Co, 0.19% added W and 0.01% added B, E1/E2 have W ratios 55/53% and B 100/97%, relative resistance 68/58. Changing order, wet treatment and thermal history in C6/C7 gives 100/100% W, 72/96% B and resistance 144/125. E5 and C5 both have 53% W and 100% B elution yet resistance 90 vs 122 at B contents 0.17 vs 0.23%. At 15 mol% Co, Table 4 C11 meets the numerical dose and extraction screens but ties the other comparators at 100 on that table's scale. The scales reset by table. Table 1 C1 also places a 60 under B elution despite no added B and blank W elution. Retain the printed row and avoid a mechanistic inference.

The powder is washed **before** the W addition in E1. The W assay is a later standardized challenge of retained material. A 95% share of what water would remove over a particular duration has a different numerator, denominator and chemical environment. It cannot be compared directly to the patent's 60% W limit.
