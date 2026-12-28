# Five investigations after independent tests and patent comparisons

28 December 2026 · [Full repository review](../../research/novelty/) · [Earlier experiments](round-three.md) · [Claims](../../research/claims.csv) · [Patent comparisons](../../research/patents/international/) · [Verification](verify.py)

**What changed in the three earlier priorities?** The five-specimen recovery schedule has a stronger timing proof and a new warning about small differences between cells. The tungsten cathode has a test that rules out one simple explanation and a specific surface measurement that could discriminate the alternatives. The hidden-load method improves estimates at known events, but its transfer and false-alarm results argue against deploying it. The [wider repository](../../research/novelty/) also contains a strong particle-resistance study and a separate mathematical paper on diffusion experiments.

The results combine mathematical guarantees, model predictions and reanalyses of other groups' measurements. The project has not built a new cell, diagnosed an internal short in the laboratory, tested a safety system or established patentability.

## F20 · Can fewer specimens give the same recovery information?

**Most developed test method.** Assume recovery continues unchanged while drawing current. Measure each specimen only at its second cutoff. The [controller](adaptive/validation/cohort/) uses reported charge, an independent cutoff clock and the information that a probe has yet to return. The objective is to bracket accessible inventory 330 minutes after first cutoff within a **100 mAh total interval**, for every allowed history.

| Assumption changed | Minimum with one common origin | Result with staggered starts |
|---|---:|---|
| Baseline, ±32 mAh mismatch, whole seconds | 50 | Five suffice and four are impossible |
| Baseline with continuous commands | 49 | Five still suffice |
| ±32.20 mAh mismatch, whole seconds | 54 | Five in four groups fail in the stated interval class |
| ±33.15 mAh mismatch, whole seconds | 94 | Five fail even with immediate feedback |

[Sample-count proofs](adaptive/validation/cohort/pair.md) · [Clock phase](adaptive/validation/cohort/pathcheck/) · [Independent mismatch analysis](../../research/novelty/scheduling.md)

The [five-specimen schedule](adaptive/validation/cohort/span/clock/) uses two specimens starting recovery together, followed by three more with origin gaps of 5,241, 5,371 and 5,295 seconds. Its **15,907 s** span is optimal across the 16 ordered groupings within its stated family of monotone interval strategies. A [new lower bound](adaptive/validation/cohort/span/clock/general/) requires at least 220.243053 minutes even with continuous commands and exact end timestamps. The general optimum is open. A decision can take another **332 min 55.2 s** after the final origin. Calibration and external reference cells are extra.

A [separate forecast experiment](adaptive/validation/cohort/pilot/forecast/) illustrates how a valid mathematical result can fail to help a battery lab. Three adaptive voltage samples gave a worst error of 51.34 s among 20 known discharge curves. No three fixed times on the stated grid met the one-minute goal with the required warning. The rule found no match in ten later pouch and 23 later coin discharges. A [pair of similar rest traces](adaptive/validation/cohort/pilot/reference/) differed by 73.13 mAh in remaining service.

**Do next.** Run the [pilot](adaptive/validation/cohort/pilot/) using separately timed cutoffs and current logged throughout. First check mismatch, drift, instrument latency, effect of readout and whether a continuously monitored test is simpler. The count reduction could vanish for real cells. [Timing precedents and earlier patents](../../research/patents/international/recovery.md)

## F19 · Which part of the tungsten treatment is useful?

