# A second check when a magnesium cathode looks restored

F18 · [Original operando result](../extension/) · [Offline monitor](monitor.py) · [Methods, source locations and reproduction](methods.md)

**A cathode can look restored in two different instruments at once.** We combined published measurements of two altered MgCrMnO₄ states to construct a difficult test. A mixture with no pristine component could return a diffraction peak to its starting angle and the manganese absorption maximum to within 0.02 eV of its starting energy. A different part of the manganese signal, sensitive to the local oxygen environment, could expose the mixture. It needs stringent calibration.

We also tested a simpler diffraction check against independent experiments on four other spinel hosts. It caught five discharged states and allowed a reported recharge to proceed to review. **It missed remagnesiated MgCrMnO₄.** The useful result is a way to challenge apparent recovery and a specific test for deciding when the extra measurement earns its cost. The publications contain no test of our mixture or controller.

![Measured endpoint projections and sensitivity of the proposed local measurement](contrasts.svg)

## First test the original stop

The [earlier replay](../extension/) used the first return of the 440 peak midpoint after a positive excursion to select 29.78 hours in Yin et al. One proposed check was whether the peak became wider, as it might if the beam saw several regions with different lattice spacings.

Reading both sides of the published line at nine combinations of height and opacity, the apparent span changed by **−2.91% to +2.27%** at the trigger. At 32.5–33.5 hours the span was **6.12–13.64% wider** than the initial median. The largest site redistribution in the earlier fit was already above 0.08 Mg equivalents near 33 hours.

A 5% alarm looks attractive, but eight of the nine settings also produced a 5% excursion in the first three reference scans. After the candidate return the first alarm lagged by 1.35–2.29 hours. The span between plotted edges depends on intensity, line thickness and overlap. Treat it as an observation about the figure. The calibrated variance test still needs detector counts. [Timing and false alarms](operando.csv)

## A second diffraction window works on some hosts

