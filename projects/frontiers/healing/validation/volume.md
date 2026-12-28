# Thinner silicon is better only if the rest of the stack is thin enough

[Main results](README.md) · [Decision log](plan.md) · [Zhang Fig. 5e](cycles.csv) · [Results](trajectories.csv) · [All stack cases](frontier.csv)

## Compare the same 100 cycles

[Zhang et al.](https://doi.org/10.1038/s41467-025-56366-z) compared three negative-to-positive capacity ratios with common positive loading and current in pressure-free operation. Cycle numbers 1–100 are complete in all arms. The high-ratio discharge and efficiency columns **exactly reproduce** the first 100 entries of Fig. 5f. These are not independent replicates. We treat Fig. 5e's specific capacity as discharge in all arms. No start-up cycles were discarded from the main comparison.

| N/P label | Initial → after cycling, µm | Discharge at 100, mAh/g LCO | 100 / 2 | Sum 1–100, mAh/g LCO | Net in minus out, mAh/g LCO |
|---|---|---:|---:|---:|---:|
| 1.6 | 22.1 → 37.4 | 13.8 | 15.66% | 3,143.5 | 248.82 |
| 3.3 | 50.2 → 64.9 | 80.8 | 89.28% | 8,837 | 25.93 |
| 6.7 | 105 → 121.4 | 99.6 | 88.22% | 10,876 | 20.79 |

The middle arm's 86.3% in the text is not reproduced on the cycle-2 basis. Using cycle 4 gives 86.32%, but the observed post-formation maximum is at 14. The reference cycle is unresolved. The last column sums $q(100/\mathrm{CE}-1)$ with CE in percent. Six readings each in the middle and high groups exceed 100%. We retain them. This difference does not measure lithium lost or recovered.

The matching thicknesses come from Fig. 2, Fig. S16 and the review exchange. The thinnest 22.1 µm example is also described as a 75 wt% single mixture in Fig. 2a2. Do not assume identical layer topology. Post-cycling values need not be peak thicknesses or measured on the exact electrochemical specimens. Absolute growths of 15.3, 14.7 and 16.4 µm are much closer than the percentage expansions.

## The result at the chosen target is negative

Let $H$ be all other thickness allocated to one repeat and $h_i$ the allocated negative thickness. Under common area and LCO loading the ranking is by $Q_i/(H+h_i)$ for summed discharge $Q_i$. For 20 mg/cm² LCO multiply by 200 to obtain cumulative Ah/L with thickness in µm. Two trajectories tie at

$$H=(Q_i h_j-Q_j h_i)/(Q_j-Q_i).$$

At cycle 100 the thinnest arm is always dominated by 3.3 for nonnegative $H$. With after-cycling dimensions, 3.3 wins below **179.97 µm**, 6.7 above. The boundary moves to 187.30 using pristine dimensions, 167.80 using the alternative 100.5 µm in the authors' response, 178.80 with half weight for formation and 177.63 with zero weight for formation (last two use after-cycling dimensions).

| Other thickness | Middle relative to high | Cumulative leader from indicated cycle |
|---|---:|---|
| 100 µm | +9.09% | 1.6 through 12, then 3.3 |
| 200 µm | −1.42% | 1.6 through 9, then 6.7 |
| 300 µm | −6.17% | 1.6 through 3, then 6.7 |
| 500 µm | −10.62% | 1.6 at 1, then 6.7 |
| 1000 µm | −14.44% | 6.7 throughout |

At 200 µm, a **1.44% higher charge-weighted discharge voltage** in the middle arm would flip the energy ranking. No such voltage difference is established by these traces. Opposite fractional charge errors of 0.714% per arm or opposite thickness errors of 2.07 µm also tie the charge comparison. Taking ±2% charge and ±3 µm simultaneously allows ratios from 0.928 to 1.048. The 300 µm case remains below one. These are deterministic stress tests on aggregate measurements, with no cell-to-cell variance estimate.

[Mass sensitivity](mass.csv) also disfavors thinning on the original stack. With 10 versus 20 mg negative powder per cell, common mass must fall below 33.34 mg to favor 3.3. The reported 80 mg separator layers alone exceed this. In the volume test they alone would require area >1.48 cm² at an illustrative effective density 3 g/cm³. With 90 µm of other parts that becomes >2.96 cm². We do not assume the conductivity coupon area applies to these cells. Per gram of lithium preinstalled **in the negative only**, the middle gives 62.5% more cumulative charge if the same 75% alloy fraction applies. The common lithium inventory crossover is 12.73 mg. Including only lithium in the separator already cuts the apparent gain to 8.3%. Include cathode and all other lithium before making a resource claim.

## Pressure can rank the least accommodating electrode first

[Lee et al.](https://doi.org/10.1002/advs.78812) show three composites with Li₂₁Si₅ and one alloy alone. For each, Fig. S20a shows one branch toward low potential and another toward high potential. S20b compares pressure during full-cell charging at common N/P 2.08, 10 MPa, 45 °C. **Conditional calculation only** — if 2.08 referred to the capacity on the up branch and the down branch represented fresh uptake from the same state, the new-charge ratio would be $2.08\,Q_{\rm down}/Q_{\rm up}$.

| Host with silicide | Pressure change per charge, MPa cm²/mAh | Down / up, mAh/g | Conditional ratio under pixel stress |
|---|---:|---:|---:|
| Si | 0.74 | 870 / 773 | 2.28–2.41 |
| SiO | 0.64 | 432 / 806 | 1.08–1.16 |
| Alloy alone | 0.51 | 12 / 819 | 0.010–0.051 |
| SiO₂ | 0.37 | 73 / 724 | 0.183–0.236 |

[Derived ratios and checks](acceptance.csv) · [Stoichiometric scenarios](speciation.csv)

The unknown branch order, initial state, mass basis and N/P convention prevent reading this as the actual N/P. If the reported ratio used the **down** branch it would stay 2.08 by construction. That would require apparent SiO composite density about 2.65 g/cm³ at the 67.2 µm initial thickness and 3.7 mAh/cm² positive target. Using the upper branch yields 1.42. Measure the mass and initial state before choosing an interpretation.

S18b shows roughly 3.78 in and 2.92 mAh/cm² out for SiO, matching about 77% efficiency, versus 3.62 in and 1.80 out for alloy alone. Under the up-branch assumption the alloy's down branch would explain at most 5.3% of the plotted full input. The inferred NCM loading from S18a,b for that arm is 19.0–22.1 mg/cm² under reading stress, away from the 18.5 default. At least one assumption about matching, normalization, state or mechanism needs checking. A quieter pressure trace cannot resolve which one.

At a **different** pressure of 25 MPa, the first ten plotted filled capacity markers in Fig. 5h sum to 1,431 versus 1,197 mAh/g NCM for SiO and Si. At 200 µm other thickness and the ten-cycle section thicknesses this implies a charge-per-volume ratio of 1.210, or 1.067 at an adverse corner. Even the pristine dimensions give 1.027 at that corner. We assume comparable sections and active loadings. Their pressure and cell identity relative to the sections remain important uncertainties. This is a separate observation from the 10 MPa witness test. [Ten-cycle comparison](lee_ratio.csv)
