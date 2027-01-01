# Battery research frontiers

**[F21 and F22 · 1 January 2027](advances/)** · [Illustrated brief](advances/brief.pdf) · [Conductivity splits in cold lithium electrolytes](cold-electrolyte/) · [Charging a smaller flow-cell counter loop](flow-inventory/) · [Prior art](../../research/patents/solutions/)

## Five open questions about future batteries

28 December 2026 · [Claim register](../../research/claims.csv) · [Publication assessment](../../research/publication-review.md) · [Prior work](../../research/prior-work.md)

**Can a battery tell us when it is damaged, repair itself or recover after switching off? Could different ions or oxygen store more useful energy?** We tested one specific question in each direction using existing measurements and calculations. Two results look especially useful for research methods. None establishes a new working battery, a safe restart rule, legal novelty or a patentable invention.

**[Read the five follow-up investigations](round-two.md)** · F06–F10 test the previous conclusions. The original 50-minute proposal distinguishes just two examples. Under the broader model comparison, the whole first hour can be ambiguous.

**[Five proposed experiments and new validation results](round-three.md)** · [U.S. patent review](../../research/patents/) · F11–F15 extend all five directions. F15 tests how the duration of a capacity measurement changes the F10 conclusion.

**[What changed after testing the five ideas?](round-four.md)** · [All repository studies](../../research/novelty/) · F16–F20 cover blinded and retrospective challenges, new mathematical limits and the material experiment most worth trying.

## What we learned

| Question and evidence | Result in plain language | What remains unknown |
|---|---|---|
| F01 · [Can voltage reveal damage?](diagnosis/) | After charging, voltage normally settles. In **229 of 248** hour-long records we could explain the readings with or without a steady extra fall of 1 mV per hour. | With ±0.1 mV per reading and a 200 mV relaxation budget these explanations overlap. There are no independent damage labels. |
| F02 · [Does a flexible binder help silicon?](healing/) | Even counting the extra binder weight, the coating with 25% binder appears to store **2.08 times** as much charge per gram at cycle 100 as the one with 10%. | The graph must use silicon mass for this conversion. The extra charge could reflect preserved contacts, other ingredients or differences in the cells. Repair requires showing a lost connection actually returned. |
| F03 · [Can calcium or magnesium move more easily?](multivalent/) | In published calculations for a cobalt oxide, **calcium** faces the lower energy barrier when few sites are occupied. **Magnesium** wins when most are occupied. | A single calculated hop does not determine useful current. We need stable phases, comparable calculations and transport measurements over the working range. |
| F04 · [How much charge comes from oxygen?](oxygen/) | A simple conversion of the oxygen signal assigns **32%** of the discharge to a step that delivered only **25%**. Moving the readings within their error bars resolves this. | Signal conversion, changing chemical state and measurement error could each matter. The test cannot establish excess energy or an error in the source. |
| F05 · [What wakes a heat-responsive electrolyte?](adaptive/) | Two very different stories fit the same six readings. One waits before starting. The other starts immediately and takes several steps. At **50 minutes** they predict **0% versus 7.55%** recovery. | Recovery time and the original capacity used for comparison need verification. These are predictions for two example curves. The data cannot identify a real delay or count chemical steps. |

## What would justify building a prototype?

These are proposed experiments. Each needs independent specimens, a predeclared analysis, calibration records, uncertainty estimates and archived negative results. Use qualified battery laboratories and approved safety procedures for any physical work.

1. **Health monitoring.** Pair voltage records with independent charge accounting and blinded imaging at comparable temperature and state of charge. Test on new cell lots. Drop the damage interpretation if the proposed signal cannot distinguish known damage from normal settling or temperature changes.
2. **Repairable electrodes.** Compare otherwise matched electrodes with and without reversible bonding. Measure binder and carbon controls and follow the same individual contacts through loss and recovery. If the capacity gap survives but contacts never reconnect, investigate damage prevention first.
3. **Multivalent storage.** Recompute matched low- and high-filling structures with a common method, check stability and repeat on new hosts before testing diffusion. Stop pursuing the crossover in a host if one required state decomposes or the ordering fails under controlled calculations.
4. **Reversible oxygen storage.** Collect independent charge, gas and transition-metal data alongside the oxygen signal. At fixed whole-discharge oxygen share, prioritize half and full discharge. If all intervals balance within calibrated errors, retain the simpler conversion pending new evidence.
5. **Adaptive electrolytes.** First verify the clock and reference capacities. Use matched specimens and unheated controls to measure early recovery, optical clearing and electrical resistance. A combined uncertainty radius under 3.77 points per prediction separates the two fixed examples at 50 minutes. Reject either example if its prediction interval misses the measurement. Both can fail.

## Where a paper could start

**First choice for a methods paper — F05.** The [proof](adaptive/proof.md) limits what whole families of recovery curves can explain. At one percentage point of tolerance, no mixture of paths with up to four independent exponential waits each fits the six exact coordinates. Three five-stage paths do fit. A delayed alternative fits by less than one image pixel of margin. The mathematical distinction is stronger than the physical inference. Test it on a second, independently timed series.

**First choice for a materials screening benchmark — F03.** On [17 computed hops](multivalent/inputs.csv), adding arbitrary one- and two-factor corrections to the specified machine-learning estimate still forces at least one error of 145.875 meV or more. A blind prediction on an additional matched system is more informative than another fit to this small panel.

F01 gives a diagnostic limit. F02 and F04 offer controls for separating plausible mechanisms. Each merits replication before drawing a device conclusion. The source papers already describe the materials and phenomena. These are candidate contributions in analysis and experimental design. A broader literature and patent review is outstanding.

## Reproduce the analyses

From the repository root with Python 3.11+, NumPy and SciPy, run

~~~sh
python3 -B projects/frontiers/verify.py
~~~

This runs all five suites against stored tables. It also runs within [the full check](../../tools/README.md). F01 uses the repository's C10 and C12 tables. For the four optional source checks use the download instructions and exact filenames in each study. Set YUCA_SOURCE, ION_DATA_DIR, MARIE_PDF and LAN_SOURCE before running the same command. Install Pillow, openpyxl and PyMuPDF for the optional checks. The study pages document source attribution, licenses, adaptations, assumptions and limitations. Original source files remain outside this directory.
