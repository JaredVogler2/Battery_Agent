# Where the numbers came from

[Study](README.md) · [Mass balance](balance.md) · [Choosing a blend](sorting.md) · [Independent critical checks](audit/sources.md) · [Voltage data](positive/)

Reviewed on 28 December 2026. Values are transcribed facts and calculations. The source documents, page images and publisher figures remain with their hosts. The [extraction checks](sources.py) include retrieval URLs, file or abstract digests and searchable facts.

## One investigation, two publications

Takuya Matsuyama, Toyota, [US 2022/0173431 A1](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/20220173431), 2 June 2022, PDF pp. 11 and 13, paragraphs 0055–0059, 0084–0085, and [US 12,308,382 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12308382), 20 May 2025, pp. 12, 14–15. Read Example 1, comparison 3, Table 1, Fig. 5 and grant claims 1, 6 and 11. The same weights and capacities appear twice. Use one series. See [USPTO file hashes](../../../../../research/patents/international/documents.csv), [searchable application text](https://patents.justia.com/patent/20220173431) and [claim differences](../../../../../research/patents/international/silicon.md).

| Component | Active material, g | Vapor-grown carbon fiber, g | Sulfide, g | Solvent, g | Mixture used, mg per cm² |
|---|---:|---:|---:|---:|---:|
| Positive | 1.5 | 0.023 | 0.239 | 0.8 butyl butyrate | 18 |
| Negative | 1 | 0.04 | 0.776 | 1.7 heptane | 5.4 |

Example 1 uses Nb-containing protection on O2-type Li₀.₇Mn₀.₅Ni₀.₂Co₀.₃O₂, a Li₂S–LiBr–LiI–P₂S₅ electrolyte and elemental Si plus Li–Si. The alloy feed is 0.44 g lithium and 0.375 g Si. The separator contains 65 mg of electrolyte on 1 cm². The foils are Al and Cu. The comparison varies the alloy fraction of negative active material. First charge and discharge both include constant-current and constant-voltage operation, at 0.105 mA to 4.8 and 2.0 V respectively. No masses of individual dry coated oxides, amounts passed on charge or separate electrode histories accompany [the seven values](table1.csv). The text says capacity of the positive electrode. The denominator used here is an assumption. No formation or continuous pressure schedule has been inferred from a pressing step.

## Crystals and available charge

* Zeilinger et al., [Li₁₇Si₄](https://doi.org/10.1021/cm400612k) ([search record](https://scispace.com/papers/single-ncrystal-growth-and-thermodynamic-stability-nof-li-45idvlfo86mo?utm_source=chatgpt&utm_medium=tool)), [supplement](https://doi.org/10.1021/cm400612k.s001) p. 2, Table S1, 298 K. The single crystal has 20 formula units in 6576.3(2) Å³ and density 1.163 g/cm³. Use 4.25 Li/Si for this specific ideal crystal. The historical assignment of 4.2 gives a slightly different match listed in [basics.csv](basics.csv). For Li₁₅Si₄ use [the 298 K crystal](https://doi.org/10.1021/cm402721n.s003), four formula units in 1220.5(13) Å³. For Si use eight atoms in a cube of edge 5.431 Å. [Further references and constants](../extension/sources.md)
* Iwamura et al., [Scientific Reports 5, 8085](https://doi.org/10.1038/srep08085), Figs. 3a and 7a and accompanying text. Mass-specific extractions of 1007 and 1219 mAh/g alloy for pellet and sheet configurations differ by 212. Their powder uses nominal 21:5 composition. Applying just that difference to the alloy mass in arm C would give 4.83 mAh per g positive. This illustrates why an assay alone cannot establish accessible capacity. Particle size, interfaces and electrode forms differ. Kim et al. [Advanced Science](https://doi.org/10.1002/advs.202301381) also examine the contact and distribution of Li–Si and sulfide. No fitted utilization fraction comes from these papers.

## How much inactive mass is realistic?

* Cao et al., [Advanced Materials](https://doi.org/10.1002/adma.202105505), [author manuscript](https://www.osti.gov/servlets/purl/1837859) pp. 10–11 and 23–26, [search record](https://scispace.com/papers/amphipathic-binder-integrating-ultrathin-and-highly-ion-6xnj46e2j1?utm_source=chatgpt&utm_medium=tool). The thin pressed membrane has 7.9 mg/cm² at 47 µm. Cell 3 uses LiCoO₂, Li₃InCl₆ and an In-based counter electrode. The reported 175 Wh/kg includes the negative electrode, while 325 Wh/kg excludes it. We transfer only a membrane mass in one scenario.
* Changhong Wang et al., [supplement, Table S1, p. 6](https://doi.org/10.1021/acsenergylett.1c02261.s001), [search record](https://scispace.com/papers/solvent-free-approach-for-interweaving-freestanding-nand-l2keq3m0j296?utm_source=chatgpt&utm_medium=tool). Adopt the analysis dimensions, 22 positive sheets of 10 × 5 cm² and 23 negative sheets of 10.2 × 5.2 cm², foil thicknesses of 15 and 6 µm and scenario density of 1.64 g/cm³ for Li₆PS₅Cl. Use NIST densities for [Al](https://physics.nist.gov/cgi-bin/Star/compos.pl?matno=013) and [Cu](https://physics.nist.gov/cgi-bin/Star/compos.pl?matno=029). With 44 positive faces the listed 4 mAh/cm² would give 8.8 Ah, short of the listed 10 Ah. We do not import that total or the 3860 mAh/g printed for Si-C-450. The 15, 20 and 25 µm sulfide membranes in our calculation are scenarios.
* Wubin Du et al., [supporting information](https://doi.org/10.1021/acsenergylett.2c01637.s001), pp. 4, 6, 23. A sulfide-compatible high-voltage composite has substantial inactive mass. The [electrode comparison](pairing/) examines this limitation.
* Two abstract-only checks warn against claiming the first high-energy sheet. Jing et al., [Advanced Materials](https://doi.org/10.1002/adma.202312305) ([search record](https://scispace.com/papers/high-performance-sheet-type-sulfide-all-solid-state-1qy7rwefe1m8?utm_source=chatgpt&utm_medium=tool)), report a Li₄.₄Si-modified nanosilicon cell at 303.9 Wh/kg and 5.22 mAh/cm². The abstract separately mentions 96.16% retention after 100 cycles at 0.5 C, 1.18 mA/cm². Hu et al., [Advanced Materials](https://doi.org/10.1002/adma.202401909) ([search record](https://scispace.com/papers/fusion-bonding-technique-for-solvent-free-fabrication-of-all-4xjxwgse75?utm_source=chatgpt&utm_medium=tool)), report a thin membrane and a 326 Wh/kg bulk pouch. We could not establish common energy denominators or shared cycling conditions from these abstracts.

## Reproduce

From this folder with Python 3.11 or later, the offline commands need only the standard library. They check all 18 generated tables and the graphic. The optional optimization replay uses NumPy and SciPy and solved 347 comparison problems. The optional source step uses PyMuPDF and lxml. Dynamic HTML and XML can change. The checker reports such changes and verifies selected facts, requiring exact hashes for the four downloaded PDFs and the two abstracts.

~~~sh
python3 -B tables.py
python3 -B figure.py
python3 -B test_alloy.py -v
python3 -B verify_lp.py
python3 -B sources.py /tmp/f17-originals --fetch
F17_ALLOY=/tmp/f17-originals python3 -B test_alloy.py -v
~~~

The witness calculations retain rational numbers. CSV values are rounded for display. Blank values indicate no admissible value or an inapplicable field. Read [audit](audit/), [positive](positive/) and [pairing](pairing/) for their separate tests and source instructions.
