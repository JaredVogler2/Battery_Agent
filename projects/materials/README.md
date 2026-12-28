# From added sodium to usable cell energy

**27 December 2026 · M01 and M02 · Exploratory mass and charge balances**  
[Calculation](scripts/inventory.cjs) · [Reproduce](../../tools/README.md#energy-comparisons) · [Research portfolio](../../research/README.md)

**28 December · M11–M12.** [Sodium inventory](../../manuscripts/sodium-inventory/) combines stoichiometry, net charge and voltage crossings to challenge a joint loss interpretation.

**28 December · M09–M10.** [Two hundred measured profiles](../../manuscripts/sodium-profiles/) from Qin et al. allow a second check of sparse energy estimation and mass normalization. The study includes source replay instructions.

**28 December follow-up on mass and throughput.** [M07–M08](../../manuscripts/sodium-throughput/) reconstruct the effect of counting the additive mass and test the impact of 93 missing energy values per arm.

**28 December follow-ups.** [A 200-cycle accounting check](../../manuscripts/sodium-comparison/) uses Wu et al.'s source workbook. [Pouch-cell energy and acetate](../../manuscripts/sodium-comparison/core.md) revisits M02 using the supplementary measurements by Tao Zhang, Ji Kong and colleagues. Zhang and Kong contributed equally.

Two published sodium-ion full-cell results raise different questions. Can additional sodium alone supply an apparent gain in specific capacity? How much of a cell-core energy gain survives packaging and cycling? The calculations below use **indexed primary abstracts**. The full methods, supplementary tables, individual cell masses and absolute capacity traces were unavailable for this analysis. Each paper describes a different system. We keep their values separate.

**28 December follow-up.** [M03–M04](../../manuscripts/sodium-loading/) uses Fang et al.'s supporting information to bound the electrode area ratio and check the initial half-cell charge balance. Kai Fang and Yonglin Tang contributed equally. The original comparison below used the abstract alone.

## M01 · Sodium inventory and hard-carbon mass

[Fang et al., Nano Letters (2023)](https://scispace.com/papers/injecting-excess-na-into-a-p2-type-layered-oxide-cathode-to-2evamz9n?utm_source=chatgpt&utm_medium=tool), [DOI 10.1021/acs.nanolett.3c01890](https://doi.org/10.1021/acs.nanolett.3c01890), report 61 and 125 mAh/g in hard-carbon full cells with an oxide of nominal composition $\mathrm{Na_{0.67}Li_{0.1}Fe_{0.37}Mn_{0.53}O_2}$ before and after adding 0.32 Na per formula unit. The indexed abstract reports a P2 to P′2 conversion. It leaves the mass denominator unspecified. We test an inventory-only interpretation before assigning a mechanism.

Use one mole of original oxide as the basis. Fixed atomic masses in g/mol for Na, Li, Fe, Mn and O are 22.98977, 6.94, 55.845, 54.938044 and 15.999. The oxide weighs $M=97.875$ g and extra sodium weighs 7.357 g. At most one electron per additional Na gives

$$
A=\frac{0.32\times96485.33212}{3.6}=8576.47\ \mathrm{mAh}
$$

per mole of oxide, using the Faraday constant in C/mol. Assume matched host and hard-carbon loadings, unchanged losses, unchanged access to the original inventory and comparable voltage windows. Let $B$ be baseline counted grams per mole and $d$ the additional grams counted in the modified denominator. The absolute gain then has to satisfy

$$
125(B+d)-61B=64B+125d\le A .
$$

| Mass convention | Extra sodium excluded | Extra sodium included |
|---|---:|---:|
| Maximum baseline mass, g/mol | 134.007 | 119.639 |
| Maximum hard carbon if both actives count, g/mol | 36.132 | 21.764 |
| Minimum required hard-carbon throughput, mAh/g | 463.6 | 729.4 |
| Fraction of added charge used if based on oxide alone | 73.04% | 83.76% |

If both actives count, $B=M+h$ where $h$ is hard-carbon mass. The required throughput $125(M+h+d)/h$ decreases with $h$ and reaches its minimum at the largest allowed mass. For the oxide-only convention use $B=M$ directly. [Calculated balances](results/inventory.csv) are separate scenarios. The abstract gives no measured hard-carbon throughput to compare against these thresholds.

### A falsifiable test with a measured throughput ceiling

For an independent ceiling $C>125$ mAh/g of hard carbon under the same conditions, the modified cell needs $Ch\ge125(M+h+d)$. Hence

$$
h_{\min}=\frac{125(M+d)}{C-125},\qquad
Q_{\rm beyond}\ge\max\{0,64(M+h_{\min})+125d-A\}.
$$

For $C\le125$, no finite positive $h$ suffices on this two-active basis. Extra carbon above the minimum increases the required absolute gain at 64 mAh per additional gram. The following **hypothetical** ceilings test sensitivity. Entries are the minimum share of the absolute gain that added sodium by itself cannot supply.

| Ceiling (mAh/g) | Added mass excluded | Added mass included |
|---:|---:|---:|
| 300 | 20.1% | 28.5% |
| 350 | 12.0% | 21.5% |
| 400 | 5.9% | 16.3% |
| 500 | 0% | 9.0% |
| 750 | 0% | 0% |

See [masses and charge shortfalls](results/throughput.csv). Zero means this necessary test does not rule out the explanation. Changes in accessible native sodium, kinetics, irreversible losses, cutoff or normalization can change the result. The reported structural change warrants checking these alternatives. We find no contradiction in the reported data.

**Decision.** Obtain the actual mass convention first. Compare matched, absolute discharge Ah, oxide and carbon loadings, sodium content, first-cycle losses and half-cell throughput within the full-cell potential window. If only cathode mass counts, set aside the two-active thresholds. If both count and a measured ceiling leaves a positive shortfall after uncertainty propagation, reject the inventory-only explanation under the stated controls. Retain all raw mass and charge records.

## M02 · How much core gain survives packaging?

[Zhang et al., ACS Energy Letters (2023)](https://scispace.com/papers/converting-residual-alkali-into-sodium-compensation-additive-15udw97p1b?utm_source=chatgpt&utm_medium=tool), [DOI 10.1021/acsenergylett.3c02075](https://doi.org/10.1021/acsenergylett.3c02075), report a 2.0 Ah pouch cell, **112 to 130 Wh/kg based on cell-core mass**, and 95.1% capacity retention over 120 cycles. Core-to-finished mass fraction $f$ converts a core-specific value to a finished-cell value by multiplication. For control 0 and modified cell 1, initial finished-cell improvement requires

$$
\frac{f_1}{f_0}>\frac{112}{130}=0.861538\ldots
$$

If the 130 Wh/kg value uses the same initial reference as the retention figure and mass stays fixed, comparison at cycle 120 against the **fresh control** instead requires

$$
\frac{f_1}{f_0}\frac{\bar V_{120}}{\bar V_{\rm initial}}>
\frac{112}{130\times0.951}=0.905928\ldots
$$

Here $\bar V$ is discharge energy divided by discharge Ah. With $f_1/f_0=0.90$ and unchanged mean voltage, the illustrative advantage of 4.46% initially becomes a deficit of 0.65% against that fresh baseline. A 5% drop in mean voltage raises the required fraction ratio to 0.95361. See [eight scenarios](results/core_mass.csv).

**Decision.** Request paired core and finished masses, a consistent bill of materials, cycle-resolved discharge Wh and Ah, retention reference and a matched aged control. Capacity retention alone cannot establish delivered energy retention. No finished-cell gain or comparison between two aged populations follows from these abstract values alone.

## Scope

The inputs are rounded literature values treated as fixed arithmetic scenarios. No uncertainty distribution is available here. Neither a new chemistry nor a manufacturing result has been demonstrated. A full-text source check and independent replication are required before selecting a material or making a performance claim.

## M13–14 · Polarization

[Matched branch gaps and inventory bounds](../../manuscripts/sodium-polarization/) test constant and state-dependent corrections. The manuscript gives the source checksum, full replay commands and conditions for interpreting the reversal voltage.
