# A phase measurement to distinguish resistance changes in one particle

**C71-72 · 28 December 2026 · Exploratory prediction from optical amplitude data**

[Plan](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-controls/PHASE-PLAN.md) · [Initial contact comparison](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-controls/README.md) · [Computation](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/scripts/contact_phase.py) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/tests/test_contact_phase.py)

## Prediction to test

For the same Prussian blue particle before and after drying, does the effective series resistance change by a factor of at most five, or at least twenty? Under the circuit and error assumptions below, the published *amplitudes* permit both explanations. Their predictions for the change in optical phase lag at **0.4 Hz** differ by more than **17.50°**.

| Weak / enhanced resistance | Enhanced lag at 0.4 Hz | Weak minus enhanced lag |
|---|---:|---:|
| 1-5 | At least 26.29° | At most 41.67° |
| 20 or higher | At most 19.71° | At least 59.17° |

These bounds allow absolute amplitude errors of 5% of each spectrum's own peak. At 0.4 Hz one cycle takes 2.5 seconds, so the predicted gap is equivalent to **over 0.121 seconds**. This is a phase difference expressed in time units for a sinusoid. It is not a propagation time.

**No phase measurement for this comparison is given in the workbook.** The gap would separate these two ranges if the absolute error on the measured lag difference were below 8.75°, or conservatively below 4.37° on each lag separately. Those are design targets, not precision claims. A measurement between the two predictions could favor an intermediate ratio or call the model into question. No classification of the actual particle follows yet.

## Source and scope

