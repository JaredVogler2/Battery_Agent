# Publication plan and scientific handoff

**Prepared for independent expert review. No submission or contact has been made.** The current PDFs have no byline. They are editable research drafts with [methods and figures](REPRODUCE.md), [a source map](literature.md) and [proposed validation](validation.md).

## Recommended route

Seek the originating team’s technical review first. If the analysis survives, send a short scope inquiry to **Digital Discovery**. Its [author guidelines](https://www.rsc.org/publishing/publish-with-us/publish-a-journal-article/digital-discovery) describe a *Commit*, submitted as a Technical Note, for incremental improvements to work previously published in that journal. See the [editorial](https://doi.org/10.1039/D4DD90053G). The relevant Digital Discovery paper is [Fischer et al.](https://doi.org/10.1039/D6DD00149A). [Yan et al.](https://doi.org/10.1039/D3TA06249J) supplied the lithium measurements in a different journal.

The improvement to consider is a per-temperature report of the observations supporting a fit, together with a check of how the ranking changes with selection. The source work is about a wider learning workflow. Our example concerns a downstream decision that we introduced. The editor should decide whether that is sufficiently connected to the original article. Avoid suggesting a correction or attributing the ranking to the authors.

If invited as a Commit, shorten the paper around Figs. 2–3 and the reporting tool, retaining the checks in the supplement. Under the guidelines reviewed on 1 January 2027, the proposed title would be

> Commit: Unlocking a shortcut: acceleration of non-aqueous electrolyte development by active machine learning for sodium-based batteries

If the editor prefers a full paper, consider broadening the evaluation with **new** matched preparations or evidence from a second platform. An independent alternative is [Scientific Reports](https://www.nature.com/srep/about/aims). Review its [submission instructions](https://www.nature.com/srep/author-instructions/submission-guidelines) and [AI policy](https://www.nature.com/nature-portfolio/editorial-policies/ai) before making that choice. No journal has evaluated the draft. Confirm scope, costs, any institutional open-access agreement and waiver eligibility before selecting a route.

## Work that needs a human lead

| Decision | Proposed responsibility, subject to agreement |
|---|---|
| Scientific leadership | Invite [Professor Andreas Heuer](collaborators.md) to assess the fit, involve the appropriate contributors, lead validation and, if willing, manage submission, correspondence, reviewer responses and corrections. |
| Source interpretation | Ask the laboratory and notebook teams to verify ID mappings, sample histories, exclusion reasons, actual temperature paths and overlap with previously published results. |
| Jared Vogler’s prospective role | Personally reproduce and audit the key numbers, review the prior work, challenge assumptions, analyse discrepancies, and substantively rewrite Methods and Results with the group. Record work actually completed. |
| Independent check | Have a human scientist rebuild the central comparison from the original tables without relying on the supplied scripts, then compare results. Include a statistician if the prospective design or uncertainty argument needs revision. |
| All authors | Agree on credit, order, CRediT statements and responsibilities from actual contributions. Review the complete paper, approve the submitted version, address concerns and accept accountability. A file handoff, project ownership or a request to join does not establish authorship. |

## Before submission

1. **Check priority.** Complete the [journal-text and supplement comparison](literature.md). Confirm which analyses were original to the source team. Narrow or abandon the claim if it is duplicated. Verify citations against actual text. Confirm that “Mirko” in the later software release is credited as its record requires.
2. **Verify every result.** Check [the three deposits and regression replay](REPRODUCE.md), review the Y053/Y058 decisions with the investigators and compare original spectra if the laboratory can provide them, and have human authors regenerate and inspect all plots from verified data. Keep reanalysis and prospective work separate. Do not infer preparation counts or physical states from the stored file order.
3. **Resolve AI eligibility before submission.** Follow the [RSC guidance for authors](https://www.rsc.org/publishing/journals/processes-and-policies/author-responsibilities). The use here exceeded copy editing. The project involved AI-assisted question development, searches, calculations, code, plot generation through numerical scripts, interpretation, review and drafting. Preserve actual available research prompts, dates, model details and outputs. Include the applicable prompts and uses in Methods, the tool and model in Acknowledgements and a disclosure in the cover letter. Do not invent a prompt history. No model inference is required to execute the numerical analysis. Ask the editor which inference-log and figure policies apply, especially if the record is incomplete. If the work cannot satisfy those rules, do not submit it in this form.
4. **Complete the record.** Verify funding, affiliations, conflicts, permissions and licensing with each contributor. Disclose the public GitHub release and its date. Confirm any relevant preprint or prior-publication requirements. Distribution of earlier work follows its [source attribution](../../projects/frontiers/cold-electrolyte/data/README.md). Decide the licensing of the new submission and code with the rights holders. Check any IP concerns with qualified counsel.
5. **Archive the accepted version.** Give reviewers access to code and data. For Digital Discovery, plan a persistent, versioned deposit and give the editor DOIs for the latest and archived code in the data availability statement at acceptance. Include the required data DOIs before publication. The GitHub copy is a working release. There is no DOI for this draft.
6. **Prepare the journal files.** Remove review headers, update the title if required, insert agreed author names and corresponding address, finalise statements and provide source, high-resolution figures, manuscript, supplement and data links in the chosen format. Confirm the editor’s current requirements and all coauthors’ approval before submission.

## Proposed disclosure for human review

> OpenAI Codex (GPT-6, OpenAI) and parallel AI agents were used extensively to frame the secondary analysis, search the literature, derive and implement calculations, generate data-plotting code, test interpretations and prepare the initial text and supplement. The review package was assembled on 1 January 2027. It uses archived measurements. The numerical procedures are implemented in code and can be run without a language model.

Add the actual prompts, human checks, tool details for earlier stages and any additional use before submission. The statement above does not certify that anyone has performed those human checks.

## Draft presubmission inquiry

> Dear Editors,
>
> Would Digital Discovery consider a Commit linked to Fischer et al. (10.1039/D6DD00149A) on reporting the direct measurements supporting low-temperature conductivity fits? In the lithium comparison accompanying that study, we reconstructed three processing schemes. At −20 °C, one pair changes order after filtering leaves the higher fitted estimate without a direct measurement there. We quantify sensitivity to the selected readings and propose a small reporting addition. The downstream ranking is our test. The original team already compared the schemes and illustrated separated readings.
>
> The public review draft used OpenAI Codex substantially for analysis, programming, plotting code and drafting. The numerical workflow runs without AI inference. Could you advise on article type, the required AI-use record and the treatment of code-generated plots? The working materials are at https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/cold-electrolyte.
>
> Sincerely, the prospective corresponding author

## Cover-letter text to adapt after approval

> Dear Editor,
>
> Please consider our study of how processing choices affect the ranking of liquid electrolytes at low temperature. We connect a change of order at −20 °C to the exact measurements entering the fits, quantify how it depends on selection at other temperatures and identify when a proximity filter cannot preserve observations on both sides of a specified threshold. We provide an auditable reporting procedure and a proposed independent test. We make no claim of new measurements or an established chemical benefit.
>
> We credit Yan et al. for the lithium measurements and Fischer et al. for the release and preprocessing comparison. An earlier review draft and supporting analyses were made public on GitHub. We used OpenAI Codex (GPT-6) and parallel agents extensively during the initial analysis, code and figure preparation, interpretation and writing. The accompanying disclosure should be read together with the Methods, Acknowledgements and verified human contribution statements.

The corresponding author should add the agreed article type, title, actual verification and AI records, approved declarations, repository identifiers, name and contact details. Do not send this draft as a certification.
