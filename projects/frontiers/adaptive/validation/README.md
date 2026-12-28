# Can a clock replace more battery tests?

F20 · Thermal recovery · [Plan](plan.md) · [Observation law](first-stop.md) · [Optimal schedules](sequence.md) · [End timing](endpoint.md) · [Measured controls](rates/) · [Three lithium–sulfur studies](physical/) · [Independent review](check/)

Imagine trying to measure how much water is in a tank while a tap is filling it. If you drain the tank for ten minutes, the collected water includes some that came in **during** the measurement. A cell recovering from shutdown might do something similar. A capacity reading that starts at minute 81 could describe a much later state.

**We found a limit on what another test can tell us.** In one model with imperfect control of discharge rate, even unlimited capacity readings cannot guarantee a range narrower than **4.12 percentage points** for the inventory at minute 81. Recording the end age independently to within a minute lets **four tests** reach **2.84 points**. Timing changes what can be learned about a cell. It does not increase the charge in it.

![Worst-case widths with charge alone and with an end timestamp, and sensitivity to timing precision](clock.svg)

These are theoretical limits for a stipulated meter. An independent study of real cells found ordinary differences across currents large enough to mimic recovery. We have not validated the common-inventory model on a synchronized recovery experiment. No temperature, current, operating limit or restart is recommended.

## What the old data permit

