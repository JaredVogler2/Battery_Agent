# Battery proposals compared with U.S. grant claims

**[F21 and F22 · Cold electrolytes and flow-battery measurements](solutions/)** · 1 January 2027. Separate first-claim search and source comparisons.

## Five earlier battery proposals

**[Read the expanded claim and literature review](international/)** for applications, dependent claims, direct source checks and the revised assessment of the five experiments. The study below preserves the earlier first-claim search.

28 December 2026 · [Study decisions](../../projects/frontiers/round-three.md) · [Detailed comparisons for F11, F12 and F14](documents.md) · [Materials review for F13 and F15](materials.md) · [Disclosure inventory](../disclosures.md)

**No candidate has established patentability.** Prior claims cover important parts of all five directions. If allocating the next hardware work, start with the instrumented ion-inventory fixture (F13) and the two-current recovery instrument (F15). They have measurable failure conditions. The reservoir switching, current channels and statistical checks may still be routine engineering. No verified advantage over conventional apparatus has been demonstrated.

## What the searches covered

We screened 5,291,756 normalized first claims in 21 annual U.S. grant files, 2005 through a partial 2025. The first [search](search.py) kept 93,093 records mentioning batteries, electrochemical cells or related electrode terms. Five overlapping families of expressions yielded 942 matches across 934 grant IDs. A second [search](expand.py) removed that initial gate and used combinations of technical terms. It returned 172 grants, 162 additional. The union has **1,096 distinct grant IDs**. Only a selected subset has been read closely. These counts include false positives.

| Study | Main matches | Second pass | Reason to look outside the first filter |
|---|---:|---:|---|
| F11 | 329 | 50 | Charging and discharging relaxation may appear under ageing |
| F12 | 270 | 53 | Differential capacity can be claimed without mentioning repair |
| F13 | 179 | 2 host + 9 reservoir | A synthesis claim can omit the end use |
| F14 | 62 | 48 | A surface composition can omit oxygen redox |
| F15 | 102 | 10 | Some coatings and phase-responsive electrolytes omit battery terms |

[File sizes by record count and hashes](sources.csv) · [Primary matches](matches.csv) · [Additional queries](expanded.csv) · [Nine selected first claims](selected.csv) · [Five supplemental first claims](supplement.csv). Ten of the fourteen are discussed with bibliographic or additional claim checks in the two detailed notes. The four additional comparisons below are limited to the normalized first claim. An older grant, [US 6,677,082](../../projects/frontiers/oxygen/prototype/), is considered separately outside the file range.

### F11 · Paired rest instrument

