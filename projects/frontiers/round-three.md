# Five battery ideas ready for a decisive test

28 December 2026 · [Previous results](round-two.md) · [Experiments and code](README.md) · [Patent comparisons](../../research/patents/) · [Claim register](../../research/claims.csv) · [Illustrated report and portable studies](../../research/artifacts/4948611d/)

**The best material experiment is a surface treatment for a cobalt-free cathode. The strongest candidate for a methods paper is a correction for how we measure a battery while it is recovering.** We also found a quantitative limit on how much charge a magnesium cathode can retain. These conclusions come from published measurements, calculations and software tests. No cell or fixture was built. The candidate materials, their individual ingredients and many of these methods have precedents.

## 1 · Can we keep the extra capacity without losing lithium?

[Oxygen and zirconium, F14](oxygen/prototype/) · **First material experiment**

A lithium-rich nickel–manganese oxide with internal lithium zirconate layers delivered 168.7 mAh/g at cycle 300 versus 110.1 for its control in Zhang's data. But the charge put in minus the charge delivered over cycles 5–300 adds up to about **771 versus 233 mAh/g**. This is a warning about efficiency. It does not tell us where the charge went. Opposing efficiency errors of just over 0.54 percentage points can reverse the comparison.

Test the existing core with two phosphate surface treatments and both untreated and sham controls. The internal structure may help preserve voltage while the surface might reduce reactions that waste charge. Advance only if a treatment halves the imbalance, preserves at least 95% of the sham-treated control's final energy per treated mass, and keeps the voltage advantage. Verify lithium loss directly in full cells. If the internal structure is destroyed or resistance increases too much, stop.

## 2 · Is the magnesium going where we think?

[Magnesium and calcium, F13](multivalent/prototype/) · **First instrument experiment**

Read literally as a closed store, 15 cycles in a published magnesium study would require **6.58 magnesium atoms per V₂O₅** at the largest accumulated charge. Even reducing all the vanadium to metal only accommodates five. At least 8.83% of reduction charge falls outside that generous budget under those assumptions. A hidden reset equivalent to just **1.28 µA over about 730 active hours** on 2 mg would remove the contradiction. Check the raw sequence, counterelectrode and reactions during cycling before attributing this to the host.

Compare two known vanadium oxide hosts using the same 0.53-ion change per formula unit and record where the metal goes. Use a separate switchable electrolyte reservoir to distinguish supply limits from changes inside the solid. Start with the calcium bronze. Its proposed full occupancy swing gives 245.9 mAh/g, close to the published approximate 247. The arithmetic cannot establish reversible uptake or a practical calcium-metal cell.

## 3 · How do we measure a battery that changes during the test?

[Heat-responsive electrolyte, F15](adaptive/prototype/) · **First methods paper**

At 50 percentage points of capacity per hour, reading 41.67% takes 50 minutes. If recovery continues under load, the result may depend on the test current. In a model where recovered inventory becomes immediately deliverable, the six readings exclude delayed first-order mixtures at rates of 50 and 60 but admit them at 90. An immediate multistep model fits at 50 and 60. At 50, widening the reading tolerance from 1 to 1.3 points admits a delayed example too.

This qualifies the earlier [81-minute result](adaptive/next/). Its proof applies to instantaneous observations. Before scheduling a test, establish the original clocks and reference capacity. Use matched specimens at two currents, with a held-out current and independent temperature, phase and resistance records. Real voltage cutoffs may invalidate the new model too. Do not infer safe restart times.

## 4 · Does a bigger rebound give a better silicon battery?

[Silicon repair, F12](healing/prototype/) · **Prioritize contact measurements**

In an independent half-cell study the formulation that rebounded about 24% finished above twice its comparator's capacity. It still delivered an estimated **135 vs 146 Ah per gram of silicon** summed over cycles 5–100. The ranking can reverse with wider tracing or loading uncertainty. Two reaction windows show a change in shape that simply scaling the number of identical active particles cannot explain under the tested alignment assumptions.

Pair the two-window measurement with direct tracking of electrical connections and controls with repair chemistry disabled. A proposed split between high early and late capacity loses its apparent advantage under small penalties. Do not build a segmented cell on this evidence.

## 5 · Can a battery tell when it has an internal leak?

[Voltage diagnosis, F11](diagnosis/prototype/) · **Repeat the cold test before building a detector**

Across 881 opposite-pulse pairs from nine cells, a simple threshold gave 622 alerts after charging alone and 22 with both readings. All 22 occurred at 10 °C. Of those, 20 contradict the model and two are undecided. No known-fault labels were available. The lower count does not establish better detection.

In three cold sodium cells at two charge levels, the voltage drop accelerated after the largest, last recharge. The other 102 matched comparisons slowed. Randomize pulse order, replicate across lots and record temperature drift and independently imposed loss. The software can flag a broken assumption. It cannot diagnose microscopic damage.

## Independent checks and patent assessment

Each linked folder contains the calculations, data tables, assumptions, sensitivity checks and failure criteria. Run all fifteen studies and the patent integrity checks from the repository root with `python3 -B projects/frontiers/verify.py`. Run `python3 -B tools/verify.py --all` for the wider archive. [Full replay instructions](../../tools/README.md) and source attribution are in the individual studies.

The [U.S. first-claim screen](../../research/patents/) includes a second search that recovered a synthesis claim missed by battery keywords. Close precedents include conductive healing binders, two-peak voltage diagnostics, vanadium oxide nanowires, oxide surface treatments and reversible thermal shutdown. None of the proposed combinations has established novelty, patentability or freedom to operate. These public research disclosures can affect filing options.
