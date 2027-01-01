# A blinded test of the seven-point substitution

**Proposed protocol. No pilot observations have been collected.** [Findings](README.md) · [Planning](results/planning.csv) · [Joint scenarios](results/joint.csv) · [Empty worksheet](results/pilot_template.csv) · [Scorer](trial.py)

## Decision

Does the 7% PC blend B reduce the risk of a low reading after 24 hours at −20 °C relative to both A and C? B must also retain warm conductivity and meet a separate absolute limit on its own low readings. Passing the worksheet justifies further challenges and independent replication. It cannot establish cell performance, service reliability or safety.

Use **0.90 mol LiPF₆ per kilogram of combined solvent**. This common loading removes the 0.872 versus 0.877 mol/kg difference in the archived all-LiPF₆ pair. Measure the compositions by solvent mass before adding salt.

| Code | EC / PC / EMC, wt% | Purpose |
|---|---|---|
| A | 70 / 0 / 30 | Original EC-rich reference |
| B | 63 / 7 / 30 | Replace seven percentage points of EC with PC |
| C | 63 / 0 / 37 | Same EC as B, using EMC for the seven points |
| Secondary | 50 / 0 / 50 and 45 / 5 / 50 | Compare two intermediate-EMC alternatives with and without substitution of 10% of the original EC mass |
| Secondary | 30 / 0 / 70 | Compare a high-EMC cold benchmark |
| Secondary | 35 / 35 / 30 | Test a larger PC dose at fixed EMC |

## Collect the measurements

Use a qualified battery laboratory with approved moisture control, chemical safety, chamber and waste procedures. Work with sealed conductivity fixtures. Exclude cold-cell charging from this experiment.

1. **Unscored setup.** Calibrate the cell constants and qualify the impedance fits, repeatability and internal temperature readings, including for samples that partially solidify. The primary endpoint is bulk liquid conductivity. Put the separator and an electrically isolated graphite coupon in contact with the liquid outside the calibrated sensing path. Check for electronic leakage, surface signals and changes to the cell constant. Through-separator conductivity requires its own measurement and threshold. Lock the geometry, thermal and quality rules, analysis version and secondary sample counts publicly before enrollment.
2. **Allocation.** Use 36 independent blocks. Make a fresh preparation of each of A, B and C per block, 108 primary preparations in total. Balance stock lots, days, operators, stations and positions. Use separate random permutations within each block for mixing order and fixture position. Conceal assignments from the analyst until quality flags are final. Worksheet order must never determine physical order. Aliquots, repeated spectra, setpoints and cycles are nested observations. Score each preparation once.
3. **Primary exposure.** Verify a clear starting state at 20 °C and measure the baseline. Cool at 1 °C/min to −20 °C. Start the hold when internal temperature equilibrates. Take the median of three qualified spectra during the last 15 minutes of a 24-hour hold. This endpoint measures status at 24 hours. To study duration, retain the full time series. Measure 60 °C in a matched sealed aliquot after a common equilibration procedure. Record raw spectra, calibrations, chamber files, liquid mass, salt assay, water, fill volume, surface area, fit uncertainty and internal temperatures.
4. **Mechanism and persistence.** Follow matched aliquots with and without graphite, keeping the separator and sensing geometry fixed. Measure both contact conditions at **24 and 72 hours** under the same ramp. Continue the primary aliquot to 72 hours for the graphite arm. Report paired changes over time within each contact condition and contact differences at each time. Record cooling and warming curves, optical evidence of solids, mass before and after, and differential scanning calorimetry in both directions. Look for delayed nucleation, shifted melting behavior and loss of the advantage after contact. Include the four secondary formulations, reporting absolute values, low counts and matched contrasts with B separately.
5. **Adverse outcomes.** Define invalid measurements, below-range readings and true lows before enrollment. Log every attempt, including censored values, phase separation, missing spectra and re-runs. Preserve the raw evidence. Never replace a failed preparation silently. The worksheet requires 36 complete, qualified blocks with positive finite readings. Censoring or missing blocks stop this decision and require a separately predeclared analysis.

## Score three primary screens

Call an endpoint **low** below 1.25 mS/cm. All thresholds are proposed choices made after exploring the archive.

