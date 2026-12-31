# Scientific handoff and submission plan

[Article](article.pdf) · [Supplementary Information](supplement.pdf) · [Reproduction guide](REPRODUCE.md) · [Closest prior work](literature.md) · [Prospective collaborators and invitation](collaborators.md)

**31 December 2026 · For discussion with a prospective research lead.** The manuscript makes a conditional claim about experimental design. It uses published measurements to define an example. There are no new laboratory results. Authorship, priority, physical validity and journal eligibility remain open.

## A first meeting

Ask the prospective lead to read pages 2–5 of the article and the pilot on page S6. The first decision is whether a discharge can reasonably be treated as a passive measurement of an underlying recovery curve. Even if it cannot, an experiment separating readout current from time spent recovering may be worth pursuing. Ask a second, independent methods specialist to try to defeat the specimen bounds.

Offer the full [review archive](review-package.zip), [source tree](https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/recovery-scheduling) and [verification record](verification.md). Agree on the question and the lead's authority to redesign the study, narrow the claims or stop. Record the revision being reviewed and preserve criticisms and failed comparisons.

## Responsibilities to agree before work begins

| Proposed role | Decisions and deliverables |
|---|---|
| Scientific lead and prospective corresponding author | Direct the physical model and validation. Choose collaborators and venue with the team, oversee scientific revision and permissions, obtain final approvals, manage submission, reviewers, proofs, post-publication inquiries and corrections. |
| Project initiator and prospective coauthor | Explain how the question and evidence were selected. Recheck source readings and assumptions personally. Lead an agreed sensitivity or comparator analysis, document findings and critically revise the interpretation, limitations and responses to reviewers. Record the work actually done. |
| Independent methods contributor | Derive the comparison without relying on the supplied software. Look for counterexamples to the feedback lower bound and test whether published search theory subsumes the result. Document alternatives and revise the mathematics where needed. |
| Experimental contributors | Select comparable cells and instruments. Predefine calibration, exclusions, matching, health checks and stopping criteria. Preserve all records and determine whether the model survives. |

These roles are proposals. Decide author order, CRediT roles and correspondence by agreement based on substantive contributions and the selected journal's rules. Each author should contribute to drafting or critical revision, approve the final version and accept accountability. Project initiation, a file handoff or general advice alone does not establish authorship. Obtain permission for acknowledgments. No scientist has yet agreed to join.

## Questions that could change the paper