[Niu et al., Nature Communications (2022)](https://doi.org/10.1038/s41467-022-30058-4), [Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf), §§11-12, and [Source Data](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls), Supplementary Figure19, C2:D17 and F2:G17. [C69-70](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-controls/README.md) documents units, attribution and normalization. This analysis transforms those 16 paired amplitudes into frequency-specific phase bounds. The paper describes an approximately twentyfold decrease in the particle resistor after vacuum drying. The fitted resistor can include both contact and charge transfer. The [main-figure phase series](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-relaxation/README.md) cannot be substituted for either missing phase trace.

The two ratio families and tolerance were selected after observing amplitude fits and before computing phase bounds. We considered all 16 measured frequencies and selected the strongest separation retrospectively. The 3%, 7.5% and 10% stresses were specified in the plan. We added a dissipation sensitivity after the primary calculation.

## C71 · Constant capacitance changes the answer

Let $X$ denote enhanced contact after drying and $Y$ weak contact before drying. Use independent positive optical gains. At frequency $f_i$, let each true amplitude lie in a band $[l_i,h_i]$ around its reported value, after dividing by its own condition's observed peak. Under a single resistance $R$ and capacitance $C$ per condition, write $T=(2\pi RC)^2$. A single positive gain exists exactly when

$$
\max_i l_i^2(1+f_i^2 T)\le\min_i h_i^2(1+f_i^2 T).
$$

Every pair of lines gives a half-line for $T$. Intersecting these with the nonnegative axis yields the feasible interval. For **common constant** $C$, the resistance ratio $r=R_Y/R_X=\sqrt{T_Y/T_X}$ lies between the two extreme quotients. Allowing separate constant capacitances turns this into a bound only on the ratio of time constants.

\newpage

| Absolute allowance per peak | Smallest ratio | Largest ratio |
|---:|---:|---:|
| 3% | 3.320 | 3.806 |
| 5% | 2.515 | 4.851 |
| 7.5% | 2.005 | 6.640 |
| 10% | 1.596 | 9.350 |

[Computed intervals](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/contact_phase_fixed.csv). A ratio of one requires approximately 14.85% of peak, and a ratio of twenty approximately 15.16%. This strong restriction depends on holding capacitance constant. [C70](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-controls/README.md) permits a different common real capacitance at every frequency. Its ratio at 5% has infimum 2.389 and no finite upper bound. This analysis does not reconstruct the authors' fitting procedure.

## C72 · Keep capacitance free across frequencies

Retain positive real gains $g_X,g_Y$, frequency-independent resistances and common positive $C_i$ at each frequency. Assume optical intensity follows stored charge with a common phase reference. Let $p_i=(f_i X_i)^{-2}$ and $q_i=(f_i Y_i)^{-2}$ for adjusted amplitudes. The resulting intervals are denoted by minus and plus superscripts. Infinite upper endpoints are permitted. [C70](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-controls/README.md) gives

$$
q_i=a p_i+b,\qquad a=(g_X/g_Y)^2,\qquad
b=a(r^2-1)(2\pi R_X/g_X)^2 .
$$

First relax the resistance constraint to allow any $r\ge1$. Require $a>0$ and

$$
B_-(a)=\max(0,\max_i(q_i^--a p_i^+))\le b\le
\min_i(q_i^+-a p_i^-)=B_+(a).
$$

Intersecting all pairs of affine inequalities gives $[a_-,a_+]$. Put $b_-=B_-(a_+)$ and $b_+=B_+(a_-)$. For $k_i=b/(a p_i)$ the lower and upper bounds are

$$
k_i^-=\frac{b_-}{\min(a_+ p_i^+,q_i^+-b_-)},\qquad
k_i^+=\frac{b_+}{\max(a_- p_i^-,q_i^--b_+)} .
$$

Indeed the feasible interval for $a p_i$ is the intersection of its scaled box and the translated $q_i$ box. Both intercept envelopes decrease in $a$, so the stated endpoints are sharp in this relaxation. With an infinite denominator the lower bound is zero. An independent linear-fractional program checks both ends at each frequency for each tolerance.

### Converting the amplitude information into a prediction

Write $t_i=2\pi f_i R_X C_i$. The positive phase lags in radians are $\phi_X=\arctan t_i$ and $\phi_Y=\arctan(r t_i)$. For $r>1$,

$$
k_i=(r^2-1)\sin^2\phi_X,\qquad
\tan(\phi_Y-\phi_X)=\frac{\sqrt{k_i(r^2-1-k_i)}}{r+1+k_i}.
$$

At fixed $k_i$ the difference increases with $r$. For fixed $r$ it peaks at $k_i=r-1$. For the low-ratio family maximize at $r=5$, clipping 4 into the allowed $k_i$ interval. For the high family minimize at $r=20$, testing both ends after clipping to $[0,399]$. If the range extends past 399 use zero as a conservative lower bound. At unity the difference vanishes. At 0.4 Hz and 5% the unrestricted $k_i$ interval is approximately 4.709-45.349. A common instrumental phase offset and delay cancel in the paired difference at one frequency. A change in optical transfer or clock alignment between acquisitions would not cancel.

[All frequencies](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/contact_phase_windows.csv) · [Paired deletions](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/contact_phase_deletions.csv)

| Peak allowance | Best sampled frequency | Guaranteed gap at that frequency |
|---:|---:|---:|
| 3% | 0.4 Hz | 24.94° or more |
| 5% | 0.4 Hz | 17.50° or more |
| 7.5% | 0.2 Hz | 10.71° or more |
| 10% | None certified | Inconclusive |

At 5% the 0.2 Hz difference bounds are 41.70° from above for the smaller ratio and 59.06° from below for the larger one. Delete each **other** frequency pair, recompute the peaks, and retain the target amplitudes. Across these 15 deletions for each target, the gap stays above 16.37° at 0.4 Hz and 16.24° at 0.2 Hz. This is internal sensitivity. It does not test transfer to a different particle. The maximum constant-capacitance ratio can reach 6.49 among deletions, so five is a chosen comparison boundary rather than a universal limit.


\includegraphics[width=\linewidth]{lag.pdf}

**Figure 1.** Limits on the weak minus enhanced phase lag at 5% of peak. The orange line lies above the green line at settings with certified separation. Lines connect sampled settings for readability. Overlap makes the test inconclusive.

### Loss and scope of the prediction

Real $C_i$ varying independently is a pointwise description. It need not form a causal circuit across all frequencies. To examine common dissipation, add $\eta_i R_X$ in series in both conditions, with $0\le\eta_i\le m$, retaining a common reactive impedance and optical proportionality to integrated current. The effective ratio becomes $(r+\eta_i)/(1+\eta_i)$. The intercept becomes $b_i=b(1+2\eta_i/(r+1))$. For $r\ge20$, relax to $b\le b_i\le s b$, $s=1+2m/21$. Divide the lower intercept constraints by $s$ and use $s b_+$ in the upper ratio bound. Use $(20+m)/(1+m)$ as the lower effective ratio. For $r\le5$ use the universal difference ceiling $\arcsin(4/6)$, about 41.81°.

[Loss sensitivity](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/contact_phase_loss.csv). With 5% amplitude error and $m=0.5$, the guaranteed gap remains above 10.42° at 0.4 Hz and 14.13° at 0.2 Hz. For $m=1$, 0.4 Hz becomes inconclusive while 0.1 Hz retains over 10.18°. This relaxation can lose separation before the models actually overlap. Separate reactive changes, parallel losses and condition-dependent optical phase shifts are outside these bounds.

## Independent check

Use new particles and record paired amplitudes **and** phases at the same settings before and after the contact change. Fix 0.4 and 0.2 Hz before seeing outcomes, calibrate phase drift, repeat unchanged controls and estimate the error model. Recompute the bounds from each particle's amplitudes before revealing its phases. Report all outcomes, including particles whose amplitude constraints already exclude a family or whose intervals overlap. The 17.50° value belongs to the original amplitude record.

~~~sh
export NIU_WORKBOOK=/tmp/niu.xls
python3 projects/charging/scripts/contact_phase.py "$NIU_WORKBOOK"
python3 projects/charging/tests/test_contact_phase.py
~~~

Use the [workbook and verification steps](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-controls/README.md) from C70. The script checks four aggregate files. Its interval calculations use fractions on exported decimals, with square roots and angles evaluated in floating point. The independent programs require NumPy and SciPy.


\clearpage

# Does electrical contact change the optical response beyond a change in gain?

**C69-70 · 28 December 2026 · Exploratory reanalysis of single Prussian blue particles**

[Plan](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-controls/PLAN.md) · [Code](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/scripts/optical_controls.py) · [Checks](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/tests/test_optical_controls.py) · [Factors](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_controls_costs.csv) · [Shift sets](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_controls_ranges.csv) · [Peak sensitivity](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_controls_floors.csv)

## Decision

[Follow-up on constant capacitance and paired phase measurements](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-controls/phase.md)

The contact comparison carries a stronger signal than the bias comparisons. A frequency-independent gain alone requires an absolute amplitude allowance of **14.05% of each contact spectrum's peak**. A change in the source circuit's resistance, with common frequency-dependent capacitance and free gains, requires **2.47%**. At a hypothetical 5% allowance the weak-to-enhanced resistance ratio has infimum **2.389** and no finite upper bound. The published estimate of about 20 is compatible under those assumptions. This test does not isolate that value.

That separation depends on the error model. Requiring equal *relative* precision at the weakest signals erases the improvement. Both explanations then need a factor of 1.479. The relative test was [planned](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-controls/PLAN.md). The absolute sensitivity and reversal of the resistance ordering were added after inspecting the discrepancies. Neither allowance is a calibrated instrument specification.

**Retain contact as a possible source of kinetic heterogeneity.** Prioritize independent noise and phase or impedance information before interpreting the amplitude difference as a numerical contact resistance. This example cannot apportion the spread in [C63-64](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/particle-kinetics/README.md), which uses a different experiment and electrolyte.

## Observations and provenance

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* (2022). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9051208/), Eqs. 1-6 · [Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf), sections 10-12, printed pp. 14-17 · [Source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls). The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transformed published amplitudes to comparison bounds and report new aggregates. No author endorsement is implied.