**Best materials experiment.** Both [Ying et al.](https://doi.org/10.1126/sciadv.aei9538) and [Kong et al.](https://doi.org/10.1021/jacs.4c08115) reported better cycling from tungsten treatments. We compared several ways a treatment could appear to help.

* **Mass removed.** [Inactive salt alone](oxygen/validation/redox/wash.md) would have to account for at least **7.08%** lost powder mass at the favorable digitization endpoints. The lost W supplies at most **2.10%** as lithium tungstate under the fixed-Mn calculation. This comparison measures the initial wash effect. The published work already discusses the opposite wash effects with and without treatment.
* **Recovery of finished powder.** [Estimated cumulative work](oxygen/validation/redox/yield/) over cycles 40–200 is 87.53 versus 81.10 kWh per kg of finished active powder for the two processes. The estimate reconstructs missing voltage histories. The ranges overlap. If the first process recovers only **92.65%** as much dry powder per normalized input as the second, the central estimates tie. These totals span 161 cycles and exclude inactive components.
* **Defect identification.** A [closed composition example](oxygen/validation/redox/tungsten/evidence/) permits both zero and two missing Li per W in the host at the same elemental totals and mean Mn valence. The predicted surface-spinel Mn valences differ by 0.370. A symmetric error below 0.185 would separate these two exact values if model and phase fractions were known. The reported 19.03° shoulder needs reindexing under conventional cubic spinel symmetry.
* **Structural hypothesis.** Two related [machine-learned models](oxygen/validation/redox/tungsten/extension.md) initially rank all 36 pairs of nearby Li vacancies below 460 other pairs at fixed coordinates. Moving the ions changes the winning order in selected tests. This is a concentrated model in ordered Li₂MnO₃ with a prescribed W substitution. It does not identify the composition of the experimental powder.
* **Power delivery.** A [240-cell model](oxygen/validation/reconfigure/) gains 12.89 Wh out of roughly 37 kWh against 98% conversion and loses 18.95 Wh against 99%. Resolve actual conversion losses before developing the switching hardware.

**Do next.** [Randomize matched parent batches](oxygen/validation/redox/fractions/) across heat-only controls, unwashed and washed W-treated powder, W-free controls and mock handling. Account for retained solids, liquids and fines. Measure host W, surface Li and Mn valence. Use independent preparations and matched loadings. Score complete voltage histories and work per incoming mass. A one-point wash benefit or a preferred computed vacancy pair is insufficient. [W-specific patent comparisons](oxygen/validation/redox/tungsten/prior.md) · [Measurement controls](oxygen/validation/redox/fractions/control/)

## F16 · Can ordinary electrical traces reveal a new leakage path?

[Two landmarks](diagnosis/validation/contrast/) improved the estimated change in nominal bypass conductance from 3.70 to 1.78 mS mean absolute error on 171 large changes across 19 Cui cells. The largest miss remained 20.32 mS. The labels were external resistors, and the two methods missed the same assigned load. Separate [discharge-only tests](diagnosis/validation/challenge/) show how an allowance for ageing can hide the whole signal.

* [Pack transfer](diagnosis/validation/contrast/generalization/) tested a different quantity, redistribution among branches of one pack. On two driving comparisons the timing errors were 58.12 and 34.70 mS. Assuming unchanged branch share gave 3.05 and 4.49 mS.
* [Independent LFP resistor records](diagnosis/validation/replication/) let us calibrate a different short-window estimator using 59 ordinary current changes. At four dynamic switches the mean absolute error fell from 32.73 to 7.56 mS against the two-reading comparison. A separate search across records returned all four and **26 extra peaks**. One fixed gain on the corrected signal has at least 23.2% worst relative error on the two nominal 3 Ω closures across rest and drive.
* [Charge history](diagnosis/validation/loop/) and [meter settling](diagnosis/validation/reference/) can change the apparent load. Measuring the actual bypass independently is essential.

**Do next.** Use blinded switched external references, sham events and independent branch-current meters across cell lots, temperature and state of charge. Freeze thresholds in advance. Report misses, false alarms per operating hour and coverage during current changes. Reserve internal damage or safety claims for independently labeled damage studies. [Earlier claims](../../research/patents/international/diagnosis.md)

## F17 · How much can extra lithium explain in a silicon electrode?

[Reanalysis of an existing patent series](healing/validation/alloy/) found **19 mAh/g** more first discharge against at most **4.71 mAh/g** from the additional alloy lithium under matched loading and printed feed weights. Different first charge or loading can also explain the gap. [A binder comparison](healing/validation/alloy/retention/) shows 72.64 mAh/g more cumulative unreturned input in one solid cell over cycles 10–100. Neither demonstrates reconnection after damage.

A [5 MPa pouch check](healing/validation/alloy/pairing/stack/) bounds practical energy. Above 3 V on cycle 30 a 300 Wh/kg target permits 32.55 mg/cm² total. Its two electrodes alone weigh 33.4 mg/cm² under the paper's basis. This rules out that particular window and mass calculation. Other windows, designs and chemistries need separate tests.

**Do next.** Determine the actual positive and negative masses, alloy composition, first charge and irreversible inventory. Record complete discharge voltage and pressure hardware mass. To test self-repair, image the same contacts through loss and return. [Earlier claims](../../research/patents/international/silicon.md)

## F18 · Can feedback prevent a local magnesium shortage?

[Switching contacts and adjusting the return current](multivalent/validation/device/collector/return_path/) gives a conditional model result. For 500 draws of 0.9 mAh/cm² and 499 returns, **0.99397 mAh/cm²** of starting magnesium suffices in a uniform sheet under the stated feedback policy. A fixed schedule from the comparison class requires at least **1.03022** in one of two kinetic cases. A spatial perturbation equivalent to just **1.25 μV** can preserve all four tap voltages and terminal currents yet raise local need to **1.0340**. Even perfect voltage readings could miss that shortage.

[Structural ambiguity](multivalent/validation/monitor/) and [time-matched device comparisons](multivalent/validation/device/comparison/) separately show why a recovered diffraction peak or a count of cycles can overstate progress.

**Do next.** Measure accessible metal separately at center and edges. The two model predictions at draw 200 need contrast error below about **8.75 μg Mg/cm²**. Compare fixed and feedback schedules at equal throughput with inactive deposits, salts and starting nonuniformity measured. [Earlier claims](../../research/patents/international/magnesium.md)

## Evidence and disclosure

The [register](../../research/claims.csv) records assumptions and next tests. [Earlier papers and patents](../../research/patents/international/) already describe many of the underlying components. A narrower result may merit a methods publication or an invention review after a decisive experiment. No patent was filed. [Public GitHub disclosures](../../research/disclosures.md) may limit future options.
