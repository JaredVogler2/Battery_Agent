# The same nominal 3 Ω bypass gave different voltage steps

**F16 · Independent LFP measurements · 28 December 2026**

[Plan written before scoring](PLAN.md) · [Exploratory follow-up](FOLLOWUP.md) · [Methods, bounds and sources](METHODS.md) · [Offline readout](blind.py) · [Tests](test_replication.py)

**One calibration fails even on one cell.** A nominal 3 Ω resistor closed during rest gave **12.47 mV per nominal ampere** of short-time voltage change. During a dynamic discharge the figure was **7.77**. The corresponding removal values were **12.32** and **7.96**. One fixed proportional calibration of this slope-corrected signal must miss at least one of the two closures by **23.2%** relative to nominal conductance. Even choosing the most favorable clock offsets through ±0.5 s, ±0.1 mV errors on each voltage median and independent ±5% resistance variation leaves a **10.8%** lower bound. Those are sensitivity assumptions. The lead resistances and timing uncertainty were unmeasured. [Calculation and counterexamples](limit.csv)

The [Aalborg University data](https://github.com/RemusTeodorescu/4680-cell-models/tree/ca2e9334b6cce54be69edd4abb159ac0b33f0ff0/Micro-short-circuit-detection-in-LFP-4680-modules/lab_data/resistor_tests) give seven manual external-resistor episodes on one BYD FC4680 LFP/graphite cell. The experimenters inferred switching times from voltage. The files record potentiostat current **without a separate branch-current measurement**. All errors below use nominal labels. Neither internal damage nor absolute leakage is identified here.

![Retained positive and negative voltage steps in three matching current profiles, followed by a comparison of response at rest and during a dynamic discharge. The 3 ohm intervals separate for both changes.](replication.svg)

## A negative replication and a better calibration under load

The [earlier F16 analysis](../reference/METHODS.md) compared two voltage medians on either side of a switch with an estimate using four medians to cancel local slope. **At rest the four-window estimate lost on the primary endpoint.** At the planned 70 s spacing after calibration on the first 10 Ω closure, mean absolute error over the nine other signed changes was **18.63 mS** versus **18.15 mS** with the simple pair. It also lost at each of three alternative spacings. Its worst error was lower, 64.97 versus 88.74 mS. Both missed the reported 100 Ω removal using a 5 mS signed decision level. That event has a timing problem discussed below. Dropping it in a sensitivity check makes the primary difference negligible, 19.29 versus 19.23 mS.

The short version uses about two seconds per side at 10 Hz. We separately calibrated each method from 59 large ordinary current steps in B4, the unshunted repeat of the dynamic current profile. These pulses require **no resistor labels**. The corrected median response was 8.086 mΩ. The four dynamic changes comprised one closure and one removal each at nominal 3 and 10 Ω. Their signed estimates were **+320.3, −328.0, +93.3 and −105.2 mS**, versus ±333.3 and ±100. At the same four times on the ordinary run, the slope correction also greatly reduced the apparent changes.

| Known times, short windows | Calibration | Simple pair MAE, mS | Slope-corrected MAE, mS |
|---|---|---:|---:|
| Four dynamic changes | Ordinary pulses | 32.73 | **7.56** |
| Four dynamic changes | Resting 10 Ω closure | 32.10 | **56.71** |
| Four matching ordinary times | Ordinary pulses | 32.80 | **1.76** |
| Nine other rest changes | Ordinary pulses | 159.56 | **154.14** |
| Nine other rest changes | Resting 10 Ω closure | 38.43 | **41.35** |

[All signed estimates](estimates.csv) · [Errors and timing shifts](scores.csv) · [Ordinary pulse subsets](ablation.csv) · [Matched responses](matched.csv)

The ordinary record supplies the scale and the time-matched negative comparison. The dynamic shunted records are separate. All visits share a cell and repeated waveforms. Shifting all scored dynamic times by up to two samples gave 7.54–10.43 mS corrected error. Selecting ordinary pulses by direction or profile third gave 7.13–10.49 mS. The data cannot separate state of charge, recent current, temperature, day, contact resistance or manual timing as causes. At 10 Ω the uncertainty ranges can overlap.

## Finding changes without the switch times

Across two loaded profiles and one unshunted profile, the planned **1 mV** scan matched all four reported changes and gave **26 other peaks** with correction, versus **246** for the simple pair. Ten of the corrected extras came from the unshunted record. Both scans use a current gate that leaves about 80% of sample times available. Events during excluded intervals remain untested. On the two rest files the corrected scan found all six stronger changes in B2, only one of four weaker changes in B5, and an extra peak at the end of the preceding discharge.

**Exploratory only.** At **2 mV**, selected after looking at these scores, the corrected scan retained just the four dynamic changes. The pair still gave 155 extras. A competing control that subtracts the time-aligned ordinary record from the corrected signal already matched the four changes without extras at 1 mV. Moving that reference by one second produced 6 or 10 extras. The two-channel result at 2 mV survives arbitrary perturbations smaller than **83 µV per grid voltage** and up to **20 mA per grid current** under a sufficient bound on these recorded profiles. It guarantees only the count, direction and ±3 s annotation matches. This is a narrow retrospective margin. [Proof](METHODS.md) · [Certificates](certificates.csv) · [Scan table](scans.csv) · [Matched events](events.csv)

[An offline readout](blind.py) takes only the aligned current and voltage arrays. It requires one positive then one negative change, estimates the scale from ordinary pulses preceding each peak and integrates the measured voltage between them. All three profiles were ambiguous at 1 mV. At the exploratory 2 mV setting the unshunted repeat was quiet.

| Dynamic profile | Times returned, s | Onset estimate, mAh | Average of edge estimates, mAh | Nominal ∫V/R, mAh |
|---|---:|---:|---:|---:|
| 3 Ω | 1805.7–5318.8 | 1024.44 | 1058.58 | 1031.29 |
| 10 Ω | 1810.1–5368.0 | 327.71 | 338.15 | 314.68 |

Onset errors were −0.66% and +4.14%. Averaging both edges worsened both estimates. The nominal integral uses the source times and much of the same voltage trace. This is a check against the resistor model, with no independent measurement of lost charge. The software sees complete records and was developed on labeled data. [Results including abstentions](blind.csv) · [Earlier pulses](prior_pulses.csv) · [Separate known-time comparison](charge.csv)

## A doubtful annotation at 100 Ω

The authors' unsigned three-sample-lag rule reproduces all four B5 times, yet the last removal gives a **downward** 0.5214 mV change at 22,528.3 s. Removal should increase terminal voltage. **34 of 87** other disjoint blocks had an unsigned extreme at least as large. With adjacent medians of 5 to 60 samples the same search instead finds an **upward** 0.40–0.48 mV change **85–103 s later**. The true time remains unresolved. All primary results retain the source assignment. [Timing audit](annotation.csv)

**Decision.** Keep the short, locally calibrated estimator as a candidate for changes during stable sections of a varying load. Reject a universal fixed gain for this signal and reject the 1 mV standalone scan as a clean event counter here. A decisive independent record would need measured branch current, independent switch timestamps, repeated changes across cells and ordinary profiles spanning both steady and changing currents. Freeze the exploratory 2 mV setting, gate and abstentions before that test. A missed eligible edge, an extra ordinary peak or a failure to improve sizing over the pair would directly challenge the observed advantage. There is no evidence here for an operational alarm, a 100 Ω dynamic test, a patentable invention or a general performance rate.

## Replay

Run in this directory with Python 3 and the standard library. The offline suite checks the archived reductions, comparisons, bounds, figure and artificial unit cases.

```sh
python3 -B test_replication.py
```

To check the measurements, choose an empty scratch directory. The first command downloads about 5 MB from the pinned source and checks [SHA-256 hashes](inputs.csv). Omit `--download` with files already present. All commands below compare to saved tables without overwriting them.

```sh
D=/tmp/f16-aau-c4
python3 -B extract.py "$D" --download
python3 -B support.py "$D"
python3 -B timing.py "$D"
python3 -B limit.py "$D"
python3 -B compare.py
python3 -B transfer.py
```

Data by N. A. Weinreich, AAU Energy, Aalborg University, November 2026. Adapted tables and graphic under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [Teodorescu et al., arXiv:2612.29564v1](https://arxiv.org/abs/2612.29564v1) section 5.6 and [full attribution and transformation details](METHODS.md).
