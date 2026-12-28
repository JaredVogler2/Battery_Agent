# What could account for the 19 mAh/g jump?

F17 · [Alloy study](../) · [Sources, extraction and test commands](sources.md)

**Measure the first charge before inferring a change in silicon utilization.** In [Matsuyama’s patent](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12308382) the negative electrode’s Li–Si alloy fraction goes from 11.8 to 12.5 wt% and initial discharge goes from 196 to 215 mAh per gram of positive material. We checked the two markers against the grant drawing. They agree with the table. The comparison lacks the first-charge amounts, separate electrode potentials, cell-level reference masses and repeatability needed to attribute the increase.

Three independent challenges follow. One uses a **measured sulfide electrolyte** to test whether extra lithium could come from the positive composite. A second checks a silicon cell at nearly the same nominal Li/Si. A third uses **six full cells** with known prelithiation inputs to test what happens when the negative electrode seems to run out of room. None reproduces the patent cell. All quantities below are first-cycle values unless specified.

## An explicit alternative with unchanged losses

Write the balance per gram of positive active material as $D=I+P-L$, where $I$ is the first charge that supplies lithium to the negative side, $P$ is its initial lithium expressed as charge, and $L$ is the total withheld by the end of discharge. This idealization counts one electron per Li and excludes untracked reservoirs. A higher $D$ need not require a smaller $L$.

Under the dry-mixture interpretation, and treating the alloy as Li₁₅Si₄, the initial lithium increments by only **2.52 mAh/g** across the disputed pair. Here is a constructive counterexample for the first three entries.

| Alloy wt% | Initial lithium P | Incoming I | Withheld L | Discharged D |
|---:|---:|---:|---:|---:|
| 0 | 0 | 169.00 | 20 | 149 |
| 11.8 | 42.53 | 173.47 | 20 | 196 |
| 12.5 | 45.05 | 189.95 | 20 | 215 |

We chose 20 mAh/g for illustration. All three inputs fit the formal starting lithium of uncoated Li₀.₇Mn₀.₅Ni₀.₂Co₀.₃O₂, and the positive can accept the indicated return without exceeding one Li per formula unit. The total sent to silicon remains below a 3.75 Li/Si ceiling. They are constructed inputs. There is no claim the electrode voltage curves, coating mass, side reactions or kinetics permit them. The all-feed-retained version needs a 16.17 mAh/g input change. Neither construction explains the later high-alloy rows. [Two mass conventions](varying_input.csv)

The 16.48 mAh/g difference in the named case amounts to approximately **0.252 mAh**, equivalent to 2.40 hours at the patent’s 0.105 mA. The protocol states CC/CV limits of 4.8 and 2.0 V. It does not specify the history of current during the holds. An equivalent current integral does not determine a difference in elapsed times. If an independently closed balance showed $\Delta I\le5$ mAh/g, the named dry case would instead require at least **11.48 mAh/g less withheld** or a further source.

## A sulfide oxidation control puts that alternative under pressure

