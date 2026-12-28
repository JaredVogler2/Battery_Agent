# Verification and attribution

Data reviewed on 28 December 2026. Run commands from `pairing/art`. Offline verification uses the standard library and the [two recipe rows](../../trial_bins.csv). Python 3.12.14 was used. Commands leave the repository unchanged unless `--write` is passed explicitly to the artifact generators.

~~~sh
python3 -B test_art.py
python3 -B evidence.py
python3 -B wang.py
python3 -B challenge.py
~~~

## Physical comparison

[Paper hashes](papers.csv) refer to the article XML, main JPEG and supplement used here. External image replay used Pillow 13.0.0. Substitute a local folder outside the repository. Omit `--fetch-papers` if the four files are already present.

~~~sh
python3 -B evidence.py --papers /tmp/f17-art --fetch-papers
python3 -B wang.py /tmp/f17-art
F17_WANG=/tmp/f17-art python3 -B test_art.py
~~~

* [Wang, Jeong, Nelson, Sridhara, Anderson and McDowell (2025), *Prelithiation of Alloy Anodes via Roll Pressing for Solid-State Batteries*](https://doi.org/10.1002/adma.202508973), [PMC12592915](https://pmc.ncbi.nlm.nih.gov/articles/PMC12592915/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [wang.csv](wang.csv) is adapted from Fig. 1g and Supporting Information Fig. S6b. We select Si return branches, calibrate pixels, omit obscured regions and replace the preloaded terminal coordinate with the text endpoint. Original electrode weights, porosity and electrical conditions come from Results, Experimental Section and figure captions. No original artwork distributed. The assumption of common loading is testable.
* [Frankenstein et al., *Elucidating ‘Transfer-Lithiation’ from Graphite to Si within Composite Anodes during Pre-Lithiation and Regular Charging*](https://doi.org/10.1002/cssc.202401290), [PMC11960597](https://pmc.ncbi.nlm.nih.gov/articles/PMC11960597/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See especially the discussion accompanying Figs. 3–6. Their methods mention two different first-cycle loss figures, 216 and 140 mAh/g. Use their reported full-cell outcomes and nominal dose labels without reconstructing the net inventory.
* Europe PMC title/abstract leads included silicon or Si with prelithiation, pre-lithiation or their participles and solid-state or all-solid, silicon and prelithiation with full cells, and silicon lithiation with interruption or open circuit terms. We selected accessible original data with controls. This was a targeted search. No exclusion of other direct comparisons can be inferred.

## Patent screen

[Source protocol, manifest and cache instructions](../../../../../../../research/patents/international/). IFI CLAIMS Patent Services and Google via [patgr-data build 20261219T040542Z](https://huggingface.co/datasets/patgr-data/us-patent-claims/tree/8dcd3fd4ea75d3aa6a5ff8786bc4363b4ab37a3d), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adaptations include filtering, whitespace normalization, identifier conversion, extraction of selected claims and checksums. Our conclusions are independent. No endorsement implied.

[search.py](search.py) reads only the existing 13 technically filtered shards, verifies cache signatures, and examines US records with claim text. The search is single-process. It uses zstandard 0.25.0. With `/path/to/records` replaced by the path to that cache, run

~~~sh
python3 -B search.py /path/to/records --keep /tmp/f17-art/hits
python3 -B evidence.py --claims /tmp/f17-art/hits
~~~

The [counts](counts.csv) include a per-shard digest of each hit's canonical seven-field row hash followed by the query tags and a line feed, concatenated in cache order. Among 470,163 US claim-bearing rows, 1,341 passed the new lexical rules on title plus claims. Overlapping tags yielded 482 balancing, 203 staging, 970 precharge and silicon and 258 potential assay or blending records. Words can be scattered across unrelated claims. We further read selected claims and examples by hand, prioritizing dose calculations, silicon, actual formation comparisons and joint composition adjustments. [claims.csv](claims.csv) contains 52 selected claims from ten publications. They are not ten independent technologies. Claims may omit symbols or formulas. US applications have a zero inserted after the year for links. The cache's earlier technical gates, US text coverage, terminology, omission of patent descriptions from the search and selective verification can all miss material. We have not determined family identity, prosecution history, current legal status, publication cutoff or enforceability. EP, WO and non-English claims were outside this follow-up.

[scans.csv](scans.csv) pins selected USPTO page images rather than varying PDF metadata. Download each distinct URL to `/tmp/f17-art/NUMBER.pdf` with its decimal number, then run

~~~sh
python3 -B evidence.py --scans /tmp/f17-art
~~~

This compares the actual Group 4 fax streams of the logged pages. We reviewed the tabulated history examples in US12021217B2 pp. 8–9, US12671073B2 p. 12 and relevant grant claims. For US20260162960A1 only a partial USPTO PDF was accessible locally. Pages 4 and 5 confirm the related-art and controlled efficiency graphics. The [description including comparative details](https://patents.justia.com/patent/20260162960) was checked through the text mirror alongside the claim index. The additional apparatus, composition and manufacturing comparisons without logged pages rely on the indexed claim text. Separately verify primary filings before using a limitation to make a legal determination.