The article describes optical readout of the Prussian blue / Prussian white transition with potassium transport in a two-electrode arrangement. Biases below follow the source convention. The response here is the magnitude of the oscillating optical signal. Use all rows 2-17 per sheet, 0.01-10 Hz, including the exported 1.99566085069691 Hz in S19. The 16 frequencies probe one particle per comparison. There is no assumption of particle identity between panels, replication across particles or independent evidence from each bias pair.

* **Supplementary Figure18** uses B for frequency, D/F/H for -40/-25/-10 mV respectively. At a common modulation amplitude of 20 mV the authors associate the biases with approximately 30/50/70% PB and report similar corner frequencies of 0.8/0.8/0.7 Hz. Their resistance values of 0.047/0.036/0.056 enter here as ratios only. The table orders each pair by increasing reported resistance.
* **Supplementary Figure19** uses C/D for enhanced and F/G for weak contact, with identical frequency columns. Weak precedes and enhanced follows vacuum drying. We use enhanced as reference $X$, weak as $Y$. The figure labels amplitudes as normalized even though the workbook uses intensity-unit headers. Preserve the export and allow independent positive gains. The authors describe a roughly twentyfold resistance decrease. Their particle resistor can include charge transfer as well as electrical contact.

## C69 · Gain and frequency shifts

Each positive observation $A$ may move anywhere in $[A/K,KA]$. Optimize the worst factor over both arms. A gain alone gives $K=(\max(Y/X)/\min(Y/X))^{1/4}$ by intersecting the admissible gain intervals. No smoothness is imposed for that baseline.

For shifts, fit a single positive response up to gains at $f$ for $X$ and $\lambda f$ for $Y$. Require every log-log secant slope to lie in $[-1,0]$, motivated by the source's reciprocal-frequency and constant-plus-inverse-square-root regimes. This is an additional shape restriction. It need not hold for an arbitrary optical circuit. Search all shifts retaining at least one decade of frequency-range overlap, including both directions. The full search spans $0.01\le\lambda\le100$. A nominal resistance ratio is only an illustrative shift. A variable capacitance generally prevents simple frequency rescaling.

| $X$ → $Y$ | Gain only | Shape at $\lambda=1$ | Shape at nominal ratio | Best shifted shape | Circuit at nominal ratio | Best ordered circuit |
|---|---:|---:|---:|---:|---:|---:|
| -25 → -40 mV | 1.165 | 1.203 | 1.203 | 1.203 | 1.143 | 1.143 |
| -25 → -10 mV | 1.080 | 1.128 | 1.136 | 1.128 | 1.080 | 1.080 |
| -40 → -10 mV | 1.102 | 1.203 | 1.203 | 1.203 | 1.102 | 1.102 |
| Enhanced → weak | 1.479 | 1.479 | 1.361 | 1.361 | 1.479 | 1.479 |

Every best shifted fit reaches the worse arm's individual shape limit. For weak contact alone, the drop from 4 to 5 Hz forces $K\ge\sqrt{4Y_4/(5Y_5)}=1.3610$ with subscripts in Hz. Even deleting any single paired frequency leaves the optimal shifted factor at least 1.324. At the full-data optimum, admissible contact shifts occupy **two disjoint intervals**, approximately $[0.01,0.03774]$ and $[4.005,100]$. A free gain permits opposite directions near opposite ends of the overlap range. No shift passes at 1.20 for this comparison. Among biases, only -25 → -10 mV passes the shape test at 1.20 and none passes at 1.10. None of these results tests equality of the authors' fitted corner frequencies directly.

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

Eliminating $\alpha\in[L-2d,U+2d]$ gives $4d=\max(4d_0,L-U)$ at optimum. Between consecutive $T_{ij}$, this is the maximum of affine functions with slopes -1, 0 and 1. Clip the intersection of the rising and falling lines to each segment to minimize, and intersect each segment with all three inequalities for the feasible sets. No shift grid is needed.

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
| -25 → -40 mV | 2.405% | 0.947% | 0.947% | 2.405% | 1 |
| -25 → -10 mV | 1.916% | 1.237% | 1.237% | 1.916% | 1 |
| -40 → -10 mV | 1.988% | 1.988% | 1.988% | 1.171% | 1 |
| Enhanced → weak | 14.051% | 2.470% | 2.470% | 14.051% | 2.389 |

The reversed control swaps the arms and again optimizes over $r\ge1$. For contact, every single-frequency deletion with peaks recomputed leaves an equal-resistance requirement of at least 12.055% and an ordered requirement of at most 3.030%. At 5%, the ratio infimum stays at least 2.272 across deletions. At 2% on all frequencies no ordered ratio suffices. The opposing bias order preferred for -40 → -10 mV counsels against attributing all bias effects to one mechanism.

### Feasibility and identifiability

Map the amplitude intervals into inverse-square intervals $[p_i^-,p_i^+]$ and $[q_i^-,q_i^+]$, with infinite upper ends for intervals reaching zero. Put $P=\min_i p_i^+$ and $Q=\min_i q_i^+$. For fixed $a,r$, feasibility in the closure requires and suffices that

$$
\max(0,\max_i(q_i^- - a p_i^+))\le b\le
\min\{\min_i(q_i^+ - a p_i^-),\,a(r^2-1)P,\,(1-r^{-2})Q\}.
$$

This follows by intersecting each $p$ interval with the inverse image of its $q$ interval and $[c,\infty)$. At $r=1$, set $b=0$ and choose $c$ sufficiently small. Compare every lower with every upper to get linear inequalities in $a$. The last two upper bounds relax as $r$ increases. Thus **there is no finite upper bound on the ratio** in this model once a ratio above unity passes. At the largest feasible $a$ for unrestricted ordered resistances, use the smallest admissible $b$. This minimizes both $b$ and $b/a$, giving the infimum $r^2=\max(1+b/(aP),Q/(Q-b))$ when $b<Q$. Boundary optima may require limiting parameters. Report infima, with no claim of finite exact fits at equality.

\newpage

## Verification and limits

