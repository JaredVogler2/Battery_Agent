# F18 · When magnesium and charge agree for different reasons

[Diffraction timing test](extension/) · [Second measurement and offline monitor](monitor/) · [Measured Mg and Ca device energy](device/)

**A chloride measurement improved the estimate of first charge in a published Mg battery. Even perfect agreement could still leave the identity of the moving ion unresolved.** We found feasible explanations in which MgCl⁺ carries anywhere from **0 to 84.9%** of the charge, given the central numbers and the chemical model below. An isotope measurement at just the discharged endpoint could narrow that range. The [proposed instrument](hardware.md) has yet to be built.

Think of saltwater on a sponge. Weighing the salt tells you how much was left behind. It takes an extra test to tell what actually moved into the material as the battery ran.

This is a numerical reanalysis of published observations and a test design. [The analysis sequence](PLAN.md) records which results were visible when the question was chosen. The comparison with Yoo et al. used a paper selected for its reported mechanism. It is a check on new numbers outside the development examples, with no independent replication or claim of discovering MgCl⁺ storage.

![First-charge predictions and the feasible fraction of charge under different assumptions](charge.svg)

## What the electrodes say

[Yoo et al.](https://doi.org/10.1038/s41467-017-00431-9) investigated expanded TiS₂ and reported MgCl⁺ insertion with evidence including spectroscopy, calculations and diffraction. We compared stages **3 and 4**, the first fully discharged and recharged states. This avoids equating all Mg at discharge with reversible transfer. It also avoids using the paper's later activated-cell capacity of 239 mAh/g as the first charge.

| Quantity per Ti unless noted | Stage 3 | Stage 4 | Difference |
|---|---:|---:|---:|
| Mg by bulk ICP-OES | 1.00 | 0.14 | 0.86 |
| Mg/Cl by EDS | 1.10 | 0.80 | — |
| Cl combining both measurements | 0.909 | 0.175 | 0.734 |
| 2 Mg − Cl, apparent electrons | 1.091 | 0.105 | 0.986 |

In Fig. 3a we read 10.22 h at 24 mA/g, or **245.3 mAh/g** on initial TiS₂. One electron per Ti gives 239.33 mAh/g. Here is the [branch comparison](chloride.csv).

| Assumption | Charge estimate, mAh/g | Error vs figure |
|---|---:|---:|
| Two electrons per Mg transferred | 411.6 | +67.8% |
| One electron per Mg transferred | 205.8 | −16.1% |
| Two per Mg minus one per Cl transferred | 236.0 | −3.8% |

Only the third central value passes our ±10% check. **It fails a robustness test.** Moving the four Mg/Ti and Mg/Cl measurements independently by ±10% allows **181.4–290.5 mAh/g**. Moving inferred Mg/Ti and Cl/Ti independently instead allows 155.4–316.5. The paper gives roughly 1 ± 0.1 for Mg/Ti at stage 3 and 1 ± 0.2 for Mg/Cl across stages. These [sensitivity boxes](precision.csv) are illustrative. ICP and EDS probe different volumes. Methods describe 7 mg pressed specimens for analysis versus 0.4–0.8 mg active in ordinary composite electrodes. The plotted operando cell and destructively analyzed specimens cannot be linked to the same individual branch. Matched states are the closest available comparison.

**The first discharge tells a different story.** Using 5 mA/g over the lower segment of the same figure gives about 530 mAh/g. The simplified chloride count plus the reported 0.20 organic pillars per Ti gives only 309. Even assigning every Cl to AlPh₂Cl₂⁻, with only half an anion charge per Cl, Mg/Ti ≤1.10, Mg/Cl ≤1.20 and total pyrrolidinium ≤0.22, gives at most **469.5 mAh/g**. That conditional ceiling assumes the only positive contributors are Mg and the organic ions, and all chlorine costs at least half a negative charge per atom. It fails for other complex populations or extra carriers. The organic amount comes from a composition model. Idle time, specimen differences or unmeasured reactions could matter. Assigning two electrons per Mg plus 0.20 per Ti happens to give 526.5 while ignoring Cl. A close fit alone is a weak mechanism test. [Extraction details and other failure cases](evidence.md) include the last part of activation.

## Why the carrier fraction is ambiguous

Define Δ as discharged minus recharged on equal amounts of host. For an electrolyte containing Mg²⁺, Li⁺ and a monovalent anion A⁻, the apparent transferred charge in electrons is

~~~
Z = 2 ΔMg + ΔLi − ΔA
~~~

Neutral MgA₂ and LiA cancel separately, even if different amounts remain at each endpoint. A MgCl⁺ ion contributes one. This is ordinary conservation of charge. It needs every relevant species in a valid chemical form. A total elemental assay can omit fluorides, protons, other ligands, organics or charged surface products. The simplified Mg/Cl result above omits changes in Al complexes and organic ions.

To test the consequence, allow each endpoint to have host amounts x of Mg²⁺, y of MgCl⁺ and neutral residues a of the all-phenyl complex [Mg₂Cl₃][AlPh₂Cl₂], p of organic chloride and s of MgCl₂. All amounts are per Ti. Assume fixed host pillars and no other current.

~~~
measured Mg = x + y + 2a + s
measured Cl = y + 5a + p + 2s
charge E = 2 Δx + Δy = 2 ΔMg − ΔCl + Δa + Δp
fraction assigned to MgCl⁺ = Δy / E
~~~

Require nonnegative inventories and nonnegative Δx, Δy. These residue formulas are accounting possibilities. They greatly simplify reactive electrolyte speciation. Holding the residual mixture to the nominal 0.25 M all-phenyl complex plus 0.20 M organic chloride imposes p = 0.8a and s = 0. The central fraction then becomes **59.3%**. Allowing a and p to vary separately gives **0–81.4%**. Allowing s too gives **0–84.9%**. Both extremes reproduce the four ratios and electrical result. Zero means no *net transfer* of MgCl⁺. Some may still be present. A model with only Mg²⁺ and MgCl⁺ and no residue cannot reproduce the central charged-state Cl excess. Even a pure MgCl₂ residue alone misses the central electrical value exactly.

[The calculated bounds](carriers.csv) include example compositions and identify infeasible models. These intervals deliberately exclude the paper's spectroscopic and spatial constraints. The authors observe Al near 1 atomic % at both endpoints, and attribute it to adsorbed electrolyte species. The result cannot be converted reliably to paired bulk Al/Ti from those percentages alone. A calibrated Al/Ti assay could reject some solutions. The intervals concern identifiability from the selected numbers, with no verdict against the paper's broader interpretation.

**Even knowing Al and the organic amount can leave two answers.** Two host MgCl⁺ have exactly the same elemental inventory and charge as one host Mg²⁺ plus one neutral MgCl₂ outside it. The [worked pair](same_totals.csv) fixes a = 0.020 at both endpoints and p = 0.03921 at discharge, zero at charge. These are hypothetical amounts chosen to match the measured ratios and inferred charge. The charged state is identical in both constructions.

| Discharged amount per Ti | Explanation A | Explanation B |
|---|---:|---:|
| Host Mg²⁺ | 0.57506 | 0.19012 |
| Host MgCl⁺ | 0 | 0.76988 |
| Neutral MgCl₂ outside host | 0.38494 | 0 |
| Total Mg including all residues | 1.00000 | 1.00000 |
| Total Cl including all residues | 0.90909 | 0.90909 |
| MgCl⁺ share of the charge | **0%** | **75.1%** |

The decisive measurement separates retained salt from host metal. A bound of 0.05444 residual Mg per Ti would reject A (0.42494) and allow B (0.04000). The pair makes no claim that such amounts survived washing.

For exact bounds [the solver](balance.py) divides each unknown by E and adds t = 1/E. For example a measurement m ± δ becomes (m − δ)t ≤ scaled Mg ≤ (m + δ)t. The EDS ratio bounds multiply scaled Cl. The electrical equation now has right side 1 and the objective is the difference in scaled y. Two linear programs give the sharp extremes for these constraints. [Tests](test_validation.py) recheck every stored witness in unscaled amounts.

## Which measurement is worth adding?

In the two-carrier model the same fraction equals **2 ΔMg_host / E − 1**. Only residual metal on the **discharged** specimen hurts a lower bound. Residue at the charged endpoint makes a lower bound more conservative. Challenge just the former with a matched electrolyte containing enriched stable Mg after interrupting current. Capture and analyze the electrode separately from the separator. The proposed test counts all isotope uptake against the bound, including exchange with the solid.

With hypothetical errors of ±2% in Mg, ±5% in Mg/Cl and ±1% in charge, the feasible fraction is **0–91.8%**. If the test additionally establishes residual Mg at discharge ≤0.05444 per Ti, the same model gives **51.2–91.8%**. At ±10% for both metal and ratio and ±5% for charge, the lower bound falls to **28.5%**. No such tracer measurement was made in the source. The [fixture and rejection criteria](hardware.md) show exactly how trapped liquid can cause a false pass.

**A test can also reject the assumed chemistry.** If no neutral organic chloride survives rinsing, set p = 0 at both endpoints. The central allowable fraction becomes 0–69.6%. Now the discrepancy E − (2 ΔMg − ΔCl) requires 0.03921 more all-phenyl complex units per Ti at discharge, containing **at least 0.07842 Mg per Ti** there. This conflicts with the proposed 0.05444 limit. Under that limit, matching the exact central readings instead requires at least 0.01199 extra organic chloride per Ti at discharge, beyond the fixed host pillars. Measure it. Allowing the ±2%, ±5% and ±1% errors above restores feasibility with p = 0.

Outside a two-carrier model this statistic measures excess Mg relative to divalent charge. For example, three MgCl⁺ and the pair Mg₂Cl₃⁺ plus Mg²⁺ have identical Mg, Cl and charge. No elemental measurement alone resolves the bonding. Structural and spectroscopic controls remain essential.

## Other materials and implications for F13

- [MgₓZr₂S₄](thiospinel.csv) provides a useful divalent control. Measured reversible Mg changes imply 1.30 or 1.32 electrons against an electrical equivalent of 1.22. Both central values pass the two-electron screen. The partial discharge fails.
- [Mg–Li TiS₂](titanium.csv) gives only 114.9 mAh/g of apparent first charge from paired cations against 206 reported. By cycle five the corresponding figures are 187.4 and about 193.4. [Boron and rinse controls](borate.csv) could test this discrepancy.
- [Hydrated calcium vanadate](calcium.csv) gives 0.462 Ca per V₂O₅ returned by bulk elemental ratios, versus 0.587 at discharge. A 2.16% opposing scale error would move the return to the F13 design target of 0.477. This is a different host from the proposed water-free bronze.
- [CuSe and VS₄ checks](evidence.md) show the limits of residual-salt and cross-instrument corrections.
- [F13's proposed reservoir](../prototype/README.md) cannot run completely out of Mg through storage in 2 mg of V₂O₅ alone at either nominal volume, even down to metallic V. The [calculation](reservoir_limits.csv) and [experimental redesign](hardware.md) prioritize inventory and contamination measurements.

**Publication opportunity.** A paired dataset on the same loading, with blinded salt additions, quantified isotope penetration and independent structural checks, could test the method across TiS₂, Zr₂S₄ and the Mg/Ca oxides. Neither higher capacity, a new chemical carrier nor patentability has been demonstrated. See [prior research and invention leads](hardware.md#prior-research-and-invention-leads).

## Replay

Python 3.11+, NumPy and SciPy suffice offline. The first command prints the results. Add `--write` to regenerate the derived CSV files. The last command regenerates the figure. [The source replay](extract.py) additionally needs Pillow, PyMuPDF and network access. Set `F18_SOURCE=1` for the tests or run `python3 -B extract.py` to verify all 122 stored readings against nine SHA-256 pinned PDFs in memory. [Sources, licenses, coordinate conventions and scope](evidence.md) accompany [the readings](observations.csv). Values beyond measurement precision support arithmetic checks.

~~~sh
python3 -B balance.py
python3 -B pulse.py simulated_inputs.csv
python3 -B test_validation.py -v
python3 -B figure.py
~~~
