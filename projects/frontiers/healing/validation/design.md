# A bilayer that passes an inventory screen can miss its energy goal

[Main results](README.md) · [Case file](case.json) · [Offline calculator](budget.py) · [Sensitivity cases](trials.csv)

## A mass budget that changes the projection

[Zhang et al.](https://doi.org/10.1038/s41467-025-56366-z) give a hypothetical NCM design in Table R2 of the open review exchange, PDF page 38. At the high endpoint the masses are 30 mg active, 3.5 mg additional positive ingredients, 10 mg separator and 10 mg negative. The arithmetic $6\times3.6\times1000/53.5=403.74$ Wh/kg checks. At both 3 and 6 mAh the negative row is labeled 3.3. A fixed negative capacity cannot maintain that ratio to a doubling positive capacity. The label may refer to the earlier LCO example. The following is a test of what would be required **if 3.3 were a reserve for new lithium**. This is not the only definition of N/P.

Use their 50:50 wt% Si and Li₂₁Si₅ core with an equal mass of Li₂₁Si₅ covering it. The total powder is 25% added Si and 75% silicide. For initial moles per gram $(s,l,o)$ of Si, Li and O, the most incoming charge in an ideal closed host ending at $\nu$ Li per Si with all O assigned to Li₂O is

$$C=F(\nu s + 2o - l).$$

All listed materials in this particular bilayer have $o=0$. A negative value implies that some Li must be accommodated elsewhere under the specified endpoint. Do not clip each component to zero before combining them. A gross from-empty capacity would omit the last term. Additional charge from other materials or side reactions falls outside this balance.

| Assumed endpoint | Net mAh/g of starting powder | Maximum ratio for 10 mg at 6 mAh | Negative mg needed at 3.3 | Wh/kg with that mass |
|---:|---:|---:|---:|---:|
| 3.75 | 737 | 1.23 | 26.88 | 306.9 |
| 4.20 | 1,002 | 1.67 | 19.76 | 341.4 |
| 4.25 | 1,032 | 1.72 | 19.20 | 344.5 |
| 4.40 | 1,120 | 1.87 | 17.68 | 353.1 |

This grants complete utilization, equal input and output, unchanged voltage and no added inactive parts. For 10 mg the required endpoint would be **5.86 Li per Si**. The bound is about binary Si storage. A separate lithium-metal store or a different negative composition would have different accounting. [All Table R2 cases](projections.csv)

## Reduce the initial lithium, preserve a surface layer

The 400 Wh/kg target at 6 mAh and 3.6 V allows 10.5 mg for the entire negative. Keep the original 50:50 core but decrease the pure silicide cap. At 4.2 Li/Si a cap of at most 0.620 mg fits, even with perfect use. At 85% use there is no feasible cap even at 4.4. With a nominal Li₁Si core, 3.75 and full use permit 0.992 mg. At 85% use that case also closes. [Mass limits](envelopes.csv) · [Nominal 10 mg Li₁Si examples](candidate.csv)

Consider a **nominal Li₀.₂₅Si core and a thin, more lithiated contact layer**. These labels specify initial elemental proportions. They do not establish stable phases or that the gradient will survive equilibration. [Ham et al.](https://doi.org/10.1038/s41467-024-47352-y) observed poorer contact for the low-lithium composition. Fig. 4 reports 92.1% efficiency paired with LCO. Use that as one trial value. Neither this efficiency nor the assumed fraction of available lithium is established in the new architecture.

The [calculator](budget.py) tests a lower requirement on **outward** stock on a fresh witness and an upper limit on initial lithium from **inward** room on another. These are separate diagnostics. They cannot both be added to a cell's capacity. With total binary powder mass $m$ in grams, Li mass fraction $w$, released fraction $p$, available fraction $u$, and atomic masses $M$ in g/mol, the necessary arithmetic is

$$Q_{\rm outward}\le p F m w/M_{\rm Li}$$

$$R Q_{\rm discharge}/{\rm CE}\le u F m[\nu(1-w)/M_{\rm Si}-w/M_{\rm Li}].$$

Check both at the **lowest** allowed mass. For a manufacturing target, move the lower bound on $w$ up and the upper bound down by the absolute composition error. Convert the remaining interval to a cap fraction using the two starting Li mass fractions. Check energy at the highest mass. No optimization across incompatible corners is used.

~~~sh
python3 -B budget.py case.json
~~~

Example assumptions include 10 ± 0.1 mg, ±0.002 absolute Li mass fraction, 1.5 mAh required outward at 50% release, 75% inward use, endpoint 3.75, ratio 3.3 and 92.1% efficiency. The outward target is an engineering stress equal to a quarter of the stated 6 mAh output. The interval is **8.05–8.98 wt% Li**, equivalent to **0.494–0.701 mg of nominal cap**. At 70% inward use, 80% efficiency, or with 5 mg additional hardware mass, the joint 400 Wh/kg case fails. It also needs 6.51 mAh in and 6 mAh out. A real positive must provide both.

## Independent test using measured NCM curves

Ham et al. Fig. 5b shows first NCM discharges with unpreloaded Si and nominal Li₁Si at 75 MPa. Integrating gives about 591 and 620 Wh/kg positive active, respectively. This transfers a **whole-cell** profile per gram of positive active to a different stack. The transfer itself is uncertain.

At a positive active mass $a$ in mg let $c$ be the measured input in mAh/g, $e$ the output in Wh/kg active, $D$ the fixed other mass in mg and $\beta$ the positive inactive/active mass ratio. If absolute inward room is $C_-$ in mAh, the requirements for target $E$ and ratio $R$ are

$$a\ge DE/[e-(1+\beta)E],\qquad a\le1000C_-/(Rc).$$

If the first denominator is nonpositive no finite positive mass works for $D>0$. Even with the most favorable admissible Li fraction, $D=20.1$ mg and $\beta=3.5/30$, the Li₁Si central profile requires at least **46.34 mg** for 400 Wh/kg and permits at most **30.59 mg** at 3.3. Even its favorable plot corner gives 38.90 versus 31.27 mg. The second profile also fails. The table includes an extreme pure-Si relaxation that drops the outward requirement while retaining 75% utilization. [Transfer challenge](substitution.csv)

## A reduced target and why it is still risky

A retrospective alternative uses 0.55 mg cap and 9.45 mg core, 28.65 ± 0.15 mg NCM, a 5 mg separator and 5 mg combined allowance for other repeating hardware, with the same composition and mass errors. At 89.55% active positive, 30/33.5, the less favorable of the two downward plot stresses gives **307.2 Wh/kg**, inward ratio 3.306 and outward stock 1.55 mAh. At 2% less energy the margin for further mass is just 0.187 mg. At 5% less it fails, as it does at 85% active or 10 mg separator. The energy and acceptance minima can occur at different positive masses. In the table, `max_packaging_mg` is the additional mass margin after the 5 mg hardware allowance. Negative values indicate a shortfall. [Full grid](thin_stack.csv)

On an illustrative 10 mm disk, the active loading is 36.5 mg/cm². A 5 mg separator at 1.85 g/cm³ implies 34.4 µm. The 5 mg hardware allowance corresponds to 6.37 mg/cm². Foil sharing, pressure load paths and cell packaging must be costed separately. The projection does not establish cycle life, rate performance or a manufacturable film. **Direct contrary evidence** comes from Kim's discussion of Fig. S10. Their 90% active NMC at 45 mg/cm² gave 77.3% initial efficiency and significant fading, leading them to use 80%. A new high-active-fraction demonstration is needed before investing in the thin stack.

Test graded, uniform and reversed negatives with the same total Si and Li, including separate witness electrodes for outward capacity and first inward acceptance. Map the actual Li profile after assembly and rest. A uniform profile after rest, a local shortfall despite a total pass, lost contact, or extra metal eliminates the proposed benefit. A lower target does not by itself establish novelty. [Jing et al.](https://doi.org/10.1002/adma.202312305) already report Li₄.₄Si-modified nano-Si and 303.9 Wh/kg. [Hu et al.](https://doi.org/10.1002/adma.202401909) report ultrathin sulfide films. Both comparisons are abstract-level and mass boundaries may differ.