The positive recipe contains 0.239 g sulfide electrolyte and 0.023 g vapor-grown carbon fiber per 1.5 g positive active material. [Siller et al.](https://doi.org/10.1002/smll.202508796) measured a related carbon–Li₃PS₄ electrode. Oxidation of this electrolyte can supply current on charge. That capacity cannot automatically be added to the return. The released lithium would have to reach the negative electrode and later find available sites on discharge.

The patent’s 0.550 g Li₂S and 0.887 g P₂S₅ are close to the 3:1 molar ratio for forming two formula units of Li₃PS₄ per P₂S₅. Formal allocation of the limiting reagent gives 71.88% Li₃PS₄ equivalent in the 1.999 g dry precursor feed, including LiI and LiBr. This is **0.11453 g equivalent per gram of positive active material**. We have no phase assay. The comparison excludes electrolyte outside the positive composite.

| Electrolyte scenario | mAh/g Li₃PS₄ | Scaled mAh/g positive | Can its entire change cover 16.48? |
|---|---:|---:|---|
| Published first positive sweep | 86 | 9.85 | No |
| Published potentiostatic steps up to 5.0 V vs Li | 149 | 17.07 | Only with at least 96.6% of that response |
| Portion left above 3.4 V in that stepped measurement | 5.96 | 0.68 | No |
| One electron per formal Li₃PS₄ | 148.9 | 17.05 | Only near full activation |

The key comparison is a **difference between two nominally identical positive composites**. If the activated electrolyte follows Siller’s stepped curve and both positives reach 3.4–5.0 V vs Li, 96% of the oxidation has already occurred by 3.4 V. Shifting only the upper endpoint within that interval would have little effect. The full-cell upper cutoff cannot establish those individual potentials. A large difference in which particles are electrochemically accessible, time spent reacting, or a different decomposition pathway could change the conclusion.

Under the dry named interpretation, even a complete switch from zero to the measured 149 mAh/g response falls short by **2.82 mAh/g** at 80% recovery of that extra lithium. Across all eight loading and stock cases, the necessary change ranges from 87% to 104% of the stepped response with perfect recovery. The patent has a halide-bearing formulation, a different processing route, an active oxide and a smaller carbon/electrolyte mass ratio, about 0.096 versus 0.25. These scenario capacities are not bounds on the patent chemistry. A formal one-electron allowance for both halides adds up to 11.36 mAh/g. That is only a stoichiometric sensitivity. No conversion of those salts is established. [Full electrolyte screen](electrolyte.csv)

## A nearby silicon composition tests a smooth response

[Ham et al.](https://doi.org/10.1038/s41467-024-47352-y) used stabilized lithium powder and Si, a sulfide separator and a LiCoO₂ positive. Fig. 4b gives initial efficiencies of 78.3%, 92.1%, 95.7% and 95.5% at nominal Li/Si of 0, 0.25, 1 and 2. The [earlier F17 analysis](../../) used these normalized endpoints. Here we compare the shape of that response with the patent and independently read the voltage and conductivity panels.

For alloy fraction $f$ and lithium mass fraction $w$ in the stock, the blend Li/Si is $x=fw M_{Si}/[(1-fw)M_{Li}]$. The disputed pair **straddles 0.25** only if the stock has the named composition.

| Stock interpretation | Nominal x at 11.8% | At 12.5% | Predicted rise if only the Ham efficiency ratio transfers at fixed first input | Required input ratio using that response |
|---|---:|---:|---:|---:|
| Li₁₅Si₄ | 0.2435 | 0.2589 | 0.86 mAh/g | 1.092 |
| Entire stated feed retained | 0.2753 | 0.2929 | 0.18 mAh/g | 1.096 |

This interpolates linearly between the nearest Ham points and anchors the first discharge to 196. Absolute efficiencies may exceed 100% with an initially lithiated negative and a lithium-deficient positive. No equivalence between the two cathodes or an abrupt transition at 0.25 is assumed.

A broader result uses no transfer of Ham’s numerical efficiencies. Suppose $D(x)=I(x)\eta(x)$ with $\eta$ nonnegative and concave from zero to the higher composition. Concavity gives $\eta(x_1)\ge(x_1/x_2)\eta(x_2)$, hence $I_2/I_1\ge(D_2/D_1)x_1/x_2$. A fixed first charge fails this class. The minimum rise in first charge is **3.1%** centrally and still **1.7%** with favorable independent half-unit rounding of input fractions and reported discharge. Requiring the first two inputs at zero and 11.8% to match tightens the central minimum rise for the last pair to about 8.0%. Alternately, a sufficiently steep change in efficiency can fit. [Calculations](transfer.csv)

**A fixed voltage offset also misses the measured shape.** In Ham Fig. 4a compare the Si and nominal Li₀.₂₅Si discharge voltages at equal discharged charge, allowing the two unknown charge-axis scales to differ by ±5%. At 55% of the Si trace’s normalization the shift is −5 to +84 mV. At 75% it is +137 to +288 mV. Even ±8% leaves separate intervals under the stated pixel allowance. A single constant voltage shift at the stated C/20 condition cannot align the curves in that registration range. State-dependent voltage, transport, different starting states and side reactions remain possible. [Voltage audit](voltage.csv)

One reason to avoid a conductivity extrapolation is internal calibration. Fig. 3a labels 0.05 V while Methods specifies 100 mV. Applying $\sigma=JL/V$ to the plotted current densities in mA/cm² and the labeled conductivities gives apparent lengths of about **50–1005 cm** at 50 mV. Taking the current scale as A/cm² reduces these by 1000. Neither change is justified by the panel alone. The current geometry and measurement normalization need confirmation before attributing a voltage gain to bulk resistivity. [Unit check](conductivity.csv)

## An external six-cell test of the room left on charge

[Abe et al.](https://doi.org/10.3390/batteries8110210) used a hard-carbon/Si composite with 20 wt% Si, liquid electrolyte and NCM523. These are separately prelithiated full cells. Their capacity and cutoff histories differ from Matsuyama’s. The measurements let us test the two accounting assumptions independently.

| Cell | Pre-input, mAh | First charge from Fig. 5, mAh | Remaining capacity in Table 2, mAh | First discharge, mAh/g positive |
|---|---:|---:|---:|---:|
| RL0 | 0 | 1.36 | 2.91 | 69.2 |
| RL38 | 0.79 | 1.31 | 2.11 | 158.0 |
| RL57 | 1.18 | 1.27 | 1.71 | 155.4 |
| RL75 | 1.59 | 1.26 | 1.34 | 157.0 |
| RL95 | 2.05 | 1.24 | 0.96 | 153.8 |
| RL113 | 2.38 | 1.20 | 0.54 | 148.0 |

1. **The nearby patent jump is not reproduced.** Every adjacent increase in returned capacity is smaller than the increase in measured prelithiation input, even with favorable plot and rounding errors. After RL38 the first charge per gram of positive material falls by about 7.9% through RL113. This establishes that the measured first input can move appreciably across prelithiation arms. It moves in the opposite direction from that needed by the constant-loss patent counterexample. These steps are much wider and prelithiation charge includes formation losses. [Pairwise tests](abe_changes.csv)
2. **The empirical remaining-capacity estimate fails as a hard cap.** RL95 and RL113 accept at least 0.25 and 0.63 mAh more charge than their tabulated margins under the stated reading stress. RL113 still delivers approximately 148 mAh/g. Its combined pre-input and first full-cell input reach **903 mAh/g negative**. Directly reading the same material’s first half-cell lithiation gives about 730 mAh/g. Even conservative bounds leave a difference above 150 mAh/g. A second reconstruction using areal loadings gives about 900 mAh/g. [Readings and alternative normalization](abe_first.csv)
3. **A source discrepancy does not remove that result.** Equation 2 subtracts pre-input from nominal anode capacity divided by 0.733. The five nonzero cases instead imply roughly 0.720 and exceed the equation’s predicted margins by 0.049–0.055 mAh. Half-unit display errors do not bridge the difference. The zero control is consistent. The authors’ prose also describes the RL95 ordering opposite to Table 2. We use the more generous printed margin and separately check the half-cell curve. [Recalculation](abe_equation.csv)

The half-cell and full-cell tests use different voltage boundaries. Additional silicon utilization, electrolyte conversion, interphase formation and metallic deposition could all complicate a charge balance. These measurements cannot identify where the excess went. A missing empirical margin alone cannot establish plating, a hard occupancy limit or zero return.

## The experiment that would separate the explanations

Use adjacent compositions from one assayed stock and one positive batch. Record each active mass and coating basis, initial silicon and lithium inventories, absolute charge and discharge, current integrals during both voltage holds, and both electrode potentials against an independent reference. Include the no-alloy control, randomized preparation order, independent batches and a positive composite with matched carbon and electrolyte contact but an inert oxide control for the parasitic current. Verify the electrolyte’s oxidation products at matched positive potentials. A blank alone cannot reproduce an active oxide interface.

If the first-input difference accounts for the excess and the final unreturned inventories match, a change in silicon accessibility is unnecessary. If the increase survives paired absolute-charge, mass and stock controls at matched first input, separately inventory residual lithium, irreversible products and silicon state. If the amount attributed to the positive electrolyte would require nearly complete activation in only one arm, a symmetric sulfur oxidation response rules against that specific source. No battery improvement, new phase or filing priority is established by this analysis.
