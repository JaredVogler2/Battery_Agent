# What the measurements support

[Design](README.md) · [All 54 markers](s1.csv) · [Nine comparisons](readings.csv) · [Extraction](s1.py)

## Experimental anchor

Eylul Ergun, Daniel Rourke, Shabdiki Chaurasia, Tulsi M. Poudel, Patrick J. Cappillino and Ertan Agar, [Influence of Alkali Cations on Redox Matching and Capacity Access in Redox-Mediated Flow Batteries](https://doi.org/10.1021/acsomega.5c08835), ACS Omega, published online 31 December 2025. The [open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12809325/) uses a [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/). Sections 2.2, 2.5 and 4 describe the following conditions.

- Both ferri/ferrocyanide liquids started at 50% oxidation, nominally 25 and 95 mL. Total mediator concentrations were 0.100, 0.150 and 0.200 M in 1 M corresponding chloride. The 5 cm² cell ran at 10 mA/cm² with ±0.5 V cutoffs. Section 4.4 reports 20 mL/min, used for the [one-pass conversion estimate](REVERSAL.md).
- The small reservoir received Prussian blue pellets. The authors describe introduction in the fully charged state, a 70/20/10 dry mass ratio of Prussian blue, carbon black and PVDF, and a theoretical 124 mAh/g of Prussian blue.
- [Supporting information](https://doi.org/10.1021/acsomega.5c08835.s001), Figure S1, pages 1–2, uses the second baseline and fourth loaded discharge for each concentration. The article body mentions the third discharge. We follow the explicit S1 cycle numbers 2/6, 9/13 and 16/20. At 100 mM potassium the third loaded point is about 102.5 mAh versus 103.8 on the fourth.

The [supporting file](https://api.figshare.com/v2/articles/30979005) carries [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The two numeric source tables `s1.csv` and `readings.csv` are attributed reconstructions under those terms. We converted vector marker coordinates into approximate readings and calculated differences, nominal bounds and minimum equivalent volumes. The authors have not endorsed this analysis. The original PDF and figures are not redistributed here. The model and its design table use the stated assumptions independently of these readings.

## Check the inventory before interpreting gains

At the nominal 25 mL, a 0.200 M one-electron liquid holds 134.0 mAh across **the entire 0–100% range**. Figure S1 cycle 16, before adding pellets, reads about **154.4 mAh for potassium and 147.9 mAh for sodium**. Those values require at least 28.8 and 27.6 mL respectively at the labeled concentration if the liquid alone supplies the charge. These are equivalent volumes. Actual volumes were not measured here.

The calculation uses the plotted zero line, axis height and axis maximum for each panel. Allowing a full marker radius of 2.625 graph units independently on both axis ends and the marker center, even the deliberately loose lower estimates are 139.49 and 135.43 mAh. This stress check covers graph geometry only. Tubing inventory, actual concentration, charge accounting or figure labels need clarification. No correction is applied. The 100 mM potassium baseline fits the nominal limit. Under the initial matched-solid assumption and a full nominal mediator range, the 100 mM potassium counter geometry allows up to (25 + 95)/2 × 2.68015 ≈ 160.8 mAh for an ample solid. Its 103.8 mAh reading falls well below that ceiling. The larger-cell readings give no evidence that this bound caused the reported utilization.

## Why the incoming solid matters

The blue charge curve in [Figure 3a](https://pmc-oa-opendata.s3.amazonaws.com/PMC12809325.1/ao5c08835_0003.jpg) suggests about 94% solid oxidation at 95% mediator oxidation. In the archived 684 × 160 image, the first panel spans approximately columns 36–224 and rows 135–4. The blue line at column 215 lies around rows 11–14. This mapping combines a coated electrode curve with a Nernst calculation. It does not directly measure a pellet endpoint in a working tank. Use a **6 percentage point shortfall as a stress scenario**. The 2.968 g label in Figure S1 could imply 257.6 mAh if it denotes composite pellets containing 70% active mass, or 368.0 mAh if it denotes active mass. Six percent corresponds to 15.5 or 22.1 mAh, respectively. Either exceeds the proposed 45 mL cell's 8.55 mAh allowance for a full blank and a 100 mAh test. This is why the proposal requires a direct charge assay.

## Earlier work and scope of the proposal

- [Goulet and Aziz, 2018](https://doi.org/10.1149/2.0891807jes) used unequal volumes and 50% starting oxidation in symmetric stability tests. They discuss crossover when conditions depart from symmetry.
- [Moghaddam et al., 2021](https://doi.org/10.3390/molecules26082111) treated booster thermodynamics and kinetics. [Neyhouse et al., 2023](https://doi.org/10.1149/1945-7111/ace938) deliberately used compositional imbalance to quantify crossover and showed how capacity can grow.
- [Rourke et al., 2025](https://doi.org/10.1149/1945-7111/ae0c41) studied Prussian blue pellet formulations with both liquids starting at 50% and discuss residual electrolyte in tubing and electrodes. Their flow-cell section includes 15/30 and 25/90 mL tests.
- Related U.S. first claims include [US11876270](https://patents.google.com/patent/US11876270B2/en) on an alkaline ferrocyanide system with a metal hydroxide, [US11916271](https://patents.google.com/patent/US11916271B2/en) with a lithium iron phosphate or ferric phosphate solid and [US8916281](https://patents.google.com/patent/US8916281B2/en) on iron-based rebalance cells. These limited comparisons do not establish patentability or freedom to operate.

The research contribution proposed here is the **joint bound for the two measurements**, the starting fraction that preserves both and the matched-solid pilot. The ingredients, conservation principle and general need for capacity balancing are established.

## Replay the reading

Obtain the [hash-pinned PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12809325.1/ao5c08835_si_001.pdf) and run the following from this folder.

```sh
python3 -B s1.py /path/to/ao5c08835_si_001.pdf
```

The parser accepts only SHA-256 `fa730c7ae106749c4d1290d2805233075f9a3d0b2a91bc5937f4ee752a900fd1`. It reads the original compressed vector stream. Panel identities, axis maxima, concentration labels, mass labels and cycle numbering are transcribed from the figure. Coordinates and arithmetic retain extra digits for reproducibility. They are not instrument precision.
