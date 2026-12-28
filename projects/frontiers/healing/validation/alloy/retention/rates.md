# The first return after fast cycling

[Main result](README.md) · [Capacity proof](balance.md) · [All windows](excursions.csv) · [Errors](errors.csv) · [Source hashes](sources.csv)

## A draw on previous inventory

[Li et al.](https://doi.org/10.1038/s41467-025-67985-x) supply capacity and per-cycle coulombic efficiency (CE) for seven silicon/NCM solid full-cell rate series. Let $a$ be the last discharge at the earlier rate, $b$ the last fast discharge and $c=b+1$ the first return to the earlier rate. Take $W=B_b-B_a$ over the intervening faster cycles and $E=D_c-I_c$ on the return. Capacities here use the positive basis in mAh/g. $G=D_a-D_b-W$ is the minimum fall in charged stock through the fast block under [conservation](balance.md). No accumulation of inactive lithium is needed for such a fall.

| Si modification | W | E | W − E | G | Minimum E under stress |
|---|---:|---:|---:|---:|---:|
| Bare | 17.80 | 18.10 | −0.29 | 38.80 | 17.81 |
| Al | 34.82 | 34.51 | 0.31 | 79.58 | 34.05 |
| Zn | 19.30 | 19.86 | −0.56 | 79.40 | 19.44 |
| Mg | 26.65 | 26.39 | 0.26 | 78.25 | 25.97 |
| P | 33.29 | 33.39 | −0.10 | 85.51 | 32.94 |
| Ta | 33.19 | 32.41 | 0.78 | 80.41 | 31.93 |
| Bi | 33.49 | 33.72 | −0.23 | 80.51 | 33.29 |

The Al trace supplies 123 at a reported 139% CE. That implies 88.49 input and **at least 34.51 from earlier inventory**. A species claim would require subtracting any competing reservoirs or unsupported discharge. The inference needs the unrounded cycle pairing. Deliberately taking the CE one row earlier or later gives 0 or −0.25 instead. The panel clips high values. Confirm the synchronized tester export before treating this as a quantified material effect.

* A positive $E$ requires $R_b\ge E$ and $R_b-R_c\ge E$ in this model. It cannot date the creation of that stock. For Al, with $P=0$ and an illustrative $U=230$ from $1.15\times200$, the full record still permits **0–48.40** residual on cycle 1 and **34.51–106.72** on cycle 33. The bare cell likewise permits **0–48.15** then **18.10–99.88**. The lower bounds do not rank actual stocks.
* For a direct assay at the two lower-rate endpoints, require $|R_c-R_a|\le t$. Then $R_b-R_a\ge E-t$. If $t<E_{\min}-W_{\max}/2$, a majority of the intervening net input must have accumulated as residual by $b$. On the supported branch the respective thresholds are **7.87** for bare and **13.95** for Al with the stresses below. Use strict inequalities with full values. A small $W-E$ alone cannot establish $t$. If $W-E<-t$ there is no compatible sink under that tolerance.
* All seven require a fall in charged stock even under independent branch choices per row and the stress below, at least **35.26** for bare and **72.44** across the six modified traces. Distinct negative control windows from cycle 50 to the earlier of 400 and series end have positive nominal $G$ but all seven lower bounds cross zero. Long sums amplify CE errors. [Diagnostics](statistics.json) under `rate_checks` include these intervals, the first-to-fast drop, earlier residual floors and CE shift controls.

## Could an instrument anticipate the next charge?

For negligible intervening sink and repeated charged state, predict $\hat I_c=D_a-W$. Exactly, $\hat I_c-I_c=G_{ac}$. This uses only measurements available before the return charge. It is a way to challenge the equal-state assumption. Given the return charge one can separately predict $\hat D_c=I_c+W$ under repeated discharged state and negligible sink. That second test uses more information.

| Dataset | Visits | Charge prediction MAE | Repeat earlier discharge | Repeat earlier charge | Charge wins vs repeating discharge |
|---|---:|---:|---:|---:|---:|
| Li, preferred capacity branch | 7 | **1.09** | 29.45 | 29.61 | 7 |
| Li, reverse branch | 7 | 21.76 | **0.98** | 1.11 | 0 |
| Zhang, inferred mirrored steps | 8 | 6.39 | 12.34 | 13.03 | **3** |

The first row is exploratory. All seven central errors are positive, 0.22–2.10, and all uncertainty intervals include zero. Borrowing the median return input/output ratio from the other six chemistries and multiplying by $D_a$ gives MAE 3.16. This stronger comparison uses data from other return visits.

**External limit.** [Zhang et al.](https://doi.org/10.1038/s41467-025-56366-z) report both branches directly, in a different solid cell using Li₂₁Si₅/Si–Li₂₁Si₅ and LiCoO₂. Under the mirrored schedule interpretation, **all eight** error intervals exclude zero. At cycle 142 the estimate is 63.4 against 80.4 reported. The previous discharge of 92.1 is closer. Removing the outermost comparison to formation, charge MAE **6.53** loses to simply repeating discharge **6.30**. Predicting discharge after seeing the input also degrades from 0.36 MAE on Li to **12.85** on Zhang, versus simply repeating discharge at 1.11 and 11.51. These are correlated windows in one trace. The favorable first result cannot justify a universal sensor.

## Extraction and scope

* Li workbook `hal.xlsx`, `Supplementary Fig. 35` rows 3 onward. C:D and F:G are Al and bare. B tags 0.1, 0.2, 0.5, 1, 1.5, 2, 3 and 0.5 C starting on indices 1, 4, 9, 14, 19, 24, 29 and 34. Thus $a=13,c=34$. S35 plots only an initial portion. `Supplementary Fig. 48`, row 5 onward, A cycles, B:C through J:K in pairs Zn, Mg, P, Ta and Bi. $a=14,c=35$ follows the five-step spacing and shared change points. Here the exact earlier rates are **inferred**. The [peer review](https://pmc-oa-opendata.s3.amazonaws.com/PMC12864858.1/41467_2025_67985_MOESM2_ESM.pdf), PDF p. 10 R4, shows the initial rate sweep, return at 0.5 C and later 1 C. The workbook contains additional cycles beyond the plot.
* Both sheets label only specific capacity $q$. Li's Methods gives $\mathrm{CE}=100D/I$ in percent. Primary $q=D$ is supported by S47 rows 4 onward, paired voltage profiles AD:AW. The first two pairs end at 4.3 V and the next two at 2.5 V, so adjacent headers cannot safely assign every chemistry. Compare the **unordered** five charge and five discharge endpoints with S48 first cycles. Minimum worst discrepancies over permutations are 0.60 and 0 respectively for $q=D$, versus 47 and 40.85 for $q=I$. This supports the branch in S48 and indirectly in S35. It does not certify shared cells or every row.
* Vary Li $q$ by ±0.5 with a zero floor and CE by ±0.5 percentage points. Compute rowwise extrema of each linear combination of $I,D$ at the joint corners, retaining cancellations. For the mixed test take the union over both branch conventions per row. Do not interpret these boxes as estimated measurement distributions.
* Zhang `11761052.xlsx`, Fig. 5d A:D rows 2–162. 45 °C, 3.2 mAh/cm², 2.0–4.2 V per Methods and panel. Capacity changes and outbound labels support a first 0.3 mA/cm² point then ten-cycle blocks ascending from 0.6 to 9. Use all eight return steps $c=82,92,\ldots,152$, paired with $a=153-c$. Descending current labels are absent, so equal return rates remain conditional. Central scores use the two capacity columns directly. For a separate consistency test intersect ±0.05 on each capacity with CE ±0.005 points via $e_{\min} I\le100D\le e_{\max} I$. Every row admits a joint solution. Because central rounded columns need not exactly satisfy CE, central errors can lie outside the tighter joint intervals. These intervals reject exact closure under the stated rounding model only.
* Jun Fig. 5c gives capacity without CE on its rate sequence. S40 lacks a return to the formation rate. Neither supplies a comparable forecast check. This targeted search does not establish coverage of other experiments.
