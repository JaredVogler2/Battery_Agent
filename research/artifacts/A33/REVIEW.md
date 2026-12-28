# Restricted owner review · A33 · v1 · 27 December 2026

**Internal exploratory evidence. Withhold this record, implementation and associated tables from public release pending owner review.** This local working copy is separate from Git. An owner-designated confidential archive, permitted recipients beyond the requester, contractual obligations and counsel remain unverified. The earlier A31–A32 timing tests are public. No external submission, prototype, ownership conclusion, human inventorship assignment or filing decision is recorded here.

## Decision in brief

A conventional two-visit trend correction for a fixed procedure improved average accuracy on completed tests. It increased large underestimates and made the largest absolute error worse. Known position did better than early voltage after correction. A separate charge-based warning failed. **Do not implement as an operating rule.** Treat the result as a lead for replication and a baseline to beat. No originality or exclusivity is established.

## Origin and control

This idea was tested after inspecting A32, including the concentration of errors at visits with fewer recorded pauses. No formal holdout remains in this cohort. Codex developed this exploratory calculation in response to the owner's battery research goal, with parallel software agents checking the public source. The data creators carried out the experiments. No human technical contribution beyond the research direction has been verified here. Preserve design notes, evidence of human conception and prior disclosure records separately and obtain qualified review before any enabling disclosure.

[Public dependency pinned to 2c90a863](https://github.com/JaredVogler2/Battery_Agent/tree/2c90a863fc4a29786882c1b3e035ac3536e44e90). Also see the A123 audit and manuscript in that snapshot. The [source study](https://doi.org/10.1016/j.apenergy.2021.116440) considered hybrid vehicle ageing. The [archive](https://doi.org/10.5683/SP3/23MFNE) supplies the driving profile count for each folder. Standard linear extrapolation is a common forecasting baseline. See Hyndman and Athanasopoulos, [simple methods including drift](https://otexts.com/fpp3/simple-methods.html). Short-rest and coulomb-counting approaches already exist, for example [Che et al.](https://doi.org/10.1021/acsenergylett.4c03223). A detailed search of patents, priority dates, prior art on ageing compensation, prognostics, repeated diagnostic cycles and active implementations remains outstanding.

## Test

Use the latest two eligible completed visits of the same cell with profile counts a < b. The current scheduled count c > b must be known. Here the count comes from archived folder names. Let H denote the earlier visit's measured net remaining energy at the first eligible half-hour pause. For the two visits form

    loss_Wh = (H_a − H_b) × (c − b) / (b − a)

Subtract that signed value from each A32 latest-visit estimate. Do not clip. The primary comparison uses nearest 10 s voltage. Ablations use final voltage and known position. No current energy outcome or eventual pause count enters the subtraction. Hypothesis under a fixed protocol is that a declining total shifts the remaining energy curve approximately uniformly. Shifts can fail when position matching fails, terminal pulse groups change, the usable-energy trajectory bends or earlier visits were interrupted.

The separate warning compares the analogous positive forecast decline in net Ah at the first pause with net Ah delivered after the prior visit's last eligible pause. Flag if the decline reaches that residual. Compare with always, never, and a decline in pause count at the preceding visit. This is a descriptive check. The prior residual need not be the physical distance to losing a pause, because the return sequence and terminal cutoff can change.

## Evidence and failure modes

Use two completed historical references. This removes the first later visit of each serial from A32. The common set has **103 visits and 956 forecasts**, with three serials weighted equally after within-visit and within-serial averaging. Errors in Wh are estimate minus recorded net delivery.

| Reading | Unadjusted MAE | Adjusted MAE | Adjusted error range | Errors below −0.25 | Errors above +0.25 |
|---|---:|---:|---:|---:|---:|
| 10 s | 0.10123 | 0.05914 | −0.7028 to +0.1917 | 3 → 10 | 47 → 0 |
| End | 0.10401 | 0.05536 | −0.9518 to +0.1917 | 2 → 7 | 50 → 0 |
| Known position | 0.10770 | 0.05068 | −0.2795 to +0.1917 | 0 → 5 | 54 → 0 |

Early MAE improved on all three serials, from 0.17910 to 0.09510 on SN1140, 0.08306 to 0.05265 on SN0756 and 0.04153 to 0.02967 on SN0030. Bias changed from +0.09093 to −0.01009 Wh. Peak absolute error increased from 0.5551 to 0.7028 Wh. Two adjusted early estimates were negative. The warning found 1 of 19 declines, with no false positives. Using the previous decline as an alert found 0 and issued 18 false positives. Neither is a useful screen.

The early MAE gain persisted under integrated net work (0.10192 to 0.05491), main discharge work (0.11818 to 0.06955), and meter-agreement screening (75 visits, 0.12954 to 0.06842). Including incomplete and interrupted visits **reversed** the result (107 visits, 0.13823 to 0.16525). Peak absolute error then reached 4.9031 Wh on SN0030_1252 after a disrupted visit. These are retrospective selection rules with dependent errors across observations and visits. The absence of large overestimates on the primary subset does not imply a safe reserve.

## Reproduction and next decision

Use the source archive for the pinned public revision. With this folder as working directory set PYTHONPATH to its projects/ageing/scripts directory. Run `python3 -B test_drift.py`. The primary program checks a123_drift_visits.csv and a123_drift_summary.csv. The audit reconstructs trends from A32 predictions and independently checks 30 cases in a123_stress.csv, including errors on both sides, without reusing the primary trend function. Append --write only to the two analysis programs to regenerate tables. Scripts write here, outside public version control. SHA256SUMS identifies the inputs to this review bundle.

Next freeze the same comparison before opening a different cohort or an unseen set of diagnostic outcomes. Require at least 20% lower equally weighted MAE versus the strongest simple baseline with the same information, no increase in either tail count outside ±0.25 Wh, no worse peak absolute error, and separate accounting for missed and interrupted visits. Require actual prospective availability of profile counts. Repeat across independent lots. The current evidence fails the joint tail criteria. Investigate prior work and disclosure implications before any design extension.

Adapted data tables from Anselma, Kollmeyer, Lempert and Zhao, [Borealis v1.1](https://doi.org/10.5683/SP3/23MFNE), 2023. Changes include selection, extrapolation and scoring. Use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) for those adaptations. This internal handling decision does not restrict rights in the original public data. Funding, agreements, conflicts, jurisdictions, review authority and human contributors remain to be confirmed.
