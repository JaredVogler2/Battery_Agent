# How much of a lithium-rich pouch's extra energy can a device use?

F19 extension · Full-cell energy delivery · Reanalysis and engineering proposal

**Build the test around the low-voltage part of discharge.** In published 40 Ah graphite pouches, the cell cycled down to 2 V delivered **23.44 Wh more** than the 3 V control at cycle 400. Above 3 V it delivered **2.94 Wh less** on the raw traces. A device that stops drawing power there could miss the entire advantage. A second normalization moves that −2.46% difference to +0.12%, so the sign of the small difference is uncertain.

We propose measuring one extra voltage-weighted energy sum to decide whether a converter is worthwhile. The calculation uses nine published full-cell discharge profiles and checks cumulative energy against 400 cycles. For a load accepting variable voltage and power, a **conventional boost stage with bypass** captures most of the modeled gain. Only investigate a smaller series stage if its lower active power requirement solves a real constraint.

![Computed differences in discharge energy for the large pouches, and low-voltage energy shares for three formats](delivery.svg)

[Source audit and reproduction](sources.md) · [Cycle comparisons](comparisons.csv) · [Conversion estimates](conversion.csv) · [All-cycle bounds](cumulative.csv) · [Stress tests](sensitivity.csv)

The experimenters established the cells and voltage protocols. Our results are calculations on their data. No converter, modified cell, pack or new chemistry has been demonstrated here.

## What the cells actually delivered

