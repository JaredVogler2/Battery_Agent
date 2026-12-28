# When smaller series steps matter, and where they are already described

F19 · 28 December 2026 · [Pack calculations](../) · [Selected claims](selected.csv) · [Count sensitivity](counts.csv)

**Do not lead with voltage-triggered reconfiguration, a low switch count or equal-size strings.** All have close precedents. A narrower question is whether one measured set of contact resistances can keep all strings sharing current across four nonbinary partitions while saving energy and mass against a partial-power circuit. [The model](../) gives little margin even before switching transients.

## Three tests of overlap

1. **Control law.** [US20230336015A1](https://patents.justia.com/patent/20230336015) (19 October 2023), Fig. 57, ¶0121, claims 1–2 and 20. Claim 20, depending on 2, describes measuring voltage during discharge, increasing the number of series units at or below a predetermined level and repeating as needed. Claim 2 includes a ratio of current-regulating devices to electrochemical units below three, at least two connection modes, and a change in system electrical characteristics. Claims 7–12 cover possible units and devices including transistors. The [official scan](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/20230336015) puts all claims on PDF p. 67. Whether changing only the partition within series-parallel operation counts as multiple modes, and how to count devices and units, remain open interpretation questions.
2. **Connections and timing.** [US20240063642A1](https://patents.justia.com/patent/20240063642) (22 February 2024), Fig. 5 and claims 1–8 and 11–13. Voltage sensing and stepwise lower-limit control are explicit. Dependents 5, 8 and 13 add doubling on discharge. Broader claims omit doubling. The document describes **parallel modules grouped into series-connected strings**. We put **series cells into parallel paths** without internal cross-ties. Terminal voltage can coincide for identical cells. Internal nodes and unequal-cell currents can differ. See [official scan p. 15](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/20240063642).
3. **Opposite orientation.** [US10305298B2](https://patents.justia.com/patent/10305298), claims 1, 13 and 14. Claim 13 sizes series strings for required voltage and determines possible parallel groups. Claim 14 minimizes bypassed units. Claim 1 also specifies reversible polarity, simultaneous charging and discharging capability, and an availability-aware controller. Our offline model assumes no such functions. An omitted feature in one grant says little about other rights or novelty of the remaining idea.

The [transcriptions](selected.csv) also cover selectable series and parallel modules in [US7075194B2](https://patents.justia.com/patent/7075194), permanent parallel members in [US7456521B2](https://patents.justia.com/patent/7456521), star variants [US7893561B2](https://patents.justia.com/patent/7893561) and [US8084887B2](https://patents.justia.com/patent/8084887), [US9450274B2](https://patents.justia.com/patent/9450274) switch-module counts, load-aware backup [US9891685B1](https://patents.justia.com/patent/9891685) and [US9910471B1](https://patents.justia.com/patent/9910471), and distinct output potentials in [US11327901B2](https://patents.justia.com/patent/11327901).

## What happened after publication?

A [second check](families.csv) followed five publications in Google Patents on 28 December 2026. The [events for US20230336015A1](https://patents.google.com/patent/US20230336015A1/en#legalEvents) include an STCB abandonment entry dated 19 September 2026 for failure to respond. The [events for US20240063642A1](https://patents.google.com/patent/US20240063642A1/en#legalEvents) include a non-final action sent 21 July 2026. See also [WO2024039738A1](https://patents.google.com/patent/WO2024039738A1/en). The [parent US10074997B2](https://patents.google.com/patent/US10074997B2/en#claims) of the third document describes series and/or bypass connections with polarity reversal in claim 1. These are secondary index leads. Review the file history, related claims and national registers before interpreting status. Published teaching can matter even if an application later lapses.

## Two calculations to test superficial differences

A doubling step cannot stay inside 48–70 V on both sides of an instantaneous change with identical loaded cell voltages and lossless connections. Before the step the pack must be at least 48 V. Doubling then produces at least 96 V. With a 1 V guard at each end the maximum admissible ratio is 69/49. A factor of two has an excess of at least 29 V, or 29/98 of the smallest doubled voltage. Other current schedules, impedance, storage or conversion can change this. The [120 and 240 cell designs](../paths.csv) use largest ratios of 4/3 and 5/4. Changing the step size alone is a weak candidate for protection.

On the **same schematic**, changing the counting convention changes the comparison to three.

| Arrangement | Banks / cells | Light packages / cells | Banks / permanent groups | Light packages / permanent groups |
|---|---:|---:|---:|---:|
| 120 cells | 45/120 | 240/120 | 45/16 | 240/16 |
| 240 cells | 93/240 | 490/240 | 93/32 | 490/32 |

Each boundary between permanent groups needs three independently commanded banks in this circuit. For M groups this makes the count per group 3−3/M, always below three. Counting semiconductor packages instead can reverse the comparison. The maximum size of a uniform unsplit module is the greatest common divisor of the required series lengths. At 240 cells, pairs are possible. The light example has 490 packages for 120 such pairs. [Counting code](counting.py) evaluates 48 combinations including wider banks and a one-way relaxation. Other protection and driver devices are excluded. No legal interpretation or avoidance conclusion follows from these physical counts.

## Experimental precedent and a measurement requirement

[Ji, Liao and Wu](https://doi.org/10.1016/j.est.2020.101213) already describe controlling full-cycle voltage by reconfiguration. [Zhu et al.](https://doi.org/10.1109/POWERCON.2018.8602284) address switch reduction. For these two, the comparison is limited to the [indexed Ji abstract](https://scispace.com/papers/self-reconfiguration-batteries-with-stable-voltage-during-3cu4or8w8p?utm_source=chatgpt&utm_medium=tool) and [Zhu abstract](https://scispace.com/papers/a-novel-design-of-reconfigurable-multicell-for-large-scale-1yc1ysoi38?utm_source=chatgpt&utm_medium=tool). [Gong et al.](https://doi.org/10.1109/TTE.2022.3190167) compare discrete switching against converters in a hybrid LFP and LTO simulation ([accepted paper](https://dspace.lib.cranfield.ac.uk/bitstreams/2f939f10-2800-4d60-8d22-3800a2d89fa4/download), §VI).

[Hassan et al.](https://doi.org/10.3390/electronics15143106) actually tested second-life cells and relay-based recombination. See Table 9 and §7 of the [paper](https://mdpi-res.com/d_attachment/electronics/electronics-15-03106/article_deploy/electronics-15-03106.pdf). They report convergence in six cases at the prototype's resolution. Their table notes integer state-of-charge reporting and roughly ±2 percentage points of uncertainty. They also discuss differences during charging. This is a concrete reason to distinguish operating state from **remaining capacity to cutoff at the applied current**.

At 44.394 Ah the [model's sufficient early exhaustion](../mismatch.csv) is only 0.23606 Ah (0.532%) against 98%, 0.12104 Ah (0.273%) against 99%. Even two *equal reported* remaining capacities could differ by this much if their independent errors reach half those thresholds in opposite directions. For an exact tie, the absolute error bound on each channel must be below half the respective threshold to exclude that particular gap by the readings alone. Conservative targets under independent errors are ±0.118 Ah and ±0.0605 Ah. They do not guarantee routing is preferable. Similar displayed state of charge on cells with differing capacities cannot do this test. Measure remaining Ah and compare synchronized stopping with independent completion on the same variable-power service.

Full-paper SHA-256 for the copies read, in the order Gong, Hassan

~~~text
9053650a573e6e6cdbf775f5864713c3092542ddc615018ab0749f71a544d7d6
013f01a61585f824de650918dd7b2de3f6642b0af52e50de4eda689ba8dd7d1e
~~~

## Search, limits and reproduction

[IFI CLAIMS Patent Services and Google, via patgr-data](https://huggingface.co/datasets/patgr-data/us-patent-claims/tree/8dcd3fd4ea75d3aa6a5ff8786bc4363b4ab37a3d), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reused the [13-shard filtered records and source checks](../../../../../../research/patents/international/). [New selectors](landscape.py) look for battery titles, series counts, voltage tracking, switching modes and balancing. [Filtered and whitespace-normalized results](matches.csv) cover 821 US records with claims and titles for another US record, 65 EP and 57 WO. Latest hit 16 September 2026. We deliberately chose 11 US publications near the proposed functions. [39 selected claims](selected.csv) had their numbering separated and whitespace normalized. All 39 [match a second transcription](comparison.csv) after retaining only lowercase alphanumeric content. That comparison drops punctuation and cannot establish accurate inequality signs. [Image checks](pages.csv) identify specific pages reviewed at the USPTO. Some additional PDF transfers were incomplete. Only the pages listed were relied upon as primary scan checks.

The initial gate misses known battery work. Our title and language filters, absence of most non-US claim text, no comprehensive classification search, and incomplete review of office actions and families preclude clearance. Two transcriptions may trace to the same data provider. A published application can affect novelty even without a grant. No opinion on legal status, validity, patentability or infringement.

~~~sh
python3 -B counting.py
python3 -B test_art.py
# Optional after reproducing the central patgr cache
python3 -B landscape.py /cache/records --keep /cache/reconf
python3 -B review.py --claims /cache/reconf --documents /cache/docs --fetch
python3 -B families.py /cache/docs --fetch
~~~

Use Python 3.12. Offline checks use the standard library. Full checks also use the central reader's dependencies and lxml. The optional tests read directories F19_ROUTE_HITS and F19_ART_DOCS. Omit --fetch for a local cache. Use --write only to regenerate reviewed results. [Oxide review](../../redox/tungsten/) shares this extraction code.
