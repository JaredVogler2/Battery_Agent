# How much of a lithium-rich pouch discharge can a converter actually deliver?

F19 · [Cell data](../extension/) · [Measurement prototype](../instrument/) · [Source audit and mathematics](methods.md)

**A 48 V, 10 A path is undersized for the proposed 95% recovery target.** At the reported 11.7 A, even perfect conversion with no energy storage can deliver at most 91.57–91.70% of the energy below 3 V per cell on four Song pouch discharges. The 98.7% typical efficiency of the Analog Devices DC2519A at its specified test point cannot overcome that power limit. This rejects one hardware configuration under a specified duty. It leaves open the benefits of a larger conventional converter, a load with a wider voltage range or partial-power conversion.

We combined public cell measurements with **three board reports from two manufacturers**. The sources give different kinds of evidence. One supplies a hard rating and full-load losses, one has efficiency curves at the needed voltage and current ratios, and one supplies tabulated tests near 48 V with important compatibility limits. These calculations have not been tested on a physical battery and converter together.

![Power-limited recovery and sensitivity of the scaled comparison](limits.svg)

## Where power capacity matters

Use 16 identical cells, a variable-power load accepting at least 48 V through the charged stack voltage and an external bypass at or above 48 V. A single conventional converter processes the whole input below 48 V. Source current follows the published protocol. The conversion path needs to accept nearly **562 W** just below the transition. It gets roughly 374 W near the end. A 480 W output limit constrains the first part, when the cells are still relatively full of energy.

| Song cycle | Below 48 V (Wh) | Most deliverable through 480 W (Wh) | Minimum W for 95% | Minimum W for 98% | Ideal buffer peak for 95% (Wh) |
|---|---:|---:|---:|---:|---:|
| 5 | 216.63 | 198.64 | 502.51 | 527.18 | 9.52 |
| 50 | 320.99 | 293.94 | 503.05 | 527.05 | 14.32 |
| 150 | 394.10 | 361.28 | 501.96 | 525.09 | 16.97 |
| 400 | 422.12 | 387.06 | 501.41 | 524.15 | 17.83 |

The minimum ratings are necessary even with zero loss and optimally timed curtailment. A device delivering 95% **instantaneously** needs 533.5 W near 48 V, or 11.12 A at nominal output, before transient and thermal margins. Select an engineering benchmark with room above these requirements. The earlier [series-stage model](../extension/hardware.csv) processes only about 139 W at peak, but its series path still has to carry the load current.

**An energy buffer alone does not restore the schedule.** At 480 W the entire low-voltage interval is too short for 95% recovery on all four profiles. The buffer column assumes a constant 95% net conversion before ideal scheduling. At cycle 400 it still holds 9.06 Wh at the end, requiring about 68 extra seconds to empty at 480 W. If energy has nowhere else to go, a real current limiter changes the cell trajectory. The ceiling presumes any excess can be discarded while holding the recorded current. It gives no credit for draining the cells more slowly.

[Rating and sensitivity results](rating.csv) include the optimistic 489.6 W case, a 470.4 W case, a 47 V load floor, ±5 mV cell offsets and the alternate 13.497 A implied by the Song C-rate. None meets 95% without storage. Even the optimistic 489.6 W case has a ceiling of 93.22% or less. The highest permissible current for 95% at 480 W would be about 11.16–11.20 A if voltage versus charge stayed fixed. Retest at the new current before relying on that threshold.

## What the measured efficiency curves change

**Scaled conventional benchmark.** Texas Instruments reports curves for its LM5176EVM-HP at 8 and 12 V input with 12 V nominal output. Model four independent 4-cell modules serving four separate variable loads. Each module uses a high-voltage bypass and a dedicated converter only below 12 V. Compare aggregate delivered energy at the same source charge, current and per-cell voltage requirement. No outputs are electrically combined. This tests the loss budget at a realistic scale. It cannot establish service to one 48 V load.

| Song cycle | Conventional tail efficiency | Efficiency matching the series model | Series minus conventional (Wh) | With voltage-sweep shape (Wh) |
|---|---:|---:|---:|---:|
| 5 | 97.736% | 97.132% | −1.282 | −1.628 |
| 50 | 97.746% | 97.622% | −0.390 | −0.897 |
| 150 | 97.739% | 97.792% | +0.204 | −0.417 |
| 400 | 97.740% | 97.896% | +0.646 | −0.025 |

