# How to challenge the result in the laboratory

**Proposed studies only.** No new liquids, cells or measurements are reported. The primary scientific question is whether rankings from the development data predict the order in fresh material. A separate study asks whether changing the solvent reduces low readings compared with simple dilution. Both require a qualified battery laboratory, independent safety approval, calibrated sealed fixtures and appropriate moisture, temperature and waste controls. Neither includes cold charging.

[Article](article.pdf) · [Supplement S8–S10](supplement.pdf) · [Source methods](literature.md) · [Reproduction](REPRODUCE.md)

## Ask the originating team first

The two central groups are **ID 132 = Y053** and **ID 133 = Y058**. The ID comes from the reduced notebook. The Y code is a local identifier based on the five reported masses. At −20 °C the selected Y053 records are Y0285, Y0286 and Y0290. The [retention table](d3.csv) also covers other temperatures and the notebook’s four illustrated examples.

1. Can the team link each record to a preparation, aliquot and measurement, including repeat runs, blanks and instrument interventions? Are the six positions at different temperatures comparable? File order alone cannot settle this.
2. Were the low and high readings in different lots or stations? Request component assay, water, actual masses, calibration, cell constants, timestamped temperature trajectories, cooling direction, equilibration, contact materials, raw spectra, fit residuals and the reason for any manual rejection.
3. Did the quality record justify removing the observations? In particular, what do entries 3513 and 3514 of notebook 1.2, cell 17 represent? Was ID 132 meant to be evaluated at −20 °C after filtering? Was this ranking ever used for selection?
4. Verify the LiFSI gram/mmol disagreement in two Y016 blocks. Recover documented identities before treating records as independent preparations or inferring a rate. Recompute contrasts by preparation, station and run before any physical interpretation.

An instrument fault could justify a rejection. If the reported values are invalid, correct the analysis and retain an auditable account of the correction. If the comparison is already in the papers or review history, cite it and reconsider whether there is a sufficient independent contribution.

## 1 · Independent evaluation of the ranking

**Question.** For the nominal 50 mol% LiFSI, 50 mol% LiPF₆ pair, which locked prediction agrees with new measurements at −20 °C? Fix total molality at 0.90 mol/kg solvent to remove the small loading difference. A and B are respectively 70/0/30 and 63/7/30 EC/PC/EMC by solvent mass. This matched-loading design changes the archived compositions slightly. This evaluates the methods on new data at a common loading. To test the two archived predictions directly, add separate arms using the [reported masses and mmol amounts](../../projects/frontiers/cold-electrolyte/data/curves.csv). Obtain assays, preparation details and actual temperature paths from the laboratory.

**Before enrolment.** Decide what change would matter in the intended application. Lock a minimum ratio above 1, the number of blocks, uncertainty method, handling of invalid or censored spectra, stopping rules, upper and lower temperature paths, hold durations and contact conditions. Use separate feasibility material to estimate variability and size the evaluation. A single universal number of required samples would be unjustified. Record deviations and every attempted preparation. Assign lots, preparation order, fixtures and positions in randomised blocks. Mask the analyst until quality decisions are fixed.

**Development.** Use independent preparations for A and B and a prespecified −30 to 60 °C grid in 10 °C steps. Define in advance what counts as a reading, how the three positions are selected, the random seeds, minimum retained temperatures, model error limit and handling of extrapolation or a failed fit. Lock the order of formulations, records and temperatures, the background formulations included and the treatment of the cluster screen. With a shared random stream, input order and counts at other formulations can affect the draws even with a fixed seed. Preserve the raw and retained distribution and full exclusion log. Generate D1 and D3 predictions for both liquids using the agreed implementations. Lock them before seeing evaluation outcomes. A failure to produce a qualified prediction must be reported.

**Evaluation.** Use disjoint fresh preparations. Record one endpoint per preparation per arm per block under the locked thermal exposure. Preserve all technical repeats. For each pair compute the natural log of A divided by B and average those differences equally across blocks. Its exponential is the geometric mean ratio. Compare the direction and magnitude with the two locked predictions. Report uncertainty under the prespecified analysis and show the original-scale means and counts below 1.25 mS/cm separately. If the predictions agree, the experiment cannot distinguish their directions. If the interval includes an inconclusive range or the two arms are effectively tied, report that outcome.

### Blank inputs and a descriptive calculator

- In a separate study directory, copy [rank-plan.json](rank-plan.json). Fill in the protocol identifier, **all** development preparation IDs, planned evaluation block IDs, the practical ratio above 1 and both pairs of predicted values in mS/cm. Record the temperature grid, support, seeds, model code version, raw evidence and uncertainty plan with the protocol. Time-stamp the plan in a suitable independent registry before opening the held-out results.
- Copy [paired-template.csv](paired-template.csv). Enter one complete A/B pair per planned evaluation block. Use distinct preparation IDs and one positive endpoint per arm in mS/cm. Set each status to `qualified` only after independent quality review. Keep a separate full log of exclusions and underlying spectra.
- Run from this directory, replacing the two file paths with those of the completed copies.

```sh
python3 -B -S holdout.py /path/to/locked.json /path/to/paired.csv
```

[holdout.py](holdout.py) compares the geometric mean A/B with the practical ratio and its reciprocal. Equality stays within the margin. It refuses duplicate JSON keys, missing or repeated blocks, reused development or evaluation IDs, nonpositive readings and unqualified outcomes. [Synthetic tests](test_holdout.py) include a boundary tie and a reversed result. The output is descriptive. The tool cannot authenticate registration time, detect renamed preparations, establish independence or provide the required inferential analysis.

Changing the ranking only for the original data establishes sensitivity of the analysis. A consistent advantage in fresh material would warrant an external test. One pair is insufficient to validate screening accuracy generally.

## 2 · Chemistry test with LiPF₆ alone

Use the [original blinded protocol](../../projects/frontiers/cold-electrolyte/experiment.md), [108-row blank worksheet](../../projects/frontiers/cold-electrolyte/results/pilot_template.csv) and [scorer](../../projects/frontiers/cold-electrolyte/trial.py). Hold loading at 0.90 mol/kg solvent with **no LiFSI**. Add C, 63/0/37 EC/PC/EMC, to distinguish replacing EC with PC from lowering EC by adding more EMC.

- In each of 36 independent blocks, make one independent preparation of A, B and C. Use a graphite-contact condition and 24-hour endpoint at −20 °C. Compare matched aliquots with and without graphite at 24 and 72 hours. Record optical and thermal evidence separately. Directly challenge the very low B reading seen with **10 mol% LiFSI** in its own prespecified arm.
- The proposed cold screen requires zero B lows and at least eight lows in each comparator. The warm criteria also require the median B/reference ratio to reach 0.95 at both 20 and 60 °C for each comparator. The screen is particularly severe. With a true 5% B event rate, the chance of seeing zero in 36 independent blocks is only 15.78%. If the two joint win probabilities are each 0.35, all cold criteria pass in at most 15.47% of such hypothetical trials. [Operating characteristics](planning.csv) · [Calculation](planning.py) · [Derivation](supplement.pdf)
- Choose a tolerable absolute risk and revisit the sample size and decision rule **before** registration. Even zero events in 36 independent trials would still admit an upper one-sided 95% binomial bound of about 7.98%. The 0.95 ratio checks alone cannot establish statistical noninferiority.

If C does as well as B, the simpler dilution explanation remains viable. A loss of the apparent gain with carbon contact or time argues against advancing this use case. A positive result would still require independent replication, phase identification, electrode compatibility and full-cell performance and safety work.
