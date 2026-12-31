# Preparing a journal submission

[Manuscript](article.pdf) · [Supplementary Information](supplement.pdf) · [Evidence and prior work](literature.md) · [Potential collaborators and first messages](collaborators.md)

**Status on 31 December 2026** · A computational research draft for prospective collaborators. No journal has been approached through this project work. No byline has been assigned. The central claim concerns a measurement method applied to one published example. Do not present it as a newly built battery, an experimental confirmation or a correction to Niu et al.

## Where to ask first

**Scientific Reports** is a possible home for a human-led Article that joins an inverse problem to a reproducible electrochemistry case study. Ask about policy eligibility before preparing a formal submission. The [author instructions](https://www.nature.com/srep/author-instructions/submission-guidelines) accommodate an initial integrated PDF below 3 MB with a separate supplementary PDF. The draft has a short title, an unstructured abstract below 200 words, six keywords, two figures and one main table. The section on computational provenance is part of Methods. Final author details, declarations and scientific oversight are still required.

**The extent of AI assistance affects the choice of journal.** OpenAI Codex and parallel agents proposed and developed substantial scientific reasoning, mathematical constructions, analysis code, checks, interpretations and manuscript text. The current draft used GPT-6. Record earlier tools and versions where known. The [Nature Portfolio AI policy](https://www.nature.com/nature-portfolio/editorial-policies/ai) places scholarly judgment and accountability with human authors. A declaration alone cannot establish that condition. The editor may decline the work given its history. Do not represent the AI-originated analysis as human-derived.

The [ACS policy](https://researcher-resources.acs.org/publish/aipolicy) restricts AI generation of scientific reasoning, analysis and results. The exception for AI as the research methodology should not be presumed to apply to these analytical methods. [PLOS](https://journals.plos.org/plosone/s/ethical-publishing-practice) also expects the authors' own work and ideas. The publication strategy depends on the contribution people make and each journal's current rules. Recheck policies at the time of contact.

## Draft policy inquiry

**Subject — Eligibility of a human-led follow-up to an AI-assisted electrochemical analysis**

Dear Editorial Office,

I would appreciate guidance on your AI policy before considering a submission. A [public research draft](https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/particle-resistance) studies the resistance changes compatible with normalized optical signals from one Prussian blue particle. OpenAI Codex with parallel agents generated substantial parts of the mathematical reasoning, software, analysis, interpretations and draft. The original experimental data are from Niu et al. (2022). No new measurements are claimed. The code and numerical proof files are public.

I am seeking collaborators to independently derive and challenge the bounds, assess the physical assumptions and determine what the evidence supports. If human researchers carry out that work, make substantive original contributions and fully document the provenance, could a resulting manuscript be eligible for consideration under your policy? Are there specific records of verification or disclosures you would need?

Thank you for your guidance.

[Name, affiliation if applicable and professional contact]

## Scientific decisions for the author team

| Decision | Evidence to record before approval |
|---|---|
| What resistance is inferred? | Reconstruct the original normalization, drive convention and capacitance assumptions from the [source and supplement](literature.md). Distinguish the earlier fitted particle resistor from the high-frequency series term. Revise if the original fit used additional information. |
| Does the proof hold? | Independently derive both inequalities and test the gain elimination, signs, limiting rates, cases near equal resistance and finite total mass. Reimplement at least one nontrivial bound or find a counterexample. Save a signed assessment of scope, changes and residual concerns. |
| Is the method new? | Read the closest work on relaxation-time bounds, Stieltjes interpolation, finite-band dispersion and constant phase elements. Document reductions or differences. If an earlier theorem applies directly, credit it and recast the paper as an application. |
| What is experimentally credible? | Review the observation model with an experimentalist. Seek paired phase and calibration records. Assess drift and blank subtraction. For experimental claims, obtain independent observations with uncertainties and justify a limit on unresolved storage. [Supplementary Information, p. S5](supplement.pdf) outlines a pilot. |
| Which results can transfer? | Recompute from any new particle's own data. Report departures from shared storage and all exclusions. Keep any untested numerical prediction conditional. A mathematical paper may stand on a narrower claim. |

## Submission checklist

- [ ] Document the intellectual and practical contributions of each person, including who takes responsibility for the mathematics and the electrochemistry. Agree on author order, corresponding author, affiliations, professional contact and ORCIDs. Obtain final consent from every author and permission to name anyone acknowledged. A reply to a data question alone does not establish authorship.
- [ ] Record contributions using applicable CRediT roles, for example conceptualization, methodology, software, validation, investigation and writing. Keep AI tools out of the byline. Make the Methods disclosure complete about the tools, affected sections, human decisions and independent checks. Record the editorial guidance received.
- [ ] Resolve funding, competing interests, data and code rights, publication costs and any institutional approvals. The source workbook has its own [CC BY 4.0 attribution](REPRODUCE.md). Confirm licensing of the new materials before choosing distribution terms. The public repository is a disclosure. If pursuing IP, ask qualified counsel about the history and timing.
- [ ] Update the shared [byline and footer](style.tex), [article](article.tex) and [supplement](supplement.tex). Replace every pending declaration with verified facts. Rerun the [workbook audit and tests](REPRODUCE.md). Check all edited numerical statements and figures against the results and inspect the rebuilt PDFs. Freeze a commit, retain its checksum and cite a versioned archive or DOI when available.
- [ ] Recheck the [journal policies](https://www.nature.com/srep/journal-policies/editorial-policies), including pre-publicity. Identify the public GitHub URLs and any later postings in the cover letter. Confirm originality, related submissions, permissions and author approval before making any representations.
- [ ] Prepare the main PDF, the single supplementary PDF and [individual figure files](figures/). Supply the code and tables through a versioned research archive. Keep contact research, correspondence and planning material out of the submission. Screen potential referees for conflicts and exclude actual collaborators from the suggested list.

## Cover letter for the revised, author-approved paper

**Draft only.** Replace bracketed text. Revisit the claims after the independent analysis. Use the editor's response to decide whether to proceed.

Dear Editors of *Scientific Reports*,

Please consider “Optical amplitudes alone leave single-particle resistance changes ambiguous” as an Article. The paper asks which changes in particle resistance can be established from normalized optical measurements when the charge storage response is uncertain.

We examine one published before-and-after comparison. Two passive circuits reproduce all 32 amplitudes within a stated tolerance, despite fivefold and twentyfold changes in series resistance. Their complex responses agree exactly at two selected frequencies. We then derive a way to test a large resistance change with additional electrical information. Reproducible calculations bound the capacitance variation required across all finite positive relaxation spectra in the model. The electrical constraints are hypothetical. [Describe the independent work by the authors and the resulting changes to these claims.]

The method may interest readers designing single-particle measurements and readers working on inverse problems. It distinguishes information obtained from an optical signal from assumptions about unresolved electrochemical processes. We explain why our resistance parameter can differ from the one fitted by the original investigators.

The [research draft and code](https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/particle-resistance) were posted publicly on GitHub. [List version, other public postings and overlapping work.] The Methods section discloses substantial use of OpenAI Codex and parallel agents for scientific reasoning, analysis, software and manuscript preparation. [Summarize the authors' direct contributions, checks and accountability. Give dates and substance of any prior discussions with an editor, including the policy inquiry.]

[Confirm author approval, originality, exclusive consideration, permissions, conflicts and funding as applicable. Give proposed independent referees with professional contact details and identify any requested exclusions with reasons.]

Sincerely,

[Corresponding author, affiliation, postal address and email]