[US 10,345,388 and 9,608,456](documents.md) cover particular self-discharge tests. [US 12,292,482](https://patents.justia.com/patent/12292482) brings a closer combination of both polarities, power pulses and relaxation. Its first claim uses a relaxation time constant, charge and discharge curves versus charge, and their intersection to infer capacity. [F11](../../projects/frontiers/diagnosis/prototype/) instead checks bounds on the same drift in two rests, preserves a contradiction outcome and screens curvature. Both the paired acquisition and generic relaxation analysis face substantial prior art. Test whether the rejection rule reduces actual misclassification against calibrated current and temperature references before pursuing a particular fixture or controller.

### F12 · Contact and reaction-state witness

[US 9,490,045 and 12,315,871](documents.md) constrain broad conductive-binder and electrolyte healing concepts. [US 9,018,916](https://patents.justia.com/patent/9018916) describes Si oxide and a ratio of two differential-capacity peak intensities using negative electrode voltage versus a lithium reference to sense electrode state. [US 9,768,476](https://patents.justia.com/patent/9768476) uses a two-peak ratio with voltage reconstructed from a separate positive-electrode half-cell curve. [F12](../../projects/frontiers/healing/prototype/) integrates two fixed voltage windows on silicon and proposes registering electrical contact histories alongside the ratio. An area ratio could be an obvious variant of peak heights. No basis for claiming the general ratio diagnostic. A credible advance would need to separate preservation from actual repair against blinded controls and show why simpler electrical or imaging tests fail.

### F13 · Switched inventory fixture

[US 11,870,067 and 11,990,613](materials.md) address ζ nanowire synthesis and an electrode used in a rechargeable battery. Both matter for the control arm. Neither first claim requires [the proposed fixture](../../projects/frontiers/multivalent/prototype/) combining independently switchable known electrolyte inventory, unchanged stack wetting, a charge stop tied to ion and host ceilings, and a separate counter-potential measurement. No absence of other relevant claims is implied. Search flow-cell fixtures, reference electrodes, coulometry and fluid dosing independent of cathode chemistry. Show reproducible inventory perturbations at fixed resistance and independently measured ion balance before arguing a technical improvement.

### F14 · Zr ordering and surface phosphate

The [underlying oxide, earlier coatings and foundational layered oxide claims](../../projects/frontiers/oxygen/prototype/) make a broad material claim weak. [Two 2022 grants](documents.md) cover different coatings. [US 10,651,500](https://patents.justia.com/patent/10651500) claims a specified transition-metal oxide with 0.1–2 wt% lithium metal phosphate nanoparticles of D50 ≤200 nm, with Zr among the second formula's choices. Its host and phosphate formulae matter. AlPO₄-equivalent precursor feed is not a measurement of that product. Establish actual core and coating phases, particle size, dose and interdiffusion. Require an unexpected benefit of combining the two treatments against both individual treatments, including energy, gas, impedance and lithium inventory.

### F15 · Recovery under load

[US 10,693,188 and 11,362,400](materials.md) cover reversible electrolyte phase separation and temperature-responsive separator pores respectively. The former is particularly close to the source chemistry. [F15](../../projects/frontiers/adaptive/prototype/) tests how current changes the apparent time of recovery by recording capacity, start, cutoff and temperature on paired channels. A mathematical bound alone is a weak basis for an apparatus claim. Assess existing thermal test equipment, coulomb counters, rate tests and controls. Require a demonstrable, reproducible improvement in measurement under real switching transients. No restart or safety claim is supported.

## Scope, priority and public disclosure

The [source dataset](https://huggingface.co/datasets/mhurhangee/us_patent_claim1/tree/be0923cadfaaf175f959224a9bb9394c38f86c71) by mhurhangee derives from PatentsView and lists MIT terms with public-domain source records. This archive quotes selected public grant text with whitespace normalized by the dataset. OCR, stripped formulae, case, terminology and length filtering (256–3,072 characters) can lose essential features. These searches are exploratory and were refined after inspecting results. We did not systematically search applications, continuations, other claims, descriptions, non-U.S. families, legal status, prior sales, earlier grants, newer filings or unpublished work. Review drawings and grant text directly before relying on any interpretation.

For U.S. review distinguish [novelty](https://www.law.cornell.edu/uscode/text/35/102), [obviousness](https://www.law.cornell.edu/uscode/text/35/103), [eligible subject matter](https://www.law.cornell.edu/uscode/text/35/101) and [description and enablement](https://www.law.cornell.edu/uscode/text/35/112). Check each proposed combination against single disclosures and plausible combinations with literature, including this repository's earlier releases. Verify dates, human contributions to conception and ownership with counsel. A patentability search cannot clear a product for use. Public GitHub disclosure can impair rights, including before any application is filed. No grace period is assumed. No application was prepared or filed.

## Reproduction

Offline checks require Python 3.11+. Full search replay used DuckDB 2.0.1, network access and approximately 2 GB of source files. Use fresh directories. The outputs are deterministic under the recorded inputs. The second script uses the archived primary matches to flag same-track overlap.

~~~sh
python3 -B test_patents.py -v
src=$(mktemp -d)
out=$(mktemp -d)
python3 -B search.py "$src" "$out" --download
python3 -B expand.py "$src" "$out"
for f in sources matches selected expanded supplement; do
  cmp "$f.csv" "$out/$f.csv" || exit 1
done
~~~