The nominal map predicts a narrow advantage for series assistance at cycles 150 and 400. **A second plot in the same report reverses both signs** when we apply its observed voltage dependence near 10 A output to the rest of the heavy-load map. That transfer is a sensitivity test. The predicted differences are smaller than a one-percentage-point efficiency shift on any of the four discharges. There is no demonstrated energy winner.

The comparison retains a hypothetical 85% series stage, a common 2% reserve and an **aggregate differential** cost against series of 0.50 W throughout, 0.80 W extra when active, 2 mΩ in the current path and 0.05 J per crossing. The scaled case gives the series route the same aggregate cost as in the earlier model. Four controllers, isolation, cooling and bypass leakage could change it. The [reference](reference.csv) also gives direct delivery through the first crossing and with resumption. If equipment can accept the entire cell voltage range directly, benchmark that first.

At the 0.7 A Zheng duty the corresponding 12 V curves indicate only about **89.7%** on the mapped portion. The series model leads by 2.90–3.70 Wh even allowing zero to perfect conversion on the small unmapped part. At a flat 95% conventional efficiency the [previous comparison](../instrument/) instead favored the conventional route. The modeled lead here is worth only about 0.14–0.18 W over 20 hours. Additional idle power could erase it. This is a reason to test a smaller light-load converter. [Full scaled results](scaled.csv)

**Actual 48 V board data.** The TI PMP21943 test table gives only 47.54–47.60 V output across the reported rows, and the design needs a negative input of magnitude 36–60 V. It fails the strict 48 V service screen. An isolated comparison at a relaxed 47 V floor suggests 95.13–95.14% for Song on the covered 36–47 V range. At 0.7 A, interpolating power loss yields about 59%. Assuming losses stay within neighboring current measurements gives 55.35–59.91%. Direct interpolation of efficiency gives about 16% and violates that assumption. No-load input is already 10.15–13.44 W at 36–48 V. Verify actual light-load losses before selecting hardware. [Restricted comparison](inverting.csv)

## Does missing the tail target kill the battery concept?

No. The projected gain over a cell cycled only to 3 V depends on how much extra low-voltage energy is available. In the [four paired discharges](paired.csv), the ideal 480 W ceiling with a 2% reserve still permits 6.84–15.40% more delivered energy than the ideal shallow arm. Those are **upper limits**. At cycle 5, an added mass above 1.75% of the equal-mass baseline would already preclude a 5% specific-energy advantage in that comparison.

For the 400-cycle question, one missing measurement is particularly useful. **Record cumulative Ah on the same basis as cumulative Wh.** Their ratio gives a charge-weighted mean voltage. Given the published aggregate energy ratio and a conditional delivery guarantee of at least the lesser of 90% of instantaneous input or 480 W on the tail, a cumulative mean of 3.261 V would suffice for a 5% advantage with equal installed mass per unit positive material. With 2% extra installed mass, the requirement rises to 3.398 V. Opposing 3% energy-scale errors alone raise it to 3.726 V. The four observed means are 3.448–3.546 V. They cannot establish the cumulative mean. The source's inconsistent implied mass makes an independently verified normalization essential. [Proof and conditions](methods.md) · [Sensitivity](cumulative.csv)

## What to test next

1. Replay the source duty on a programmable supply with an independently metered variable load. Include an appropriately rated conventional path and direct drive wherever supported. Compare with an isolated series stage only after verifying fault isolation, cooling, voltage margin and current paths. No battery operation or controller code is supplied here.
2. Map losses and delivered voltage continuously through 32–48 V at the relevant source currents. Include hysteresis, chatter, bypass leakage, fan and auxiliary supply power, startup, ripple and temperature. Measure source and load Wh synchronously. Count time extension and any energy spilled. Check the charged stack limit near 69 V for Song and up to 76.8 V for Zheng.
3. With the assumed differential expenses, a conventional path matching the cycle-400 series model can lose **10.88 W on average** during conversion. The slower profiles allow about 2.70 W. Replace those assumptions with measured expenses. Resolve differences below 0.65 Wh on roughly 2,235 Wh before treating the nominal cycle-400 ordering as meaningful. Require a positive paired lower uncertainty limit and a mass, cost or power-rating advantage.
4. Only a validated duty and independent matched-cell cycling can address lifetime performance. Record cumulative Wh and Ah, losses, active and installed mass, failures and time on every arm. A different current, imbalance, chemistry or fixed-power load requires new cell data.

This is an independent engineering analysis of published equipment and cells. It establishes no new chemistry, patentability, hardware safety or measured pack improvement. [Reproduce the analysis and review scope](methods.md)
