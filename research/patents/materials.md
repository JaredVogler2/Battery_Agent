# Materials grant review for F13 and F15

28 December 2026 · Four selected US grants

**Two decisions matter before prototyping.** Record how the ζ-V₂O₅ comparison electrode was made as well as what went into it. The battery keyword filter missed a relevant synthesis claim. For the thermal study, separate what the electrolyte does from how the instrument measures recovery. Existing claims already address reversible shutdown through phase separation.

## F13 · [Vanadium oxide test cells](../../projects/frontiers/multivalent/prototype/)

Both grants below name The Texas A&M University System as assignee on the cover. They have distinct priority records. Both list provisional filings on 21 December 2017, international filings on 21 December 2018 and international publications on 27 June 2019. The following comparison uses the grant covers for bibliographic evidence and the [first-claim dataset](https://huggingface.co/datasets/mhurhangee/us_patent_claim1/tree/be0923cadfaaf175f959224a9bb9394c38f86c71/data) for the claim elements.

**[US 11,870,067 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11870067) · 9 January 2024**<br>
*Synthesis of a metastable vanadium pentoxide as a cathode material for ion batteries*<br>
Banerjee and Andrews · provisional 62/609,225 · WO 2019/126800 · US 2020/0321614 A1

Claim 1 concerns the **synthesis** of ζ-V₂O₅ nanowires. It specifies a hydrothermal reaction of a soluble V(IV) and/or V(V) source with a Cu(I) or Cu(II) source in the presence of a reducing agent, forming β-CuₓV₂O₅ nanowires with 0.33 < x < 0.66. A subsequent reaction in solution containing an oxidizing agent topochemically leaches Cu. The resulting ζ nanowires show no copper signal by energy-dispersive X-ray spectroscopy (EDS).

**[US 11,990,613 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11990613) · 21 May 2024**<br>
*Electrochemical storage incorporating size- and morphology-controlled metastable vanadium pentoxide as a cathode material for ion batteries*<br>
Banerjee et al. · provisional 62/609,220 · WO 2019/126808 · US 2020/0321613 A1

Claim 1 concerns a **rechargeable battery**. Its electrode comprises metastable ζ-V₂O₅ nanowires, a conductive agent and a polymeric binder coated onto a current collector. The nanowires show no evidence of AgCl by powder X-ray diffraction. The first claim specifies neither Mg alone nor a numerical wire size. The abstract discusses Mg insertion. The cover lists an affidavit or declaration under 37 CFR 1.130(b), whose effect requires review of the file record.

**Design implications.** For F13's [nanometric ζ control](https://doi.org/10.1039/D0NR05060A), a particle dimension near 100 nm alone cannot resolve wire morphology, precursor route, electrode construction or either analytical condition. Preserve microscopy, route and supplier records, electrode recipe, current collector, EDS and diffraction data with detection limits. The Cu and AgCl observations concern different analytes and methods. The proposed β-MgₓV₂O₅ and β-CaₓV₂O₅ test electrodes also differ chemically from the copper bronze precursor. A shared Greek letter does not identify a common synthesis.

Neither first claim specifies F13's switchable side reservoir, charge budget stop or equal change in metal occupancy across two chemistries. Adding a measurement fixture leaves the underlying electrode and manufacturing questions open. A follow-up search should also examine electrolyte supply control, inventory-limited cycling and tracer-based testing without restricting documents to cathode terms.

## F15 · [Recovery under different currents](../../projects/frontiers/adaptive/prototype/)

**[US 10,693,188 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10693188) · 23 June 2020**<br>
*Thermally responsive electrolytes*<br>
Roberts and Kelly · Clemson University · provisional 30 October 2014 · filed 29 October 2015 · US 2016/0126590 A1

Independent claims on grant pages 19–20, columns 15–18, distinguish the method from the device and composition.

| Claim | Required subject and selected elements |
|---|---|
| 1 | A method using a lithium-ion cell with an initially single-phase electrolyte containing a thermally responsive polymer, thermally stable **ionic liquid** and lithium salt. Separation to a biphasic mixture at about 50–160 °C decreases conductivity and inhibits cell operation. Reversal to the single phase occurs below about 50 °C. |
| 8 | A lithium-ion cell using a responsive polymer, thermally stable **solvent** and lithium salt. The electrolyte is configured for the specified phase transition, lower biphasic conductivity, interruption of operation to inhibit thermal failure and return to the single phase below about 50 °C. |
| 15 | The electrolyte itself, with the polymer, thermally stable **solvent**, lithium salt and the corresponding transition, interruption, conductivity and reversal requirements. This claim matters when evaluating materials outside a complete cell. |

Check dependent claims 2, 9 and 16 for methacrylate derivatives, 3, 11 and 18 for ionic liquid classes and 4, 12 and 19 for salt lists. The independent claims state lithium salt more generally. The specification also describes reversible coating of electrode interfaces in column 15.

[Lan et al.](https://doi.org/10.1002/advs.202400953), supporting information §§1.2–1.4 and Figs. S7, S11–S17, describe a methacrylate polymer, imidazolium ionic liquids, lithium salts and an LFP/lithium-metal test cell. There is meaningful formulation overlap. Recovery of capacity at nominal **50 °C** alone does not establish return to a single phase **below about 50 °C**, the conductivity comparison or the legal interpretation of lithium-ion cell. Preserve temperature history, phase and impedance measurements separately from capacity. Assess the cell type and the word *about* against the full record.

**[US 11,362,400 B2](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11362400) · 14 June 2022**<br>
*Nano-porous BNNT composite with thermal switching for advanced batteries*<br>
Dushatinski et al. · BNNT, LLC · provisionals 2 February and 29 November 2016 · PCT filed 2 February 2017 · WO 2017/136574 · US 2019/0123324 A1

Independent claims 1, 10 and 18 on grant pages 12–13, columns 11–14, respectively cover a separator membrane, an ion battery incorporating it and a method for minimizing thermal runaway by positioning it between electrodes. Central elements are porous boron nitride nanotube (BNNT) scaffolding with ion channels spanning the electrode sides, and a thermoresponsive coating on the nanotubes that expands at a threshold temperature, shrinking pores, reducing local ion flow and lowering local temperature to prevent thermal failure. The Lan supporting information identifies porous polypropylene film. Polymer deposition during electrolyte separation alone cannot establish BNNT scaffolding.

**Instrument question.** F15 compares delivered charge under paired discharge currents while recovery may continue during readout. Record actual current, elapsed time before and during discharge, temperature, common normalization and cutoff. The thermal claims reviewed here do not require F15's specific paired-current comparison. Lan already describes rate studies and recovery testing. Any further priority search should target the paired acquisition and correction for recovery during measurement. There is no basis here to claim a new thermal-switch chemistry or a safe restart criterion.

## Evidence and replay

The linked USPTO front pages confirm titles, grant numbers and dates. Dates for provisional filings are as printed, with no finding about priority entitlement. The two thermal grants were reviewed through optical character recognition of their claim pages, with claim 1 checked against the dataset. The two vanadium PDFs were only partially retrieved. Their covers identify 11 and 7 claims respectively. This review of their substantive elements is confined to dataset claim 1. The official images control any discrepancies.

The [screen](search.py) and [matches](matches.csv) identify three of the four grants. Their first-claim text hashes matched the records checked. For an additional search we removed the battery filter and looked for ζ, zeta or metastable within 150 characters of V2O5 or vanadium pentoxide in either order, in the available 2019–2025 files. This recovered US 11,870,067, whose synthesis claim omits the battery terms used in the gate. A limited companion query looked for *electrolyte reservoir* up to 170 characters before or 150 characters after *test*, *inventory*, *sample* or *switch*. The visible hits involved a sensor, aqueous sample measurement and analyte concentration (US 10,352,892, 11,714,059 and 11,906,409). This narrow terminology leaves substantial gaps in apparatus coverage. The [2024 file](sources.csv) contains both vanadium records. To reproduce the supplemental hit with DuckDB, run the following query from the source-data directory.

```sql
SELECT patent_id, claim_text, sha256(claim_text)
FROM read_parquet('claims_2024.parquet')
WHERE patent_id IN ('11870067','11990613');
```

The raw UTF-8 claim text digest for 11870067 is `252069a7dbf95a7ea62e036b18ba35622c9568c444d5730e959d64661d4efd6f`. These selective technical comparisons leave other claims, jurisdictions, pending applications, legal status, amendments and nonpatent prior art open. They cannot establish patentability or freedom to operate.
