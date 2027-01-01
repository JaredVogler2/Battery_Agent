# Invitation to review the cold-electrolyte study

**First choice — Professor Andreas Heuer**, Theory of Complex Systems, Institute of Physical Chemistry, University of Münster. His [university profile](https://www.uni-muenster.de/Chemie.pc/en/forschung/heuer/prof.dr.heuer.html) lists `andheuer@uni-muenster.de`. [His group’s publications](https://www.uni-muenster.de/Chemie.pc/en/forschung/heuer/publikationen/index.html) and [a separate paper on blended salts](https://europepmc.org/article/MED/40726478) provide additional context.

The [Yan record](https://api.openalex.org/works/doi:10.1039/D3TA06249J) and the [Fischer record](https://api.openalex.org/works/doi:10.1039/D6DD00149A) both identify him as a corresponding author. He can assess the relationship to both papers, which records reflect separate preparations and who should check the original processing. The contact and affiliation were checked on 1 January 2027. This is an invitation draft. No one has been contacted or listed on a byline.

## To

```text
andheuer@uni-muenster.de
```

## Subject

```text
Collaboration on a −20 °C ranking reversal in your lithium electrolyte data
```

## Body

```text
Dear Professor Heuer,

Could you help verify a ranking reversal I found in the lithium electrolyte data from Yan et al. released with Fischer et al.’s Digital Discovery study?

I compared two EC/PC/EMC blends, 70/0/30 and 63/7/30 by solvent mass, with roughly equal moles of LiFSI and LiPF₆. At −20 °C, the original fits favor the 7% PC blend by 0.729 mS/cm. In my reconstruction of the alternative filtered workflow, the PC-free blend leads by 0.304 mS/cm.

In notebook 1.2 of the v0.1.2 release, three of six readings at −20 °C were selected for the PC-free blend (ID 132). None survived both filters, so its estimate extrapolates from −10 °C and above. All three selected readings for ID 133 survived.

Your Fig. S5 notebook shows separated readings for other compositions. Could you clarify which preparations these records represent and whether this particular comparison has already been reported?

I used OpenAI Codex extensively in this reanalysis and draft. If the finding warrants a paper, would you consider leading validation, revision, submission and peer-review responses as corresponding author? I’d like to contribute as a coauthor by independently checking the calculations, revising the methods and results, and sharing responsibility for the final paper.

Manuscript
https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/manuscripts/cold-electrolyte/article.pdf

Supplement, data, code and validation plan
https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/cold-electrolyte

Complete review package
https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/manuscripts/cold-electrolyte/review-package.zip

Best regards,
Jared Vogler
```

## If the group is interested

- Start with [Fig. 2, article p. 3](article.pdf), [the source map](literature.md) and [the three D3 decisions for Y053](d3.csv). Ask whether Peng Yan, Mirko Fischer and the experimental team can help resolve the provenance questions. They deserve credit for their original work regardless of whether they join this study.
- Invite Professor Heuer to choose the right leader or recommend a colleague. [Dr Isidora Cekic-Laskovic](https://www.fz-juelich.de/profile/cekic-laskovic_i), a coauthor of the primary, later and comparison papers, would be a logical alternative for experimental review. Coordinate with the team to avoid duplicate requests.
- Agree on contributions, authorship, a lead for communication with the journal, and how the work will be checked before naming authors. A transfer of the files confers no byline or obligation. [Submission and disclosure checklist](submission.md) · [Independent validation](validation.md) · [Reproduction](REPRODUCE.md)
