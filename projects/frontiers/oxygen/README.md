# Can the oxygen signal account for a whole discharge, one step at a time?

[Read the F09 follow-up](next/) · [All five follow-ups](../round-two.md)

Track 4 · Reversible oxygen storage · 28 December 2026

**Candidate result.** A lithium-rich cathode experiment reports that oxygen accounts for 34% of charge at cycle 100. If each unit of its oxygen signal represents the same number of electrons throughout discharge, the plotted means assign **32.00% of the entire discharge to oxygen within a 25% interval**. This would require a compensating process of opposite sign, a change in the relation between signal and charge, or different true point values. Modest shifts within the published error bars restore a conventional charge balance. The early cycle passes the same test at the plotted means.

**Experimental implication.** With a fixed whole-discharge oxygen share, the half-discharge and full-discharge measurements together control most of the uncertainty. With centers held fixed, shrinking both error spans to one quarter of their plotted sizes would make the excess survive both sensitivity cases below. Shrinking any other pair by the same factor would leave the specific interval test inconclusive. With an independently fixed conversion from signal to charge, improving half discharge alone suffices in the same example. The calibration determines which measurements matter.

## Observation and assumptions

[Marie et al.](https://doi.org/10.1038/s41563-024-01833-z) followed $\mathrm{Li}_{1.2}\mathrm{Ni}_{0.13}\mathrm{Co}_{0.13}\mathrm{Mn}_{0.54}\mathrm{O}_2$ in Li-metal half-cells. They studied trapped molecular oxygen using resonant inelastic X-ray scattering (RIXS). Their Fig. 2 samples five discharge states from fully charged (FC) through quarter, half and three-quarter discharge (QD, HD, 3QD) to fully discharged (FD). They define the intermediate points by fractions of the discharge capacity. We use equal quarters first. We also use differences in horizontal marker position normalized by the total FC to FD difference in panels a and d, since several markers differ from exact quarters.

The paper reports a decrease in the reversible oxygen contribution from 0.48 to 0.22 electrons per formula unit and from 55% to 34% of total charge over cycles 2 to 100. Take these fractions as discharge shares for a consistency test. They were obtained using oxygen measurements. They are **not independent calibration data**. If the percentages refer to different charge totals or samples, the corresponding actual discharge fractions should replace them. The test does not require equal gain across cycles.

Consider three assumptions together.

1. The full-discharge oxygen share is $f$.
2. Within one discharge, the oxygen charge delivered in each step is proportional to the decrease in the integrated RIXS signal. The proportionality is fixed, and a constant background cancels.
3. Over every step both the net oxygen and the remaining net charge contributions are nonnegative in the discharge direction.

This is a stricter local reading of the signal than the paper's qualitative statement about most oxygen reduction occurring above 3 V. No assertion is made that the authors imposed all three assumptions. Partial internal electron transfer, oxygen escaping a particle, a change in the scattering response, or a change in sampled material could break this reading.

## Local balance

Let $I_0,\ldots,I_4$ be the five signal intensities in discharge order. With $I_0>I_4$, the assigned fraction of total discharge in interval $j$ is
$$
 a_j=f\frac{I_{j-1}-I_j}{I_0-I_4}.
$$
If $w_j$ is that interval's share of delivered capacity, then $0\le a_j\le w_j$ is necessary and sufficient for a nonnegative two-component decomposition at those sample times. The remainder is $w_j-a_j$. Both a common scale factor and a common offset cancel. This identity tests each interval even when the total matches by construction.

| Discharge interval | Cycle 2 oxygen share of entire discharge | Cycle 100 oxygen share of entire discharge | Cycle 100 interval width from panel d |
|---|---:|---:|---:|
| FC to QD | 15.64% | 3.10% | 24.55% |
| QD to HD | 9.79% | 32.00% | 25.75% |
| HD to 3QD | 20.45% | −0.50% | 25.92% |
| 3QD to FD | 9.12% | −0.60% | 23.78% |

The QD to HD decrease at cycle 100 accounts for 94.13% of the full signal decrease. At the plotted means this interval alone limits the oxygen share to 26.56% for quarter spacing or 27.35% using panel d, if the remainder cannot reverse. The two small rises in signal after HD separately violate nonnegative oxygen discharge at the means. A share ceiling exceeding one in cycle 2 means this interval constraint is uninformative beyond the physical unit bound. The figures are spatial averages on sampled electrodes. Neither number of electrons nor gas release is directly measured by this calculation.

If the 0.22 electron estimate and 34% share both apply, a 7.00 percentage point excess would require about 0.045 electron per formula unit in the opposing direction. If the transition metals alone supplied that offset, their weighted mean formal valence would have to increase by about 0.057 over this interval, dividing by 0.80 transition metal per formula unit. This is a **target for an independent measurement**, not an observed oxidation state.

[All eight interval balances](intervals.csv) · [Coordinate sensitivity](sensitivity.csv). At cycle 100 even lowering $f$ to 0.335, using the wider interval and allowing ±0.5 signal unit per plotted center leaves a minimum local excess of 5.05 percentage points. The coordinate perturbation is an illustrative digitization check and excludes experimental variability.

## How much can the plotted points move before the mismatch disappears?

Use the plotted error bar lengths as scales. Each marker can move independently by up to $k$ times the distance to the cap on the side toward which it moves. Denote these distances by $u_i$ for higher intensity and $d_i$ for lower intensity. We use deterministic intervals. The Fig. 2 caption describes mean and standard deviation for 15 measurements. Methods describes 15 **locations** and the standard deviation of the mean. This does not supply independent cell variation or a joint probability model. No confidence level is attached to $k$.

With $f$ held fixed we refit the signal conversion $f/(I_0-I_4)$ when the endpoints move. For $w=w_2$, the excess in signal units and its maximum reduction per unit $k$ are
$$
 A=f(I_1-I_2)-w(I_0-I_4),\qquad
 B=f(d_1+u_2)+w(u_0+d_4).
$$
Necessarily $k\ge\max(0,A/B)$. For fixed endpoints omit the last term of $B$. To attain this lower bound, move QD down, HD up and, when allowed, FC up and FD down each by the permitted amount. Move 3QD as little as needed to lie between HD and FD. The script checks positivity, all five boxes and all four interval constraints with rational arithmetic on the recorded coordinates. The lower bound is sharp for these data because the constructed witness passes every check. It need not be sharp for other experiments.

| Cycle 100 case | Smallest $k$, endpoints free | Smallest $k$, endpoints fixed |
|---|---:|---:|
| $f=0.340$, quarters | 0.51672 | 0.88238 |
| $f=0.340$, plotted widths | 0.45587 | 0.78812 |
| $f=0.335$, plotted widths | 0.42519 | 0.73971 |

For example, adjusted intensities (118.765, 106.906, 34.825, 26.988, 20.735) at cycle 100 can match the nominal share and all quarter budgets to rounding. The center values were (116.362, 108.363, 25.686, 26.988, 28.530). [All 24 witnesses](bounds.csv) include cycle 2, both choices of interval widths and a half percentage point sensitivity on either side of each reported share. Numerical linear programs independently check all optima.

## Which two states deserve better measurements?

Keep the plotted centers, shrink selected spans to fraction $r$ and leave the others at full length. If $S$ is the sum of the selected terms of $B$, the QD to HD upper limit is necessarily violated when
$$
 A-(B-S)-rS>0.
$$
For fixed $f$ the [precision table](precision.csv) gives the break-even $r$ for each single state and pair among FC, QD, HD and FD, plus the four together. A negative threshold means reducing those spans alone cannot establish this inequality. The 3QD measurement has zero coefficient in this one test.

With fixed $f$, HD and FD have the largest combined leverage. At quarter spacing with the headline share the threshold is 0.41195. At the wider panel-d spacing and $f=0.335$ it is 0.29968. **Only the HD and FD pair clears both at $r=0.25$.** This recommendation addresses one specific inequality, and assumes the unselected spans are meaningful bounds. Narrower spans without control of systematic changes in response or state alignment are insufficient.

**Alternative calibration.** Suppose an independent reference fixes the conversion $g$ in discharge units per signal unit. Illustrate with $g=f/(I_0-I_4)$ calculated once at the plotted centers. The inferred total oxygen share may now vary as the true endpoints move. The interval limit is $g(I_1-I_2)\le w$ and the FC and FD terms drop out of $B$, while the central $A$ is unchanged. The critical span factor for **HD alone** is 0.86363 in the nominal case and 0.69821 in the wider case. Thus the same fourfold reduction at HD suffices under fixed conversion. The table omits selections having zero leverage. An actual independent calibration would have its own uncertainty. Neither scenario establishes how the source estimates covary.

## Decisive next experiment

Use independent cells at matched discharged capacity, with extra states between QD and HD. Register charge per formula unit on the same basis at each state. Prioritize HD for spatial and cell replication and include FD when the endpoints set the conversion. Measure the oxygen response with dose controls, independent calibration, transition metal valence over the same interval and isotope-resolved gas evolution. If the revised intervals still exceed the total budget and the metal valence change supplies the offset, test internal redox compensation. If oxygen escapes or the signal calibration changes, separate those effects before assigning electron transfer. A feasible ordinary decomposition would remove the need for that explanation. This analysis cannot separate oxygen escape from retained inactive oxygen by itself.

[Hu et al.](https://scispace.com/papers/evolution-of-redox-couples-in-li-and-mn-rich-cathode-4esizn8uhp) studied redox changes and voltage fade across cycling. [Dixon et al.](https://scispace.com/papers/direct-observation-of-reductive-coupling-mechanism-between-ypf2wnsoz3) studied metal–oxygen coupling in a different composition. [Li et al.](https://scispace.com/papers/could-irradiation-introduce-oxidized-oxygen-signals-in-4nj877s0z0) studied irradiation effects. These precedents motivate independent controls. Our candidate contribution is the interval check, its sharp sensitivity on this figure and the resulting measurement priorities. Priority and practical utility remain unverified.

## Source, rights and reproduction

John-Joseph Marie, Robert A. House, Gregory J. Rees, Alex W. Robertson, Max Jenkins, Jun Chen, Stefano Agrestini, Mirian Garcia-Fernandez, Ke-Jin Zhou and Peter G. Bruce, [Trapped O₂ and the origin of voltage fade in layered Li-rich cathodes](https://doi.org/10.1038/s41563-024-01833-z), *Nature Materials* 23, 818–825 (2024), Fig. 2a,c,d,f and discussion of Fig. 3. [Open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC11150160/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Our adaptations under that license are digitized marker and cap coordinates and derived tables with new normalization, allocation and sensitivity calculations. No endorsement by the source team is implied.

[Coordinates](coordinates.csv) are PDF points measured from the top left of page 3 (printed page 820), rounded to 0.001 point. The vertical origin and 200-unit tick provide linear calibration. The caption of Fig. 2 refers to principal component analysis. Methods describes normalized peak integration. We use the plotted values without assuming that the underlying spectra can be reconstructed. The source article directs readers to the authors for underlying data.

From this directory, Python 3.11+ checks the stored tables. Tests also require NumPy and SciPy. Optional PDF recovery used PyMuPDF 1.26.6.

~~~sh
python3 -B balance.py
python3 -B test_balance.py -v
export MARIE_PDF=/tmp/PMC11150160.1.pdf
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC11150160.1/PMC11150160.1.pdf -o "$MARIE_PDF"
python3 -B extract.py "$MARIE_PDF"
python3 -B test_balance.py -v
~~~

[Extraction](extract.py) checks the original PDF hash and vector geometry. [Calculations](balance.py) and [tests](test_balance.py) compare saved results by default. Append the --write option to the extraction and calculation commands only for intentional regeneration. Rounded CSV output reflects computational precision, not experimental accuracy.
