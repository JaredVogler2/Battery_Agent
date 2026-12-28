# Which silicon cell still wins after the first discharge?

F17 · 28 December 2026 · [Plan](plan.md) · [Cycling evidence](cycling.md) · [Pairing equations](methods.md) · [Blend proof](proof.md) · [Sources and replay](sources.md)

**Keep the aluminum-substituted oxide as a reference-electrode experiment. Do not advance it to a pouch on these numbers.** On separate electrode traces it gives the most energy when discharge cannot spend more than first electrical input. Even an ideal mixture of the three oxides cannot do better under the same model. The proposed solid positive would have to work well at a loading and active fraction that the closest measured alternatives miss.

There is a separate result from **working cells**. In 50 published discharges, adding partially fluorinated graphene to a silicon–sulfide negative gave a cumulative charge lead big enough to survive a stringent comparison on energy per mass. That evidence supports a matched replication. It does not establish a high-energy product.

## What the operating cells teach us

![Three measured charge series and lower bounds on cumulative energy per mass relative to two controls](cycling.svg)

[Kitaba et al.](https://doi.org/10.1021/acsami.5c11621) used the same NMC811 positive and equal nominal Si mass. The three full cells supplied about **79.77, 41.55 and 48.60 mAh/cm²** over 50 discharges with fluorinated graphene and sulfide (FG), sulfide alone in the Si composite, and plain Si respectively. The authors report improved utilization and retention. Our question is how much of a lead remains without access to all the voltages.

* Allow ±4 pixels per capacity reading. Give FG just 2.4 V for every electron and its competitors 4.2 V. Count both composite layers. At the reported masses, FG still wins over the Si–sulfide control by at least **2.52%** cumulatively. The guarantee begins at cycle 47. Independent ±1.24% mass variation nearly erases it. Plain Si is lighter and the bound does not settle that comparison.
* All three miss **300 Wh/kg averaged over 50 discharges**, even granting 4.2 V throughout, five pixels of upward error and 5% lighter masses while counting just the positive active and Si. The largest resulting upper limit is **288.88 Wh/kg** rounded up. Practical energy will be lower. The plotted cells do not define a population distribution.
* Combining the separate electrode profiles comes within **2.1%** of one measured FG full-cell energy, yet overestimates another cell's energy by **28.2%** under a common loading assumption. The projected ranking from separate traces can be wrong. [Two readings of each of 150 points and a transfer test](cycling.md)

## An electrode pair worth challenging

![The parent oxide leads at first, the Al version leads with a charge budget. Inactive mass can destroy both projections.](pairing.svg)

Use [Sugiyama's three oxide profiles](../positive/) and [Wang's pretreated silicon](art/). Set the positive mass so its measured first charge supplies the 3.815 mAh/cm² electrical input observed after the negative's nominal 4 mAh/cm² external dose. For each positive, integrate from the top of discharge until the earlier of the voltage limit and exhaustion of either electrode. In a second calculation also cap the return at the first electrical input. This removes a credit for one-time extra charge. Future charge, voltage and durability are unknown.

| Positive | Oxide mg/cm² | First Wh/kg to 2 V | Capped Wh/kg to 2 V | Capped Wh/kg to 3 V |
|---|---:|---:|---:|---:|
| Undoped O2 | 25.12 | **358.9** | 291.4 | 277.4 |
| Mo replaces 0.1 Mn | 27.44 | 328.7 | 286.8 | 264.9 |
| Al replaces 0.1 Mn | 22.35 | 354.9 | **323.7** | **308.9** |

These are **hypothetical pairings**. The Al material is nominal Li₀.₇Mn₀.₄Ni₀.₂Co₀.₃Al₀.₁O₂ with mixed O2/O3 stacking. The positives were tested against Li in liquid electrolyte, the negative in a solid half-cell. The model assumes 85.13% active oxide in the positive, a 20 µm separator, shared foils, 6.08% extra negative and separator area, and 10% of final mass for hardware. The parent voltage is shifted to its tabulated mean. Leaving it unshifted raises its capped 2 V estimate to 296.4 Wh/kg. [Full table](matched.csv)

### Three ways to reject this design

1. **Inactive material.** For 300 Wh/kg the Al pair requires at least **76.34% oxide** at 2 V and **81.61%** at 3 V. A published high-voltage sulfide positive recipe would put only about 50% core oxide in the coating. If limited to 50%, every blend of the three measured profiles misses 300 under the input cap, even without separator, hardware or foils. [Proof with an independent optimization check](proof.md)
2. **Energy loss.** At 3 V and 85.13% oxide the Al pair can lose only 2.87% of its projected energy. A uniform additional 0.10 V loss reduces the estimate to **290.3 Wh/kg**. The closest [working lithium-rich silicon pouch](loading/) gives about 226 Wh/kg on the two films alone at a 3 V stop. Its widely different materials and voltage range matter.
3. **Pressure.** The [fixture test](pressure/) shows why a large pressure need can erase the gain. The pretreated Si half-cell operated at 5 MPa. The originating group's full cells used 50 MPa. Test electrochemistry and thickness change at the same lower pressure before assuming a lightweight frame.

[An alternate allocation of the first dose](methods.md#what-if-formation-uses-two-sources) shows how a first-discharge design at 332 Wh/kg can miss 300 after only a few repetitions at one fixed loading. [Activation evidence and 52 selected claims](art/) challenge any presumption that splitting the dose preserves behavior. The question and the [earlier alloy screen](../) are related, but neither experiment uses the other's electrode preparation.

### Decision for a physical study

Start with the **positive electrode**. Require measured solid-electrolyte compatibility, actual area loading, active fraction, upper potential, first charge and integrated return at a stated pressure and common current. Separate losses at both electrodes with a reference. Include electrode blanks and controls from unmodified oxide, unpretreated Si and the working FG formulation. Check recovered lithium chemically. At the modeled mass of 42.526 mg/cm², **12.758 mWh/cm²** is the minimum terminal energy to reach 300 Wh/kg. Recompute after weighing all components, including restraint. Require later-cycle repeats before any durability claim. See the [specific falsification program](loading/) and [matched activation comparison](art/).

The compositions and preliminary treatment have concrete precedents. The bounds are candidates for methodological publication after external review and wider validation. These calculations establish neither patentability nor safe operation.