The workbook SHA-256 is \newline{\small\texttt{65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b}} and the supplement SHA-256 is \newline{\small\texttt{3e7e2d6f43422fc21c422223a7dfa51451eeca46771835ef411a354e5db5a968}}. From the repository root with the linked workbook stored outside the repository, use Python 3 and `xlrd` (tested 2.0.1). The optional raw test also uses SciPy (tested 1.17.0).

```sh
export NIU_WORKBOOK=/path/to/41467_2022_30058_MOESM3_ESM.xls
python3 -B projects/charging/scripts/optical_controls.py --workbook "$NIU_WORKBOOK"
python3 -B projects/charging/tests/test_optical_controls.py -v
```

The script verifies the source hash and three result files byte for byte. Add `--write` to regenerate. With `NIU_WORKBOOK` unset, tests use only the standard library. Circuit thresholds use floating-point bisection. A separate primal linear program checks full-data feasibility above and below thresholds, including both error models, equal and reported ratios, unrestricted ordered resistances and the reversed absolute test. A second program optimizes the fitted log heights directly at fixed shifts and checks the endpoints and geometric midpoints of the optimum shift intervals. The relative shift search merges log-scale gaps below $10^{-12}$. Reported digits describe computation, not experimental precision.

These are pairwise compatibility tests. They impose no joint three-bias fit. Normalization can correlate errors. Drift, drying-induced changes in accessible material, optical backgrounds, a changing capacitance spectrum and deviations from a scalar optical gain can also change the measured response. The data do not calibrate these possibilities. A useful independent check would combine repeat spectra and measured noise with phase or electrical impedance on the same particle. No electrode-scale charging or battery performance benefit follows from these optical controls.


\clearpage

# When does a second relaxation time help explain a grain's optical response?

**C65-66 · 28 December 2026 · Exploratory mathematical and empirical study**

[Plan](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-relaxation/PLAN.md) · [Amplitudes](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_relaxation_amplitudes.csv) · [Phase](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_phase_joint.csv) · [Code](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/scripts/optical_relaxation.py) · [Tests](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/tests/test_optical_relaxation.py)

## Finding

On four of seven published optical spectra of Prussian blue particles, **adding even infinitely many positive relaxation times cannot reduce the worst multiplicative amplitude error** of one adjustable time. The other three spectra admit a strict improvement. The direction of the curvature of the reciprocal squared amplitude determines when adding a second time helps. A separate phase measurement constrains the explanation further.

The result concerns one error measure, a particular response family and seven selected panels. A minimum-error fit with one relaxation time does not establish one microscopic process. The data could reflect measurement noise, voltage normalization, optical transfer, contact or electrochemical dynamics.

## Data and assumptions

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* 13, 2316 (2022). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9051208/) · [Source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls) · [Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf). The authors describe diffusion and surface charging, derive an RC expression in Eqs. 1-5 and report Kramers-Kronig checks in Supplementary Figure 12. Our question concerns a narrower positive relaxation class. It makes no allegation of noncausality.

We use columns B-C of Figure2a and Figure2b, rows 2-21, and Figure3a-f, rows 2-16. We preserve exported frequencies, including the slightly displaced 5 and 10 Hz settings. Each panel is its own test. These are light responses of particles on indium tin oxide in aqueous potassium nitrate. Supplement §6 describes changing drive amplitudes to manage signal-to-noise ratio, then normalizing to 20 mV. We assume the resulting amplitudes are comparable across frequency and take positive phase lag as the negative of the tabulated phase. Phase is available only for Figure 2 among these examples. No independent measurement-error envelope was supplied for this analysis.

Let $f>0$ denote frequency in Hz. Write the optical transfer as $F(i f)$ where

$$
 F(s)=\int_{r>0} \frac{r}{r+s}\,d\mu(r),\qquad 0<\mu((0,\infty))<\infty .
$$

Here $\mu$ is positive and includes the unknown gain. At a single rate $r$ this gives the authors' first-order formula with $\tau=1/(2\pi r)$. The model assumes same-sign additive responses, a frequency-independent transfer from charge to light and a linear stationary small-signal experiment. A signed optical combination, separate filtering or variable electrode state can invalidate it.

## C65 · A finite test for whether more times help

At distinct increasing $x_i=f_i^2$ write $A_i>0$ for observed amplitudes and $z_i=A_i^{-2}$. Let $K$ be the smallest factor, interpreted as an infimum, such that each predicted amplitude lies between $A_i/K$ and $K A_i$. For $i<j<k$, let $L_{ik}$ interpolate $(x_i,z_i),(x_k,z_k)$ linearly. Define

$$
\begin{aligned}
B&=\max\left\{1,\ \max_{i<j}\left(\frac{z_i}{z_j},\frac{x_i z_j}{x_j z_i}\right),\
               \max_{i<j<k}\frac{L_{ik}(x_j)}{z_j}\right\},\\
D&=\max\left\{1,\ \max_{i<j<k}\frac{z_j}{L_{ik}(x_j)}\right\}.
\end{aligned}
$$

Omit empty maxima. **The single-time optimum has $K_1^4=\max(B,D)$. Every mixture has $K^4\ge B$. A second time improves the optimum strictly if and only if $D>B$.**

### Proof

By adjusting the gain, a single time is equivalent to finding a line $a+bx$ between $z_i$ and $K^4 z_i$ with $a,b\ge0$. Zero coefficients describe limits. The two pair bounds express nondecreasing response of this line and nonincreasing response after division by $x$. For a triple the allowable middle interval must intersect the interpolated interval, giving the two chord inequalities. These tests suffice by the planar half-plane form of Helly's theorem. Three data constraints are covered by the chord test. With a sign constraint, an inconsistent triple would already contradict a pair bound. Equivalently, intersect the intervals for the intercept as the nonnegative slope varies. Strictly positive coefficients are available with arbitrarily small additional tolerance.

For a positive mixture, $S(x)=|F(i\sqrt{x})|^2$ is a positive mixture of $1/(1+u x)$. Indeed, for any two positive inverse rates $v,w$, the real cross term is

