# Does electrical contact change the optical response beyond a change in gain?

**C69–70 · 28 December 2026 · Exploratory reanalysis of single Prussian blue particles**

[Plan](PLAN.md) · [Code](../../projects/charging/scripts/optical_controls.py) · [Checks](../../projects/charging/tests/test_optical_controls.py) · [Factors](../../projects/charging/results/optical_controls_costs.csv) · [Shift sets](../../projects/charging/results/optical_controls_ranges.csv) · [Peak sensitivity](../../projects/charging/results/optical_controls_floors.csv)

## Decision

[Follow-up on constant capacitance and paired phase measurements](phase.md)

The contact comparison carries a stronger signal than the bias comparisons. A frequency-independent gain alone requires an absolute amplitude allowance of **14.05% of each contact spectrum's peak**. A change in the source circuit's resistance, with common frequency-dependent capacitance and free gains, requires **2.47%**. At a hypothetical 5% allowance the weak-to-enhanced resistance ratio has infimum **2.389** and no finite upper bound. The published estimate of about 20 is compatible under those assumptions. This test does not isolate that value.

That separation depends on the error model. Requiring equal *relative* precision at the weakest signals erases the improvement. Both explanations then need a factor of 1.479. The relative test was [planned](PLAN.md). The absolute sensitivity and reversal of the resistance ordering were added after inspecting the discrepancies. Neither allowance is a calibrated instrument specification.

**Retain contact as a possible source of kinetic heterogeneity.** Prioritize independent noise and phase or impedance information before interpreting the amplitude difference as a numerical contact resistance. This example cannot apportion the spread in [C63–64](../particle-kinetics/), which uses a different experiment and electrolyte.

## Observations and provenance

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* (2022). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9051208/), Eqs. 1–6 · [Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf), sections 10–12, printed pp. 14–17 · [Source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls). The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transformed published amplitudes to comparison bounds and report new aggregates. No author endorsement is implied.

The article describes optical readout of the Prussian blue / Prussian white transition with potassium transport in a two-electrode arrangement. Biases below follow the source convention. The response here is the magnitude of the oscillating optical signal. Use all rows 2–17 per sheet, 0.01–10 Hz, including the exported 1.99566085069691 Hz in S19. The 16 frequencies probe one particle per comparison. There is no assumption of particle identity between panels, replication across particles or independent evidence from each bias pair.

* **Supplementary Figure18** uses B for frequency, D/F/H for −40/−25/−10 mV respectively. At a common modulation amplitude of 20 mV the authors associate the biases with approximately 30/50/70% PB and report similar corner frequencies of 0.8/0.8/0.7 Hz. Their resistance values of 0.047/0.036/0.056 enter here as ratios only. The table orders each pair by increasing reported resistance.
* **Supplementary Figure19** uses C/D for enhanced and F/G for weak contact, with identical frequency columns. Weak precedes and enhanced follows vacuum drying. We use enhanced as reference $X$, weak as $Y$. The figure labels amplitudes as normalized even though the workbook uses intensity-unit headers. Preserve the export and allow independent positive gains. The authors describe a roughly twentyfold resistance decrease. Their particle resistor can include charge transfer as well as electrical contact.

## C69 · Gain and frequency shifts

Each positive observation $A$ may move anywhere in $[A/K,KA]$. Optimize the worst factor over both arms. A gain alone gives $K=(\max(Y/X)/\min(Y/X))^{1/4}$ by intersecting the admissible gain intervals. No smoothness is imposed for that baseline.

For shifts, fit a single positive response up to gains at $f$ for $X$ and $\lambda f$ for $Y$. Require every log–log secant slope to lie in $[-1,0]$, motivated by the source's reciprocal-frequency and constant-plus-inverse-square-root regimes. This is an additional shape restriction. It need not hold for an arbitrary optical circuit. Search all shifts retaining at least one decade of frequency-range overlap, including both directions. The full search spans $0.01\le\lambda\le100$. A nominal resistance ratio is only an illustrative shift. A variable capacitance generally prevents simple frequency rescaling.