[Song et al.](https://doi.org/10.1038/s41467-026-76366-x) found that discharging deeply helped restore oxidized oxygen in their lithium- and manganese-rich layered oxide. We compared their graphite cells after formation, holding the 4.3 V charge limit fixed. Protocol 4320 used a 2 V discharge limit, and 4330 used 3 V. The table integrates terminal voltage against discharged capacity on each branch. The last column is the difference after counting only energy at loaded voltages ≥3 V.

| Format and cycle | Deep, Wh | Shallow, Wh | Extra Wh overall | Deep Wh below 3 V | Extra Wh at ≥3 V |
|---|---:|---:|---:|---:|---:|
| 40 Ah, 5 | 157.44 | 143.38 | 14.06 | 13.54 | +0.52 |
| 40 Ah, 50 | 156.54 | 136.96 | 19.58 | 20.06 | −0.48 |
| 40 Ah, 150 | 152.79 | 129.57 | 23.22 | 24.63 | −1.41 |
| 40 Ah, 400 | 143.15 | 119.71 | 23.44 | 26.38 | −2.94 |

The below-3 V interval grew from **25 to 49 minutes** at the reported 11.7 A. That time needs a useful destination for power. Dropping the interval from the accounting still assumes the cell was fully discharged by another path. Physically stopping at 3 V could change oxygen reduction and subsequent aging.

The 1–1.5 Ah graphite cells at 45 °C give a sharper test of an electrode screen. At cycle 150 the deeper protocol gained **73.30 Wh/kg** of positive active material overall but **lost 33.69 Wh/kg above 3 V**. In the recovered positive electrodes tested against fresh lithium, it **gained 14.11 Wh/kg above 3 V vs Li**. The same sign reversal appears at cycle 50 (−17.54 and +10.57 Wh/kg). A recovered electrode winning that test can still lose usable energy in the device. The counterelectrode, temperature, reference voltage, electrolyte history and starting state change. The contrast cannot apportion causes among oxygen, lithium inventory and polarization.

This matters for [F19's mixed-salt and phosphate candidates](../). Require a graphite-cell terminal energy test alongside charge balance, gas and harvested-electrode tests. Song used a different formulation. These data provide no direct comparison of F19 additives.

## A small measurement for choosing a discharge path

Consider a buffered load accepting **at least** 3 V per cell through the full charged voltage, with no upper regulation required. Replay the published cell current. Bypass the converter above the service minimum U. Below U, an isolated converter draws power from the battery and adds only the missing voltage U − V in series. The output current falls toward the end of discharge. A fixed-power load needs another test.

Define H as directly served energy at or above U. For the usable part of the lower-voltage interval record tail energy T, the lowest served voltage and one extra sum M. In a battery monitor, accumulate these with synchronized loaded voltage and positive discharged capacity increments. For an interval crossing a limit, split the increment at the crossing.

```text
dE = V dQ                 z = 1 − V/U
T = ∫tail dE              M = ∫tail z dE
Z = 1 − Vmin/U
```

At active stage efficiency η, conservation of power gives
`V Icell = V Iload + (U − V) Iload/η`. The stage input is a fraction
`f(z) = z / [η + (1 − η)z]` of battery power. For measured stage input energy W the output after a separate fractional overhead r is

```text
W = ∫tail f(z) dE
B = (1 − r)[H + T − (1 − η) W]
```

Since f is concave for 0 < η ≤ 1, its chord on [0,Z] lies below the curve and Jensen's inequality bounds the energy-weighted mean from above. Thus for T > 0

```text
M / [η + (1 − η) Z]  ≤  W  ≤  M / [η + (1 − η) M/T].
```

These bounds use only T, M and the permitted voltage range. The lower endpoint is approached by energy concentrated at U and the minimum, the upper by one voltage at z = M/T. If the tail is empty W = 0. The upper W gives a conservative lower B. That lower B also holds if η is a guaranteed pointwise minimum and r caps the remaining losses, because the loss fraction decreases with η. The two-sided interval presumes fixed η and r. A near-zero-load efficiency collapse or large quiescent drain could invalidate the guarantee.

**Replay against the full traces.** With η = 85% and r = 2%, the cycle-400 pouch gives T = 26.383 Wh, M = 1.962 Wh and W = 2.256 Wh. Only 1.58% of the total energy enters the active stage although 18.43% arrives below 3 V. The moment bounds predict **139.951–139.965 Wh** at the load. Full integration gives **139.954 Wh**, about 20.25 Wh above the ideal shallow arm.

Across seven deep Song traces the widest interval was 0.0101% of discharge energy. An independent check used [Zheng et al.](https://doi.org/10.1038/s41467-026-72531-4) first discharges from high-loading 14 Ah Si–C and graphite pouches. Those delivered 46.62 and 47.25 Wh, with **29.93% and 29.78% below 3 V**. The interval remained under 0.019% in both. This measures the information lost by compressing the curves into sums. It excludes instrumentation and hardware error. Zheng's cells require a higher maximum input voltage and have no matched shallow arm here.

## Does the result survive 400 cycles?

Four voltage curves cannot establish cumulative energy. A looser check uses every published discharge energy in the large-format series. If all voltages stay at or above 2 V and all energy is routed, the worst instantaneous conversion fraction occurs at 2 V. For U = 3 V, multiply total measured discharge energy by at least `(1 − r)η/[1 − (1 − η)2/3]`. This is **92.56%** under the primary assumptions. There is no interpolation of missing voltage curves.

| Song protocol | Cycles included | Source sum, kWh/kg positive | Modeled lower output, kWh/kg positive | Lower gain vs ideal 4330 |
|---|---:|---:|---:|---:|
| 4330, 4.30–3.00 V | 1–400 | 225.29 | 225.29 ideal | reference |
| 4320, 4.30–2.00 V | 1–400 | 270.29 | 250.16 | +11.04% |
| 425200, 4.25–2.00 V | 1–400 | 261.03 | 241.60 | +7.24% |
| 425200, 4.25–2.00 V | 1–883 | 563.96 | 521.98 | unavailable |

The sums are energy throughput per kg of positive active material, with no allowance for elapsed time or added system mass. The 4.25 V arm changes both operating limits. Its 883-cycle result has no comparable 883-cycle control. The 400-cycle lower gains shrink to +0.78% and −2.67% at η = 70%, r = 4%. With the primary assumptions and opposing 3% scale errors they fall to +4.57% and +0.99%. A lower bound below a target leaves that target unresolved.

## What to build and when to stop

1. **Benchmark a bypass plus conventional booster first.** At 95% efficiency on the entire tail and the same 2% overhead, its output is `0.98(H + 0.95T)`. It beats ideal 4330 by 7.15–16.11% in the seven Song profiles. Series assistance adds only **0.31–0.67%** of raw energy. If only the series design incurs the extra 2%, it loses to the ordinary booster in all nine profiles. At 95% guaranteed tail efficiency the ordinary design even has a slightly higher worst-case 400-cycle bound. A wide-input load that accepts 2 V per cell directly should be the benchmark wherever possible.
2. **Size for power as well as energy.** For an ideal 16-cell series string at 11.7 A and a 48 V minimum output, the modeled active stage input peaks at **139 W**, versus 562 W for a full boost path. The stage peak occurs at the larger of the minimum voltage and `U/(1 + √η)`. The bypass and series output still carry load current. These are active powers before component margins, transients, isolation and reactive current. The load must tolerate up to about 69 V on bypass. At a 32 V string input the model delivers only **347 W**. Holding 550 W would require **18.57 A**, outside the measured trajectory. See [hardware.csv](hardware.csv).
3. **Reject efficiency and power claims.** At the reported cell current the conservative model gives 7.48–16.91% more energy per discharge than the shallow arm but **4.76–7.63% less average discharge power** across the seven comparisons. Output divided by terminal charging energy falls in every pair. At cycle 400 it is 91.22% vs 95.92%. The benefit requires more input energy and time.
4. **Measure each cell.** A [synthetic mismatch test](series.csv) puts fifteen cycle-5 deep traces in series with one cycle-400 trace, all starting at full charge. At the first cell's 2 V limit the pack still reads 45.07 V. The others are at 2.87 V and retain 2.88 Ah each. About 4.50% of their combined independent energy is unavailable. A pack-only lower limit cannot enforce the cell limits or guarantee identical low-voltage exposure.
5. **Pressure-test the margins.** A 3.1 V guard for voltage drops leaves at least 7.42% modeled gain across the seven pairs against the original ideal shallow comparator. Crediting energy only down to 2.5 V leaves 6.31–14.70%, while an auxiliary sink must still complete the measured discharge. Under primary assumptions the smallest lower gain exceeds 5% with opposing 1% scale errors but falls to 3.27% at 2%. At η = 60%, r = 8%, the early large-cell gain bound goes negative with 1% errors.

**Decisive experiment.** Start with a programmable source replaying the published curves under fixed source current into a variable-power sink. Compare direct bypass, conventional boost and series injection with the same voltage limits and metrology. Independently log stage input, load output, switching and idle losses, minimum voltage and temperature including transition regions. Reject the series option if added losses erase the small advantage and the power rating yields no useful mass or cost saving.

Only then use qualified, independently protected research cells within their validated limits. Randomize matched graphite pouches across 4330 and 4320 within each production lot, crossing both with baseline and candidate chemistry. Include a deep arm delivering the tail to a separate sink, with identical cell current, to isolate conversion from cycling. Predeclare a 5% minimum improvement in cumulative load Wh per total installed mass through 400 cycles, including the converter. Count failures, measure charge demand, gas and heat, and power the replicate study from pilot variance. Require the lower uncertainty limit to clear the target and all safety criteria to hold. Failure to reproduce the deep trajectory or a smaller delivered benefit would stop this design. Nothing here licenses lowering the cutoff of a commercial cell.