$$
\frac{1+x v w}{(1+xv^2)(1+xw^2)}
 =\frac{v}{v+w}\frac1{1+xv^2}+\frac{w}{v+w}\frac1{1+xw^2}.
$$

Thus $1/S$ is increasing and $(1/S)/x$ decreasing. Its second derivative equals $-2\,\mathrm{Var}_x[u/(1+xu)]/S(x)$, where the probability measure reweights the mixing law by the kernel and normalizes. Concavity supplies the first chord bound. Equality on a binding chord forces a single time whenever the optimum is attained by positive finite rates.

Conversely, any finite positive sum $S(x)=\sum_j w_j/(x+a_j)$ with distinct $a_j>0$ is a squared magnitude of the stated kind. Its zeros are negative and strictly interlace its poles by strict decrease between successive poles. Replace each numerator and denominator factor $x+d$ by $s+\sqrt d$ and take the positive square root of the leading gain. Interlacing gives positive residues by evaluating each residue at its pole.

If $D>B$, an optimal line touches the upper limits at the two ends of a binding triple and the lower limit in the middle. Both coefficients must be positive, since a constant or a line through zero would then attain a pair bound. No upper contact can lie between two lower contacts, as this would make $B$ active. Choose $h,k>0$ in gaps so all lower contacts lie strictly inside $(h,k)$ and all upper contacts outside. Add to the line a sufficiently small positive multiple of

$$
 -\frac{(x-h)(x-k)}{x+d}
 =-x-\frac{hk}{d}+\frac{(d+h)(d+k)}{d}\frac{x}{x+d},\qquad d>0.
$$

Every contact moves strictly inward. The result has the form $a'+b'x+c'x/(x+d)$ with all three coefficients positive. Its reciprocal has two negative poles separated by the zero at $-d$ and positive residues. The preceding factorization constructs two positive relaxations. Finiteness of the observations gives strict improvement.

### Bounds beyond three points

We also bracketed the unrestricted optimum. On a selected set of $n$ squared frequencies choose $b=0$ or 1 and a polynomial $P$ with $2\deg P+b<n$. The partial fraction coefficients

$$
\lambda_i=\frac{(-x_i)^b P(x_i)^2}{\prod_{j\ne i}(x_j-x_i)},\qquad
\sum_i\frac{\lambda_i}{t+x_i}=\frac{t^b P(-t)^2}{\prod_j(t+x_j)}\ge0
$$

give $\sum_i\lambda_i S(x_i)\ge0$. Therefore $K^4$ is at least the sum of $|\lambda_i| A_i^2$ over negative coefficients divided by its counterpart over positive coefficients. We use a gridded linear program to propose alternating observations. Interpolating $P$ from its values on the positive indices makes the quotient a ratio of squared norms. A singular vector proposes roots. Decimal trial roots and residues are checked with fractions, yielding a lower bound over all rates and an upper bound from an explicit positive sum. No exclusion depends on the grid. The bounds agree to within 0.000001 in factor for all reported comparisons.

\newpage

## What the amplitude data say

The table gives approximate optimal factors. The last column counts deletions of one frequency that preserve equality of the two optima.

| Panel | Pair floor | Single time | All mixtures | No gain after deletion |
|---|---:|---:|---:|---:|
| 2a | 1.1134 | 1.1175 | 1.1175 | 19/20 |
| 3a | 1.8395 | 1.8396 | 1.8396 | 15/15 |
| 3b | 1.0453 | 1.0888 | 1.0459 | 0/15 |
| 3c | 1.2857 | 1.2857 | 1.2857 | 15/15 |
| 3d | 1.2280 | 1.2501 | 1.2358 | 1/15 |
| 3e | 1.1218 | 1.1234 | 1.1234 | 15/15 |
| 3f | 1.3177 | 1.7711 | 1.3583 | 0/15 |

[Deletion results](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_relaxation_deletions.csv). The changes in 3b and 3f survive all single deletions. The large discrepancy in 3a falls to 1.2633 on omitting the highest frequency. Over the overlapping range through 10.00021429 Hz the classification of every panel is unchanged. With the stricter common cutoff 2.5 Hz only 3b and 3c improve. These checks reuse points and cannot establish population prevalence.


\includegraphics[width=\linewidth]{spectra.pdf}

**Figure 2.** Coincident markers mean no improvement is possible, even over arbitrary distributions of positive relaxation times. All seven panels come from the same publication.

**Noise metric.** To check the influence of weak signals, we added a uniform absolute allowance $e$ in fractions of each observed peak, using peak-normalized $A_i$. Replace the reciprocal intervals by $[(A_i+e)^{-2},(A_i-e)_+^{-2}]$, using an infinite upper limit at zero. The pair and chord checks use the most favorable ends. For example, a chord between lower limits cannot exceed the middle upper limit. Dropping the opposite chord test gives a necessary mixture condition. Retaining both is exact for a single time in the closure. [Additive results](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_relaxation_absolute.csv) put the one-time errors at 2.19-5.02% of peak. Panel 3a, the worst by relative error, needs only 2.19% of peak. Under this metric a single time attains the mixture floor to within 0.000001 of peak for 2a, 3a and 3e. No calibrated noise model selects one metric.

\newpage

## C66 · Timing supplies an independent constraint on the model

The binding amplitude triple in 2a is 0.01, 0.5 and 40 Hz. At the optimum the only relaxation time is 2.635835 s. This follows from equality at the two endpoint bounds and strict concavity for a nondegenerate spectrum. This number optimizes worst-case amplitude agreement. Its predicted phase lag differs from 2b by up to **3.311°**. A free phase offset reduces this to 2.957°, a free offset and signed delay to 2.953°. For an affine phase adjustment the optimum is half the largest absolute deviation of an interior residual from the chord through two others, by the same three-constraint argument. These checks treat phases as consistently unwrapped.

### Joint test without fixing the number of times

For a finite positive sum, poles and zeros of $F$ interlace on the negative real axis. Form a band from each positive pole rate to the next zero rate, with the final band extending to infinity. Let $\xi$ be its union's indicator. Writing the phase lag in radians and taking a reference frequency $f_0$ gives

