# When to measure recovery after a thermal switch

F10 · Methods manuscript · 28 December 2026 · [First analysis](../) · [Proof](proof.md) · [Code](certify.py) · [Tests](test_next.py)

## Abstract

Two models of electrolyte recovery can look identical during the entire first hour yet make incompatible predictions just 21 minutes later. We compare mixtures of first-order processes starting at different times by hour one with mixtures of immediate paths of at most five sequential exponential waits. Both can match six published capacity ratios to within one percentage point each. We show that **81 minutes uniquely maximizes the worst-case separation over all nonnegative whole minutes**. At that time the first family predicts at least 28.1159% recovery and the second at most 23.9826%. Relaxing the timing or complexity assumptions can eliminate the separation. This is a conditional observation-design result. No laboratory measurements, recovery mechanism or safe restart policy are inferred.

**Update from [F15](../prototype/)** · The proof assumes instantaneous capacity observations. Measuring while recovery continues can change which model families fit. Do not schedule a single 81-minute test without checking the readout law.

## Why the recommended time changed

The [earlier study](../README.md) compared **two fixed curves** that differed by 7.55 points at minute 50. A laboratory may instead want to reject a model family, allowing each explanation to refit its rates and amplitudes. The same six observations now admit two curves that agree for the entire first hour. Even noiseless continuous monitoring of that hour alone cannot guarantee discrimination.

We analyze the same [six markers](../markers.csv) in Fig. S11 of [Lan et al.](https://doi.org/10.1002/advs.202400953), digitized at 1, 2, 4, 6, 12 and 24 hours. They describe recovery of discharge capacity in an LFP/lithium half-cell using a thermoresponsive electrolyte. The article text and plot imply different reference capacities under a common-denominator interpretation. See the [source and clock audit](../README.md#source-and-clock-audit). We condition on the labels and do not combine incompatible summaries. The one-point allowance is a scenario chosen in exploratory analysis. It is not a measured uncertainty.

## The model comparison

Each response is the sum of a nonnegative baseline and nonnegative contributions with a total, including baseline, at most 100%. Arbitrarily many components and continuous mixtures are allowed.

- **P, distributed starts.** Each contribution switches on between time zero and a deadline $D$ and then approaches its final value exponentially at a constant positive rate. The main deadline is 60 minutes. The earlier example with one common 51-minute onset belongs to this family.
- **E, sequential waits.** Each contribution starts immediately. Its recovered fraction is the probability that up to $j$ successive independent exponential waits have all finished. Rates can differ within and across paths. The main limit is $j=5$. These mathematical stages need not correspond to identifiable chemical steps.

Keep every curve that fits every marker within the stated error. For a new time $m$, define separation as the infimum of $|P(m)-E(m)|$ over all such pairs. An overlap gives zero separation. The [certificate](proof.md) combines an all-rate bound at one minute with feasible pairs limiting what any other minute can achieve. The difference between minutes 80 and 81 is only about 0.0064 points at the limiting pair. Exact optimality on this grid does not imply experimental precision to the minute.

## When does the test fail?

The table gives a signed margin, the smallest P prediction minus the largest E prediction. Times within a stated uncertainty can differ between candidate explanations. Each entry changes one assumption at a time. Negative margins here mean overlap, certified by feasible curves with both orderings.

| Variation at nominal minute 81 | Margin in percentage points |
|---|---:|
| Reference scenario | +4.1334 |
| New clock ±1 minute | +3.0401 |
| New clock ±2 minutes | +1.9297 |
| New clock ±3 minutes | +0.8014 |
| New clock ±4 minutes | −0.3455 |
| Source readings ±1.25 points | +2.2863 |
| Source readings ±1.5 points | +0.8980 |
| Last allowed start at minute 69 | +0.4719 |
| Last allowed start at minute 70 | −0.1347 |
| At most nine waits | +0.6859 |
| At most ten waits | −0.0018 |

The ten-wait overlap is much smaller than one pixel of the original graph. Allowing two points of error on the original readings also permits overlap. Timing errors on the six existing observations, unverified normalization, variable reaction rates, coupled parallel and serial processes or a nonlinear observation law could change the result substantially.

[Clock and reading bounds](bounds.csv) · [Complexity and latest start](limits.csv) · [Curves agreeing in the first hour](coincident.csv) · [Feasible paths](paths.csv) · [Supporting inequalities](dual.csv). CSV values are rounded for display. All comparisons use rational enclosures.

## Experimental decision

First establish what time zero and the reference capacity meant for each specimen. Verify that testing capacity over a nonzero period can be related to recovery at a defined instant. A slow capacity test can invalidate this interpretation. Optical clearing and impedance are useful independent observations but cannot replace the fitted capacity ratio without calibration.

Use separate, matched specimens at a qualified laboratory. Predefine the clock, fit rules, onset deadline, measurement duration, specimen-level reference and all exclusions. Retain the original six times and reserve the new endpoint for validation. In the reference scenario a new total measurement error below 2.0667 points per reading is sufficient to separate the families. With an additional ±1 minute of timing uncertainty that allowance falls to about 1.52 points. At ±2 minutes and ±1 point of measurement error the worst-case intervals already overlap.

A measurement interval wholly below the P floor excludes P. One wholly above the E ceiling excludes E. Both families can fail, including for a precise measurement in the gap. An allowed prediction is not evidence that the corresponding chemical mechanism has been established. If the original clock or normalization cannot be established, use the procedure to design a fresh study and recompute the bounds before choosing a validation time.

## Relation to earlier work

[Yu et al.](https://scispace.com/papers/smart-electrolytes-for-lithium-batteries-with-reversible-3636s0wekw) and [Liu et al.](https://scispace.com/papers/a-non-volatile-thermo-reversible-and-self-protective-gel-1bs023yf) provide precedents for reversible thermal protection. [Hauber et al.](https://scispace.com/papers/estimating-chain-length-for-time-delays-in-dynamical-systems-3ivhmlkxlq) study inference of delay-chain length. The [earlier mathematical context](../proof.md) covers generalized Erlang mixtures. The candidate contribution here is a certified choice of observation time under family-wide refitting, with an explicit first-hour counterexample. Prior publication of related optimal discrimination results has not been ruled out.

Yueyang Lan and colleagues, [*Thermal Warning and Shut-down of Lithium Metal Batteries Based on Thermoresponsive Electrolytes*](https://pmc.ncbi.nlm.nih.gov/articles/PMC11337062/), Advanced Science (2024), supplemental Fig. S11. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for adapted data and plots. Changes include digitization, kinetic models and uncertainty analysis. No endorsement implied.

## Reproduction

Run `python3 -B test_next.py -v` in this directory with NumPy and SciPy. Run `python3 -B certify.py` for the standard-library proof. Optional source re-extraction is in [F05](../README.md#data-and-reproduction). [candidates.py](candidates.py) regenerates trial rates, masses and support weights numerically. Only run it in a disposable checkout if comparing solver versions. Then use `python3 -B certify.py --write` to check them and refresh the three output tables. The proof does not rely on convergence of a nonlinear solver.
