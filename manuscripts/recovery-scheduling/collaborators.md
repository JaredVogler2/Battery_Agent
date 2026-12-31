# Who could lead the lithium–sulfur recovery paper?

[Manuscript files](./) · [Six source readings](../../projects/frontiers/adaptive/validation/variation/evidence.md) · [Schedule](../../projects/frontiers/adaptive/validation/cohort/span/clock/) · [Sensitivity](../../research/novelty/scheduling.md) · [Proposed pilot](../../projects/frontiers/adaptive/validation/cohort/pilot/validation.md)

**Invite Dr Monica Marinescu to lead the scientific work.** The most important question for the paper is whether a discharge used to measure recovery changes the recovery process itself. She coauthored the experiment that sets the scale for the calculation and has led work combining lithium–sulfur experiments with mechanistic models.

These are prospective collaborators. Nobody has been contacted, agreed to participate or endorsed the work. Public professional routes were checked on 31 December 2026. Confirm them before writing.

## First invitation

**Dr Monica Marinescu** · Associate Professor, Department of Mechanical Engineering, Imperial College London · [University profile](https://profiles.imperial.ac.uk/monica.marinescu) · `monica.marinescu@imperial.ac.uk`

In [Zhang, Marinescu, Walus and Offer (2016)](https://doi.org/10.1016/j.electacta.2016.10.032), the five selected shorter rests in Fig. 4 precede a 1 C second discharge. The five-hour rest in Fig. 3 precedes a 0.2 C discharge. Both rest time and readout current change. [Marinescu et al. (2018)](https://doi.org/10.1149/2.0171801jes) combined partial cycling experiments with a model of dissolution, precipitation and shuttle. Their slower-charge intervention is a different recovery protocol. That distinction makes their experience separating reversible effects from permanent losses valuable here.

**Propose a first decision together.** Can one recovery curve account for both readout rates within measured uncertainty? Start with matched rest periods, then compare at overlapping **second-cutoff ages**. A slower discharge gives the cell more time to recover during measurement. Ask Dr Marinescu to direct the physical interpretation, design a test capable of rejecting the model and lead the scientific revision even if the comparison fails.

Teng Zhang was the [2016 corresponding author](https://spiral.imperial.ac.uk/server/api/core/bitstreams/9e3b0e66-4b24-4ff0-bc78-e72236fc49db/content). Ask for an introduction to him or Sylwia Walus about original cell identifiers, reset histories, timing logs and data permissions. Current direct addresses for those two authors were unconfirmed.

## Other routes

| Prospective collaborator and public contact | Evidence of fit and proposed contribution |
|---|---|
| **Václav Knap**, head of the [Battery & Energy Storage Systems group](https://fel.cvut.cz/en/research-groups/battery-and-energy-storage-systems/contacts), Czech Technical University in Prague · [Faculty profile](https://fel.cvut.cz/en/faculty/people/923-vaclav-knap) · `vaclav.knap@cvut.cz` | **Alternative experimental lead.** His [2016 pulse study](https://doi.org/10.1149/07401.0095ecst) varied current, pulse length, temperature and rest. He also coauthored the [2025 pouch-cell study](https://doi.org/10.1016/j.cej.2025.170341) used for our [timing checks](../../projects/frontiers/adaptive/validation/cohort/pilot/). Ask him to design a pulse-history control and test reproducibility across fresh cells and lots. |
| **Gregory Offer**, Professor in Electrochemical Engineering, Department of Mechanical Engineering, Imperial College London · [University profile](https://profiles.imperial.ac.uk/gregory.offer) · `gregory.offer@imperial.ac.uk` | **Alternative source-team lead.** A coauthor of the [2016 transport paper](https://doi.org/10.1016/j.electacta.2016.10.032) and [zero-dimensional Li–S model](https://doi.org/10.1039/C5CP05755H). Ask whether actual current and start timestamps available from the tester would make a simpler controller competitive. Approach one Imperial lead at a time. |
| **Andreas Jossen**, head of the [Chair of Electrical Energy Storage Technology](https://www.epe.ed.tum.de/en/ees/staff/), Technical University of Munich · [University profile](https://www.epe.ed.tum.de/en/ees/staff/andreas-jossen/) · `andreas.jossen@tum.de` | **Independent model comparison.** [Maurer et al. (2018)](https://doi.org/10.3390/wevj9020034) modelled Li–S capacity recovery after interrupted discharge. Ask his team to challenge the common recovery curve against a rate-dependent model with independently varied currents before and after rest. |
| **Nina Prakash**, corresponding author, National Laboratory of the Rockies, as listed in the [publisher PDF, p. 1](https://www.osti.gov/servlets/purl/17151982) · `Nina.Prakash@nlr.gov` | **Experimental design and cost.** [Prakash et al.](https://doi.org/10.1016/j.jpowsour.2026.241525) compared sequential designs and early stopping for lithium-ion lifetime tests. Ask for a benchmark that counts occupied channel-hours, elapsed time, failed runs and calibration cells separately. The paper verifies her correspondence route and affiliation at publication. A current staff title was unconfirmed. |

## Working agreement for human authors

1. **Check the claim independently.** Have a human methods collaborator reconstruct the bounds and look for a cheaper counterexample under exactly the same measurement restrictions. The [50 versus five result](../../projects/frontiers/adaptive/validation/cohort/) concerns a 100 mAh total interval at 330 minutes with one-second commands. The example spreads recovery starts over 265 minutes 7 seconds. It excludes calibration and reference cells.
2. **Try to break the assumptions.** Agree on the [pilot and rejection criteria](../../projects/frontiers/adaptive/validation/cohort/pilot/validation.md) before observing new data. At ±33.15 mAh allowed mismatch even five fully sequential probes fail the theoretical guarantee. A pilot that passes still cannot establish a uniform ±32 mAh bound for future cells. Report violations and compare against continuous current monitoring.
3. **Agree on responsibility.** OpenAI Codex and parallel AI agents contributed substantially to the proposed mathematics, code, verification, literature work, interpretation and drafting. Document these uses. Human authors must independently check the work, make substantive intellectual contributions, draft or critically revise the paper, approve the final text and accept accountability. Decide author order and correspondence together based on actual contributions. Seek permission to acknowledge limited assistance.

## Draft invitation · No message sent

**To**

~~~text
monica.marinescu@imperial.ac.uk
~~~

**Subject**

~~~text
Would you lead a study on measuring lithium–sulfur battery recovery?
~~~

**Body**

~~~text
Dear Dr Marinescu,

In your 2016 paper with Teng Zhang, Sylwia Walus and Gregory Offer, the five-hour rest was followed by a slower discharge than the shorter rests. That raised a question for me. How much of the extra charge became available during the rest, and how much during the measurement itself?

I’ve prepared a methods draft using six readings from Figures 3 and 4. In the model, staggering when cells first reach cutoff reduces the minimum from 50 cells to five to estimate recovered charge at 330 minutes within a 100 mAh-wide interval. The five-cell schedule takes longer. It assumes tight agreement between cells and that probing leaves recovery unchanged. Neither assumption has been established experimentally for this design.

Would you be open to a 20-minute call about leading the study? I’d especially value your judgment on comparing discharge rates at matched rest times and at similar discharge end times.

I’d like to hand over the full research package. If the work merits publication, would you consider serving as corresponding author and leading validation, revision, journal selection, submission and responses to reviewers?

I used OpenAI Codex and parallel AI agents extensively for the mathematics, code, interpretation and writing. Independent human review is essential. I hope to earn coauthorship by rechecking the source data, extending the sensitivity analysis and revising the paper with you. I would share responsibility for the final work.

Manuscript
https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/manuscripts/recovery-scheduling/article.pdf

Full package with proofs, code and proposed experiment
https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/recovery-scheduling

Best regards,
[Your name]
~~~
