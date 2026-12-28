# Can the pressure frame fit the silicon cell's mass budget?

F17 · 28 December 2026 · Retrospective engineering screen

**At the 50 MPa used in the source Si full cells, even the aluminum tension members alone exceed the available mass at 4 mm per pouch with a separate 10% packaging reserve. Sharing the ends cannot fix that.** At 5 MPa, sharing looks sufficient in a published static model. A motion challenge based on real pouch data reverses that answer under a specified linear spring limit. At 1 MPa a shared pressure system has a less severe mass target, but operation of this electrode pair there remains unproven.

This calculation challenges a projected 300 Wh/kg. The neighboring [formation comparison](../art/) and [positive study](../../positive/) use measured half-cell traces. No integrated cell, module or pressure fixture was built or weighed here.

## Mass and force

Replaying [materials.py](../materials.py) for Al/pre with [charge truncation](../limits.py) gives a Sugiyama Fig. 5 positive at 22.3452 mg active/cm² and C. Wang's preloaded Si. Count 22 double-sided 10 × 5 cm positives, 23 overhanging 10.2 × 5.2 cm negatives, 44 active pairs, 15 and 6 µm Al and Cu collectors respectively, and a 20 µm separator at 3.28 mg/cm². The 3.8154 mAh/cm² discharge budget equals the positive's first charge. Recurrence at this level is hypothetical.

| Per pouch | Value |
|---|---:|
| 2,200 positive cm² × 13.7660 mWh/cm² | 30.2852 Wh |
| 2,200 positive cm² × 38.2738 dry mg/cm² | 84.2024 g |
| Total ceiling at 300 Wh/kg | 100.9507 g |
| **Everything else** | **16.7483 g, or 7.6129 mg/positive cm²** |
| Pressure system if other parts consume 10% of final mass | **6.6532 g** |
| Pressure system if only two ideal packaging foils are counted | **15.6344 g** |

The 10% here reserves space for all **non-pressure** overhead. If the parent's 10% covers everything, it grants only 9.36 g all-inclusive at its original mass estimate. If instead 10% refers to packaged pouch mass before the frame, 7.39 g remains for mechanics at 300 Wh/kg. The two-foil extreme uses 2 × 10.5 mg/cm² across the larger footprint, omitting seals, terminals, cooling, monitoring, insulation and every other burden.