**B versus each of A and C.** B wins when the reference is low and B is at least 1.25, and loses in the reverse case. Equal classifications are ties. Require both of the following for each comparison.

- The observed reduction `(wins − losses) / 36` is at least 20 percentage points and the one-sided exact discordant-pair p-value is at most 0.025. This requires at least eight more wins than losses. Under independent blocks and exchangeable treatment labels under the null, wins conditional on the discordant count follow a binomial law with probability ½. The two tests at 0.025 each bound familywise error at 0.05 for these two comparisons. The tests assess zero improvement. The 20-point requirement is an observed effect screen and carries no confidence guarantee on the true effect size.
- The median of paired B/reference ratios is at least 0.95 at **both** 20 and 60 °C. Report every paired change. The medians serve as engineering criteria and cannot establish statistical noninferiority.

**Absolute risk in B.** Require **zero low readings in the 36 primary B preparations**. For example, both comparisons could pass if all 36 A and C samples are low, 28 B samples are low and the warm ratios are one. Eight wins and zero losses give p = 0.00390625. The absolute screen rejects that result.

For a single prespecified B endpoint and independent, identically distributed block outcomes, zero events give a one-sided 95% exact binomial upper risk bound of `1 − 0.05^(1/36)`, about **7.98%**. The scorer reports the corresponding Clopper–Pearson bound for any count. It applies to the specific laboratory protocol, with no simultaneous coverage claim for the other screens. Shared batch effects can invalidate this model. A zero-event decision is deliberately stringent.

## How often the trial could pass

The [single-comparison calculations](results/planning.csv) sum multinomial probabilities over all counts of wins, losses and ties satisfying the cold rule. For one comparison with hypothetical win and loss probabilities 0.35 and 0.05 per independent block, the chance of passing that rule is **80.05%**. At 0.30 and 0.10 it is **38.11%**.

The same B measurement enters both comparisons. The [joint calculations](results/joint.csv) illustrate two possible dependence patterns at the same marginal win and loss rates `p` and `q`. In both examples assume that when both comparisons tie all three samples are above or at the conductivity cutoff.

| Example at p = 0.35, q = 0.05 | Risk B is low | Both cold rules pass | Zero lows in B | Both cold rules and zero lows in B |
|---|---:|---:|---:|---:|
| Coincident outcomes | 5% | 80.05% | 15.78% | 15.47% |
| Disjoint outcomes | 10% | 63.08% | 2.25% | 2.20% |

- With coincident outcomes, B wins both comparisons with probability `p`, loses both with `q`, and otherwise ties both.
- With disjoint outcomes, B wins only against A or only against C with probability `p` each. It loses only against A or only against C with probability `q` each. The other comparison ties. Both tie with probability `1 − 2(p + q)`.

Enumerate the accepted win and loss counts, then weight each combination by its multinomial probability. In these examples, zero B lows require zero losses. Allowing all three arms to be low on a double tie would further lower the chance of meeting the absolute screen without changing either comparison. The scenarios exclude the warm criteria. They illustrate design sensitivity, with no estimate of actual joint power from the archive. Revisit the sample size and absolute limit using separate feasibility data before locking the trial.

## Use the worksheet

Copy the [blank sheet](results/pilot_template.csv) outside the repository. After unblinding, supply unique preparation identifiers and the three qualified conductivity values per preparation in mS/cm. Set `qc_ok` to 1 only for a qualified test. Preserve leading identifiers as text. From this folder run

```sh
python3 -B trial.py --score /path/to/completed.csv
```

The A and C output rows give each reference's absolute counts and the corresponding paired comparison with B. The B row gives its absolute outcome. All three screens must pass.

## Decisions after measurement

- **B improves on A alone.** A shift in EC or EMC could explain the result. Compare with C on cost, vapor behavior and cell compatibility before attributing a benefit to PC.
- **B fails its absolute screen or loses its advantage after longer holds or changes in contact.** Stop the broad cold-use claim. Examine the failed samples and timing of the changes.
- **B passes and survives the challenges.** Check that it offers a useful trade against the secondary references. Repeat on a second platform before pursuing cells. Then examine dose response, LiFSI blends, formation, graphite damage, interfacial impedance, gas, aluminum compatibility, capacity retention and discharge power under approved protocols. An advantage in liquid conductivity can disappear at the electrode.
