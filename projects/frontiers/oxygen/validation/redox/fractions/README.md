# F19 · When should a tungsten-treated cathode stop being washed?

[Evidence and source replay](evidence.md) · [Balance and uncertainty](balance.md) · [Isotope test](tracers.md) · [Plan](PLAN.md) · [Parent study](../wash.md)

**Try an early stop only if two separate signals agree.** In a pilot, measure how much tungsten leaves with each wash, and how much lithium keeps leaving after most of that tungsten is gone. Then test whether stopping early actually preserves delivered energy per gram of starting material. We found a reason to measure energy twice, before and after slow cycling. A published graphite full cell comparison reverses its ranking at the same nominal rate.

This is an experimental design and a reanalysis of published measurements. There are **no measured wash fractions for the target powder**, no new cells and no demonstrated process improvement. The 5, 15 and 60 minute stops, assay tolerances, decision thresholds and tracer doses are proposed challenges. They are open to falsification.

## Three results that change the experiment

1. **A cheap conductivity endpoint deserves a head-to-head test.** Two nonnegative release histories in a linear two-solute model give identical conductivity at every collection and identical total Li and W. At 15 minutes they have removed **98.0% vs 68.8%** of the ultimately released W. The order of Li and W release reverses. Measuring the two elements separately breaks this ambiguity. A calibrated conductivity trigger could still win on a particular production line. [Counterexample and bounds](balance.md)
2. **A lower net Li loss need not mean the original Li stayed in place.** For the proposed final rinse, two synthetic mechanisms release the same 2.06 µmol net Li/g, with either 2.06 or 47.29 µmol/g of old Li exported. A 15 mM lithium pulse with a known isotope ratio predicts **90.1% vs 40.3%** ⁶Li in the outgoing mixture under the stated assumptions. Too strong a pulse erases this distinction within the stress errors. [Dose and failure cases](tracers.md)
3. **An experimentally observed benefit depends on cycling history.** In Hartmann et al.'s graphite cells, a post-wash changes 1C capacity by **−45.85 mAh/g** at cycle 14 and **+20.73 mAh/g** at cycle 18, with three slow cycles in between. Static dilution cannot explain this reversal. The measured chemistry uses a phosphate buffer and liquid electrolyte. It is a reason to test this failure mode in the tungsten system. [Reanalysis](evidence.md)

## Target and controls

