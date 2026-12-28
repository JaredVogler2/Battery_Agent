# Patent review of five battery experiments

28 December 2026 · [Earlier search of U.S. grants](../) · [Publication assessment](../../publication-review.md) · [Public disclosures](../../disclosures.md)

**No filing recommendation on the available evidence.** We found close precedents for a leakage equation, silicon alloy loading, electrolyte tracer switching, partial-power conversion and recovery tests at multiple currents. A narrower experiment may still produce a useful, unexpected improvement. Establish that improvement against the closest existing method before treating a difference in the wording of a claim as technically important.

| Study | Close precedent | Decision and result that would change it |
|---|---|---|
| [F16 · Loss diagnosis](diagnosis.md) | US10908227B2, description near Figs. 4D–4E | Set aside a broad claim on charge loss per time and voltage. Show that checking the full charge history beats the simpler endpoint checks on independently metered, partial records. |
| [F17 · Silicon inventory](silicon.md) | US12283662B2, continuation US20250201914A1, EP4597614A1, US11626591B2 | A different positive electrode alone does not distinguish the continuation. Use matched assays of inward room, outward reserve and alloy composition to predict blind full-cell outcomes. |
| [F18 · Magnesium measurements](magnesium.md) | US4483748A, EP3300159A1, US12656307B2, US10876980B2 | Compare post-discharge labeling of an isolated specimen against rinsing and two-sided labeling, including hidden solids and incomplete liquid exchange. Independently test false structural returns. |
| [F19 · Cathode and power delivery](oxygen.md) | US12451716B2, US20240372378A1, US20230223517A1, US20260125282A1 | Test a fixture against calibrated meters and actual power ratings. For a coating, show a reproducible interaction with the core after measuring where the coating landed. |
| [F20 · Recovery timing](recovery.md) | US11526639B2 claims 8–9, US8854003B2, CN118519057A, Chernous'ko (1968) | Test a separate end clock and specimen budget against ordinary current monitoring and fixed schedules. Seek fewer specimens for the same independently verified coverage. |

These are technical recommendations. Paper merit, newness of a specific claim, nonobviousness, implementability and the right to use a product require different evidence. We prepared no application, contacted no third party about filing and did not determine ownership, validity, expiry or freedom to operate.

## What the search actually covered