| $X$ → $Y$ | Gain only | Shape at $\lambda=1$ | Shape at nominal ratio | Best shifted shape | Circuit at nominal ratio | Best ordered circuit |
|---|---:|---:|---:|---:|---:|---:|
| −25 → −40 mV | 1.165 | 1.203 | 1.203 | 1.203 | 1.143 | 1.143 |
| −25 → −10 mV | 1.080 | 1.128 | 1.136 | 1.128 | 1.080 | 1.080 |
| −40 → −10 mV | 1.102 | 1.203 | 1.203 | 1.203 | 1.102 | 1.102 |
| Enhanced → weak | 1.479 | 1.479 | 1.361 | 1.361 | 1.479 | 1.479 |

Every best shifted fit reaches the worse arm's individual shape limit. For weak contact alone, the drop from 4 to 5 Hz forces $K\ge\sqrt{4Y_4/(5Y_5)}=1.3610$ with subscripts in Hz. Even deleting any single paired frequency leaves the optimal shifted factor at least 1.324. At the full-data optimum, admissible contact shifts occupy **two disjoint intervals**, approximately $[0.01,0.03774]$ and $[4.005,100]$. A free gain permits opposite directions near opposite ends of the overlap range. No shift passes at 1.20 for this comparison. Among biases, only −25 → −10 mV passes the shape test at 1.20 and none passes at 1.10. None of these results tests equality of the authors' fitted corner frequencies directly.

### Continuous search

Let $t_i=\log f_i$, $s=\log\lambda$, and $d=\log K$. A log response at positions $u_i$ with central log amplitudes $h_i$ is feasible exactly when

$$
h_i-h_j\le 2d+\max(0,u_j-u_i)\quad\text{for all ordered pairs}.
$$

Necessity follows from the slope bounds. For sufficiency take the pointwise minimum of $h_j+d+\max(0,u_j-u)$ over $j$. It stays inside each interval and respects the slopes. Set $h=\log X$ or $\log Y-\alpha$ where $\alpha$ is the unknown log gain. Within-arm inequalities give a lower bound $d_0$. Across arms write $D_{ij}=\log(Y_j/X_i)$ and $T_{ij}=t_i-t_j$. Then

$$
L=\max_{ij}[D_{ij}-\max(0,T_{ij}-s)],\qquad
U=\min_{ij}[D_{ij}+\max(0,s-T_{ij})].
$$

Eliminating $\alpha\in[L-2d,U+2d]$ gives $4d=\max(4d_0,L-U)$ at optimum. Between consecutive $T_{ij}$, this is the maximum of affine functions with slopes −1, 0 and 1. Clip the intersection of the rising and falling lines to each segment to minimize, and intersect each segment with all three inequalities for the feasible sets. No shift grid is needed.

## C70 · Can a change in resistance explain the contact comparison?

The paper's Eq. 4 gives an optical amplitude proportional to charge amplitude. Write it as

$$
A_i=\frac{g C_i}{\sqrt{1+(2\pi f_i R C_i)^2}} .
$$

Here $g>0$ includes the drive, optical sensitivity and any scalar normalization. As a test, let $g,R$ vary between arms and take an arbitrary positive $C_i$ common to the two arms at each frequency. This relaxes the capacitance law across frequencies while imposing equality across conditions. It is a pointwise amplitude model with no causality or phase constraints. The analysis does not reconstruct the authors' fitting procedure.

Define $p_i=(f_i X_i)^{-2}$ and $q_i=(f_i Y_i)^{-2}$ for *adjusted* amplitudes. With $r=R_Y/R_X\ge1$, $a=(g_X/g_Y)^2$, $c=(2\pi R_X/g_X)^2$ we have

$$
p_i=c+(g_X f_i C_i)^{-2},\qquad q_i=a p_i+b,\qquad b=a(r^2-1)c.
$$

Allowing the gains to differ matters. At the nominal bias ratios, equal gains require factors 1.254, 1.206 and 1.146 in table order. Differences in optical sensitivity and capacitance can both accompany a bias change.

**Why the contact factor cannot improve.** For any nonnegative intercept, the model gives $Y_j/Y_i\le\max(X_j/X_i,f_i/f_j)$ by taking a ratio of two positive sums in $Y^{-2}=aX^{-2}+bf^2$. Take $i=1$ and $j=4$ Hz. The observed $X_j/X_i$ exceeds $1/4$, so the observation intervals force $K^4\ge(Y_j/Y_i)/(X_j/X_i)$ using the observed amplitudes. These two frequencies already realize the extreme gain ratios. Equal resistance attains the bound. Even the most favorable single deletion still requires $K\ge1.426$ for the ordered circuit.

