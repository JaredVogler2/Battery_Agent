# Tungsten in a lithium-rich cathode

[Main result](../wash.md) · [Claim comparisons and four preparation histories](prior.md) · [Next experiment](../fractions/) · [Defect calculation plan](plan.md) · [Selected relaxations](models.md) · [Electrostatic checks](review/) · [Which findings distinguish the mechanisms?](evidence/)

**The best experiment is a mass balance coupled to discharge tests.** A wash can remove inactive material, exchange Li, carry off active particles or change how easily the electrode passes current. In two published preparations the reported improvement would take more mass loss than removing tungsten salt alone can supply under the stated accounting assumptions. That narrows the explanations. It does not yet establish which one works. A third preparation suggests testing deliberate retention of some W. A fourth shows why a single residual-Li result can be misleading.

For the atomistic comparison we distinguish a W substitution from a W substitution with two missing Li. The [coordinates](1514066.cif) are [COD 1514066](https://www.crystallography.net/cod/1514066.html), [CC0](https://creativecommons.org/publicdomain/zero/1.0/), from [Lee et al.](https://doi.org/10.1088/0953-8984/24/45/456004). See [cell expansion and symmetry](crystal.py) and the [periodic CP2K input generator](deck.py).

## Patent search and its limits

[IFI CLAIMS Patent Services and Google, via patgr-data](https://huggingface.co/datasets/patgr-data/us-patent-claims/tree/8dcd3fd4ea75d3aa6a5ff8786bc4363b4ab37a3d), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Modifications include filtering, normalizing whitespace, separating numbers from claims and assigning search tags. We reused the [13-shard screen, hashes and triage](../../../../../../research/patents/international/) and the [review tools](../../reconfigure/art/).

* [W, wash, salt, spinel and lithium-rich terms](literature.py) produced [709 records](matches.csv), 672 with US claims plus 6 US, 14 EP and 17 WO titles only.
* [Expanded queries](variants.py) found [771 US records with claims](variants.csv), comprising 570 surface or spinel hits, 188 liquid or wash hits and 14 Li-vacancy hits with one within-pass overlap. 172 already appeared in the first pass. Total 1,308 publications. The latest hit is dated 17 September 2026.
* [Deliberate sample](selection.csv) of 16 US documents, [77 individual claims](selected.csv). [75 match](comparison.csv) Justia after retaining only lowercase letters and digits. Two differences involve the position of a “wherein” block in US11437609B2 claim 1 and the formula in US11532815B2 claim 4. See the [14 grant, publication and page checks](pages.csv) and [related documents and images](additional.csv). Matching alphanumeric strings cannot verify signs or punctuation, and the two transcriptions may share an upstream source.
* [Selected family links and recorded events](families.csv) include a later grant and a final rejection. These are indexed extracts, with relationships restricted to documents in the table. They do not provide a complete file history, current enforceability, full priority analysis or proof of what a claim means.
* This sample misses other languages, non-US claims, records dropped by the initial filter and potentially important documents in related classifications. It does not count independent inventions. It includes false positives. See also [wash-control literature](../fractions/control/). A professional search and review of public disclosures, inventorship and prosecution histories would be needed before relying on rights.

## Reproduce the checks

The offline tests and balances use Python 3.12 and the standard library. The optional caches follow the central screen. Use separate scratch directories for licensed inputs. The scans and web family checks also require the [review dependencies](../../reconfigure/art/README.md). The URLs and hashes for the extra manual table checks are in [additional.csv](additional.csv). Place those files under their listed names in the documents directory.

~~~sh
python3 -B inventory.py
python3 -B test_tungsten.py
python3 -B deck.py near --w
# Optional source checks
python3 -B literature.py /cache/records --keep /cache/w
python3 -B variants.py /cache/records --keep /cache/extra
python3 -B ../../reconfigure/art/review.py --oxide --claims /cache/w /cache/extra --documents /cache/docs --fetch
python3 -B ../../reconfigure/art/families.py /cache/docs --oxide --fetch
F19_OXIDE_HITS=/cache/w:/cache/extra F19_ART_DOCS=/cache/docs F19_FAMILY_DOCS=/cache/docs python3 -B test_tungsten.py
~~~

Omit `--fetch` if the original files are already cached. Use `--write` to regenerate results only after reviewing input changes. Manual interpretations and decimal transcriptions remain subject to review, even if every hash matches.
