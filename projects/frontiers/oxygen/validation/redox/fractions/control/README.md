# F19 · Can the first three wash samples tell us when to stop?

[What the experiments show](observations.md) · [Calculation and assumptions](bound.md) · [Prior claims and source replay](claims.md) · [Original question](PLAN.md) · [Earlier fraction design](../README.md)

**Keep fixed-dose washing as the benchmark.** A liquid that stops changing for a few minutes can still release a lot of metal later. On one published lithium trace a prediction using the last two observations says at least **96.94%** of the hour's release is already out at 20 minutes. The actual reading is **79.69%**. A third reading taken *earlier* would have been enough to reject that prediction. We have a way to test this problem, but no evidence yet that it improves a tungsten-treated cell.

The [previous design](../balance.md) compared completed wash fractions. Here the question is whether to choose a cut **without seeing the final fraction**. There is no measured time series of both Li and W in the target Ying process in these sources. We replay real Li histories and separate manufacturing series, then test the proposed instrument with synthetic W distributions at the target composition scale. No new cells, wet work or plant control.

## Decisions the data support

* **Vary water dose independently of time.** In one published nickel-rich cathode series, extending a wash from 5 to 30 minutes reduced residual surface Li by almost the same amount at two water doses. Fifty-cycle retention rose one percentage point at the lower dose and fell two at the higher. The smaller dose beat the larger at both durations. The [conditional capacity difference](observations.md) between those time effects is 5.736 mAh/g. Independent unreported scale changes of only 0.166% per result could erase its sign after printed rounding. Keep dose as a separate experimental factor.
* **Reject a simple dissolved-metal threshold.** A lower Al assay cutoff appears to improve selection in a duration sweep. Fixing the time gives the same result. The cutoff then rejects two better settings with changed firing. Even the Al challenge and the reported Al retention test on the same grade cannot be treated as the same removal experiment. Existing disclosures already claim Al, W, pH, impurity and conductivity criteria. [Nine-document check](claims.md).
* **Measure what stays in the wet powder.** In the most favorable of five deliberately constructed examples, measuring cumulative W at 5, 10 and 15 minutes requires the independent part of the reading error below about **0.092%** for a conditional 95% removal test. Collecting separate liquid fractions in a redesigned repeating process can pass even at **1%**. It fails if the amount of liquid carried forward in the cake is poorly known. A filter press in a related patent achieved about 5% water in an intermediate powder. [Test that lower liquid carryover first](bound.md#try-the-filter-press-before-a-tracer). The precision requirements apply to the whole measurement chain and remain unverified here.

## A narrow prototype to challenge

Use matched sacrificial aliquots of the W-treated powder from [Ying et al.](https://doi.org/10.1126/sciadv.aei9538). Predict whether three identical contacts capture at least 95% of the W that **twelve such contacts** would put into solution, including retained liquid. Also limit current Li minus twice W to 100 µmol/g of dry starting powder, an illustrative budget equivalent to 2.68 mAh/g of monovalent charge. This difference includes all sources of Li and W. It cannot establish loss of lattice Li. Both the required stripping and whether retaining a coating might be better remain open experimental questions.

1. Start with the [paired controls](../README.md) including heat, vehicle, bare oxide, pH, fines, no wash and matched drying. Add equal five-minute contacts with fresh 5 mL/g per stage and matched separations. Reserve a sister set to run to stage twelve even when an early cut qualifies. In parallel use single uninterrupted baths and equal-volume controls. Three and twelve contacts spend 15 and 60 mL/g respectively. The twelve-stage exposure has a different solvent history and cost from a single hour. Compare the cheapest practical single wash and equal-total-water fixed and conductivity cuts directly.
2. Record liquid mass and density, retained liquor, time including separation and dwell, dissolved and total Li, W and host metals, tracer recoveries, pH and conductance. Compare direct weighing against a paired dilution reference on sacrificial splits. Include full-process blanks, pre-filter and post-filter spikes and independent digests. Bound between-aliquot and stage variation. [Reject failed checks](bound.md) before computing a decision. In a real wet hold, a pause can continue the reaction. Prefer a pretested matched pilot followed by a separate timed batch unless latency is independently bounded.
3. Freeze the candidate cut and **run every validation branch to its assigned end**. Blind the stage-four to twelve results until predictions are logged. A qualified stop whose actual mobile W share is below 95% beyond measurement bounds falsifies the implementation or the kinetic assumptions. Log refusals and the cost of a prespecified fixed-process fallback. Compare the rule also to pH, a conductivity endpoint, residual alkali, and fixed water per powder mass or BET area, each trained on the same pilot lots.
4. Release into a cell trial only after direct product checks. Measure yield times integrated discharge energy per starting mass under [the parent protocol](../README.md), including the reference rate following slow cycles, gas, impedance and lifetime. Require superiority after including reagents, effluent, assay delay and failure costs. If simpler controls tie, retire this proposal.

The method contributes a falsifiable measurement requirement and a way to catch a particular premature stop. The underlying moment inequalities, quadrature, analytical assays and washing operations are established tools. There is no novelty or rights finding.

## Reproduce

Run here with Python 3.11+ and the surrounding checkout. The numerical model and checks use the standard library.

```sh
python3 -B test_control.py
python3 -B run.py
F19_CONTROL=/path/to/control-cache python3 -B test_control.py
```

The first command checks saved results. The second regenerates the analysis tables. The third also verifies [the source cache](claims.md). The tests include exact polynomial identities, independent grids and physical witness mixtures, all 32,768 combinations for one liquid-balance challenge, timing and corrupted inputs. [endpoint.py](endpoint.py) implements the proposed rules. Its qualification flag is an external requirement and can only be established through independent controls. The example calls in [run.py](run.py) assume qualification to test the arithmetic.