[Congcheng Wang et al.](https://doi.org/10.1002/adma.202508973) use 5 MPa in the Si/Li half-cell comparison and 50 MPa with NMC622 full cells. Pressure times one projected area sets the force. Series stacking in the load direction multiplies stroke and energy, leaving force unchanged. The 1 MPa case is exploratory. A [different micron-Si system with elastic electrolyte](https://doi.org/10.1038/s41467-024-46472-9) motivates testing lower external pressure, with no evidence of equivalent performance in this sulfide stack.

## Static benchmark and two bounds

[Kravchyk, Černe & Kovalenko, 2026](https://doi.org/10.1038/s42004-026-02293-z), SI pp. S2–S4 and Table S1, model two carbon-composite plates, four 7075-T6 rods, fasteners and springs. Their 200 × 300 mm pouch uses a different chemistry. We transplant the model to a = 52, b = 102 mm and h = 5.8 mm per pouch, sweeping h = 4–8 mm. Set A = ab, p in MPa = N/mm², N pouches per pair of ends. With densities in g/mm³, the [static results](static.csv) use

```text
t = a sqrt(0.25 p / 700)
M_ties = 0.00281 p A h / 275
M_frame = 2 × 0.00155 A t / N + (1 + 0.25 + 0.20) M_ties
Wh/kg = 900 × 30.2852 / (84.2024 + M_frame)
```

| MPa | Force, positive to outer kN | Frame g, N=1 | Frame g/pouch, N=20 | Wh/kg, N=20 |
|---:|---:|---:|---:|---:|
| 1 | 5.00–5.304 | 16.61 | 1.26 | 318.9 |
| 5 | 25.0–26.52 | 38.41 | 4.09 | 308.7 |
| 50 | 250–265.2 | 137.04 | 28.50 | 241.8 |

The nominal benchmark uses the outer footprint. One pouch misses even at 1 MPa with only the two ideal foils. The spring allowance is empirical. The source explicitly omits dynamic expansion and plate deflection.

**1. Axial load path.** Any tension return across the clear stack height with allowable axial stress per density at most 275 MPa / (2,810 kg/m³) needs at least the tie mass above. Force balance on every transverse cut requires that much area, then integrate over height. At 50 MPa even on just 50 cm² the 6.6532 g budget allows at most **2.6045 mm** per pouch. Separators and collectors already occupy 1.348 mm. Fitting the positive oxide alone into the rest requires at least **7.83 g/cm³** at the specified loading, before adding the Si, transferred lithium, any positive additives or porosity. For context the benchmark uses 4.77 g/cm³ for NMC111. The threshold is conditional on retained layer dimensions and the stated axial specific strength. A stronger return path or lower packaging burden changes it.

**2. End force spreading.** A separate lower bound applies if all returns lie on or outside the loaded rectangle and the ends transfer uniform normal traction. Let d be the distance to the nearest rectangle edge inside, zero outside. Use a virtual axial displacement d independent of depth through each end. Its in-plane gradient has norm at most 1. Virtual work gives

```text
p ∫ d dA = ∫ (σxz, σyz) · ∇d dV ≤ S m_end
mean(d) = ∫₀^(a/2) (a−2x)(b−2x) dx / A = a/4 − a²/(12b)
```

Here S bounds the magnitude of axial shear stress per density. The same lower bound holds for local pressure everywhere ≥ p. Assume no interior reactions, body forces or other axial tractions doing virtual work. Using an illustrative cap of 44.8 MPa at 1,590 kg/m³ gives **20.31 g per pair** at 5 MPa, divided by N. Add the axial bound only across the disjoint clear height. Reactions through internal gaps could shorten this distance, at a cost in area and structural mass. There is no free support at each layer.

## Motion challenge with measured inputs

[Heng Wang et al., 2026](https://doi.org/10.1038/s41560-026-02087-6), Fig. 1 and Supplementary Figs. 2–6, measured 4 × 20 × 35 mm nominal 210 mAh **graphite/NMC811 liquid** pouches using regulated pneumatic bellows. [Re-extraction](motion.csv) of the third C/10 cycle uses all finite source rows in Fig1c, column `Expansion_Dil` in µm. The 822 HP rows agree exactly with Fig1b. HP expands 36.706 µm through charge, contracts 39.116 µm through discharge and ends 2.410 µm thinner. Maximum minus minimum over all recorded samples is 50.650, 44.182 and 39.307 µm at 0.30, 1.25 and 3.75 MPa. These are three traces, each with many samples. The repeated HP figure is one record.

The authors report about 20%, 6% and below 0.8% pressure variation for their bolted, spring and pneumatic fixtures. We adopt **our own** ratio r = (maximum − minimum)/minimum at those numerical scales. We impose a hypothetical installed stroke x per pouch of 39.307 µm either unchanged or scaled by 5.8/4 to **56.995 µm**, alongside 5 µm and 2% scenarios. These choices test sensitivity. They do not predict silicon swelling. Changing the load compliance can itself change x. [Lee et al., 2026](https://doi.org/10.1002/advs.78812), Fig. 2, independently measured rises of 3.53 and 1.59 MPa at about 10 and 40 MPa in SiO solid cells. One cannot convert those pressure rises to displacement without system compliance.

### What sharing cannot remove

Suppose a conservative linear elastic system with a single load coordinate, fixed load shape, positive stiffness k and zero spring force at zero elastic strain. Let F be minimum force and Nx the motion **seen by the frame**. The tabulated case assumes synchronized motion across pouches. For different strokes x is the total frame travel divided by N. If the actual fractional increase is s ≤ r ≤ 1 then k = Fs/(Nx). The peak stored energy per pouch is

```text
U = [F(1+s)]² / (2kN) = F x (1+s)²/(2s) ≥ F x (1+r)²/(2r).
```

Use x in metres for joules. The factor decreases to s = 1. This is peak recoverable energy, distinct from net work per cycle. It scales with N in total. If each part stores at most uᵢ J/kg, Σ mᵢuᵢ ≥ U per pouch, with masses in kg. Apply this alongside strength requirements without adding masses twice. Active regulation, nonlinear force compensation, gas storage, slipping and irreversible change require their own models.

[Stroke results](stroke.csv) include a uniaxial elastic benchmark u = σ²/(2Eρ). At 275 MPa and assumed 72 GPa, Al stores at most 187 J/kg by that model. [Corrado et al., Table 2](https://doi.org/10.3390/polym16121659) tabulate IM7/8552 unidirectional inputs E₁ = 171.42 GPa, G₁₃ = 5.29 GPa, density 1,590 kg/m³, longitudinal strengths +2806/−1200.1 MPa and longitudinal shear strength 89.6 MPa. Using half-strength scales of 600 and 1,400 MPa gives **660 and 3,596 J/kg** for ideal uniaxial loading. The latter requires tension. These are modeling assumptions. Uniform full utilization of every gram, including joints, is especially optimistic.

| Minimum MPa | r | Scaled-stroke U, J/pouch | Required J/kg over 6.6532 g | Max motion if all at 660.4 J/kg |
|---:|---:|---:|---:|---:|
| 1 | 0.20 | 1.09 | 164 | 230 µm |
| 5 | 0.20 | 5.44 | 818 | 46.0 µm |
| 5 | 0.06 | 14.15 | 2,127 | 17.7 µm |
| 50 | 0.20 | 54.41 | 8,179 | 4.60 µm |

For a 5 MPa minimum and 6 MPa maximum the scaled challenge fails at 660 J/kg regardless of sharing. The **unscaled** stroke needs just 564 J/kg, so that rejection depends on stroke. Under the published rod length and spring mass fraction, if only rods and springs flex and rods are sized at the peak, crediting rods their full ideal energy still requires **10.79 kJ/kg of spring** for the scaled stroke at r = 0.20. Pressure cancels from this last comparison because both tie mass and U scale linearly with force. A weight allowance alone cannot establish sustained pressure.

## A real four-pouch mock-up

[H. Wang et al., Supplementary Fig. 35](https://pmc-oa-opendata.s3.amazonaws.com/PMC13391380.1/41560_2026_2087_MOESM1_ESM.pdf) shows two bellows, four 125 × 60 × 6 mm 5 Ah graphite/LFP pouches, pressure paper and cycling past cycle 400. Their small-cell rig separately showed pressure stability over 160 hours (Fig. S6). Fig. S35 provides no assembly mass or calibrated spatial pressure limits. Its marked **220 × 115 × 100 mm** frame envelope alone would give just **47.9 Wh/L** with four of our modeled pouches, before external utilities.

A [photo scale check](fixture.csv) asks what happens if we carry over one comparable top plate. At the indicated height scale the apparent front-edge depths are about 5.5 and 6.1 mm. Perspective, reflections, hidden geometry, tilt and arrow placement preclude accurate thickness or mass measurement. For a nominal full-plan 5 mm plate, the **entire** four-pouch pressure allowance requires apparent density below **0.210 g/cm³** including voids, or 0.494 g/cm³ with only ideal package film. At 1.55 g/cm³ a solid plate even **half** this thick would weigh 98.0 g against those 26.6 or 62.5 g budgets. This rules out a simple full-plan solid replacement of that scale. Actual laboratory hardware need not prioritize mass.

[Source scan](fixture.py) uses PDF page 42, printed p. 41, Poppler 26.05 rendered at long side 4,900 px. Crop origin (500,860), image size 1,320 × 725. The 100 mm arrow runs approximately from y = 100 to 682. For each column x in 165–285 and 550–699 of the upper plate face, use the steepest grayscale drop around the top and rise around the front-to-underside edge. The median separations are 32 and 35.5 px. These two windows are checks on the same photograph.

## Alternative pressure control and decision

We separately test a conventional gas compliance model, motivated by the regulated bellows measurements. The published apparatus had external pressure control. Our comparison assumes an ideal equal-area piston and sealed gas instead. It investigates which residual hardware masses are worth verifying. It gives no pressure-vessel specification.

For an ideal adiabatic nitrogen volume at 298.15 K initially, absolute pressures P₀ = p + 0.101325 and P₁ = p(1+r) + 0.101325 MPa, the equivalent initial length per pouch is x/[1−(P₀/P₁)^(1/1.4)]. This follows from PV^1.4 constant for a volume change Ax. Gas mass follows from PV = nRT. This ideal pressure is spatially uniform on the fluid side. Seals, diaphragm tension, tilt, thermal drift and stress transfer through the stack can change actual contact.

For a stiffness sensitivity, use two line-supported ends spanning the short direction, modeled as independent simply supported strips loaded at q = p(1+r). For unit width, maximum moment qa²/8 and support shear qa/2 give peak bending stress 3qa²/(4t²) and shear 3qa/(4t). Integrating bending and shear deformation gives midpoint bow

```text
w = 5 q a⁴/(32 E₁ t³) + q a²/(8 × (5/6) G₁₃ t).
```

Solve for minimum t meeting 600 and 44.8 MPa and an illustrative 50 µm bow cap per end. This changes the support condition from the static benchmark. The model requires continuous side reactions. Four corner bolts alone do not meet this assumption. Bow alone does not certify pressure uniformity. At 1.2 and 6 MPa the span/thickness ratios are 8.5 and 3.8. Three-dimensional checks are particularly important for the latter. We omit this approximation at 50 MPa where the computed thickness exceeds span.

[Subtotals](frame.csv) include both ends, gas, aluminum ties sized at peak over the stack plus gas length and both ends, and 20% tie mass for fasteners. For r = 0.20, the scaled stroke gives

| Minimum MPa | Shared pouches | Subtotal g/pouch | Remaining g/pouch under 10% reserve |
|---:|---:|---:|---:|
| 1 | 20 | 5.73 | 0.92 |
| 1 | 40 | 3.13 | **3.52** |
| 5 | 20 | 14.55 | −7.90 |
| 5 | 40 | 8.57 | −1.92 |
| 5 | 80 | 5.58 | **1.07** |

**The 1 MPa shared case is the better measurement target.** Even there, the missing pressure boundary, load spreaders, side support, attachments and any regulation must fit the 3.52 g/pouch remainder at N = 40. The 5 MPa subtotal at N = 20 flips from failure to 1.08 g remaining if one allows only ideal package film. These are conditional budgets. A complete lightweight assembly has not been shown. The first discriminants are actual matched-cell energy and height change at pressure, the spatial minimum and maximum pressure through cycling, and a weighed complete assembly including containment. Fatigue, creep, aging, thermal exposure, safety and failure isolation are unresolved. A lower average pressure is of little use if the source electrode performance needs 50 MPa.

## Reproduction

Run `python3 -B test_pressure.py` here to replay the neighboring electrochemical model, verify the aggregate tables, and check force, integrated virtual work, spring energy, gas law and strip deformation independently. `python3 -B pressure.py --write` regenerates the mechanical tables. The [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13391380.1/41560_2026_2087_MOESM2_ESM.xlsx) is optional. Set `PRESSURE_XLSX` to its local path for the raw test, or run `python3 -B pressure.py --source FILE --write` with openpyxl installed. To replay the photograph, also set `PRESSURE_SI` to the linked supplementary PDF, with Poppler and Pillow installed. The scripts check SHA-256 before extraction.

Methods, parameters and calculated motion summaries adapted from the linked Kravchyk, Heng Wang and Corrado studies under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The pressure model, changes of geometry, threshold calculations, fixture comparisons and interpretation here are ours. Original data remain with the sources.
