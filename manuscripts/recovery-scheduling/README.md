# Staggered starts reduce specimen requirements in a model of lithium–sulfur recovery tests

**Research article for independent review** · 31 December 2026 · [Read the article](article.pdf) · [Proofs and experimental plan](supplement.pdf) · [Download the complete review package](https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/manuscripts/recovery-scheduling/review-package.zip)

How much charge could a battery deliver after resting for five and a half hours? Measuring that charge takes time. If all cells reach cutoff together, by the time a researcher sees the first result, the best moment to test a second cell may already have passed. Giving some cells a later first cutoff keeps that option open.

For a model based on six published measurements, the goal is to narrow the range of possible reference charges to **100 mAh total width** at **330 minutes**. The model allows each cell to differ from that reference by up to 32 mAh at every age. The tester accepts whole-second commands, hides the actual start and current, and guarantees a report within 60 seconds of the end.

| Recovery starts | Minimum specimens | Time from first to last cutoff | Decision time from first cutoff in the example |
|---|---:|---:|---:|
| All together | 50 | 0 | By 5 h 32 min 54 s |
| One pair followed by three singles | 5 | 4 h 25 min 7 s | By 9 h 58 min 2.2 s |

The minima hold under the assumptions in Methods. Five is the minimum even if staggered tests have unlimited time. The shortest possible overall schedule remains open. Both designs exclude preparation, calibration, reference specimens and failed runs. No experiment has demonstrated these savings.

## New result in this draft

The [exact calculation](serial.py) finds the greatest allowable variation for each budget of two through six sequential specimens. With unlimited time, the five-test guarantee ends at **113911/3440 mAh** (about 33.114 mAh). Six suffice through **23139/688 mAh** (about 33.632 mAh). Beyond that, two possible recovery histories can produce indistinguishable replies to every whole-second command. Waiting longer or adding more specimens cannot resolve that ambiguity under the same rules.

The actual four-group timetable above is proved at 32 mAh. The larger sequential limits may need longer waits. At 33.15 mAh, for example, six sequential specimens or 94 simultaneous ones are needed. See the [exact fractions](serial.csv), [sample comparisons](common.csv) and [separate implementation](test_serial.py).

## What a collaborator can test

[Zhang and colleagues](https://doi.org/10.1016/j.electacta.2016.10.032) used a slower second discharge after a longer rest. Their results do not establish how closely cells match or whether a probe changes the underlying recovery. The [proposed pilot](../../projects/frontiers/adaptive/validation/cohort/pilot/validation.md) varies current at matched rest times and compares second discharges that end at similar ages. A [log checker](../../projects/frontiers/adaptive/validation/cohort/pilot/gate.py) can reject the model even when individual readings appear plausible. A separate timing exercise reuses archived voltage crossings. The raw timing trace still needs a fresh check.

## Review and reproduce

From the root of the repository or the fully extracted ZIP, run the following command with Python 3.11 or later. The default checks need no network or third-party packages.

~~~sh
python3 -B manuscripts/recovery-scheduling/reproduce.py --tests
~~~

- [Reproduction guide](REPRODUCE.md) · [Verification record and checksums](verification.md) · [Previous sensitivity analysis](../../research/novelty/scheduling.md)
- [Timed schedule and proof](../../projects/frontiers/adaptive/validation/cohort/span/clock/) · [Exact command table](../../projects/frontiers/adaptive/validation/cohort/span/clock/policy.csv) · [General timing lower bound](../../projects/frontiers/adaptive/validation/cohort/span/clock/general/)
- [Article source](article.tex) · [Supplement source](supplement.tex) · [Plot code](figures.py) · [Timeline data](figures/timeline.csv) · [Sensitivity data](figures/sensitivity.csv)
- [Related work and source audit](literature.md) · [Potential collaborators and first invitation](collaborators.md) · [Scientific handoff and submission plan](submission.md)

OpenAI Codex and parallel AI agents contributed substantially to the mathematics, code, interpretation and draft. Human scientific review, an assessment of originality, author agreement and a journal policy check remain outstanding. No submission or coauthor commitment has been made.
