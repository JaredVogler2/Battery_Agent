# Can a rate test distinguish silicon reconnection from slow kinetics?

F07 · Follow-up to [F02](../README.md) · Exploratory secondary analysis

**The commercial PVDF control gains more capacity on returning to C/10 than the self-healing binder does.** SHC25 still delivers the highest absolute capacity. The distinction matters when screening formulations for repair. Under a simple charge model, every sampled SHC capacity is compatible with the same silicon remaining accessible throughout. We derive how much additional evidence would rule out that explanation and force a loss followed by return of access to some of the same silicon.

## Observed C/10 changes

In [Yuca et al. Fig. 6c](https://doi.org/10.1021/acsomega.5c04052), C/10 is followed by C/5, C/3, 1C, 2C and then C/10 again. Compare the third and fourth points of the two C/10 blocks. Changes below are **late minus early at the same nominal rate**, in plotted mAh/g. Ranges allow adverse digitization choices. The two comparisons share a history and cannot serve as independent replicates.

| Binder | Cycles 7 → 27 | Change [range] | Cycles 8 → 28 | Change [range] |
|---|---:|---:|---:|---:|
| PVDF | 1058 → 1698 | +640 [465, 814] | 977 → 1616 | +640 [465, 814] |
| CMC/SBR | 2047 → 1872 | −174 [−349, 0] | 1977 → 1860 | −116 [−302, 70] |
| SHC10 | 2349 → 2314 | −35 [−233, 140] | 2326 → 2291 | −35 [−209, 140] |
| SHC25 | 2907 → 3035 | +128 [−47, 326] | 2837 → 3023 | +186 [0, 372] |

PVDF's smallest gain exceeds SHC25's largest by 140 and 93 mAh/g, respectively, after rounding the contrasts. The corresponding worst-case **ratios** also separate (PVDF at least 1.408 and 1.435, SHC25 at most 1.117 and 1.137). Ratios cancel any fixed mass normalization within a trace. The PVDF result is a control against treating a gain as specific evidence for the SHC mechanism. Different baseline utilization, loading, conditioning, aging, polarization and reaction pathways remain possible. The experiment lacks a matched arm without the rate excursion.

[Extracted pixels](pixels.csv) · [Changes and ratios](returns.csv) · [36 model scenarios](thresholds.csv) · [Calculation](rate_return.py) · [Tests](test_next.py)

## What calibration would force a return of access?

Follow one fixed population of silicon by initial mass at three sampled cycles A, B, C. Use (7, 23, 27) or (8, 24, 28), with B at 2C. Let 1 denote access to the conductive network and 0 absence of access, with zero silicon charge from the inaccessible part. The target is the **fraction of initial silicon mass with history 101**. Even that event would leave the cause and intermediate path unresolved. The model requires each trace to track a common population and the assigned state to apply during each measurement.

* Treat plotted capacity as mAh per gram of initial silicon. Write it as silicon charge plus a nonnegative contribution from all other solids, bounded independently at each cycle by $K(1-s)/s$. Here $K$ is in mAh per gram of non-silicon solids and $s$ is the dry silicon fraction, 0.70 or 0.55 for SHC10 or SHC25.
* Use $M=3579$ mAh/g Si as an assumed upper bound per gram of accessible silicon. At B alone require that the **mean** silicon charge per gram of accessible silicon is at least $\eta M$. A small 2C capacity can signify little accessible mass only if this lower limit holds. Both $K$ and $\eta$ are hypothetical.
* For adverse low readings $a,c$ at A,C and a high reading $b$ at B, the smallest possible accessible slow fractions are $L(y)=\max(0,y-K(1-s)/s)/M$. The largest possible fast fraction is $U=\min(1,b/(\eta M))$ for positive $\eta$, or 1 without a lower limit.

The sharp minimum over these reading intervals and assumptions is

$$
p_{101}^{\min}=\max(0,L(a)+L(c)-1-U).
$$

**Proof.** The two slow sets overlap on at least $D=\max(0,L(a)+L(c)-1)$ of the mass. The fast set covers at most $U$ of this overlap. To achieve equality put slow sets of lengths $L(a),L(c)$ against opposite ends of the unit interval. Cover as much of their intersection as possible with the fast set, placing its remaining mass anywhere else. At A and C assign as much charge as allowed to the other solids and give accessible silicon its maximum yield. At B assign the entire reading to silicon at yield $b/U$ if $U>0$ and zero charge otherwise. These choices are feasible for the sampled readings. The independent tests minimize 101 over all eight possible histories and three pairs of continuously varying silicon and other charges using the full reading intervals. Sharpness applies to this model with independent reading errors.

For $D>0$ a positive floor requires **strictly** $\eta>\eta_*=b/(MD)$. If $D=0$ or the threshold reaches 1 there is no feasible positive floor. Equivalently, for these readings and positive $\eta$, one needs $K<K_*=(a+c-M-b/\eta)s/[2(1-s)]$. A negative threshold rules out a positive floor even with zero nuisance.

| SHC | A/B/C | 2C center [range] | Required η above, K=0 | K=500 | K=1000 | Minimum 101 at K=0, η=0.5 |
|---|---|---:|---:|---:|---:|---:|
| 10 | 7/23/27 | 186 [93, 279] | 0.299 | 0.554 | 3.697 | 10.46% |
| 10 | 8/24/28 | 140 [23, 326] | 0.377 | 0.750 | 56.944 | 5.91% |
| 25 | 7/23/27 | 686 [581, 767] | 0.358 | 0.580 | 1.518 | 16.96% |
| 25 | 8/24/28 | 628 [512, 837] | 0.404 | 0.668 | 1.921 | 11.11% |

At $\eta=0.2$ every bound is zero, including at $K=0$. At $K=500$, $\eta=0.5$ also gives zero throughout. Even the extreme $\eta=1$ gives zero throughout at $K=1000$. These are sensitivity calculations. **An explicit alternative without any access change** assigns every SHC center entirely to silicon, with 100% access and variable yield. The smallest sampled 2C yield is about 140 mAh/g, above $0.03M$, and every center lies below $M$. This fits all six observations per SHC trace simultaneously. A zero bound only says the specified 101 history is avoidable. It does not in general imply a constant-access fit.

## Engineering decision

At a validated $\eta=0.5$, the two SHC25 thresholds for $K$ are 371.0 and 243.1 mAh/g of other solids. To force positive bounds on **both** windows, a prospective study could target an upper limit below 243 and a lower limit of at least 1790 mAh/g of accessible Si at 2C. Those targets use this plot's readings and should be recomputed on new cells. Do not add the two percentages, since the same mass could contribute twice.

Measure background charge with matched silicon-free blends and check for silicon-dependent side reactions. Estimate a conservative fast-rate yield in independently verified connected electrodes spanning the same loading, aging, state of charge, transport resistance, cutoffs and temperature. A fresh intact cell alone cannot supply a transferable lower bound for degraded particles. If transfer fails, report no calibrated inference. Randomize matched electrodes across the rate excursion and time-matched slow cycling, with reversible and non-reversible binder controls. Track the same particles' contact and reaction state through all three windows. Require loss and restoration of those contacts together with extra reversible charge beyond controls before attributing recovery to binder repair.

[Foss et al. (2020)](https://doi.org/10.1038/s41598-020-70001-5) report roughly 25% capacity restoration in microcrystalline silicon and discuss self-limiting lithiation, interphase formation and transport. [Yang et al. (2024)](https://doi.org/10.1126/science.adn1749) report reconnection of isolated silicon-containing particles by voltage pulses. These are distinct precedents. Neither supplies a rate-yield calibration for the present cells.

## Provenance and reproduction

N. Yuca, Ö. S. Taşkın, E. Güney, J. García-Alonso, D. Maestre and B. Méndez, [ACS Omega (2025)](https://pmc.ncbi.nlm.nih.gov/articles/PMC12332679/), Fig. 6c, abstract, Table 2 and supporting information, Cell production. Digitized points and derived tables under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include extraction, comparison and conditional modeling. No endorsement implied.

The authors use 3500 mAh/g of Si to set the 1C current and quote 3579 as theoretical capacity. The plotted denominator and charge direction are implicit. Confirmation is needed before applying the silicon model. Table 2 and the supplement agree on SHC mass fractions but appear to differ on CMC/SBR (80% versus a 7:1:1:1 recipe). Only plotted quantities and ratios are used for the commercial controls. Unbounded side reactions, incorrect mass normalization or shifting trace populations defeat the inference.

In the 696 × 518 source JPEG use zero-based coordinates from the top left. For cycles 7, 8, 23, 24, 27 and 28 take columns 110, 120, 277, 287, 319 and 329, each ±1 pixel, rows 350 through 485. Use the median row passing the RGB mask for each trace. Convert row 488 to 0 and 273 to 5000 linearly. Extend the minimum and maximum rows by two pixels each for the stress ranges. The steep segment near cycle 24 enters the window. The commercial controls at 2C are obscured near the axis and excluded. Ranges capture the specified digitization stress only. They are neither confidence intervals nor uncertainty estimates across cells.

From this directory with Python 3.11+, NumPy and SciPy, run the offline calculations and tests. Pillow is needed for the optional source replay.

~~~sh
python3 -B rate_return.py
python3 -B test_next.py -v
export YUCA_SOURCE=$(mktemp -d)
for f in PMC12332679.1.xml ao5c04052_0006.jpg ao5c04052_si_001.pdf; do
  curl -fsSL "https://pmc-oa-opendata.s3.amazonaws.com/PMC12332679.1/$f" -o "$YUCA_SOURCE/$f" || exit 1
done
python3 -B test_next.py -v
~~~

Source replay checks SHA-256 digests, extracts the image again and compares all three tables. Composition and axis assignments were audited manually. To regenerate intentionally use `python3 -B rate_return.py --source "$YUCA_SOURCE" --write`.