$$
\begin{aligned}
\phi(f)&=\int_0^\infty \xi(t)\frac{f}{t^2+f^2}\,dt,\\
\log\frac{|F(if)|}{|F(if_0)|}&=
\int_0^\infty \xi(t)\left(\frac{t}{t^2+f^2}-\frac{t}{t^2+f_0^2}\right)\,dt .
\end{aligned}
$$

Integrating one band yields the difference of the corresponding arctangents and log magnitudes of the two factors. Conversely any disjoint bands with strictly positive starts and a final infinite band give positive residues by interlacing. Limits of finite positive sums preserve bounds at all measured positive frequencies.

For observed lags $v_i$ and log amplitudes $y_i$, choose real weights $p,q$ with $\sum q_i=0$. If fitting an unknown phase offset and signed delay, also set $\sum p_i=\sum f_i p_i=0$. With amplitude factor $K$ and lag allowance $e$ in radians, a necessary condition is

$$
p\cdot v+q\cdot y \le
 e\sum_i |p_i| + \log K\sum_i |q_i|
 +\int_0^\infty\left[\sum_i\frac{p_i f_i+q_i t}{t^2+f_i^2}\right]_+dt .
$$

This support bound is sharp in the closure for each contrast. Select the positive intervals of the rational integrand, trim a possible start at zero and append a distant terminal band if needed. More generally any density between zero and one can be approximated on these finitely many integrable kernels by indicator bands matching cell averages, after truncating tails. The closed response set is therefore convex. Separation after adding the error box and nuisance subspace makes the family of all contrasts sufficient for feasibility in the closure, including pure amplitude tests with $p=0$. Closure need not guarantee a finite physical fit at equality.

[Calculation](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/scripts/optical_phase.py) · [Trial bands and weights](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/scripts/optical_phase_trials.json). We used a linear program over frequency intervals with densities between zero and one to propose contrasts and trial bands. Each partially occupied interval contributes a central band of the chosen width. Stored trials include a high terminal band where required. Replay enforces nuisance cancellation with fractions, isolates all positive roots of the rational kernel with SymPy, integrates sign intervals using 50-digit mpmath interval calculations and bounds root neighborhoods by width times a kernel bound. Feasible upper errors come from directly integrating the trial bands. Tests separately evaluate partial fractions and numerical quadrature. The brackets describe numerical model discrepancies.

| Allowed amplitude factor | Fixed phase reference | Free offset and delay |
|---|---:|---:|
| 1.1175 | 3.25016-3.25039° | 2.92896-2.92905° |
| 1.1200 | 2.72685-2.72686° | 2.30593-2.30595° |
| 1.1300 | 2.72685-2.72686° | 2.26163-2.26164° |
| 1.1500 | 2.72685-2.72686° | 2.21428-2.21429° |

At 1.15 the lower contrasts use **only phase**, so even unlimited amplitude error cannot lower either phase floor. The difference between 1.1175 and 1.12 shows that near the amplitude optimum, slight extra amplitude flexibility can materially change the best possible timing fit. The paper describes synchronized acquisition. The signed delay is a sensitivity parameter, with no inference that a delay actually occurred.

\newpage

## Prior work and decision

