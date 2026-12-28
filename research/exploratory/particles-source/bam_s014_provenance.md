# Particle-size percentiles of BAM-S014 NMC111 cathode powder

Sebastian Recknagel, Silke Richter, Marion Hoppe, Angela Meckelburg, Carsten Prinz, Janina Roik and Carlos Abad (2025). [Powering precision: development of a certified reference material for elemental composition analysis of lithium nickel manganese cobalt oxide (Li-NMC) cathode material for lithium-ion batteries](https://doi.org/10.1007/s00216-025-05766-7). [Table 7](https://pmc.ncbi.nlm.nih.gov/articles/PMC12003504/#Tab7). [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12003504/fullTextXML). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Run `python bam_table.py` in this folder. The script extracts the seven numbered rows in original order, renames headers to include units and omits the two summary rows. It checks percentile ordering and compares calculated means and sample standard deviations with those displayed in Table 7.

- Seven laboratories measured aliquots of the same BAM-S014 Li-NMC111 material. They dispersed 0.4–1 g of powder with ultrasound and measured by ISO 13320 laser diffraction using the Fraunhofer approximation. The source gives particle-size percentiles in µm. No explicit weighting basis is stated in the article. No image segmentation or boundary-particle filtering is involved. Do not infer individual counts, radii, a full histogram or a distribution family from these quantiles.
- The authors report d10, d50, d90 means of 6.18, 11.24, 19.06 µm with interlaboratory SD of 0.24, 0.21, 0.56 µm. Means from the displayed rows are 6.182857, 11.245714, 19.055714 µm. The displayed d50 values average to 11.25 µm when rounded to hundredths. The discrepancy is consistent with independent rounding but unconfirmed. All three recalculated sample SDs match to 0.01 µm.
- Particle-size values are informational, as parameter-specific homogeneity data were unavailable. Elemental composition is certified.

SHA-256 for 12003504.xml is `765666529f35f5dfb3fa25afdf1af446e6dcbf567ac79f08bbc27e0f1eec868f`. SHA-256 for bam_s014_table7.csv is `86f946997149c744c5d54ff9eeedf78a77bf456ff32172f6cf682dde99d45b0c`.
