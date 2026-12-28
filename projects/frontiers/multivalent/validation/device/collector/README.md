# F18 · How little metal can collect current without starving part of a magnesium electrode?

[Plan](PLAN.md) · [Design changes](FOLLOWUP.md) · [Derivations](METHODS.md) · [Other designs](BACKING.md) · [Sources and prior work](SOURCES.md)

**Keep the simpler two-edge control in the experiment.** At balanced outlets it beats the proposed one-edge taper. A systematic change in where the metal returns can reverse that ranking. In the model, a **10 µV** difference between opposite outlets, acting adversely in both directions, suffices over 50 cycles. This is a sensitivity under prescribed local charge conservation. The source cells supply discharge demands and a polarization scale. Nobody measured that offset or built the proposed design here.

![Analytic bounds bracketing the mass crossover and sensitivity to published electrode contacts](margin.svg)

## Why change the six stripes?

The [earlier six-stripe design](../comparison/DESIGN.md) had a favorable mean electrical loss estimate at low current under uniform injection. That estimate allows a problem to hide. Mg may strip faster close to a wire than halfway between wires. Even if only a sliver runs out, the current must then move elsewhere and the original voltage model breaks down.

For a 3 × 4 cm film, 457 Ω per square, 13.86 Ω cm² reaction resistance and **perfect** contact, an independent two-dimensional calculation gives only **63.67%** of a uniform Mg preload before the first local depletion. Fifteen straight 100 µm × 12 µm lines reach 90.74%. With ideal 18 nΩ m copper, 94 straight 20 µm × 1 µm lines reach 90.06% with much less metal. The actual sheet resistance of depleted freestanding BP remains unknown. [Series calculation](regular.csv) · [Independent finite elements](check.py)

## A testable comparison, including the cost of metal that cannot be used

