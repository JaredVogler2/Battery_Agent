# F18 · Can two contacts control where magnesium returns?

[Original plan](PLAN.md) · [Why change the actuator?](FOLLOWUP.md) · [Simplification](DIFFERENCE.md) · [Proof](METHODS.md) · [Evidence and patents](SOURCES.md) · [Previous collector study](../README.md)

**A conditional yes in a uniform sheet, with a decisive reason to distrust a voltage-only result.** Switching the collection side cancels left–right bias. It cannot by itself keep the middle and the edges supplied. In the model the *magnitude* of the return current provides a second control because the kinetics curve. Two voltage differences tell us how much of the preceding mismatch remains. A small, fixed spatial change in the reaction law defeats even perfect voltage readings. A separate spatial assay can distinguish the example before the model predicts local depletion.

![Model predictions for fixed return contrasts and a hidden bias with no signal at the four taps](inventory.svg)

## What the mathematics establishes

Imagine one Mg electrode with an initially uniform **1 mAh/cm²**. It gives up **0.9** on each of 500 draws, with 499 intervening returns of the same charge. The [earlier accounting](../METHODS.md) allows at most **223 parts per million** of persistent excess local demand averaged over the area, even if the initial distribution is carefully chosen. Here we require *every* point of a uniform preload to last through *every* prescribed draw. A local shortage means the current would have to move or the assumed chemistry would have to change. It does not establish full-cell failure.

The test is a hypothetical 40 mm sheet with contacts only at the two ends. A polarization scale comes from the voltage trace of Zhao et al.'s Mg on black phosphorus (BP). A Cu sheet resistance comes from Islam et al.'s **separate wafer** experiment. The combination, local kinetics and return fractions are unverified. The same electrode is compared against itself under different controls. The other electrode is an ideal reservoir.

* **Fixed schedules have a lower bound.** Let deposition conductance be 3% lower or 3% higher than stripping, unknown to the controller. Allow any predetermined sequence or mixture of return rates from 0.8 to 1.2 times the draw rate. Allow any outward current split between opposite contacts, even one set by a common passive load law, with ideal charge recovery. At the nominal parameters a single schedule must require **at least 1.03022 mAh/cm² in one of the two cases**. Tying the edges together raises this lower bound to **1.12016**. The argument combines the edges of one possible electrode with the center of the other. It allows passive current redistribution at the outlets. It excludes internal contacts, circulating current, adaptation and nonuniform starting stock. [General bound](passive.json) · [Simpler cases](guarantee.json)
* **A causal rule has an upper bound.** Use equal-charge mirror images in each direction of reaction. Compare the drop between the quarter points with that across the sheet, and retain the absolute outer drop too. Accumulate a corrected estimate of the difference between stripped and returned material at the edge. When the edge is owed material, choose the faster return on the next pair. Otherwise choose the slower one. The rule uses only previous pairs. The [continuous bound](differential.json) gives **0.99397 mAh/cm² sufficient**, including errors, when each pair's conductance contrast is anywhere in ±3%. The rule covers the two fixed cases and arbitrary variation between them. Neither the contrast nor the kinetic scale is an input to the rule. A separate [inverse calculation](inverse.json) bounds ideal local reconstruction error by 1.05 ppm within a specified family of reaction laws.
* **The electrical advantage has a cost.** The switched reference draw adds 2.081 mV at the current outlet against 0.536 mV for tied edges in the model. The instantaneous edge peak is 1.189 times the mean despite a paired peak of 1.049. Slower returns can take 25% longer than a reference draw. All controls have the same allowed time per return. Ideal idle carries no penalty in the main model. Switch, sensor, reference, heat, contact, bus, electrolyte, controller and fabrication costs remain unmeasured.

These one-sided mathematical bounds concern a uniform preload. They do not predict battery capacity. The positive result needs uniform sheet and electrolyte properties within each pass, symmetric Butler–Volmer kinetics, no redistribution at rest, no local storage ceiling on recharge and **at least 99.999%** of the prescribed return profile remaining electrochemically available at every location. The [separate 40-cycle BP-on-Cu experiment](../SOURCES.md) reported only **94.20% mean CE** under different conditions. It cannot establish that local return fraction. The comparison fixes dose, permits variable duration and assumes no other loss or reserve.

## Which simpler alternatives win?

Model stock required in mAh/cm² for ideal readings and perfectly available returns. Each row uses the same nominal draw and sheet parameters except where the geometry or sheet is explicitly changed. Published cycling records provide scales only.

| Collection and control | −3% | 0% | +3% |
|---|---:|---:|---:|
| Tied edges, fixed rate | 1.4582 | 0.9432 | 1.1338 |
| Alternate edges, fixed rate | 1.4590 | 0.9444 | 1.1326 |
| Alternate slow and fast returns blindly | 1.3695 | 0.9463 | 1.1734 |
| Use only the inner/outer ratio to correct | 0.9461 | 0.9461 | 1.1055 |
| **Correct with both signals** | **0.9473** | **0.9462** | **0.9452** |
| Outer voltage alone with exact sheet scale | 0.9473 | 0.9463 | 0.9452 |
| Known contrast in advance, tune rate continuously | 0.9444 | 0.9444 | 0.9444 |
| 118 nm Cu scale, tied edges | 1.1510 | 0.9193 | 1.0061 |
| Three ideal interior collection lines, fixed rate | 0.9630 | 0.9048 | 0.9268 |
| 12 µm Cu backing scale, tied edges | 0.9019 | 0.9001 | 0.9008 |

