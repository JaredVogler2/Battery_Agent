# Prior work on cold electrolytes and flow-cell measurements

**1 January 2027 · Preliminary technical comparison** · [F21](../../../projects/frontiers/cold-electrolyte/) · [F22](../../../projects/frontiers/flow-inventory/) · [Claim texts](hits.csv) · [Annual counts](counts.csv) · [Search code](scan.py)

**The strongest grounds for follow-up are scientific.** Both liquids in F21 were already measured and the general formulation overlaps an earlier grant. Instrumenting both sides of a flow battery and using charge-state differences in F22 have substantial precedent. No patent application, legal opinion, priority determination or freedom-to-operate assessment accompanies this study.

## F21 · The risk hidden by a single conductivity estimate

[Yan et al.](https://doi.org/10.1039/D3TA06249J) and the [released data](https://doi.org/10.5281/zenodo.18429013) are direct evidence of existing formulations. [Ding et al.](https://doi.org/10.1149/1.1392579) already addressed carbon effects on supercooling. [Later work](https://doi.org/10.1021/acs.jpcc.7b03306) explored EC/PC/EMC liquid range and conductivity. [Scientific sources and scope](../../../projects/frontiers/cold-electrolyte/SOURCES.md)

| Prior disclosure | What it covers in the material reviewed | Relevance |
|---|---|---|
| [US9608292B2](https://patents.google.com/patent/US9608292B2/en), claim 1, [grant PDF](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9608292) | Hybrid vehicle pack, electrode materials, impedance and other limitations. About 0.8–1.5 M LiPF₆ with EC 30–70, PC 0–20, EMC 0–60 wt% of organic solvent. EC+PC about 30–70, PC at most about 30% of their sum. Zero DMC, DEC and VC are permitted. | Both nominal 70/0/30 and 63/7/30 reach the EC+PC endpoint of 70. PC accounts for 0% or 10% of that sum. This is a numerical overlap only. A proposed 0.90 mol/kg solvent loading cannot be equated to mol/L of final solution without density. Check the other claim requirements separately. |
| [US11646450B2](https://patents.google.com/patent/US11646450B2/en), claim 1 | About 30/5/65 by weight, a lithium salt, vinylene carbonate, lithium difluorophosphate and prop-1-ene-1,3-sultone | Direct precedent for the same solvent names with different ratios and additive requirements. |
| [US9620819B2](https://patents.google.com/patent/US9620819B2/en), claim 1 | LiFSI, PC, carbonate cosolvent, vinylene carbonate and sultone families, explicit exclusion of EC | A negative limitation makes a keyword match misleading. |
| [US9490503B2](https://patents.google.com/patent/US9490503B2/en), claim 1 | Low-temperature cell with lithium titanate, sulfolane, optional PC and a specified low-viscosity solvent | A different cold-impedance strategy. |
| [US10502794B2](https://patents.google.com/patent/US10502794B2/en), claim 1 | Frozen-cell resistance is used in a leakage-current estimate for low-voltage prediction | Cold electrical testing has precedents. The assessment target and sample differ. |

A narrow scientific question is whether replicated low-tail measurements, contact controls and thermal history change formulation decisions compared with a smooth fit or a conventional conductivity measurement. Assess the experimental method against freeze-thaw qualification, phase mapping and uncertainty-aware electrolyte screening. The selected percentages, common statistical tools and observation of a pattern in public data offer weak grounds for a broad composition or method claim.

## F22 · Symmetric test fixture, volume choice and pre-discharge exclusion

[Ergun et al.](https://doi.org/10.1021/acsomega.5c08835) used Prussian blue and ferri/ferrocyanide with unequal volumes. [Rourke et al.](https://doi.org/10.1149/1945-7111/ae0c41) studied the pellets. [Neyhouse et al.](https://doi.org/10.1149/1945-7111/ace938) used deliberate imbalance for crossover measurements. [Other precedents](../../../projects/frontiers/flow-inventory/SOURCES.md)

| Prior disclosure | Why it matters |
|---|---|
| [US11876270B2](https://patents.google.com/patent/US11876270B2/en) and [US11916271B2](https://patents.google.com/patent/US11916271B2/en), first claims | Ferrocyanide and a solid in a tank are familiar. The first requires alkaline chemistry and listed metal hydroxides. The second specifies LFP or ferric phosphate particles, 3 M LiCl and a ZnCl₂/LiCl negative solution. These differ from the proposed potassium salt and Prussian blue test. |
| [US8916281B2](https://patents.google.com/patent/US8916281B2/en) and [US11942669B2](https://patents.google.com/patent/US11942669B2/en), first claims | External adjustment of electrolyte oxidation is well established. Examples include iron rebalance cells and commissioning from a common electrolyte with at least four available oxidation states. |
| [US10424797B2](https://patents.google.com/patent/US10424797B2/en), claim 1 | Pairs of charge-state measurements at tank, inlet or outlet locations and a weighted sum. The proposed lab also needs measurements at several locations. |
| [US10629932B2](https://patents.google.com/patent/US10629932B2/en), claims 1 and 9 | Multiple pairs of sensors, parameter learning and actual-capacity estimation. Claim 9 uses differences and fault thresholds to identify suspect sensors. A broad claim to multi-point capacity determination or threshold checks would face close art. |
| [US11189854B2](https://patents.google.com/patent/US11189854B2/en), claim 1 | Discharge a portion at controlled rate, then infer storage capacity or oxidation state from the end open-circuit voltage. The proposed exclusion instead uses inventory and composition at reversal before the evaluated discharge. |
| [US11735756B2](https://patents.google.com/patent/US11735756B2/en), claim 1 | Inlet or outlet charge-state measurement, a time-dependent energy profile and pump control. Flow adjustment using state information is already an active area. |

The proposed [experiment](../../../projects/frontiers/flow-inventory/PILOT.md) joins a preserved blank, separately assayed solid mismatch and two matched guard conditions. Its [inequality](../../../projects/frontiers/flow-inventory/REVERSAL.md) rejects some target discharges before running them. Charge conservation and single-pass conversion are standard engineering. A useful test of added value would compare the exclusions with conventional voltage, coulometry and tank-only estimates on blinded runs while tracking false exclusions, assay cost and test duration. Algorithmic novelty and nonobvious apparatus design remain open.

## Search boundary and replay

The [frozen dataset](https://huggingface.co/datasets/mhurhangee/us_patent_claim1/tree/be0923cadfaaf175f959224a9bb9394c38f86c71) by mhurhangee lists MIT terms and derives from public-domain PatentsView records. This folder retains selected normalized first claims, their IDs, hashes and rule labels. The [source manifest](../sources.csv) pins 21 U.S. grant files, 2005 through partial 2025. Of 5,291,756 rows, 118,359 passed a broad text filter. The final expression sets produced **238 matches across 216 unique grants**. Some are unrelated analytical flow cells, capacitors or fuel cells. The rules were refined after inspection.

| Rule in `scan.py` | Approximate focus | Count |
|---|---|---:|
| cyclics | All three solvent names or abbreviations | 68 |
| cold | Carbonates and cold operation | 7 |
| thermal | Conductivity or impedance with freezing terms | 12 |
| test | Electrolyte conductivity, temperature and comparison terms | 11 |
| balance | Flow systems and charge or imbalance | 75 |
| profile | Flow systems with measurement or control language | 36 |
| booster | Redox flow and solid or mediator terms | 29 |

Only selected records received close review. Normalization, exclusions outside 256–3,072 characters, lost formulae, narrow vocabulary and filtering on first claims all miss relevant art. We checked additional text for selected grants, including US9608292B2 and US10629932B2. We did not systematically cover other claims, applications, earlier or later grants, international families, legal status, products or unpublished filings. For any contemplated filing, have counsel check exact elements, earlier combinations, inventorship, ownership and the [public disclosure record](../../disclosures.md). Public release can limit filing options in multiple jurisdictions.

Run the first command offline with Python 3.11+. The second needs DuckDB (tested with 2.0.1) and the unmodified annual Parquet files from the [parent retrieval instructions](../README.md#reproduction).

```sh
python3 -B scan.py
python3 -B scan.py --source /path/to/annual_files
```

The first verifies text hashes and recomputes matching rules and counts on the retained records. The second also verifies every input hash, rescreens the annual files and compares both CSVs byte for byte. It does not retrieve current legal status.
