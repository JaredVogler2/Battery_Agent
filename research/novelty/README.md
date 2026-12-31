# What has Battery Agent discovered?

28 December 2026 · [Five technology investigations](../../projects/frontiers/round-four.md) · [Evidence register](../claims.csv) · [Publication review](../publication-review.md) · [Patent comparisons](../patents/international/) · [Reproduction](../../tools/README.md)

**The strongest discoveries are ways to tell which battery explanations the measurements can rule out.** One could reduce the number of specimens needed in a recovery experiment. Another could reveal when an impressive apparent improvement in electrical contact has a second explanation. The most promising material to pursue is a tungsten-treated lithium-rich cathode. Other researchers made the material. Our contribution is a quantitative way to test why it performed differently.

No new physical cell was built here. We found no demonstrated increase in the energy density, lifetime or safety of a new battery produced by this project. The results below are candidates for publication or experimental follow-up. Public priority and patentability remain unresolved.

**31 December follow-up** · The [particle-resistance article and proof package](../../manuscripts/particle-resistance/) extend the second finding to shorter electrical measurements. Each period at the lower endpoint can be 20 seconds. The electrical constraints remain hypothetical.

**31 December follow-up** · The [lithium–sulfur recovery paper and proofs](../../manuscripts/recovery-scheduling/) extend the first finding below. With whole-second commands and unlimited waiting, five probes suffice up to approximately 33.114 mAh of allowed departure per specimen. The actual departure remains unmeasured.

**31 December follow-up** · The [washed cathode article](../../manuscripts/tungsten-balance/) extends the third finding to mixtures of dry lithium and tungsten oxides, hydroxide and carbonate. The 3.17% conditional ceiling is sensitive to combined error in the assay and capacity scales. A separate [model archive](../../projects/frontiers/oxygen/validation/redox/tungsten/models.md) checks how selected vacancy energy differences change after relaxation.

## Three findings I would lead with

These are ranked by how directly they change a research decision, how well the calculation can be checked and whether the most important alternative explanation has been tested. The ranking includes both established and speculative work across the repository.

### 1. Start some recovery tests later to learn more from fewer cells

**[F20 · Lithium–sulfur recovery](../../projects/frontiers/adaptive/validation/cohort/)**

Think of estimating how much charge a resting battery has recovered. If all specimens start resting together, most test decisions have to be made before the first useful answer comes back. Stagger their starts and an early answer can tell you when to test the next cell. Even knowing that a channel is still running can help.

