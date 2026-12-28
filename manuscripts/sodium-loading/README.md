# Can the added sodium account for the capacity gain?

**M03–M04 · 28 December 2026 · Conditional materials balance**

[Calculation](../../projects/materials/scripts/sodium_loading.py) · [Tests](../../projects/materials/tests/test_sodium_loading.py) · [Earlier balance](../../projects/materials/)

## Finding

Fang and colleagues report hard-carbon full-cell capacities of 61 and 125 mAh/g before and after adding 0.32 Na per cathode formula unit. **At the reported nominal electrode loadings and equal areas, the extra sodium could cover the gain if capacity is per gram of cathode active material. It falls short if both active materials count.** The latter interpretation requires a hard-carbon electrode area no greater than 73.8% of the cathode area, or 44.5% if the modified denominator also counts the extra sodium. These are necessary conditions under a fixed-inventory comparison. The actual area ratio and full-cell mass accounting remain unresolved.

A separate reading of the supplementary half-cell plots puts the initial sodium insertion near 87.5 mAh/g, close to the nominal 87.6 mAh/g of original oxide. The same half-cell plots show why the mass convention matters even for an apparent charge difference. They cannot establish which denominator the authors used for the two full-cell values.

## Evidence and controls

Kai Fang, Yonglin Tang and colleagues, [*Nano Letters* 23, 6681–6688 (2023)](https://doi.org/10.1021/acs.nanolett.3c01890). Fang and Tang contributed equally. We inspected the [indexed abstract](https://pubmed.ncbi.nlm.nih.gov/37440609/) and the complete [supporting information](https://acs.figshare.com/articles/journal_contribution/Injecting_Excess_Na_into_a_P2-Type_Layered_Oxide_Cathode_to_Achieve_Presodiation_in_a_Na-Ion_Full_Cell/23680919). The article body was unavailable. Page numbers count from the supplement title page.

| Source | Evidence used |
|---|---|
| Abstract | Nominal oxide $\mathrm{Na_{0.67}Li_{0.1}Fe_{0.37}Mn_{0.53}O_2}$ (NLFMO), 0.32 Na added electrochemically, P2 to P′2 conversion, 61 and 125 mAh/g in full cells. |
| Supplement pp. 2–3 | About 1.0 mg/cm² NLFMO and 0.5 mg/cm² hard carbon (HC). Both coatings contain 80% active material by mass. The reported loadings already refer to active material. |
| p. 4 and Fig. S5, p. 9 | At 26 °C, Na‖NLFMO half cells cycle at 0.1 C over 2–4.3 V and HC‖NLFMO full cells at 1 C over 0.5–4.3 V, with 1 C defined as 100 mA/g. S5b separately shows an initial discharge to 1.5 V. |
| Figs. S8–S9, pp. 12–13 | S8 associates the 12-minute contact treatment with nominal Na₀.₉₉. S9 identifies NLFMO as the mass basis for the contact-treated full cell. This is a distinct preparation from the electrochemical comparison in the abstract. |
| Tables S1–S2, pp. 14–15 | The two Na-site occupancies in the structural refinements change from 0.335(5) each to 0.495(5) each. Their sums are consistent with the nominal compositions. We have no independent assay of cyclable Na or covariance of the fitted occupancies. |

## M03 · An electrode-area test

Assume the two full cells have the same original oxide and HC masses, comparable voltage limits and no difference in native sodium utilization, irreversible losses or other sources of capacity. Give each added Na at most one electron. Use a gram of original NLFMO as the common basis. From the fixed [M01 atomic masses](../../projects/materials/), the host molar mass is $M=97.87495922$ g/mol and sodium weighs $N=22.98977$ g/mol. Put $K=96485.33212/3.6$ mAh/mol of electrons. For $x=0.32$,

$$
P=xK/M=87.62685\ \mathrm{mAh/g},\qquad d=xN/M=0.075165\ \mathrm{g/g}.
$$

Let $\rho=A_{HC}/A_{oxide}$ be the ratio of coated areas counted in the mass calculation. With active areal loadings $L_H,L_O$, carbon mass per gram of host is $h=\rho L_H/L_O$. Let $b=1$ if HC counts and $s=1$ if added sodium counts, otherwise set the corresponding indicator to zero. Exclude binder, conductive additive, hardware and electrolyte. For capacities $q_0=61$ and $q_1=125$, the required gain is

$$
R=(q_1-q_0)(1+b h)+s q_1d.
$$

The inventory test is $R\le P$. Equivalently, the minimum sodium addition is

$$
x_{\min}=\frac{(q_1-q_0)(1+b h)M}{K-s q_1N}.
$$

This last form lets the counted mass vary with the hypothesized sodium addition. It holds at fixed reported specific capacities. The table uses equal areas and nominal loadings, hence $h=0.5$. The final column is the implied full-cell throughput per gram of HC, $q_1(1+b h+s d)/h$.

| Counted mass | Added Na counts | Required gain (mAh/g host) | Gain minus budget (mAh/g host) | Minimum Na per formula | Modified throughput (mAh/g HC) |
|---|---|---:|---:|---:|---:|
| Cathode active | No | 64.00 | −23.63 | 0.234 | 250.0 |
| Cathode active | Yes | 73.40 | −14.23 | 0.262 | 268.8 |
| Both actives | No | 96.00 | +8.37 | 0.351 | 375.0 |
| Both actives | Yes | 105.40 | +17.77 | 0.393 | 393.8 |

For $b=1$, the exact upper limit from the budget is

$$
h_{\max}=\frac{x(K-s q_1N)}{M(q_1-q_0)}-1,\qquad
\rho_{\max}=h_{\max}L_O/L_H.
$$

The nominal $h_{\max}$ values are 0.3692 and 0.2224. Reducing the HC mass makes the budget easier to meet but raises the required HC throughput. At the area limits it reaches the [M01 thresholds](../../projects/materials/) of 463.6 and 729.4 mAh/g HC, respectively. No usable full-cell HC ceiling was measured here.

**Sensitivity.** At equal areas, decrease the nominal HC loading and increase the oxide loading by the same fractional amount $t$. The resulting $h=0.5(1-t)/(1+t)$ first reaches the two limits at $t=15.1\%$ and $38.4\%$. Independently, consider departures of ±0.5 mAh/g in each reported capacity and ±0.005 in added Na. The most favorable corner for the two-active explanation is $q_0=61.5$, $q_1=124.5$, $x=0.325$, by monotonicity. At nominal loadings the maximum area ratios become 0.825 and 0.524, still below unity. Neither perturbation describes a measured error distribution.

[Area thresholds](../../projects/materials/results/loading_limits.csv) · [Budgets at three area ratios](../../projects/materials/results/loading_budget.csv)

## M04 · Cross-check against the half-cell profiles

Figure S5 compares an untreated Na‖NLFMO initial charge with a charge following an initial discharge to 1.5 V. We measured the horizontal spans of the gray initial traces in the supplementary PDF. For a path with endpoints $u,v$ and major ticks $u_0,u_1$ labeled zero and $Q$, the span is $Q|v-u|/(u_1-u_0)$. In both S5 panels the ticks run from 1234 to 3926 in local drawing units for 0 to 200 mAh/g.

| Trace | Start and end coordinates | Estimated span (mAh/g on its printed axis) |
|---|---:|---:|
| S5a untreated charge $A$ | 1234 → 2886 | 122.7 |
| S5b initial discharge $C$ | 2412 → 1234 | 87.5 |
| S5b subsequent charge $B$ | 1234 → 3997 | 205.3 |

S5b's charge ends slightly beyond the last labeled tick. The axis continues to that endpoint. S1 on p. 5 also spans about 87.5 mAh/g from open circuit to 1.5 V and may depict the same history. As scale checks, the S6 second downward segment measures 60.4 against a 60 mAh/g annotation and the S7 fresh trace measures 206.4 against 206. Digits retained in the [endpoint table](../../projects/materials/results/loading_profiles.csv) permit replay of the arithmetic. No raw cycler precision is implied.

For the S5b charge take a multiplier $k=1$ if normalized to the original oxide, or $k=1+d$ if normalized to the sodium-enriched oxide. The gain on the original mass basis becomes $kB-A$. We compare this with either the stoichiometric allowance $P$ or the initial discharge $C$, initially taking $C$ per gram of original host. Positive residuals mean the apparent gain exceeds the stated reference. All entries below are mAh/g of original host.

| Basis for $B$ | Gain | Gain minus $P$ | Gain minus $C$ |
|---|---:|---:|---:|
| Original oxide | 82.5 | −5.1 | −5.0 |
| Sodium-enriched oxide | 98.0 | +10.3 | +10.5 |

Allow each plotted span to vary independently by ±2 mAh/g as a sensitivity test. This covers more than the S5 gray stroke width of about 1 mAh/g on the horizontal scale. With fixed stoichiometry, the residual against $P$ shifts by at most $2(k+1)$, preserving both signs. Against $C$ the bound becomes $2(k+2)$ and the original-mass residual can change sign. If both S5b spans share the enriched denominator, compare $k(B-C)-A$ instead. Its central value is +3.9 with a range from −2.4 to +10.2 under the same perturbations. These are [conditional intervals](../../projects/materials/results/loading_balance.csv), with no allowance for electrochemical variability.

The untreated charge begins at open circuit and the other at a lower potential. Changes in accessible host charge, parasitic reactions and the structural conversion could all affect the comparison. The contrast between these half-cell histories cannot identify the full-cell denominator. Figure S6 concerns separate over-sodiated HC preparation. Its initial upward span of roughly 288 mAh/g does not impose a ceiling on the full cell. The dark descending trace in the contact-treated full cell in S9 spans about 121.5 mAh/g NLFMO. It cannot substitute for the abstract's electrochemical result.

## Decision

The equal-area two-active interpretation fails the inventory-only test at nominal loadings. A cathode-only interpretation passes that necessary test. **Keep the full-cell mechanism open.** Obtain the actual electrode areas and masses, whether injected sodium entered the denominator, and matched absolute first-cycle charge and discharge records before estimating sodium utilization. The area limits are diagnostic comparisons. They provide no operating recommendation or evidence of improved cell-level energy.

## Reproduction and attribution

Run from the repository root. The default checks use only the Python standard library.

~~~sh
python3 projects/materials/tests/test_sodium_loading.py
python3 projects/materials/scripts/sodium_loading.py
~~~

Use `--write` on the second command to regenerate all four tables. For an independent replay of the PDF coordinates, use the optional dependency `pypdf` (tested with 6.21.4) and keep the source outside the repository.

~~~sh
curl -fL https://ndownloader.figshare.com/files/41556641 -o /tmp/nl3c01890_si_001.pdf
python3 projects/materials/scripts/sodium_loading.py --pdf /tmp/nl3c01890_si_001.pdf
~~~

The replay checks file size and digests, then extracts local drawing paths, joins adjacent stroke fragments at identical endpoints and checks all major capacity ticks and the ten selected endpoint pairs. Trace identification and the meanings of the printed tick labels were read visually. These checks are specific to this PDF.

Fang et al., supporting information, [DOI 10.1021/acs.nanolett.3c01890.s001](https://doi.org/10.1021/acs.nanolett.3c01890.s001), [ACS Figshare metadata](https://api.figshare.com/v2/articles/23680919), version 1, 13 July 2023, inspected 28 December 2026. Figshare lists [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) for the supplement. That license applies to the source and any protected material adapted from it. We provide our own numerical readings and calculations. No source PDF, figure or article text is redistributed.

- File 41556641, 1,832,866 bytes. MD5 `b55c01a69adf819e133225724cd52ad2` matches Figshare.
- SHA-256 `a2a50c52b5f5ccbe9f57e296bfc0a9108fe612cc47906cda21a64505dc0125be`.