1. **Can the bounds be broken?** Reconstruct the common-prefix argument and the step recursion on pp. S2–S5. Challenge a missed lead, exact endpoint ties, zero mismatch, unobserved starts, late packets, and histories in which the last probe is active at decision. Try to find a 49-specimen common-origin or four-specimen staggered counterexample under the same rules. Separate the restricted timing optimum from the general lower bound.
2. **Is there a contribution beyond established theory?** Compare the specific observation law against the full theorems of Gal and Miranker, Chernous'ko and subsequent work on root search with bounded measurement error. Check the literature on delayed answers and sequential battery testing. If an earlier theorem applies, cite it and narrow or reposition the paper. The [literature review](literature.md) is a starting point.
3. **Are the inputs credible?** Obtain independent readings of the original figures and ask about cell identifiers, rest histories and readout protocols. Re-extract the [Zenodo timing file](https://doi.org/10.5281/zenodo.16527416) using the instructions in the reproduction guide. Reconcile every difference or omit the timing illustration. The proof does not use the timing trace.
4. **Does the probe disturb recovery?** Review the [pilot protocol](../../projects/frontiers/adaptive/validation/cohort/pilot/validation.md) with qualified laboratory personnel. Compare current at matched rest times and at overlapping stop ages. Retain actual starts and continuous signals for an alternative estimator. Predefine rejection rules and use unseen lots and independent reference cells. Report inconclusive results and deviations. A finite pilot cannot prove a uniform population tolerance.
5. **Are fewer specimens worth the extra time?** Count calibration, reference cells, channel occupancy, operator time and failed attempts. Include a comparator that uses available live measurements and a realistic processing delay. Publish a throughput claim only if measured outcomes justify it.

## Venue and disclosure

**Scientific Reports** is a possible venue for a human-led methods Article combining a new experimental design analysis with a battery application. Confirm interest and eligibility first. Its [submission guidelines](https://www.nature.com/srep/author-instructions/submission-guidelines) allow a short unstructured abstract, up to six keywords, an initial integrated manuscript and separate supplementary PDF. The present draft follows those conventions. Confirm the current template, file rules, costs, funding and [editorial policies](https://www.nature.com/srep/journal-policies/editorial-policies) before proceeding.

OpenAI Codex and parallel agents, including GPT-6 for this draft, contributed substantially to the research question, mathematical arguments, numerical search, code, interpretation, source checks and writing. The data plots use Matplotlib. The research team should retain the Methods disclosure, document tool versions where known, identify which derivations and scientific conclusions people independently established, and record changes prompted by review. The [Nature Portfolio AI policy](https://www.nature.com/nature-portfolio/editorial-policies/ai) requires demonstrable human scholarly judgment, verification, transparency and accountability. An editor may deem the history ineligible. Seek advice before investing in a submission. Do not list an AI system as an author.

## Draft policy inquiry for the prospective lead

**Subject — Eligibility of a human-led study of lithium–sulfur recovery test design**

Dear Editorial Office,

I would appreciate guidance on the eligibility of a proposed methods Article. A [public draft](https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/recovery-scheduling) investigates how staggering first discharge cutoffs affects the number of cells needed to estimate recovered charge under bounded measurement error. Six readings from Zhang and colleagues provide the scale. The specimen counts are mathematical predictions.

OpenAI Codex with parallel AI agents contributed substantial mathematical reasoning, analysis, code, interpretation and draft text. We are considering an independent human derivation, a critical comparison with earlier work and a test of the physical assumptions. If human researchers carry out and document these contributions, verify the conclusions and disclose the full history, would the resulting study be eligible under your policy? What documentation would you require?

Thank you for your guidance.

[Name, affiliation and contact]

## Before submission

- Record the editorial response. Agree on scope, contributor roles, names, affiliations, ORCIDs and corresponding author. Complete the byline in [style.tex](style.tex) and the author, funding, conflict, consent where applicable and availability statements in [article.tex](article.tex).
- Confirm source credits, reuse permissions, data licensing, institutional review requirements and permission to release additional experimental data and code. Disclose the public GitHub draft and related work. Recheck all references against the papers.
- Replace planning language with the study actually performed. Rebuild the article, supplement and review archive. Verify the final version in a clean directory. Use a fixed archived version or persistent identifier in the final paper. Confirm every author's approval, accountability and other-submission status before signing any declaration.

## Cover letter template after scientific review

Dear Editor,

Please consider “Staggered starts reduce specimen requirements in a model of lithium–sulfur recovery tests” as an Article in Scientific Reports. Our study asks how the time needed to measure a recovering cell changes the design of the next measurement. Under specified observation limits, varying the first cutoff times changes the minimum specimen count from fifty to five. We identify how the result depends on between-cell variation and when no finite budget can meet the precision goal on a one-second clock.

The comparison connects battery measurement and sequential experimental design. [Describe the authors' independent derivation, closest earlier result, physical tests actually completed and any revision of the conclusions.] The [public project](https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/recovery-scheduling) records the earlier draft and its substantial use of OpenAI Codex for reasoning, analysis, code and writing. [Describe the human scientific decisions, verification, disclosures and prior correspondence with the journal.]

[Confirm authorship approvals, interests, publication history and exclusivity after verification. List any suggested independent reviewers with institutional contact details and any justified exclusions.]

Yours sincerely,

[Corresponding author, affiliation, postal address and email]
