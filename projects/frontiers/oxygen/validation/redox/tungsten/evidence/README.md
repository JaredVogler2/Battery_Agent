# F19 · Where did the compensating charge go?

**Do not choose a W defect model from the reported lithium loss or the Mn peak alone.** In a quantitative counterexample the same elemental analysis, amount of spinel, total oxygen and mean Mn valence accommodate both two missing Li per host W and zero missing Li per host W. The distinction is where Li and reduced Mn reside. The most valuable addition is a **calibrated measurement of Li or Mn valence in the surface spinel**, together with a separate measurement of how much W is really in the layered host.

[Composition proof](balance.md) · [Diffraction check](diffraction.md) · [Spectroscopy and sources](sources.md) · [Model plan](../plan.md) · [Study plan](PLAN.md)

## Three experimental tests

1. **The reference atom moves.** [Ying et al.](https://doi.org/10.1126/sciadv.aei9538) report 1.204 → 1.175 Li and 0.0125 retained W per 0.540 Mn. The apparent 0.029 Li decline looks close to two Li per W. But if W replaces Mn, the displaced Mn exits the assayed powder, and only two Li per W leave, the expected final normalized Li is **1.20687**. The sign reverses. Even allowing residual Li₂WO₄ does not fix this restricted model. If displaced Mn stays in a secondary phase the calculation changes. At ±1.78% independent errors on the cation ratios even the simple model with W on Mn and vacancies becomes possible. No uncertainty on this scale was provided. [Thresholds](thresholds.csv)
2. **The same Mn peak is a weak discriminator.** Our Fig. 1H white-line reading gives 6558.57 eV for both powders, consistent with the reported 6558.6. The plotted Mn oxide references suggest that reducing two Mn per W at this dose would move a simple linear marker by roughly **one horizontal pixel** if all W entered the host, half a pixel if half entered. The [cell used for electronic calculations](../plan.md) would give nearly three pixels on the same scale. An experimental peak comparison at one concentration cannot select charge compensation in the other. [Sensitivity](sensitivity.csv)
3. **A diffraction assignment fails a symmetry check.** The article's text assigns the 19.03° shoulder to spinel (−1 1 2). In the conventional cubic Fd−3m indexing used for the surface, F centering cancels this reflection exactly. The peak position also implies a = 11.42 Å for those indices, far outside the measured Li–Mn spinels. Indexing it as (111) would give a = 8.077 Å, plausible for Li-poor spinel, yet inconsistent with the three printed local FFT spacings for one common unstrained cubic cell. The evidence for local surface reconstruction survives. A quantitative phase assignment needs more peaks, calibration and a stated indexing basis. [Independent measured standards](standards.csv)

## A pair of indistinguishable bulk analyses

Take the washed Table S2 composition. Assign half the retained W to Li₂WO₄, corresponding to **1.84 wt%** salt in this example. Give both models exactly 0.016875 units of LiₓMn₂O₄ shell and the same amount of layered host. Assume Mn³⁺/Mn⁴⁺, Ni²⁺, Co³⁺, W⁶⁺, O²⁻, no protons and one potential cation site per O in the layered host.

| Per 0.540 Mn, unless specified | Li vacancies compensate W | Host Mn reduction compensates W |
|---|---:|---:|
| W replacing Mn in host | 0.00625 | 0.00625 |
| Missing host Li | 0.01250 | 0 |
| Host Mn³⁺ | 0 | 0.01250 |
| Shell Mn³⁺ | 0.01500 | 0.00250 |
| Shell Li fraction x | **0.889** | **0.148** |
| Mean Mn valence in shell | 3.556 | 3.926 |
| Mean Mn valence in powder | 3.9722 | 3.9722 |
| Total O | 2.040 | 2.040 |

The models even share a common neutral layered parent. Their average Mn valences coincide because reduction moves between shell and interior. Their spectral shapes need not coincide. This constructed ambiguity requires **at least 35% of the W as residual salt** for the central assay and these phase assumptions. At ±1% ratio stress the required minimum spans 21.4–48.4%. The experiment has not determined the actual salt fraction. Excluding this family still leaves alternative defects, phases and valences. [Witnesses](witness.csv) · [Derivation](balance.md#why-the-two-powders-can-tie)

## What would distinguish them?

* **Locate W.** Split identical lots before and after the last wash. Include a W-free heat/pH blank, a measured physical Li₂WO₄ blend and an independently assayed W-substituted reference. Compare W L₃-edge local coordination with W-sensitive diffraction, quantify phase fractions and close all elements across the [wash streams](../../fractions/README.md). W⁶⁺ chemistry and projected EDS overlap alone cannot identify a cation site.
* **Test the shell first.** The examples differ by **0.370 valence units in the shell** but only **0.0247 in the layered interior**. Use spatially resolved Mn spectroscopy on calibrated, sectioned particles over multiple lots. Resolve the shell, measure thickness, mixing and dose artifacts, and blind the comparison to preparation. For either pair of point predictions to have nonoverlapping error bands the total error per local mean must be below half the separation, **0.185** and **0.0123** respectively. At 50% unresolved admixture of a common background the shell allowance halves. A salt- and phase-corrected Li balance offers an orthogonal test. [Error budget](balance.md#decision-rule)
* **Retain both atomistic controls.** Compare W on Mn with and without Li vacancies. Measure the host W concentration and quantify Ni, Co, proton and oxygen changes before attributing a difference to either route. A lower-energy configuration under imposed atom counts is conditional on those counts. Neither this reanalysis nor the modeled energies demonstrate improved battery performance or establish patentability. The separate [matched energy trial](../../yield/README.md) remains necessary.

Run `python3 -B test_evidence.py` here. The offline checks use the standard library. [Source replay and independent optimization](sources.md#replay) are optional.
