# How much additional discharge could residual sodium supply?

**M06 · 28 December 2026 · Exploratory pouch-cell balance**

[Original core-mass analysis](../../projects/materials/) · [Calculation](../../projects/materials/scripts/sodium_core.py) · [Tests](../../projects/materials/tests/test_sodium_core.py) · [Separate cycling study](README.md)

## Finding

Zhang and colleagues report a rise from 112 to 130 Wh/kg of cell core after treating an oxide cathode with acetic acid. If their supplementary weighing photographs give the denominators for those values, absolute discharge energy rose by **0.826–0.851 Wh**, or 13.3–13.8%. The lighter treated core accounts for part of the 16.1% specific-energy gain.

The nominal acid content can convert at most **0.178 Ah** of residual sodium to a one-electron source under our main mass convention. If this additional charge alone supplied the entire energy gain, it would have to deliver at least **4.65 V on average**. This conditional threshold motivates measuring how the treatment affected voltage over already accessible charge. The available evidence does not establish the pouch-cell cutoff, actual dose or linkage between the photographed cores and the reported energies.

## Sources and what the calculations assume

Tao Zhang, Ji Kong and colleagues, [*Converting Residual Alkali into Sodium Compensation Additive for High-Energy Na-Ion Batteries*](https://doi.org/10.1021/acsenergylett.3c02075), *ACS Energy Letters* 8, 4753–4761 (2023). Zhang and Kong contributed equally. We inspected the [publisher's abstract and supplementary record](https://acs.figshare.com/articles/journal_contribution/Converting_Residual_Alkali_into_Sodium_Compensation_Additive_for_High-Energy_Na-Ion_Batteries/24412418) and the full supporting PDF. We did not review the article body. The original study proposes converting residual sodium compounds to sodium acetate. We test the narrower hypothesis that charge from this acetate accounts for the energy difference without a gain on the common discharge window.

| Evidence | Use and limit |
|---|---|
| Abstract | A 2.0 Ah pouch-cell design, hard-carbon negative electrode and core-specific energies of 112 and 130 Wh/kg. The stated capacity is a rating for this audit. |
| Supplement p. 3 and Table S8, p. 34 | Six positive sheets, 8.5 by 13 cm, 15 mg/cm² per side. The treated positive coating lists 94.2% active material and 2% AC, the abbreviation for acetic acid here. The untreated active fraction is 96.2%. The text's 30 mg/cm² is consistent with counting both sides. |
| Figure S21, p. 24 | Images of the control and treated cores on a balance. Three leading digits give 55.2 and 54.0 g before the remaining decimals. Conservative display brackets are [55.2, 55.3] and [54.0, 54.1] g. These intervals describe truncation, without assessing calibration or sample variation. |
| Figures S2 and S10, pp. 5 and 13 | Residual sodium titration and a separate sodium acetate electrode measurement of 300 mAh/g. Neither is a direct measurement of charge recovered from acetate in the pouch cells. |
| Figures S8 and S15, pp. 11 and 18 | The authors report differences in wetting and impedance. The ordering of the charge-transfer resistance values in the S15 prose conflicts with the bars in panel b and the sentence that follows. We use no resistance values. |

The per-face interpretation gives a check on mass convention. Using Table S8's 8 mg/cm² negative loading, 94.5% hard carbon, 280 mAh/g negative and 115 mAh/g positive design values, the untreated ratio of areal capacities is $8(0.945)280/[15(0.962)115]=1.276$, close to the listed 1.275. This is per common area. Sheet sizes, counts and inactive faces matter for total capacity. The negative coating percentages given in the p. 3 prose sum to 100.3%, so we do not infer an exact bill of materials.

## Charge available from the reaction

Assume full double-sided coverage of each positive rectangle. The gross coated area is $A=2(6)(8.5)(13)=1326$ cm². Applying the nominal loading to the entire area favors the largest dose. With 15 mg/cm² interpreted as coating mass, the total is 19.89 g and the 2% acetic-acid equivalent is 0.3978 g. This interpretation assumes the stated percentage gives the acid input per nominal coating mass, even though reaction and drying can change final mass.

One mole of acetic acid can neutralize one equivalent of sodium in residual alkali. If all resulting acetate supplies one accessible Na per formula unit, the extra charge satisfies

$$
Q_{\rm extra}\le P=\frac{m_{\rm acid}}{60.052}\frac{96485.33212}{3600}=0.17754\ \mathrm{Ah}.
$$

The acid molar mass uses C, H and O masses of 12.011, 1.008 and 15.999 g/mol. The sodium is already present in the material. This model counts only newly available sodium associated with acetate. It gives all that charge to the discharge gain and imposes no loss. Replacing the ideal one-electron limit with 300 mAh/g of anhydrous sodium acetate, using 22.98977 g/mol Na, gives 0.1630 Ah as a separate illustrative transfer from the half cell.

**Titration check.** The measured powder chart in S2 shows roughly 27,600 ppm residual Na at zero AC and 19,500 ppm at the 2% label. The decrease is about 8,090 ppm. The acid-equivalent estimate corresponds to about 8,128 ppm Na relative to the nominal 18.736 g treated oxide, or 7,657 ppm relative to the full coating. A two-pixel shift in each bar top can change the difference by 169 ppm. The S2 treatment labels and the S8 electrode recipe need not use identical reference masses. The chart supports a similar scale. It cannot determine conversion efficiency in the weighed cores. [Chart readings](../../projects/materials/results/core_alkali.csv)

## What would an explanation by extra charge alone require?

Let $m_0,m_1$ be the control and treated core masses in grams and $e_0,e_1$ the two specific energies in Wh/kg. The conditional absolute energies are $W_i=e_i m_i/1000$. If the treatment provides no more work over their common delivered charge and changes capacity by at most $P$, the mean voltage over any additional discharge must satisfy

$$
\overline V_{\rm extra}\ge (W_1-W_0)/P.
$$

For a proposed upper limit $V$ on the voltage of the extra discharge, at least $W_1-W_0-VP$ Wh must then come from other changes whenever this number is positive. **4.3 V is an illustrative bound.** The supplement discusses 4.3 V against sodium metal for separate experiments (S22–S23). That does not verify a full-cell operating limit.

The following table always chooses the mass and energy corners most favorable to the charge-only explanation. The ±0.5 Wh/kg alternatives are numerical sensitivities to whole-number reporting. The oxide-loading alternative treats 15 mg/cm² as active oxide alone, so the inferred coating and acid masses increase by a factor $1/0.942$.

| Loading convention | Allowance per density | Maximum extra Ah | Minimum mean V required | Energy beyond a 4.3 V allowance |
|---|---:|---:|---:|---:|
| Coating | 0 | 0.17754 | 4.655 | 0.0630 Wh |
| Coating | ±0.5 Wh/kg | 0.17754 | 4.347 | 0.0083 Wh |
| Oxide | 0 | 0.18847 | 4.385 | 0.0160 Wh |
| Oxide | ±0.5 Wh/kg | 0.18847 | 4.095 | No shortfall |

The small margins matter. At the nominal densities the minimum acid equivalent needed at 4.3 V is 0.431 g. Under favorable density rounding it falls to 0.402 g, close to the nominal 0.398 g. [All endpoint calculations](../../projects/materials/results/core_budget.csv)

There is also a test without a voltage cutoff. If the extra discharge has mean voltage no higher than the treated cell's overall mean, the treated discharge capacity $Q_1$ must obey

$$
W_1-W_0 \le P W_1/Q_1,\qquad Q_1\le P W_1/(W_1-W_0).
$$

The most favorable upper limit is 1.508 Ah with nominal densities and coating loadings, or 1.708 Ah over all four scenarios. A measured 2.0 Ah discharge in the same energy comparison would therefore require a gain on the common window, higher mean voltage over the extra portion or some other departure from this model. The label on the core alone cannot establish that discharge.

**Decision.** Seek paired absolute discharge profiles, core identifiers, scale records and actual acid-equivalent doses. Compute the difference in work up to the smaller discharge capacity separately from the additional work thereafter. The evidence is insufficient to attribute the energy gain solely to neutralized surface sodium, to quantify the contribution from reduced polarization, or to infer finished-cell energy density.

## Reproduction and attribution

Run from the repository root. Offline tests and table checks use the Python standard library.

~~~sh
python3 projects/materials/tests/test_sodium_core.py
python3 projects/materials/scripts/sodium_core.py
~~~

Use `--write` to regenerate the tables. The optional image check requires `pypdf` and Pillow (tested with 6.21.4 and 13.0.0 respectively). It reads the two embedded JPEGs in the original PDF. The S21 check uses the median blue contrast across the seven display segments of each of the first three digits, with the decimal position read visually. We stopped before the fainter final digits. For S2 the chart frame center rows 62.5 and 774.5 correspond to 30,000 and zero ppm. The first red pixel near each bar center sets its height.

~~~sh
curl -fL https://ndownloader.figshare.com/files/42813119 -o /tmp/nz3c02075_si_001.pdf
python3 projects/materials/scripts/sodium_core.py --pdf /tmp/nz3c02075_si_001.pdf
~~~

Zhang et al., [supporting information](https://doi.org/10.1021/acsenergylett.3c02075.s001), [ACS Figshare version 1](https://api.figshare.com/v2/articles/24412418), 20 October 2023, inspected 28 December 2026. The supplement is licensed [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), applicable to the source and any protected adaptations. We report independently read numerical values and our calculations. No figures or source PDF are included. File 42813119 has 9,839,091 bytes, MD5 `61ed089e6e076d3978a6d1bd28e30c39` and SHA-256 `0c03eba78dcb4662194178a1abf1d48210636bd6718b953c8375baadb5a14bf9`.