[Lan et al.](https://doi.org/10.1002/advs.202400953) report a heat-responsive electrolyte. We reanalyzed the [six marker centers](../markers.csv) from Fig. S11. [F05](../README.md#source-and-clock-audit) found a difference in implied normalization across the paper. [F10](../next/) considered instantaneous measurements. [F15](../prototype/) showed that assuming a clock at discharge onset can change which recovery models fit.

This time we removed assumptions about particular chemical steps. Assume one nondecreasing stock of accessible charge, with a known upper limit on how fast it can grow. Every specimen starts unused, recovers in the same way and releases charge until demand first catches it. There is no separate voltage, transport or thermal cutoff. Demand cannot change the recovery process. The permissibility of a crossing depends on the entire path before it, even with perfect readings.

The table takes each plotted hour as a **start**, allows ±1 point per marker, and changes the assumed current expressed in points per hour. A nominal 0.5 C corresponds to 50 only if the same reference capacity is used. The figure does not settle the clock or rate.

| Assumed demand | Minimum compatible speed, points/h | At 81 minutes if speed ≤25 | At 81 minutes if speed ≤50 |
|---:|---:|---:|---:|
| 50 | 18.034 | 10.46–14.98 | 10.46–17.50 |
| 60 | 19.188 | 10.46–16.02 | 10.46–19.58 |
| 75 | 20.499 | 10.86–17.06 | 10.46–21.65 |
| 90 | 21.477 | 13.12–17.75 | 10.46–23.04 |
| 100 | 22.002 | 14.25–18.09 | 10.46–23.73 |

The first pair of markers alone sets all five speed minima. Without a speed ceiling, even taking the markers exactly leaves **11.46–41.67** points at the target. Seven of 70 planned settings are inconsistent with the model. Every compatible case includes curves attaining both extreme values. [All settings](limits.csv) · [Minimum speeds](minimum.csv) · [Curve witnesses](anchors.csv) · [Proof](first-stop.md).

## What to measure next

For the design illustration start afresh, allowing any inventory from zero to 100 points. The recovery speed limit of 65 points/h was chosen to include two fitted examples from F15. It is **not** a measured upper bound. Assume an actual rate between 147 and 153 points/h, start uncertainty of one minute either way and independent integrated-charge error of 0.25 point either way. The actual rate remains unknown. Aim at minute 81 on each fresh specimen. A later decision in this sequence can use a younger specimen. Wall-clock time, loss of specimens and equipment costs are outside the optimization.

| Fresh specimens | Best guaranteed width with charge only | With end age within ±60 s |
|---:|---:|---:|
| 1 | 23.475 | 23.475 |
| 2 | 6.895 | 6.895 |
| 3 | 4.117 | 3.340 |
| 4 | 4.117 | 2.836 |
| Unlimited | 4.117 | 2.836 |

**Budgeting matters.** Minimizing the first interval and then the second gives a worst two-test width of 7.220 points. Moving the first start earlier by about 1.41 minutes reduces this to 6.895. The end stamp first helps on the third test here. At ±90 seconds of end uncertainty its long-run floor is 3.75 points. We assumed an independent origin for the end age. Unknown thermal lag may dominate the entire clock budget.

[Exact budgets and values](budgets.csv) · [Timed limits](timing.csv) · [Indistinguishable histories](worlds.csv) · [Identical end times](timed_worlds.csv). The methods supply alternative curves and actual meter settings that give the same reports. These examples explain why the guaranteed intervals cannot keep shrinking.

## Can timing compensate for changing current?

The main calculation assumes that the same unspent inventory is accessible at all rates. The [independent controls](rates/) give reasons to be skeptical.

- In the same Lan paper, five-cycle medians at 0.5 C and 1 C are **140.6 and 119.1 mAh/g** under ordinary cycling. Either rate, cycling history or both can change the reading.
- In [Zhang et al.](https://doi.org/10.1038/srep06272), a temperature-equilibrated polymer cell retains 84.1% at one current and 58.5% at another even after separate normalizations. In a hypothetical same-start test that 25.6-point difference can be mistaken for inventory released during discharge. An additional retimed comparison could challenge that interpretation. The source did not run the proposed retiming experiment.

When the actual rate is known, [a second planner](planner.py) allows accessible inventory to decrease with current. It shifts the planned start and can change which current is most informative. With a permitted loss of 0.3 point per additional point/h of demand, the optimal first three rates from the illustrative menu are 125, 75 and 75 points/h. With zero loss all three are 150. The target is accessibility at 75. The assumed rate penalty needs independent measurement. [Rate analysis](design.md) · [Schedules](rate_plan.csv).

**Controls matter more than a narrow interval.** On synthetic trajectories P and E from F15, after six trials the correct model contains the true target in both cases. Introducing a hidden rate penalty made both intervals miss before the fourth trial rejected the data. Allowing only a third of the true penalty left errors of about 1.85 and 0.29 points, without rejection. Making recovery advance at a quarter of its normal pace under load led to misses of 2.41 and 0.51 points without rejection. A shared three-minute clock delay also misled both fits. [All trial logs](challenge.csv) · [Trajectory definitions](simulate.py). These are deliberately adverse simulations.

## Can one clock describe a real cell?

[Three lithium–sulfur studies](physical/) let us ask a stronger question. In one published experiment the shorter-pulse test reached the other schedule’s final charge **190 minutes earlier** and continued. A nondecreasing inventory determined entirely by elapsed time cannot explain that ordering if the reference and initial state match. An independent shift of the baseline can reverse this result.

Six uninterrupted readouts in a second study do admit a common clock. Its average recovery slope has to accelerate almost twentyfold between the last two intervals. A competing model with a slowing fast-current branch needs at least **0.471 Ah** extra accessibility at the slow readout. [A proposed additional measurement](physical/clock.md#how-to-schedule-the-missing-readout) separates these explanations under specified errors. These are separate chemistry and protocol checks. The heat-responsive experiment has yet to be run with a synchronized clock.

## Which part might merit publication?

**Established result.** We checked the source of a close mathematical precedent. Equation (2.13) of [Chernous'ko (1968)](https://www.mathnet.ru/eng/zvmmf7252) gives exactly the fixed-rate, exact-clock minimax rule after a change of variables. [Comparison and references](design.md#5-what-might-be-new) · [48 calculations](classical.csv). We make no priority claim for that rule.

**Candidate methods contribution.** A general first-stop inverse with strict endpoint flags, a finite-budget solution under hidden rate variation, and an information limit for a separately measured end time. For comparison, with a *known* rate of 150 and the previous start and meter errors, three full readings leave a width of **2.744** points. A binary midpoint comparison leaves **14.644**, and repeatedly starting at the target leaves **44.700**. Selecting among known rates 75–150 can reduce the fifth-test width from 2.450 to 2.233. In [worst.csv](worst.csv) the row group called uncertain_150 is just one greedy report path. Use [budgets.csv](budgets.csv) for the optimum under hidden rate variation.

**Review status.** A separate implementation used exact projection for 3,770 inverse cases and 234 one-trial designs. It checked 746 sequential decisions, conditional on the preceding continuation functions, and 12,000 timestamp pairs. [Checks and scope](check/checks.md). All 108 tabulated end-time settings have matching upper and lower guarantees. More general settings can remain bracketed. The code, mathematical argument and independent computations are parts of the same project. External review, comparison to additional prior work and an actual timed-cell validation are outstanding. No patentability, recovery mechanism or safe restart rule follows.

## A decisive physical test

First validate the clock and integration electronics on a programmable **source emulator** with known hidden curves and stop times. Introduce controlled clock slips, truncated logs, rate variation, meter bias and false early stops. Require coverage of the emulator ground truth under the declared assumptions and rejection of inconsistent data. Measure current and end time independently and retain all three channels. The next priority is to try to **reject** the common-inventory hypothesis.

A qualified laboratory could randomize fresh matched specimens across histories, start times and currents in a pre-approved test with independent safety interlocks. Include ordinary unheated, recovered and material controls at each current. Record actual temperature trajectories, reference charge, current, voltage cutoff, end time and an orthogonal phase or impedance measurement. Choose the slope and rate allowances on separate calibration lots. Reserve rates and cell lots for blinded predictions. A conflict between voltage-defined capacity and the independent measurement, or an interval excluding an actual withheld endpoint, would stop the recovery interpretation. Quantify between-cell variability before using any common-curve result.

## Run both offline planners

Use Python 3.11+ in this directory. Enter integers, exact fractions or decimal strings. Outputs retain rational values. Times are hours from the recovery origin, charges are percentage points and rates are points per hour. Both programs reject inconsistent records. Neither connects to hardware. Each call proposes one next trial, which must be reviewed against the validity of the research model.

~~~sh
printf 'nominal_h,observed_pp,observed_end_h\n' | python3 -B clock_planner.py \
  --target 1.35 --speed 65 --cap 100 --slow 147 --fast 153 --drift 1/60 \
  --error 1/4 --stamp 1/60 --remaining 4

python3 -B planner.py --speed 65 --penalty 0.3 --cap 100 --target 1.35 \
  --reference 75 --drift 1/60 --error 1/4 --rates 75 100 125 150 < example.csv
~~~

The first example has no existing readings. To update, append rows to the CSV and change the number of remaining specimens. Remove the stamp option and last column together for charge alone. The second command uses [two invented demonstration readings](example.csv) with known rates. It gives a target width of 9.842 points and a worst-case updated width of 5.415 points. Clock and rate uncertainties, reference units and applicability of each estimator must be assessed separately.

### Reproduce

~~~sh
python3 -B test_validation.py -v
F20_EXTENSIVE=1 python3 -B test_sequence.py -v
(cd rates && python3 -B test_rates.py -v)
(cd physical && python3 -B test_physical.py -v)
(cd check && python3 -B test_check.py -v && python3 -B bellman.py --full)
~~~

All five suites can run offline. The extended test enumerates report breakpoints or constructs common endpoints over 2,200 synthetic settings, two clock models and five budgets. [Original figure and supplemental data audit](rates/sources.md) uses optional dependencies. To regenerate tables and artwork, run the following in a separate checkout.

~~~sh
for program in solve simulate sequence_trials timed_trials classical figure
do
    python3 -B "$program.py"
done
~~~

[Initial Lan marker extraction](../README.md#data-and-reproduction) · Yueyang Lan et al., Advanced Science (2024), [article and SI](https://pmc.ncbi.nlm.nih.gov/articles/PMC11337062/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We reused the digitized markers and computed new limits, examples and protocols. No endorsement is implied.