In a separate laboratory, [Okamoto et al.](https://doi.org/10.1002/advs.201500072) measured diffraction and element-specific X-ray absorption on spinels. We used their Fig. 3 to test two readouts. The first locates the largest peak between 2.39 and 2.66 Å⁻¹ in momentum transfer q. The second divides the integrated area at 2.78–3.22 Å⁻¹ by the area in that first window, then divides by the starting ratio for that host. In cubic spinel these bands include the 400 and 311 reflections respectively. Other phases can contribute to both. The absorption comparison tracks the white line, a prominent maximum near the element's K edge.

| Material and treatment | Lower peak shift | Area ratio relative to start | White-line shift |
|---|---:|---:|---:|
| MgCo₂O₄, 120 mAh/g discharge | −0.23% | 3.69 | −2.42 eV |
| MgCo₂O₄, 210 mAh/g discharge | −0.47% | 4.20 | −2.76 eV |
| MgCo₂O₄, recharge after 120 | −0.26% | 0.82 | +0.03 eV |
| Co₃O₄, 200 mAh/g discharge | −0.33% | 5.25 | −3.08 eV |
| MgMn₂O₄, 140 mAh/g discharge | −0.09% | 1.96 | −1.65 eV |
| MgMn₂O₄, charge | +0.09% | 1.17 | +1.05 eV |
| MgFe₂O₄, 235 mAh/g discharge | −0.20% | 2.22 | −1.21 eV |

All five discharged patterns lie inside an illustrative 0.5% position tolerance on the lower peak. MgFe₂O₄ also lies barely inside that tolerance near 440. The area ratio exceeds 1.5 in all five cases, even when the integration windows are perturbed. The reported MgCo₂O₄ recharge stays inside the trial acceptance interval of ⅔ to 1.5. A separate MgMn₂O₄ charge illustrates a blind spot. The nominal ratio moves only 17%, yet the Mn white line moves more than 1 eV. [All states and variations](signals.csv)

**Check against a different physical channel.** For MgCo₂O₄ we used only the pristine and 210 mAh/g profiles as endpoint templates, then projected the 120 mAh/g and subsequent recharged profiles onto the line joining those templates. We repeated this independently on the Co K-edge spectra.

| Withheld from endpoint fit | Middle diffraction window | Co absorption | Lower diffraction window |
|---|---:|---:|---:|
| 120 mAh/g | 0.862 | 0.861 | 0.790 |
| Recharged after 120 | 0.052 | 0.063 | 0.418 |

The middle-window score tracks the Co score to 0.012 on these two examples. The lower-window score falsely suggests a large remaining change on recharge if interpreted as redox progress. These scores describe profile similarity. Okamoto's constrained whole-pattern refinement assigns **72.65% rocksalt** at 120 mAh/g, while 120/260 is only **46% of theoretical charge**. Neither quantity can be replaced by the 0.862 score. [Projections and fit residuals](projection.csv)

The templates exclude the scored profiles. Window choice was exploratory after seeing the paper. There are no blind replicates, independent cutoff times or estimates of sensitivity and specificity. [Analysis sequence](PLAN.md)

## Transfer fails in the target material

[Kwon et al.](https://doi.org/10.1021/acs.chemmater.0c01988) reported a roughly 2 nm rocksalt surface layer and changed Mn coordination after remagnesiation of MgCrMnO₄. Our trial diffraction ratio on their overview rises only **6.3%**. All three peak positions move less than 0.31%. Even a second reading from enlarged, narrower bands stays inside the trial ratio limits. The nominal Mn white-line shift of −0.59 eV exceeds a 0.5 eV veto. With ±0.10 eV per scan this becomes inconclusive. A locally changed shell can be hard to see against the crystalline bulk.

**Make the challenge harder.** Combine the measured charged and remagnesiated spectra in varying proportions. At the earlier calculated 47.85% charged share of the 440 intensity, the lattice-based centroid returns exactly. With equal Mn signal per unit diffraction area, the white-line displacement of the synthetic spectrum is **+0.013 eV**. A separate construction using actual plotted 440 shapes needs **40.03%** charged area to restore the centroid and predicts **−0.092 eV**. Changing the relative Mn signal per unit area by factors of ½ and 2 still leaves both examples inside ±0.5 eV across the tested readout settings. These mixtures are constructed from measured components. No such specimen was reported.

Peak **shape** helps. In the second construction the 440 standard deviation increases 53% at the central setting, with 28–120% across the graphic-reading variants. That wide spread itself warns against certifying small impurity fractions from the plot. [Mixture challenge](alias.csv) · [Shape sensitivity](zoom.csv)

## A local measurement that could reject both mixtures

Use the Mn K-edge extended X-ray absorption fine structure (EXAFS). The oscillations above the absorption edge reflect neighboring atoms. Fourier transforming them produces a peak associated with the first oxygen neighbors of Mn. In Kwon Fig. 3d, **the low-radius side of that peak is stronger in the pristine sample than in either altered endpoint**. The peak top fails this test because the charged sample has a higher maximum.

Average the Fourier magnitude over 1.00–1.25 Å on the authors' plotted transform axis. With identical linear processing of the endpoint signals, the magnitude of any mixture cannot exceed the weighted average of the component magnitudes. This remains true when their complex phases are unknown.

Let P be the pristine average, C and D the altered endpoint averages, and S a new measurement. If the three calibrated states exhaust the possible absorbers, the altered share f obeys

```text
D_min = lower bound on P − max(C,D)
f ≤ (P − S + joint measurement error) / D_min       when D_min > 0
```

The central separation is **13.92% of a fixed display height**. After stressing the color extraction it is 11.43%. Independent radial offsets of ±0.010 Å leave 6.85% separation. Then, even at an exact apparent return, the joint error on the difference must be no greater than **0.685% of that height** to bound altered absorber share by 10%. At ±0.025 Å the separation guarantee disappears. These are target tolerances for standards. The paper cannot establish that the experiment meets them. [Sensitivity and failed peak-top control](separation.csv)

This bound concerns Mn signal weights in a calibrated model. It cannot count Mg, prove surface integrity, detect every new phase or assign which sites an ion occupies. Different edge alignments or independent fitting of backgrounds can break linearity.

## Proposed experiment and stop conditions

1. Keep the original diffraction crossing as a trigger to pause and measure. At a reference-calibrated beamline record the 440 profile, both area windows and a full pattern. Independently check detector saturation, substrate lines, beam damage, sample motion, energy reference and temperature. Compare programmed pauses with a matched voltage-only control.
2. Calibrate transmitted Mn absorption on independently characterized pristine, charged and remagnesiated powders with matched edge steps and a common energy grid. Blind the analyst to mixtures, including 40%, 48% and nearby endpoint balances, 10% total altered content and out-of-model materials. Preserve complex transforms and raw counts. Reject the bound if any known mixture exceeds its claimed upper limit.
3. Reproduce the 29–30 h region and later discharge on fresh specimens. Sample the same region for diffraction and absorption where possible. Compare with independent surface microscopy, cation occupancy refinements, whole-electrode chemistry and next-cycle recoverable energy. Retire the extra channel if it fails blind controls or provides no benefit over the simpler voltage check.

The [offline prototype](monitor.py) flags departures, requests full review or returns inconclusive. It never commands hardware. This is a retrospective methods result with no demonstrated improvement in cell performance or patentability finding. [Run it and audit the sources](methods.md)