### Absolute sensitivity

The 4 Hz contact signals are small compared with the peaks. As a separate sensitivity test, give each sample an absolute allowance $\epsilon$ times its own arm's **observed peak**, retaining positive fitted amplitudes. Use free gains. This change of metric substantially reduces the influence of weak signals.

| Pair | Equal $R$ | Nominal $r$ | Best $r\ge1$ | Best reversed order | Infimum $r$ at 5% |
|---|---:|---:|---:|---:|---:|
| −25 → −40 mV | 2.405% | 0.947% | 0.947% | 2.405% | 1 |
| −25 → −10 mV | 1.916% | 1.237% | 1.237% | 1.916% | 1 |
| −40 → −10 mV | 1.988% | 1.988% | 1.988% | 1.171% | 1 |
| Enhanced → weak | 14.051% | 2.470% | 2.470% | 14.051% | 2.389 |

The reversed control swaps the arms and again optimizes over $r\ge1$. For contact, every single-frequency deletion with peaks recomputed leaves an equal-resistance requirement of at least 12.055% and an ordered requirement of at most 3.030%. At 5%, the ratio infimum stays at least 2.272 across deletions. At 2% on all frequencies no ordered ratio suffices. The opposing bias order preferred for −40 → −10 mV counsels against attributing all bias effects to one mechanism.

### Feasibility and identifiability

Map the amplitude intervals into inverse-square intervals $[p_i^-,p_i^+]$ and $[q_i^-,q_i^+]$, with infinite upper ends for intervals reaching zero. Put $P=\min_i p_i^+$ and $Q=\min_i q_i^+$. For fixed $a,r$, feasibility in the closure requires and suffices that

$$
\max(0,\max_i(q_i^- - a p_i^+))\le b\le
\min\{\min_i(q_i^+ - a p_i^-),\,a(r^2-1)P,\,(1-r^{-2})Q\}.
$$

This follows by intersecting each $p$ interval with the inverse image of its $q$ interval and $[c,\infty)$. At $r=1$, set $b=0$ and choose $c$ sufficiently small. Compare every lower with every upper to get linear inequalities in $a$. The last two upper bounds relax as $r$ increases. Thus **there is no finite upper bound on the ratio** in this model once a ratio above unity passes. At the largest feasible $a$ for unrestricted ordered resistances, use the smallest admissible $b$. This minimizes both $b$ and $b/a$, giving the infimum $r^2=\max(1+b/(aP),Q/(Q-b))$ when $b<Q$. Boundary optima may require limiting parameters. Report infima, with no claim of finite exact fits at equality.

## Verification and limits

The workbook SHA-256 is `65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b` and the supplement SHA-256 is `3e7e2d6f43422fc21c422223a7dfa51451eeca46771835ef411a354e5db5a968`. From the repository root with the linked workbook stored outside the repository, use Python 3 and `xlrd` (tested 2.0.1). The optional raw test also uses SciPy (tested 1.17.0).

```sh
export NIU_WORKBOOK=/path/to/41467_2022_30058_MOESM3_ESM.xls
python3 -B projects/charging/scripts/optical_controls.py --workbook "$NIU_WORKBOOK"
python3 -B projects/charging/tests/test_optical_controls.py -v
```

The script verifies the source hash and three result files byte for byte. Add `--write` to regenerate. With `NIU_WORKBOOK` unset, tests use only the standard library. Circuit thresholds use floating-point bisection. A separate primal linear program checks full-data feasibility above and below thresholds, including both error models, equal and reported ratios, unrestricted ordered resistances and the reversed absolute test. A second program optimizes the fitted log heights directly at fixed shifts and checks the endpoints and geometric midpoints of the optimum shift intervals. The relative shift search merges log-scale gaps below $10^{-12}$. Reported digits describe computation, not experimental precision.

These are pairwise compatibility tests. They impose no joint three-bias fit. Normalization can correlate errors. Drift, drying-induced changes in accessible material, optical backgrounds, a changing capacitance spectrum and deviations from a scalar optical gain can also change the measured response. The data do not calibrate these possibilities. A useful independent check would combine repeat spectra and measured noise with phase or electrical impedance on the same particle. No electrode-scale charging or battery performance benefit follows from these optical controls.
