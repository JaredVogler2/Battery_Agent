# What would save the Si pouch at cycle 100?

[Decision](README.md) · [Source audit](evidence.md) · [Code](pouch.py) · [Measured profiles](pouch_integrated.csv) · [Capacity series](pouch_cycles.csv)

**Ask for cycle-resolved terminal voltage on the pouch itself.** [Ying et al.](https://doi.org/10.1126/sciadv.aei9538) show full-cell profiles with Si in Fig. 5E–F. SI S29 gives only total capacity and efficiency during cycling. Even if every lost mAh came from the least useful part of the initial curve, retaining 80% of terminal energy after 100 cycles would be difficult. The 80% energy target here is our decision criterion. The authors' 80% capacity result is for different, room-temperature pellet cells.

## Check the initial denominator

At 60 °C and ~1.5 MPa after 500 MPa isostatic pressing, with a 27.5 cm² cathode and a prelithiated Si negative, the plotted terminal voltage spans 1.5–4.4 V. We integrate the upper mAh axis, independent of powder masses. The reported dry films contain 1% PTFE. The 924 mg positive film gives 924 × 0.99 × 0.60 = 548.856 mg treated powder, matching 19.96 mg/cm². The 300 mg negative film gives 189 mg Si and 27 mg Li from the 1:7:3 Li:Si:LPSC blend.

| Plot | mAh | mWh | Mean V | Wh/kg powder + Si | Wh/kg both electrode films |
|---|---:|---:|---:|---:|---:|
| 5E, first 0.1C | 124.88 | 396.84 | 3.178 | 538 | 324 |
| 5F, 0.1C | 123.17 | 384.68 | 3.123 | 521 | 314 |
| 5F, 0.2C | 110.98 | 337.38 | 3.040 | 457 | 276 |
| 5F, 0.333C | 99.85 | 294.21 | 2.947 | 399 | 240 |
| 5F, 0.5C | 86.59 | 246.55 | 2.847 | 334 | 201 |

E1's 389–405 mWh range admits 543 Wh/kg on oxide plus Si, as reported. Including the preloaded Li gives ~519 Wh/kg centrally. Neither film figure includes the two ~100 μm electrolyte films, collectors, pouch, pressure fixture or heating. The dual x axes imply ~554–555 mg active, close to 924 × 0.60 = 554.4 mg before binder. The authors' 125.2 mAh / 225.9 mAh/g gives 554.2 mg. The ~1% discrepancy is compatible with differing conventions and reading error. Neither composition nor loading is resolved more precisely by these plots.

Fig. 5F at 0.5C gives ~70% of the 0.1C plot's charge and **64% of work**. At a nominal 1C = 200 mA/g on the film-based powder estimate this corresponds to mean discharge powers of ~156 and 34 mW respectively. These are rate readings, with sequence, activation and aging potentially mixed in. Ying attributes cycling degradation to the Si side. These two-terminal curves cannot identify that cause.

## Capacity-only cycling leaves a large ambiguity

S29 digitizes to 95.08 → 56.99 mAh and **6.678 Ah** over 100 cycles at 0.333C. With only 1.5–4.4 V imposed, work can be **10.02–29.38 Wh** on that charge trace. The first point is ~4.77 mAh below the rate plot at the same nominal rate. Even ±1.5 mAh on S29 and ±1.18 mAh on 5F do not bridge this gap. Specimen identity, conditioning, capacity scaling and reference shift remain unknown.

Conditionally scale the 5F 0.333C discharge to S29's initial capacity, preserving voltage versus fraction of discharge. Assume each subsequent curve simply loses arbitrary capacity elements at unchanged voltages. Removing highest or lowest voltages first gives **17.92–21.50 Wh** across 100 cycles. Proportional fading gives **19.68 Wh** or 16.08 kWh/kg of electrode films. This is 34.32 kWh/kg of incoming oxide under the separate nominal serial ceiling and complete film use. None is a measured cumulative energy. The [pellet checks](survival.csv) on all 18 subsequent selected discharges fall below the optimistic bound centrally. Nine fall slightly below even the pessimistic deletion-only prediction (up to ~22 mV). Actual polarization or voltage fade can lower work further. These departures are comparable to plot uncertainty and do not validate a pouch model.

## A test that allows any low-voltage capacity to vanish

Let Q be the first discharge and f the surviving fraction. For a decreasing initial profile V(q), define H as work in the first fQ and T as the rest. Rearranging any retained charge to select the highest voltages maximizes the work left. Thus even with downward voltage shifts, no upward gain relative to those initial packets implies retention ≤ H/(H+T). The result needs only the ordered voltage distribution. For 80% retention the required average improvement above this best head is

```text
max(0, 0.8 T − 0.2 H) / (f Q).
```

At f = 0.5994 the optimistic retention is **67.73%**, requiring ≥0.603 V uplift over the best head, or a final mean of 3.933 V. Without uplift, solve H/(H+T) = 0.8 to get f = 0.7357 or **69.95 mAh**. The scaled work first falls below 80% at cycle 20, the optimistic ceiling at 29. Substituting the other [pouch shapes](pouch_shapes.csv), even though rates differ, gives 66.4–68.4% retention ceilings across all five. Knowing only the 0.333C mean and a 1.5 V floor would give the much weaker upper bound 79.6%.

### Joint reading errors

Let X(v) be capacity above voltage v. Write L and U for its lower and upper monotone staircases and q₋,q₊ for bounds on Q from Fig. 5F. Use the highest admissible f from S29 capped at 1. Dividing both head and tail by fQ gives outer limits

```text
h = 1.5 + ∫ min(U(v)/(f q₋), 1) dv
t = 1.5 (1/f − 1) + ∫ max(L(v)/(f q₊) − 1, 0) dv.
```

The head mean decreases as fQ grows. The tail contribution per retained mAh falls as f or Q grows. Hence h/(h+t) bounds retention from above and max(0, 0.8 t − 0.2 h) bounds necessary uplift from below. Taking the largest f is favorable because the **ratio** for any fixed true curve increases with f and the necessary uplift per retained mAh decreases. This coupling avoids combining an optimistic head with an arbitrarily small full-cycle denominator.

At double reading allowances the naive independent head/full ratio is ≤81.1%, inconclusive. The coupled limit is **74.9%**, needing ≥0.233 V. It weakens to 78.2% at triple allowances and 81.4% at fourfold. [Per-cycle stress](pouch_stress.csv) · [Summary](pouch_total.csv)

### Drop the normalization assumption

Instead allow the S29 first cycle to contain **any subset** of the 99.85 mAh in the rate plot. Only Q₁ = 95.08 mAh remains initially and k = 56.99 mAh finally. The sharp upper ratio under nested survival keeps the highest k mAh and includes the **lowest Q₁−k** mAh in the initial denominator. The middle can already be missing. This gives **68.09%**, requiring ≥0.587 V gain on survivors.

With errors, take k high and Q₁ low. Bound H for the first k by integrating min(U,k) plus 1.5k. Bound T for the last s = Q₁−k from below by 1.5s plus the integral of max(0,L−q₊+s). For a possible deviation δ in either mean of the S29 initial subsets from Fig. 5F, use H+δk and T−δs. With **double** allowances and an extra **100 mV** initial mismatch in each adverse direction one still needs ≥0.145 V gain on the survivors. Under fourfold reading stress the bound no longer excludes the target. [Nested results](nested.csv)

**Falsifier.** Record actual 0.333C terminal V(Q) and recoveries for the same dry lot and same pouch from cycle one, measuring pristine, co-fired and split washed/unwashed controls. Compute H on each cell's own initial trace. More work at cycle 100 than H, beyond readout uncertainty, rejects the no-uplift assumption. Activation, temperature gradients, changed cutoff, Si lithiation and contact evolution can all invalidate the transfer. Lower work alone does not assign a mechanism.