The screen covered [amplitude-only relaxation recovery](https://scispace.com/papers/recovery-of-distribution-of-relaxation-and-retardation-times-2yv8fynvrk), [positive exponential approximation](https://scispace.com/papers/chebyshev-approximation-to-data-by-positive-sums-of-5evyt9h27x), [Stieltjes reconstruction](https://scispace.com/papers/reconstructing-stieltjes-functions-from-their-approximate-2rpihlk3) and the [complete Bernstein representation](https://scispace.com/papers/bernstein-functions-theory-and-applications-1xeexh2387). The exponential representation applied to the reciprocal transfer underlies the phase formula. The elementary interlacing proof here avoids needing the full representation theorem. These were targeted indexed-reference checks. Priority for the exact improvement criterion, error bounds and optical application still requires comparison with earlier network synthesis and approximation results.

Repeat on independent particles with a measured noise floor at each frequency and simultaneous calibrated phase. Test frequency-dependent optical gain before assigning omitted dynamics to diffusion. The [contact study](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-controls/README.md) and [geometric study](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-depth/README.md) ask different questions of the same publication.

## Verification

The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transformed published measurements into original mathematical bounds and aggregate comparisons. No author endorsement is implied. The shared loader pins the original workbook SHA-256. Use Python 3.11+, NumPy, SciPy, xlrd 2.0.1, SymPy 1.14.0 and mpmath 1.3.0. Add --write to an analysis command to rebuild the tables.

~~~sh
host=https://pmc-oa-opendata.s3.amazonaws.com
curl -fL $host/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls -o /tmp/niu.xls
python3 projects/charging/scripts/optical_relaxation.py /tmp/niu.xls
python3 projects/charging/scripts/optical_phase.py /tmp/niu.xls
export NIU_WORKBOOK=/tmp/niu.xls
python3 projects/charging/tests/test_optical_relaxation.py
~~~


\clearpage

# How much of a Prussian blue charging depth is identified by optical intensity?

**C67-68 · 28 December 2026 · Exploratory reanalysis.** [Analysis plan](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/optical-depth/PLAN.md)

An intensity-dependent shell model captures a trend across 29 published fractions. Under a cubic size calibration, withholding one particle at a time gives a mean absolute error of **0.83 percentage points** for a fitted common depth versus **1.60** for a constant fraction. Yet the same prediction errors can correspond to different depths. With no absolute calibration, even the most favorable ordering of sizes by recorded intensity requires **1.345 percentage points** of uniform fraction allowance to admit one common depth. If the fractions are exact, the largest apparent depth must instead be at least **1.505 times** the smallest in a six-face cube model. These are conditional consistency limits. The records do not identify a unique physical thickness.

## What was measured

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* **13**, 2316 (2022), [open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9051208/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes here comprise new geometric calculations, model comparisons and sensitivity bounds. Only aggregate results are included.

The study examined selected Prussian blue nanoparticles on indium tin oxide in 0.5 M potassium nitrate. The authors interpreted the decline in the fitted surface contribution with increasing size as consistent with about two unit cells. We take the reported fractions as inputs. We make no independent assessment of their underlying spectral fits. The sodium system and fitted circuit quantities in [C63-64](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/manuscripts/particle-kinetics/README.md) are distinct.

[Source audit](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_depth_audit.csv)

* Figure3g and Figure3h, B2:C30, contain **29** distinct, exactly aligned scattering intensities $I$ despite the article and caption referring to 30 particles. The available values of $f=Q_s/Q_t$ are fractions spanning 4.85-14.36%. We analyze all available rows and cannot resolve the count discrepancy.
* Supplementary Figure20, B2:C13 and F2:G13, pairs 12 identical intensities across the two panels. Supplement §13 defines $r=\sqrt{S/\pi}$ nm from projected SEM area $S$. The equal-area square edge is $d=\sqrt{\pi}r$. The workbook supplies $r$ in panel g and a column labeled $r^3$ in nm³ in h. We follow the workbook and caption lettering for h, the lower right plot in Supplementary Figure 20. Taking cube roots agrees within $10^{-5}$ nm in eight rows. In Excel rows 5, 11, 12 and 13 it gives **6, 8, 7 and 4 nm more**, respectively, to the nearest nm. The largest cubic discrepancy is 22.91%. We keep both versions without choosing which entry is correct.
* Eleven calibration intensities match Figure 3 values within 0.05 intensity units (IU), with unique matches in both directions. This tolerance reflects apparent reporting precision. Matching brightness does not establish particle identity. With that tolerance 22 of 29 intensities lie inside the full calibration range.
* Optical $Q_t$ is also in IU. Its ratio to $I$ ranges from 0.0181 to 0.0640. Leave-one-out errors for predicting $Q_t$ average 15.28 IU by least squares through zero, 13.71 with intercept and 21.92 for the training mean. Scattering helps predict the total signal, but exact proportionality fails. The optical ratio shares the fitted denominator. These are neither independent charge measurements nor electrical capacities in coulombs.

## C67 · Scale and geometry

[Calibration, dispersion and prediction errors](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_depth_parametric.csv)

Fit $I=k r^3+b$ by least squares, primarily with $b=0$, then invert. On 20g this gives inferred square edges of **78-238 nm**. This projected-area construction does not reproduce the paper's quoted 100-360 nm size span. Actual height and longest side need not equal $d$. Withholding each calibrator in turn, the mean and maximum absolute relative radius errors are 5.74% and 27.29% on g, 8.03% and 24.89% on h. An affine fit on h has intercept 111.41 IU and no positive inverse for the dimmest particle. We report the failure and omit that fit's downstream scores.

Assume homogeneous charge per volume, complete participation of a layer of thickness $t$, and a cube of edge $d$. Write $z=t/d$ and $x_+=\max(0,x)$. The six-face volume fraction is $F(z)=1-(1-2z)_+^3$. Compare the thin approximation $\min(1,6z)$ and a blocked substrate face giving $1-(1-2z)_+^2(1-z)_+$. One unit cell is 1.02 nm. For each held-out intensity, remove its possible calibration match too. Compare a fixed cell count with the median of depths inferred on the other 28 and with the median of their fractions. The data already informed the published two-cell hypothesis. This is internal prediction error, without independent validation.

| Origin fit and geometry | Median [range] in cells on all rows | MAE 1 cell | 2 cells | 3 cells | Median depth |
|---|---:|---:|---:|---:|---:|
| g, six | 2.370 [1.785-3.175] | 4.40 | 1.28 | 1.95 | 0.829 |
| h, six | 2.448 [1.844-3.279] | 4.50 | 1.44 | 1.69 | 0.829 |
| g, thin | 2.305 [1.756-3.055] | 4.36 | 1.20 | 2.27 | 0.868 |
| g, five | 2.841 [2.141-3.804] | 4.94 | 2.26 | 0.93 | 0.828 |

Errors are percentage points (pp). The primary fitted depths have interquartile range 2.180-2.609 cells, with 19 of 29 between 1.5 and 2.5 cells. Restricting scores to the 20 targets inside their own training calibration span gives MAE 0.821 pp for median depth, 1.531 for exactly two cells and 1.396 for constant fraction.

The origin fit rescales every $d$ and every inferred $t$ by the same $k^{-1/3}$, so the median-depth predictions agree **algebraically** across g and h. Blocking one face nearly preserves prediction error while changing which integer depth scores best. As another exact counterexample, set a common depth to the largest primary apparent depth and let only a fraction $p_i$ of that shell contribute to $Q_s$, retaining the same total inventory. Taking $p_i=f_i/F(t/d_i)$ fits all rows with $0.570$ to $1$ participation after rounding. This is an alternative explanation with one free parameter per particle.

Geometry matters even for the 215 by 215 by 200 nm example in Supplement §9. At 7.2%, its printed thin-layer area $4(215)^2+2(215)(200)$ gives 2.409 cells. The cuboid surface area $2(215)^2+4(215)(200)$ gives 2.468. Removing edge and corner overlap by solving $1-\prod_j(1-2t/d_j)=0.072$ gives 2.529. Roughness and access remain unmeasured.


\includegraphics[width=\linewidth]{depth.pdf}

**Figure 3.** The thin lines span all 29 inferred depths under the origin fit to Figure 20g. The vertical line marks two unit cells. Labels show medians.

\newpage

## C68 · Sharp error budgets without a power law

[Monotone calibration results](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_depth_nonparametric.csv)

Let $d(I)>0$ be any nondecreasing function. A common positive $t$ requires nonincreasing $f$. For independent errors of magnitude at most $e$ on fractions, the sharp order-only tolerance is

$$
e_0=\tfrac12\max_{I_i\le I_j}(f_j-f_i)_+.
$$

Both orders apply at ties. A largest reversal of 2.69 pp implies $e_0=1.345$ pp, still at least 1.2175 pp after the most favorable single deletion. A common fraction needs 4.755 pp. Without size anchors any feasible depth can be rescaled arbitrarily.

For calibration edges $[a_j,b_j]$ at intensities $X_j$, allow independent changes to $[(1-s)a_j,(1+s)b_j]$. Use point values from g or h or the entire interval between them. The calibration alone requires

$$
s\ge \max_{X_j\le X_k}\frac{(a_j-b_k)_+}{a_j+b_k}.
$$

This costs **3.421%** for g and **6.277%** for h. Define $L_i$ as the largest adjusted lower edge at or below $I_i$, default zero, and $U_i$ as the smallest adjusted upper edge at or above $I_i$, default infinity. Put $Z(f)=[1-(1-f)^{1/3}]/2$. For the tested budgets $f_i+e<1$. Given calibration feasibility and $e\ge e_0$, the exact depth interval in nm is

$$
A(e)=\max_i L_i Z((f_i-e)_+)\ \le t\le\
B(e)=\min_i U_i Z(f_i+e).
$$

**Proof.** Each fraction restricts its edge to $[t/Z(f_i+e),t/Z((f_i-e)_+)]$, with division by zero giving infinity. Every lower edge must be at most every later or tied upper edge. Calibration pairs give the radius test, fraction pairs give $e_0$ and mixed pairs give $A,B$. Conversely the largest lower bound up through each intensity constructs an ordered solution. The interval expands with $e$, so bisection finds the minimum error. For fixed $t$, take the largest of $e_0$, $f_i-F(t/L_i)$ and $F(t/U_i)-f_i$ over rows, with fraction one at zero edge.

| Calibration and radius allowance | Best common error, pp | Exactly 2, pp | Exactly 3, pp | Feasible cells at 2 pp |
|---|---:|---:|---:|---:|
| g ±5% | 1.722 | 3.911 | 3.054 | 2.473-2.653 |
| g ±10% | 1.345 | 3.460 | 2.531 | 2.343-2.779 |
| h ±10% | 1.505 | 4.030 | 2.524 | 2.510-2.812 |
| Interval ±10% | 1.345 | 3.460 | 2.524 | 2.343-2.812 |

Here we treat matched intensities as tied. Keeping the two workbook intensity columns separate changes the first minimum to 1.537 pp. Under g ±5%, even the most favorable single fraction deletion with anchors retained leaves 1.622 pp. These are stress tests. No statistical confidence is attached to either allowance. A lower worst-case error for exactly three cells here can coexist with a lower mean error for two in C67 because both the calibration class and the loss function change.

\newpage

### Two additional sensitivity tests after scoring

Allow particle depths in $[t,Kt]$. Replace only the upper edge in each fraction box by $Kt/Z((f_i-e)_+)$. The same ordered comparisons give the sharp minimum

$$
K_{\min}=\max\left(1,\frac{A(e)}{B(e)},
\max_{I_i\le I_j}\frac{Z((f_j-e)_+)}{Z(f_i+e)}\right).
$$

Indeed $A(e)/K\le t\le B(e)$ suffices with the pair inequalities, and each selected edge admits a depth by continuity. With exact fractions this requires 1.505-fold spread from order alone or 1.595-fold under g ±5%. With 1 pp allowance the latter falls to 1.206. Such apparent variation could reflect geometry or participation.

[Intensity uncertainty](https://github.com/JaredVogler2/Battery_Agent/blob/c805b4d7f5137050aa6531a62edeb511badf6149/projects/charging/results/optical_depth_intensity.csv) can weaken even the order-only claim. Without anchors let intensities vary independently over $[l_i,u_i]=I_i[1-v,1+v]$. Retain only pairs $u_i\le l_j$ in the reversal formula, always including zero. This is sharp. A continuous nonincreasing fraction curve must reach at least $f_j-e$ at $l_j$ and at most $f_i+e$ at $u_i$. The pair inequalities suffice by taking suffix maxima of the lower constraints at all endpoints, clipping within the observed fraction range, then interpolating. Each rectangle intersects that curve. Inverting it via $Z$ gives ordered sizes. The threshold stays 1.345 pp through ±5% intensity error and drops to 0.645 pp at ±10%. To fit exact fractions the infimum intensity allowance is 30.987%, falling to 5.386% at 1 pp. A conflicting pair whose endpoints merely touch still imposes the order.

## Decision and replay

Retain the size trend as a useful empirical predictor. Resolving physical depth requires paired three-dimensional geometry, accessible face area, independent charge information and repeat uncertainty for the same particles. Reconcile the two size exports and particle IDs before assigning a narrow range to a material. These analyses establish no causal effect of shrinking particles or cell-level performance improvement.

Run from the repository root with Python 3.10+. The optional source replay uses xlrd 2.0.1. It checks four aggregate CSVs by default. Add the write flag only to regenerate them. Tests include direct size inversion, ordered box comparisons and a small exhaustive permutation check of intensity uncertainty. Bisections use 60 iterations in floating point. Printed decimals support replay, without implying experimental precision.

~~~sh
python3 -B projects/charging/tests/test_optical_depth.py
host=https://pmc-oa-opendata.s3.amazonaws.com
curl -fL $host/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls -o /tmp/niu.xls
python3 -B projects/charging/scripts/optical_depth.py --workbook /tmp/niu.xls
export NIU_WORKBOOK=/tmp/niu.xls
python3 -B projects/charging/tests/test_optical_depth.py
~~~

The script checks workbook SHA-256 \newline{\small\texttt{65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b}}. Geometry and text were checked against the [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf) (SHA-256 \newline{\small\texttt{3e7e2d6f43422fc21c422223a7dfa51451eeca46771835ef411a354e5db5a968}}) and [article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/PMC9051208.1.xml) (SHA-256 \newline{\small\texttt{04581aaeb90abf4b0a7eec4ab1ab3eea7e0201dbeea755f511653b96e4c21c6b}}).
