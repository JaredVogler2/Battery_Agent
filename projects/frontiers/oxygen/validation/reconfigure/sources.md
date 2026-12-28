# F19 · Evidence and reproduction

[Results](README.md) · [Methods](methods.md) · [Prior work](art/) · [Song audit](../extension/sources.md) · [Converter audit](../bridge/sources.md)

All source files stay outside the repository. Tables contain computed results. Raw checks use the following sources. The model of settled operation is a calculation with measured cell data, manufacturer specifications and explicit assumptions.

## Cell data

Munsoo Song et al., [Enhancing the longevity of lithium-manganese-rich layered oxides by promoting oxygen redox reversibility](https://doi.org/10.1038/s41467-026-76366-x), *Nature Communications* (2026). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13534720/) · [Source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13534720.1/41467_2026_76366_MOESM3_ESM.xlsx) · [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). See the original terms and third-party notices. No source curves, plots or workbooks are included.

[records.py](records.py) reuses the [original reader](../extension/source.py) and [profile integration](../extension/voltage_profile.py). It verifies workbook SHA-256 `794eaa3c5caebd190f1993deb4d4f2de9497aebb9f975e7bc7f013e87cfaf2d5`. Read `Supplementary Fig. 33`, 4320 graphite pouch, J/K, M/N, P/Q and S/T. Select discharge after the capacity reset, cycles 5, 50, 150 and 400. At 25 °C after formation the upper and lower voltage limits are 4.3 and 2.0 V. The methods give about 11.7 A and also 0.33 C with 40.9 Ah nominal. Their product is 13.497 A. Keep the reported 11.7 A and stress the electronics at the alternate value on the same curves. The actual rate dependence of the cell cannot be inferred from this sensitivity.

[Inputs](inputs.csv) integrate in reported Ah order with piecewise linear voltage and the first short interval held at its first value. Split intervals exactly at thresholds, preserving rebounds. Duplicate-charge jumps have zero area. For [mixed-profile challenges](mismatch.csv) use the last voltage at duplicates for interpolation on a common Ah axis until the first cutoff. The reported masses and specific energies in the original study do not give a verified all-in pack mass. The 750 g of common mass per cell is a sensitivity reference. These four curves cannot establish a distribution of mismatch, lifetime-integrated energy or the price of reaching the measured profiles.

## Electrical parts and packaging

- Infineon [IPT015N10N5 data sheet](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipt015n10n5-datasheet-en.pdf), rev. 2.4, 4 May 2023. SHA-256 `2f4a45447ae543c9202acbf012dd3859d784d8ae64348617bdc63eeadc142e3c`. The 100 V MOSFET has 1.3 mΩ typical and 1.5 mΩ maximum at 10 V gate drive, 150 A and 25 °C junction (p. 4). Its 211 nC maximum gate charge is for a 0–10 V transition at 50 V and 100 A. The [temperature table](device.csv) was digitized from the vector paths in diagram 9 on p. 8, starting paths 7 and 53 in PyMuPDF. Page coordinates in points use $x=85.372+0.90024(T+55)$ and $R=(364-y)/68.8$ in mΩ. Rounded upper-curve scenarios at 25, 60, 100, 125 and 150 °C provide a challenge. Neither actual resistance at 11.7 A divided among parallel parts nor production tolerances follow from this graph. At 2.2 mΩ one device carrying 11.7 A dissipates 0.301 W. Multiplying by the 62 K/W figure on p. 3 gives 18.7 K under that board assumption, with 40 K/W given for a larger copper area. Dense packages, transient energy and thermal coupling require independent checks.
- The Infineon [related part page](https://www.infineon.com/part/IPT012N08N5) includes a manufacturer record for ordering code **IPT015N10N5ATMA1**. The replay explicitly selects that code in the embedded metadata. Its `packageDetails` specifies PG-HSOF-8-1, 10.375 × 9.9 mm, 774 mg. The acquisition hash was `0a7733975bc5de54cb8efb5663102e9885ae15b0ed615b4831c792883361673c`. The page is dynamic, so the replay checks the part number and each field. This is nominal package weight. Summed body areas alone are about 503 cm² for 490 devices.
- Analog Devices [LTC7001](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc7001.pdf), Rev. G, p. 3 and note 7. SHA-256 `2fc8d931da744f5d279e15e2dc8fb7e80feba17e22460c0210fdd29350b04815`. Typical total supply current with charge pump regulating is 225 µA in the specified ON or sleep case at $V_{TS}=12$ V and open BST. Pricing that current at 12 V for 93 banks gives 0.251 W, only an order-of-magnitude check on the 1 W differential allowance. Floating supplies, gate paths, off-state leakage, monitoring, protection, reliability and fault responses are unresolved. These parts have no system qualification here.
- Copper-equivalent resistivity 0.017241 Ω mm²/m at 20 °C, density 8.96 g/cm³, 50 mm per bank and an inverse-area resistance law are modeling assumptions. The cold copper assumption favors the hot semiconductor cases. Current crowding, contacts, dielectric clearance, bus rails, connectors, thermal hardware and enclosures can increase the cost.

## Comparators

[TDK-Lambda i9C specification](https://product.tdk.com/system/files/dam/doc/product/power/switching-power/dc-dc-converter/specification/i9c_spec.pdf) v3.3, 30 March 2026, SHA-256 `87cb57f4d7d3caee60dacaf70d080a95e3fd9a1e3d1f5628641450c1881f7ef8`. The 1.5 kW rating and 115 g maximum flanged baseplate version give an illustrative electronics allowance. A 16s tail drawing $3\times11.7\times240=8424$ W just below the threshold gives six modules by power alone, or three for 120 cells on an equal per-cell basis. This assumes ideal utilization, with no taper, derating, current-sharing allowance or cooling. The actual output trim stops at 60 V. The [previous bridge study](../bridge/) used manufacturer curves with a different voltage requirement. The ideal bypass, 98% and 99% converter efficiencies and the ability to reach any allowed bus target in this comparison are independent hypotheses. Combining those assumptions with the example mass is deliberately demanding. Ji et al. [studied reconfigurable topology](https://doi.org/10.1016/j.est.2020.101213). See [prior work](art/) before interpreting any of the arrangements as original.

## Replay

From this directory, Python standard library suffices for the offline comparison and tests. The raw check also needs openpyxl and PyMuPDF. The scripts check existing files by default. Add `--write` to `records.py` to regenerate the four input tables, then to `compare.py` for all derived results.

~~~sh
python3 -B compare.py
python3 -B test_reconfigure.py -v
~~~

Example download and raw check, with separate temporary directories and both optional tests enabled.

~~~sh
export F19_CELL=$(mktemp -d)
export F19_PARTS=$(mktemp -d)
workbook=41467_2026_76366_MOESM3_ESM.xlsx
curl -fLsS "https://pmc-oa-opendata.s3.amazonaws.com/PMC13534720.1/$workbook" -o "$F19_CELL/$workbook"
curl -fLsS https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipt015n10n5-datasheet-en.pdf -o "$F19_PARTS/ipt2.pdf"
curl -fLsS https://www.infineon.com/part/IPT012N08N5 -o "$F19_PARTS/IPT012N08N5.html"
curl -fLsS https://www.analog.com/media/en/technical-documentation/data-sheets/ltc7001.pdf -o "$F19_PARTS/ad.pdf"
python3 -B records.py "$F19_CELL" --parts "$F19_PARTS"
python3 -B test_reconfigure.py -v
~~~

Review any changed digest, missing related-product data or vector-path mismatch against the original publications before updating the extraction.