[Ying et al.](https://doi.org/10.1126/sciadv.aei9538) applied 6 wt% ammonium tungstate precursor relative to starting Li₁.₂Mn₀.₅₄Co₀.₁₃Ni₀.₁₃O₂, treated it in air at 300 °C and 700 °C, and used a final one-hour water treatment and vacuum drying at 150 °C for four hours. They already propose alkaline protection, a reconstructed surface and removal of excess resistive coating. Our [earlier analysis](../wash.md) found that removing only the indicated Li₂WO₄ mass is insufficient to explain their first-discharge gain on the reported powder basis. It also found that opposing element-ratio errors of about 0.5% can erase the apparent extra Li loss. These facts motivate direct collection of the wash streams.

Use independent synthesis lots as blocks. Retain an initial aliquot from every lot before dividing into randomized arms. The proposed laboratory comparison has four parts.

| Material | Required comparison | Question |
|---|---|---|
| Pristine oxide | As received, matched final dry, water plus final dry | Does the reported adverse plain-oxide wash reproduce? |
| Oxide receiving the second heat history | Heat only and sham precursor vehicle with matched pH history, each with and without wash | Can heat, vehicle or alkalinity suffice? Measure any new counterions. |
| W-treated prewash powder C-LRMO | No wash, matched final dry without washing, one continuous hour, single baths ending at each cut, three collected fractions | Does changing solution or harvesting time matter? |
| Same treated batch, separate diagnostic aliquots | Conductivity endpoint, isotope and matched natural Li challenge, bare and treated pH controls, known salt additions and filter blanks | Can simple removal, exchange, contamination and transfer between pools be distinguished? |

First compare 1 g dry aliquots, fresh 5 mL per stage, **5 + 10 + 45 minutes** of contact, with wet separations and separate sacrificed solids at each cumulative endpoint. Include single baths at 5 and 15 mL/g, and at 10 mL/g for the 15 minute equal-volume comparison. Match the number of separations in a sham arm returning its own liquor. Record temperature, pH, conductivity, dissolved gas exposure, agitation, separation delays, liquid density, recovery and held volume. Begin at controlled 25 °C as a design setting. Measure temperature during sonication. Ying's coating solution volume cannot be assumed for the final wash. Neither these volumes nor replacement of water between cuts is an exact replication.

A trained laboratory would need compatibility, handling and residue checks before making solid-electrolyte cells. Keep diagnostic aliquots separate. Confirm moisture, foreign ions and retained salts before any transfer. This study operated no equipment.

## Decision rule for the next lot

* **Composition gate.** Require per-element closure including retained liquor, captured fines and residues. Quantify the uncertainty left for the missing flows. In completed pilot batches, select the earliest cut with at least 95% of cumulative mobile W recovered into solution by that stage relative to the 60 minute net release, a lower timing ratio above one, and a positive late Li excess after validated contaminant and host allowances. The 95% rule refers to the *removable share*, never 95% of all W in the feed. If there is material net W reuptake, reject this stopping rule. Resolve redistribution separately.
* **History gate.** Use the selected time on fresh, held-out lots. Compare first discharge under [Ying's test conditions](../wash.md), then repeat the same reference current before a demanding rate block, immediately after it and again after three slow cycles. Add randomized branches with the same elapsed time at rest, with continued reference cycling and without the demanding block. Keep load, electrode geometry, pressure, counter-electrode inventory and voltage limits matched. Record charge, voltage curves, discharge energy, resistance, O₂/CO₂ and oxygen-sensitive structure at common state of charge. Repeat in lithium-limited cells. Energy alone cannot assign oxygen stabilization.
* **Performance gate.** Use measured dry recovered fraction Y and integrated discharge E per recovered powder mass. Compare **Y × E per initial dry gram** against no wash, the full wash and a conductivity-only rule trained on pilot lots. Measure useful energy at the intended cutoff and current, along with cumulative useful energy, life, moisture, pressure and rate penalties. Include a predefined ceiling on loss of host metals and a W balance for effluent handling. Hold the rule fixed on fresh lots. If the inexpensive rule matches it within the error and economic budget, prefer the simpler process.

The first gate uses future fractions, so it is an **offline pilot selection**, never a same-run automatic stop. In deployment a fixed cut or a separately validated predictor must run without access to the future. Compare each method on independent lots under the same mass, cycle and process-cost accounting. Use replicate preparations and independently built cells. Estimate within-lot and between-lot scatter before powering a confirmatory comparison. The reported error stresses below do not estimate that scatter.

[Energy thresholds](decision.csv) illustrate why yield alone is unpromising. With nominal salt loss plus one-for-one proton replacement of the excess Li, the modeled 15 minute and hour yields in the first scenario are 0.98630 and 0.98576. To beat the hour's central 681.83 Wh/kg powder reading, the shorter route still needs **681.46 Wh/kg**, or **702.54 Wh/kg** with a further 3% proportional yield loss. To beat the unwashed center it needs 604.21 Wh/kg before that penalty. The yield model deliberately omits fines, retained liquor and other chemistry. At the adverse [wide plot limits](../wash_bracket.csv) the hour gives 636.96 Wh/kg input at that assumed yield, below the unwashed upper 645.83. The original images cannot decide the abbreviated process.

### A possible confirmatory design

As one design check, freeze one candidate route and one lot-level success definition before making 12 independent representative validation lots. Split each lot across all controls. Count a win only if the lower measurement-bound difference in Y × E exceeds the predeclared practical margin against *each* comparator at both specified duty points, and all material and cost limits pass. Prespecify how replicate cell results enter each lot result. Count ties, unexplained losses and failed builds as non-wins. This tests the probability of a reproducible joint win under that protocol, without inferring a mean effect.

Under independent lots and a win probability of at most one half, the probability of at least ten wins is at most **79/4096 = 1.93%**. At true joint win probabilities of 0.8 and 0.9 the chances of passing are only 55.8% and 88.9% respectively. [Design sensitivity](trial.csv) shows why the pilot matters. More cells from one preparation do not supply independent lots. Common systematic errors require separate checks and cannot be removed with this calculation. Choosing among candidates using the validation data voids the prospective interpretation.

## Priority and scope

Prior work already covers tungsten with lithium-rich oxides, staged washes, conductivity endpoints, W recapture, Li-bearing washes and isotope tracing. See the [parent claim analysis](../tungsten/prior.md), including US11424448B2 claim 1, US11437609B2 claims 1 and 4, US11532815B2 and US20250105270A1 claim 10. In particular compare the recapture examples using Al(OH)₃ after an initial wash, and the nickel-rich conductivity trigger. Do not transfer a numerical conductivity threshold across chemistries or ambiguous printed units. Our proposed contribution is the **specific falsifiable discrimination and validation test**. No novelty, freedom to operate or patentability finding follows.

## Reproduce

Run in this directory. The checked-in tables and standard library suffice for the numerical analysis.

```sh
python3 -B test_fractions.py
python3 -B protocol.py
F19_FRACTIONS=/path/to/cache python3 -B test_fractions.py
```

The first command checks saved results and independent calculations without overwriting anything. The second regenerates the model tables. The last also replays the primary sources with [optional packages and three local files](evidence.md#local-replay). [Tests](test_fractions.py) include independent enumeration of 8,192 measurement combinations per split, capture errors, time ordering, isotope counterexamples, an independent pulse ceiling check, conductivity aliases, actual full-cell readouts and source hashes. Tables with a `scenario` field are simulated. Numerical precision in the CSVs is for reproducibility only.