[Schedule details](schedules.csv) · [More geometry controls](matched.csv) · [Signal levels](samples.csv). The outer-only estimate at zero contrast reaches **1.4180** under opposing 500 ppm voltage errors and 10 ppm unavailable return. The two-signal rule requires at most **0.9766** across the six signed stresses on the three constant-contrast cases, including a 1,000 ppm common ratio scale error and a 20 µm fixed displacement of each interior tap. The continuous bound above covers more general disturbances. Three passive internal lines already work in these cases. If such interior access is practical, compare them before paying for new electronics. No total-mass or energy advantage over those lines or foil has been shown.

**An external offset and an internal bias behave differently.** With equal kinetics and rates, a fixed 10 µV difference imposed between two connected ends in laboratory polarity reverses sign in reaction coordinates. The adverse end then needs at least **1.29449 mAh/cm²**. Opening the unused force path prevents circulation from this particular offset. Ordinary symmetric series resistance need not create the adverse sign pattern. A bias *inside* the electrode can remain invisible even with the unused path open. [Outlet bound](METHODS.md#5-why-an-unobserved-split-cannot-match-the-result)

**A stress test from actual measurements cuts both ways.** The [Zhao sign blocks](stress.csv) move the inferred polarization scale far outside the design interval. Under common drift with an imposed ±3% contrast, the rule still needs only 0.9442–0.9481 in four numerical cases. Treat the entire voltage-sign asymmetry as two different single-electrode kinetic scales instead and requirements rise to **1.1809 or 1.1082**. The edge check fails on pair **1 or 161**, respectively. The cell voltage combines both electrodes and other losses. Neither interpretation is identified. None of the published cells measured these four tap signals.

## What would falsify the mechanism?

1. **Electronics.** With equal charge assigned to each edge, the inactive force path ideally carries zero current. A constant additive sense offset cancels in the mirrored differences. Equal-time ABBA averaging cancels linear drift too. The differential rule tolerates a fixed ±20 µm interior placement error and fixed ±1,000 ppm ratio scale error. It still needs independent ratio errors within **5 ppm absolute**, voltage/thermal scale errors within 500 ppm and orientation charge imbalance within 20 ppm. At the weakest signal a sufficient independent error allowance is about **7.5 nV per voltage difference** after cancellation. A 30 mm bus with a single centered outlet has an estimated **122 µV** lateral spread at the reference load. This is a serious threat to the one-dimensional approximation. [Instrument challenges](SOURCES.md) · [Calculation](bench.json)
2. **Independent spatial assay.** A fixed change in local kinetics equivalent to at most **1.25 µV** of equilibrium shift can leave *all four tap potentials* and terminal currents identical and require **1.0340** at the edge by draw 500. The ideal comparator needs at most **0.9463**. These are model counterexamples with zero programmed idle. Define the signed depletion contrast in the orange and green regions of panel B. At draw 200 its absolute value under the certified uniform model is at most **0.01045 mAh/cm²**. The hidden example gives **0.04917** while still within the initial stock. A contrast above **0.0298** with total error below **0.0193 mAh/cm²** would separate these two predictions. That allowance is about **8.75 µg Mg/cm²** for the whole contrast. Resolve accessible metallic inventory, initial loading, spatial alignment, residual salts, dead metal and recovery errors independently. A total elemental Mg assay alone is insufficient. [Assay design](assay.json) · [Blind spot and derivation](METHODS.md#6-indistinguishable-electrodes)
3. **Decision.** Advance the *discrimination experiment* before a battery proposal. Demand matched controls, actual current records, independent spatial evidence and quantified drift. A homogeneous-law fit to terminal voltages cannot rule out the counterexample. A valid result at the stated tolerance would motivate a controlled comparison against passive interior contacts. The [prior art](SOURCES.md#patent-and-publication-risk) includes explicit contact selection to improve charge uniformity in **US11387500B2 claims 1, 18–20**, plus multi-tab measurements, bidirectional voltage probes, deposition control and charging models. No hardware, lifetime, safety or patentability claim follows.

## Offline reproduction

Python 3.12, standard library. The fast suite includes independent integration of the potential equation and the continuous differential bound. The full suite also rebuilds the inverse proof, general passive bound and all 170 schedule cases.

~~~sh
python3 -B test_return_path.py
FULL=1 python3 -B test_return_path.py
python3 -B figure.py
~~~

The calculation scripts `inverse_proof.py`, `passive.py`, `guarantee.py`, `reach.py`, `differential.py`, `bench.py`, `assay.py`, `replay.py` and `figure.py` verify their saved outputs by default. Use `--write` to regenerate. Run the proof scripts without Python optimization so interval assertions remain active. See [source replay](SOURCES.md) for the optional fit, measured stresses and patent scan. All work is exploratory.