[patgr-data](https://huggingface.co/datasets/patgr-data/us-patent-claims/tree/8dcd3fd4ea75d3aa6a5ff8786bc4363b4ab37a3d) packages Google Patents Public Data, supplied by IFI CLAIMS Patent Services and Google under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We used build 20261219T040542Z. Its manifest reports **22,330,397 U.S. publications** with some English claim text in **19,088,576** of them. It also has **9,284,319 EP** and **6,255,248 WO** publications with titles and dates only. The index can omit claims and formulas. It warns about pre-1976 coverage. Dates, family relations, translations and current claims require checking against the responsible offices.

We checked [hashes](source.csv) while streaming 13 shards and applied the following filters to all 37,869,964 rows. These counts describe computation. Only selected passages were read closely.

1. [ASCII substring search](catalog.py) over the available row, including all supplied claim text, retained 2,698,080.
2. [Technical terms](technical.py) narrowed the U.S. material. 875,636 rows remained across all countries, including 486,485 U.S. rows. Of those U.S. rows, 470,163 contained claim text.
3. [Study expressions](motifs.py) over normalized titles and available claims produced 7,674 matches in **6,831 distinct publication records**. The rules are exploratory, refined after seeing results. They can join terms from unrelated claims. The latest hit was dated 17 September 2026. This is no guarantee of coverage through that date.

| Study | U.S. records | With claims | EP titles | WO titles | Total | Selected U.S. publications / claims |
|---|---:|---:|---:|---:|---:|---:|
| F16 | 695 | 694 | 147 | 101 | 943 | 6 / 29 |
| F17 | 1,787 | 1,787 | 115 | 97 | 1,999 | 9 / 38 |
| F18 | 934 | 924 | 77 | 133 | 1,144 | 7 / 35 |
| F19 | 2,222 | 2,222 | 7 | 11 | 2,240 | 8 / 37 |
| F20 | 624 | 624 | 8 | 7 | 639 | 17 / 27 |

A publication can match multiple studies. The union has 6,128 U.S., 354 EP and 349 WO records. A publication and a grant can describe the same invention. [All hits](index.csv) · [Filter counts by country and shard](counts.csv) · [Selected claim numbers](selection.csv) · [Selected text](selected.csv)

**The narrow filters missed known examples.** The first-claim search from [the earlier work](../) produced 1,096 distinct U.S. grant numbers. Only 286 also appear among this screen’s 2,294 ordinary U.S. A, B1 or B2 grants. Looking up the earlier 14 selected controls [directly by number](controls.csv) recovered all 14 source records. Only five hit this screen. The final technical expressions missed the other nine, including a thermoresponsive electrolyte. The newer screen supplements the earlier one. These deliberately selected controls cannot estimate overall recall.

## Claim and document checks

[Comparison table](comparison.csv) · [Source PDFs by address and hash](documents.csv) · [US page image hashes](images.csv) · [Supplementary queries](queries.csv) · [Returned identifiers](supplement.csv)

The 166 selected claim extracts from 47 U.S. publications are a purposeful sample. For each selected text we collapsed whitespace and removed the numeric heading. For the [second transcription check](compare.py), we retained only lowercased alphanumerics and compared to the public Justia page. **159 keys matched.** This checks a representation, not legal equivalence. Even identical keys can lose division bars, mathematical signs, chemical drawings, scope or context. Both services may use common source material.

| Exception | What the original page shows |
|---|---|
| US11422199B1 claim 16 | The sorting clause comes at the end, on PDF p. 21. Justia moves it ahead of the steps. |
| US12656400B2 claim 11 | The two integration conditions follow the selection of the time window, PDF p. 15. The mirrored equations move. The division in claim 13 also needs the image even though the normalized strings agree. |
| US11626591B2 claim 17 | The two equations appear separately under (vii) and (viii), PDF p. 27. Only the second term of the second expression involves division by the capacity ratio. |
| US12308382B2 claims 1, 2, 6, 11 | No Justia claim transcription retrieved. We checked the printed grant on PDF pp. 14–15, including the composition and alloy fraction, and followed the grant cover to [US20220173431A1](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/20220173431). |

Supplementary searches used Google Patents with the expressions and requested result counts logged on 28 December 2026. Nine queries returned 138 publication IDs in total from the first displayed groups. Twenty-seven other requests were unavailable. An unavailable response carries no negative evidence. Reported totals and ranking are service outputs and can change. Selected Chinese, Japanese, EP and WO documents were obtained individually. Their summaries are technical readings in the original language or of the available text and require expert legal translation. A WO publication is an application, not a global grant.

The PDF ledger records sources we could obtain and fingerprint. A row marked **partial_scan** means only the listed complete page-image streams were available in a truncated response. In particular a formula in the description cannot substitute for the original claim drawing. U.S. scans can be rewrapped with different metadata on each download. The page hashes refer to the compressed monochrome page images, in order. The other PDFs use whole-file hashes. No inference about legal status follows from successful retrieval.

## Disclosure and patent procedure

- **Novelty and combination arguments.** Compare each complete proposed claim against each individual disclosure, including figures, examples, descriptions and publications outside patents. A reason to combine known features is a separate inventive-step question. See [EPO guidance](https://www.epo.org/en/legal/guidelines-epc/2026/g_vi_1.html) and U.S. [§102](https://www.law.cornell.edu/uscode/text/35/102) and [§103](https://www.law.cornell.edu/uscode/text/35/103). This screen lacks a comprehensive family, classification, prosecution, sales and non-patent search. An unpublished application may later matter.
- **Engineering evidence.** Document the actual fixture, signal path, uncertainty limits, physical effect and comparison tests. A calculation on routine hardware can face [eligibility](https://www.uspto.gov/web/offices/pac/mpep/s2106.html) issues. Enablement and written description also need review under [§112](https://www.law.cornell.edu/uscode/text/35/112).
- **Who conceived what.** This release involved AI assistance. U.S. [inventorship guidance, 28 November 2025](https://www.govinfo.gov/content/pkg/FR-2025-11-28/pdf/2025-21457.pdf) treats AI as a tool. Only natural persons may be inventors. Preserve dated human records of conception against specific proposed claim elements. No such determination follows from a commit author, model output or project ownership.
- **Public release.** The project owner requested public GitHub release. The [disclosure record](../../disclosures.md), previous releases and public commit history must enter any priority analysis. A commit date alone does not prove the earliest public availability or establish filing priority. Public material can impair patent rights. [EPC Article 54](https://www.epo.org/en/legal/epc/2020/a54.html) has broad prior-art scope and [Article 55](https://www.epo.org/en/legal/epc/2020/a55.html) has narrow exceptions. Assess [U.S. disclosure exceptions](https://www.uspto.gov/web/offices/pac/mpep/s2153.html) with qualified patent counsel. Assume no grace period for planning purposes.

## Reproduction and attribution

Run from this directory. The ordinary offline checks require Python 3.11+ and the surrounding repository. Optional replay used zstandard 0.25.0 for the index and lxml 6.1.1 for the HTML. Source download is about **18.88 GB** plus temporary storage for filtered data, text, HTML and images if requested. Use a new cache when changing upstream filters.

~~~sh
python3 -B test_protocol.py -v

work=$(mktemp -d)
python3 -B catalog.py "$work/data"
python3 -B screen.py "$work/data" "$work/hits" --keep
python3 -B screen.py "$work/data" "$work/hits" --collect "$work/out"
cmp index.csv "$work/out/index.csv"
cmp counts.csv "$work/out/counts.csv"
python3 -B extract.py "$work/hits"
python3 -B controls.py "$work/data"
PATGR_HITS="$work/hits" python3 -B test_protocol.py -v
~~~

The next checks require online source availability and may differ if a site changes. The HTML check compares the outcomes with the recorded set, including any missing pages. The PDF check accepts identical page images when the U.S. wrapper changes and otherwise fails on content changes. An optional list of publication IDs restricts it to specific documents.

~~~sh
python3 -B compare.py "$work/html" --fetch
python3 -B documents.py "$work/pdf" US11526639B2 US11422199B1 --fetch
~~~

The [patgr index format](https://github.com/elfenomenokim/patgr/blob/main/src/index.rs) stores one compressed frame per publication. The seven fields include the source number, title, available claim text and four date fields. The SHA-256 of a matched record uses compact UTF-8 JSON with the field order preserved. The triage hash for each shard and country concatenates binary record hashes in scan order before hashing. The selected text hash uses UTF-8 after normalization. The short U.S. application numbers in the source omit one zero in the annual serial number. Selected A1 links reinsert it. The date fields retain the source's YYYYMMDD representation. Missing values are blank.

**Attribution.** IFI CLAIMS Patent Services and Google, via the [pinned patgr-data build](https://huggingface.co/datasets/patgr-data/us-patent-claims/tree/8dcd3fd4ea75d3aa6a5ff8786bc4363b4ab37a3d), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The filtered metadata, normalized titles and selected patent text are adapted from that source. Our additions include filters, hashes, number conversions, counts and interpretations. The external PDF and HTML files remain with their publishers. No endorsement is implied.