* **New calculation.** Under the specified uncertainty model, to narrow the estimate at 330 minutes to a total width of 100 mAh, a one-second command grid needs **50 specimens** with simultaneous recovery origins. Staggered origins need **five**. Both are minimum counts in that model. The [verified schedule](../../projects/frontiers/adaptive/validation/cohort/span/clock/) spreads the five origins over 265 min 7 s. [At least 220.243053 min](../../projects/frontiers/adaptive/validation/cohort/span/clock/general/) are necessary even with ideal command resolution and exact end stamps. Deciding can take another 332 min 55.2 s. Fewer specimens can cost more elapsed time.
* **Decisive weakness.** The [new sensitivity calculation](scheduling.md) found that changing allowed specimen mismatch from 32 to 32.20 mAh raises 50 to 54. At 33.15 mAh even five fully sequential specimens fail. [Six published readings](https://doi.org/10.1016/j.electacta.2016.10.032) do not establish these tolerances or show that probing leaves recovery unaffected.
* **Next decision.** Measure mismatch, timing and the effect of drawing current on recovery in a separate pilot. Compare against ordinary continuous current monitoring. Count calibration, reference cells, failed runs, tester hours and elapsed time. A separate [three-reading voltage predictor](../../projects/frontiers/adaptive/validation/cohort/pilot/forecast/) failed to match any of 33 later discharges. Leave it out of the trial.

Adaptive experimentation is well established. The candidate advance is the matching upper and lower sample counts for a delayed, uncertain observation with separate recovery origins. [Related work and claim comparisons](../../projects/frontiers/adaptive/validation/cohort/references.md)

### 2. The same optical signal can conceal a fourfold difference in the inferred resistance change

**[C73–76 · Optical ambiguity](../../manuscripts/contact-identification/)** · **[C103–105, C107–110 · Electrical tests](../../manuscripts/contact-band/)**

[Niu et al.](https://doi.org/10.1038/s41467-022-30058-4) recorded how the brightness of a Prussian blue particle responded at 16 frequencies before and after drying. We constructed two passive circuits. One says the series resistance changed **fivefold**, the other **twentyfold**. They give exactly the same complex optical response at 0.2 and 0.4 Hz, including phase. Both fit all 32 published amplitudes within 5% of the corresponding peak. The phases here are predictions. The tolerance is assumed.

* **New calculation.** For the twentyfold interpretation to work under shared passive storage, slow effective series capacitance must exceed its fast limit by a factor of 7.2169745 when total strength is finite. We now have a [finite-frequency electrical test](../../manuscripts/contact-band/proof.md). Multiply negative imaginary impedance by frequency to get $J$. If no relaxation rate exceeds 10 Hz, then $J(10)/J(0.001)>7.15$, with no lower limit on rates.
* **Decisive weakness.** A very fast hidden process can mimic a series resistor over every bounded frequency range. Removing the rate ceiling requires a different constraint. The [newest calculation](../../manuscripts/contact-band/dispersion/) brackets the minimum slow-to-fast capacitance ratio between **1,519.469 and 1,519.46944** if the true $J$ ratio is at most four. A measured upper bound of four with ±2% error still requires over **1,402**. [Two implementations](../../manuscripts/contact-band/dispersion/audit/) agree. The [earlier analysis](contact.md) also locates a required contribution above 40 Hz. These are conditional predictions. Neither ratio was measured here.
* **Next decision.** Pair phase and electrical measurements on the same particle in both states. Verify shared storage and independently constrain fast processes. A failed bound rejects the joint assumptions. Passing it cannot identify the true resistance.

The claim worth reviewing is the link from measured amplitude intervals to a required electrical response. [Classical inequalities](../../manuscripts/contact-identification/bounds.md#relation-to-a-classical-derivative-inequality) already explain one earlier mathematical constant. Passive circuit fitting itself is established.

### 3. Washing away inactive tungsten salt cannot by itself explain the reported gain under a fixed mass balance

**[F19 · Treatment comparison](../../projects/frontiers/oxygen/validation/redox/wash.md)** · [Cost in lost powder](../../projects/frontiers/oxygen/validation/redox/yield/) · [Defect chemistry](../../projects/frontiers/oxygen/validation/redox/tungsten/evidence/)

[Ying et al.](https://doi.org/10.1126/sciadv.aei9538) had already shown that washing after tungsten treatment helped in their comparison and washing plain oxide hurt. Suppose the improvement per gram came only from removing inactive material, with the same charge left in the powder. Even allowing favorable graph-reading errors, that would require losing **about 7.08% or more** of the initial powder mass. At fixed manganese, the reported lost tungsten could supply **at most 2.10%** as lithium tungstate. The central required loss is 12.61%.

* **What this rules out.** The specific salt-only explanation is insufficient. Loss of other phases, altered electrical contact, lithium exchange, measurement differences and a change in active material remain plausible. The comparison isolating the final wash covers the first discharge.
* **Where to look.** Two different assignments of missing lithium give the same bulk elemental totals and mean manganese valence but differ by **0.370** in predicted mean surface-spinel Mn valence. Also, the printed assignment of a 19.03° peak violates a selection rule for conventional cubic spinel. The indexing needs checking. That alone cannot exclude the phase.
* **Next decision.** Split matched batches across tungsten, heat and wash controls. Recover all powder and filtrate, measure the surface separately from the interior and track delivered energy per incoming kilogram. A reconstructed advantage over [another tungsten process](https://doi.org/10.1021/jacs.4c08115) disappears at a relative dry yield of about **92.65%**. Cross-paper estimates overlap. A matched trial could reverse the ranking.

The [model study](../../projects/frontiers/oxygen/validation/redox/tungsten/extension.md) asks where missing Li would prefer to sit **if** W takes a Mn site in an idealized oxide. Its predictions do not determine the real composition. [W incorporation, coatings and washes have substantial precedent](../../projects/frontiers/oxygen/validation/redox/tungsten/prior.md).

## Other findings that matter

| Question | What the repository adds | What would decide it |
|---|---|---|
| [How many samples reveal a mix of particle speeds?](charging.md) | C45–55. In an ideal sphere model with uncertain onset, five readings separate a given mixture from every single-speed fit at 0.554% error where every fixed four-reading design fails. In a separate 2% example a sufficiently late start defeats even continuous follow-up. | This is a strong mathematical paper candidate. The five-reading advantage in the first example is only 0.00108 percentage points of allowed error. Measure boundary concentration, timing and blanks. Check the determinant and approximation arguments against prior mathematics. |
| [When does a battery lose useful energy?](ageing.md) | A43–49. In six Samsung 30T histories the confirmed 80% energy mark at 1C came **75–225 recorded cycle labels** before the 80% capacity mark. Four strict leads and two possible ties survive the stated meter bounds. At equal delivered charge the voltage penalty for working harder grew by at least **95 mV** in every history. | Repeat with blinded meter checks, matched temperatures and independent cells. Only three of ten qualifying sodium histories had an energy lead. A different comparison between two **energy** endpoints is more fragile. |
| [Did a recording event look like sudden ageing?](ageing_station/) | Across 818 sodium cycling exports and 32,085,640 rows, the only three repeated sample IDs coincided with the only three within-step charge-counter rollbacks above 1 mAh. In one trace a 53.1 mAh shift fitted on an earlier stretch cut a later voltage mismatch from **105.27 to 2.28 mV**. | Investigate native tester logs. Two pairs of channels are implicated. Clocks disagree. The evidence gives no basis to assert simultaneous failure or silently replace readings. |
| [Do the two published efficiency fields track two measured cycles?](ageing_station/IMPACT.md) | A70–74. For one cell across 18 visits both fields match cycle one. The measured second-cycle mean was **98.060%** against **93.716%** in the table. An unrelated 147% apparent efficiency elsewhere was already absent. | [Both cycles survive export](ageing_station/REPEATS.md). None of 104 calendar rows duplicates the fields. Verify pass selection with the source code. All 18 visits are below the study's degradation fitting cutoff. Including the low-voltage hold shifts the 70% crossing by one visit in two of three selected cells. |
| [Can a second voltage landmark measure a hidden load?](../../projects/frontiers/diagnosis/validation/contrast/) | F16. On 171 large nominal resistor changes across 19 cells, average absolute error fell from **3.70 to 1.78 mS**. It improved on every cell. | This former top-three lead falls behind the contact test. [Pack transfer failed](../../projects/frontiers/diagnosis/validation/contrast/generalization/) on a related task. A [separate one-cell test](../../projects/frontiers/diagnosis/validation/replication/) yielded 26 extra peaks alongside four known dynamic events. Require a blind, independently metered comparison before calling it damage detection. |
| [Can added lithium explain a silicon result?](../../projects/frontiers/healing/validation/alloy/) | F17. A reported first-discharge increase of 19 mAh/g exceeds the 4.71 mAh/g maximum from additional alloy lithium at matched loading under the printed feed assumptions. | Weigh electrodes and measure composition, first charge and irreversible loss. This does not demonstrate self-repair. |
| [Can a controller redistribute magnesium?](../../projects/frontiers/multivalent/validation/device/collector/return_path/) | F18. A feedback schedule uses less initial metal in a uniform-sheet model than any fixed schedule in the specified class. A tiny spatial perturbation can hide a local shortage from all four voltage taps. | Measure local deposition independently. No magnesium prototype or 500-cycle survival was demonstrated. |
| [Can particle size and weighing explain the rate gap?](materials.md) | C61, C106. A common monotone size and rate law misses at least one NMC811 mean by 4.3637 mAh/g under the model. The exclusion survives a limited relaxation of density assumptions. | Replicate separate production lots with measured active volume and effective rate. |
| [Where did the added sodium go?](materials.md) | M15. The estimated excess first-cycle net charge lies 0.452 mAh/g below the sodium dose at equal positive mass and 0.429 above at equal hard-carbon mass. | Independently weigh both electrodes and close the inventory. Neither subtraction identifies a reaction. |
| [Which stationary control saves energy?](materials.md) | S09–12. At equal output the direction of a comparison reverses between repeats. An allowance of just 2.618 mWh per side or independent meter errors of about 0.075% can erase a guarantee. | Match initial and final stored energy, counterbalance order and calibrate the meters. |

For charging losses, sparse forecasts, archive transfer failures and negative controls, see the detailed reviews of [charging](charging.md), [ageing](ageing.md), [materials and stationary storage](materials.md) and [all five development investigations](../../projects/frontiers/round-four.md). Closely related records often describe one study. Adding the claim count would overstate the number of discoveries.

## How far the review reaches

The [archive checker](archive.py) examined [main at 6240a8a1](https://github.com/JaredVogler2/Battery_Agent/tree/6240a8a1b65a248269e85549f82bd065bf9740a1) and the [historical snapshots at 80fb71ac](https://github.com/JaredVogler2/Battery_Agent/tree/80fb71acb1a3e31a3064f0a24efb930498e68ce8). The [inventory](archive.csv) covers 3,061 and 1,937 tracked files, 221 and 201 registered evidence paths, 352 and 966 manifest digests and CRC checks of 6 and 45 ZIPs respectively. The branches overlap heavily, including 355 identical artifact files. Both had 66 manuscript readmes. This counts the starting snapshot. The review then added later study records, a new electrical manuscript and the audits above.

Integrity checks establish what was preserved. We also traced source papers, worked through the main arguments, reran selected analyses from the original records and tested specific counterexamples. Some studies share data, some estimates come from figures, several proposed conditions are unmeasured and the audit does not independently prove every theorem. No human peer review, laboratory replication by this project or journal acceptance is claimed.

## Publication and invention decisions

1. **Methods papers.** Send the recovery schedule, optical ambiguity with electrical bounds and diffusion timing arguments for independent mathematical review. For an empirical paper, lead with the matched-charge energy study and retain its failures on sodium data.
2. **Laboratory funding.** Put the matched cathode comparison first. It tests an actual material and the cost of making it. A small, separate calibration study should decide whether a larger lithium–sulfur trial is warranted.
3. **Patent work.** The [cross-jurisdiction screen](../patents/international/) found 6,831 publication records by keyword and examined 166 selected claim texts from 47 US publications. It has coverage gaps and is not a novelty or freedom-to-operate opinion. The [specific tungsten review](../../projects/frontiers/oxygen/validation/redox/tungsten/) found close process precedents. No filing recommendation follows. The [public disclosure history](../disclosures.md) may affect rights. Ask qualified counsel to review actual disclosure dates, inventorship, jurisdictions and any genuinely new measured effect before relying on protection.

## Verify the review

Use Python 3.11 or later from the repository root with assertions enabled. The first command works offline using committed data. Add `--history` in a full clone with both original branch histories to verify the older snapshots. The second command checks the new circuit proof and numerical examples. For source workbooks and the sodium data see the [materials](materials.md), [optical](../../manuscripts/contact-band/) and [station replay](ageing_station/REPLAY.md) notes.

~~~sh
python3 -B research/novelty/check.py
python3 -B projects/charging/tests/test_contact_band.py -v
~~~

The [full verification](../../tools/README.md) includes these offline checks. The external input files and optional scientific software are documented in the individual studies.