Prescribe the 50 measured nano-CuS/Mg@BP discharges in [Zhao et al. Fig. S33b](https://doi.org/10.1038/s41467-024-52949-4) to **every** design. Transfer 5.8 mg CuS/cm² and 50 mA/g, giving 0.29 mA/cm². Each intervening return restores 99% of the preceding draw. The whole electrode’s deposition conductance can change by ±1% relative to stripping on every return, with the same multiplier everywhere. These are hypotheses. Local stock cannot migrate. Each candidate must have enough **uniform initial Mg** to cover every permitted history, including recurrent adverse changes. No fraction of the observed capacity improvement over foil enters the comparison.

* **One edge.** In the model 120 straight, parallel copper lines taper in width from 5 to 40 µm toward one 30 mm bus. Pitch 250 µm, thickness 1.7 µm. A 12 µm × 1 mm exterior Cu bus has one centered ideal outlet. The Mg occupies a freestanding black phosphorus composite, with Cu on the back. A 10⁻⁷ Ω m² through-contact resistance and 24.2 nΩ m Cu resistivity are transfer hypotheses.
* **Straight-line controls.** Allow any number, width and thickness of lines with the same or higher resistivity and total longitudinal conductance independent of position along the electrode. Grant them perfect spreading in the lower bound. Keep the same BP and total bus mass. For opposite edges split the bus into two 0.5 mm strips. A constructive witness uses 76 equally spaced lines 20 µm wide, 1.7 µm thick, one central outlet per bus, and finite contact. For the class comparison the reacting layer extends to each collecting contact.
* **Foil.** An optimistic unsupported 25 µm Mg foil costs 4.35 mg/cm². The 50 µm thickness was used in a separate Mg–S experiment. The 25 µm challenge is hypothetical. An ideal foil just meeting the prescribed inventory at 99% return requires only **1.703 mg/cm²** or 9.79 µm before electrical effects. This defeats any unconditional case for adding support.

| Dry negative, nominal scales | Lower bound, mg/cm² | Sufficient mass, mg/cm² |
|---|---:|---:|
| Specified one-edge taper | 2.76762 | 2.78253 |
| Any one-edge regular design | 2.79847 | — |
| Regular opposite edges, balanced | 2.66355 | 2.68439 |
| Regular opposite edges, robust to adverse 10 µV | 2.79731 | 2.81948 |

The sufficient masses include independent budgets for a thin BP composite (0.556), bus (0.2688), Cu and installed Mg. Additional tab metal, welds, transfer layers and packaging are unmeasured. The bounds use a linear equipotential electrolyte, fixed material properties, symmetric opposite-edge geometry and an exposed collecting boundary. A directional imbalance is defined after expressing **each** current direction as positive. It raises local stripping and lowers local return at the same outlet. Passive matched paths can cancel that effect. The [mass bounds](imbalance.csv) certify a win over the specified taper for the regular witness through 6 µV and over the regular class for the taper from 9 µV among tested offsets. Neither choice wins throughout. A second connection costing more than the available margin could undo the dual-edge result.

**The gain is exceptionally fragile.** At 1 V mean discharge before collector losses and 40 mg/cm² common mass, the one-edge taper has at most 0.212 mV modeled collection loss and only **0.160 mV** of certified extra voltage headroom over the same-edge regular class. Even at 10 µV adversity it retains 0.133 mV over both classes and 25 µm foil. These figures grant the controls zero collection loss. A regular conductor below about 23 nΩ m, a 2.4 mg/cm² BP budget, high contact resistance, conductive residual Mg or an extra milligram distributed over the whole layer can invalidate the certificate. There is no matched measurement of intrinsic performance within this tolerance. [Limits](limits.csv) · [Stress grid](stresses.csv) · [Alternative widths](choices.csv)

Independent measured Cu contact values from eight graphite/SiO electrode conditions in [Yoo et al. Table 2](https://doi.org/10.3390/nano12193354) preserve the one-edge voltage margin in six cases at the nominal sheet resistance. Both single-wall-nanotube-only contacts erase the certificate. These stress tests do not validate any BP contact. The modeled same-edge advantage at the reference loading also needs roughly **96.24%** or higher return in the stressed comparison. The separate 40-cycle freestanding BP assay gave 95.26% mean Coulombic efficiency. Equating these would be unjustified. With that much fractional shortfall applied to forty recharges at the high activation demand, even a massless collector would lose to 25 µm foil once the BP and bus are counted. [Transfer tests](transferred.csv) · [Inventory tests](budgets.csv)

**Charge-label stress.** If the inferred input charges of S33c are correct, both cycle alignments supply enough for the assumed 99% of each preceding draw. An alternative assumes that a constant fraction of *charge input* becomes available Mg, with no external reserve. Depending on alignment, the least Mg even under uniform reaction is **1.369 or 2.368 mg/cm²**. The latter exceeds the transferred 2.2 mg/cm² budget before any current localization. The data cannot select the return model. [Check](recharge.csv) · [Data ambiguity](SOURCES.md)

## What the cycling evidence actually constrains

Zhao's separate symmetric BP-on-Cu voltage record has **1,000** alternating sign runs, consistent with 500 cycles at reported 90% depth. If each strip removes exactly 0.9 mAh/cm² and each electrode starts with 1 mAh/cm², the stripping-first side permits at most **223 parts per million** of persistent spatial mismatch in the averaged strip and deposit distributions. This necessary condition even allows a perfectly chosen initial distribution. It also requires at least **99.9777%** mean local-stock return under the same accounting. The record alone measures neither. Hidden reserve, smaller Mg participation, lateral replenishment, reversal transients or changing reaction paths alter the interpretation. A [two-region counterexample](METHODS.md) shows why the 50-cycle shortcut cannot be extrapolated. With only 0.1% of the area poorly connected, a 1% directional contrast can require **1.74 draws** of uniform starting stock over 500 draws even though the first strip needs only 1.0005. The result suggests testing *where* Mg returns in addition to how much charge comes back. [Proof and exceptions](METHODS.md) · [Sensitivity](sensitivities.csv)

## Decision and falsifier

**Do not claim a superior battery.** Measure depleted-state sheet and contact resistance, actual substrate mass and separate electrode potentials in matched comparisons before advancing the taper. Compare the two-edge witness, one-edge tapered and straight designs, edge-only BP and inventory-matched foil in the same chemistry. Independently resolve spatially returned metallic Mg and loss accumulated through each checkpoint, along with signed current, outlet imbalance, cycle time, input energy and capacity-weighted voltage. If a continuous Mg path dominates conductance or the reaction profile adjusts before depletion, the fixed-profile mechanism may have little bearing on the real cell. An observed balanced two-edge advantage would argue against adding taper complexity. A direction-dependent offset that tracks local inventory asymmetry would motivate a more precise investigation of outlet balance. These are criteria for judging experiments, without hardware instructions or safety conclusions.

## Replay

Python 3.12. The standard-library tests replay the calculated tables and chart, check inputs, exercise randomized passive networks and compare analytic bounds with independent integrations. In this directory run

~~~sh
python3 -B test_collector.py
python3 -B study.py
python3 -B mismatch.py
python3 -B allocation.py
python3 -B figure.py
~~~

Optional finite-element check with NumPy and SciPy, then raw replay using the [pinned downloads](sources.csv) in one or more directories. See [source directions](SOURCES.md) for dependencies and the separate patent replay.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B check.py
python3 -B collect.py /path/to/primary/files /path/to/earlier/device/cache
~~~

Use `--write` only for deliberate regeneration of the corresponding tables. [Input hashes](pins.csv) include repository artifacts and the extracted measurements. All design decisions here are exploratory. No validated lifetime, patentability or priority claim follows.
