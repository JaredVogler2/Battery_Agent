# A phase measurement to distinguish resistance changes in one particle

**C71–72 · 28 December 2026 · Exploratory prediction from optical amplitude data**

[Plan](PHASE-PLAN.md) · [Initial contact comparison](README.md) · [Computation](../../projects/charging/scripts/contact_phase.py) · [Tests](../../projects/charging/tests/test_contact_phase.py)

**Scope update from C73–78.** The separation below requires the stated real-capacitance model or a separately bounded loss. [Two passive circuits](../contact-identification/) agree exactly at both proposed frequencies despite a fourfold difference between their resistance ratios. [Finite diffusion](../contact-diffusion/) gives different bounds. Calibrate the loss mechanism before using phases to classify resistance changes.

## Prediction to test

For the same Prussian blue particle before and after drying, does the effective series resistance change by a factor of at most five, or at least twenty? Under the circuit and error assumptions below, the published *amplitudes* permit both explanations. Their predictions for the change in optical phase lag at **0.4 Hz** differ by more than **17.50°**.

| Weak / enhanced resistance | Enhanced lag at 0.4 Hz | Weak minus enhanced lag |
|---|---:|---:|
| 1–5 | At least 26.29° | At most 41.67° |
| 20 or higher | At most 19.71° | At least 59.17° |

These bounds allow absolute amplitude errors of 5% of each spectrum's own peak. At 0.4 Hz one cycle takes 2.5 seconds, so the predicted gap is equivalent to **over 0.121 seconds**. This is a phase difference expressed in time units for a sinusoid. It is not a propagation time.

**No phase measurement for this comparison is given in the workbook.** The gap would separate these two ranges if the absolute error on the measured lag difference were below 8.75°, or conservatively below 4.37° on each lag separately. Those are design targets, not precision claims. A measurement between the two predictions could favor an intermediate ratio or call the model into question. No classification of the actual particle follows yet.

## Source and scope

[Niu et al., Nature Communications (2022)](https://doi.org/10.1038/s41467-022-30058-4), [Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf), §§11–12, and [Source Data](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls), Supplementary Figure19, C2:D17 and F2:G17. [C69–70](README.md) documents units, attribution and normalization. This analysis transforms those 16 paired amplitudes into frequency-specific phase bounds. The paper describes an approximately twentyfold decrease in the particle resistor after vacuum drying. The fitted resistor can include both contact and charge transfer. The [main-figure phase series](../optical-relaxation/) cannot be substituted for either missing phase trace.

The two ratio families and tolerance were selected after observing amplitude fits and before computing phase bounds. We considered all 16 measured frequencies and selected the strongest separation retrospectively. The 3%, 7.5% and 10% stresses were specified in the plan. We added a dissipation sensitivity after the primary calculation.

## C71 · Constant capacitance changes the answer

Let $X$ denote enhanced contact after drying and $Y$ weak contact before drying. Use independent positive optical gains. At frequency $f_i$, let each true amplitude lie in a band $[l_i,h_i]$ around its reported value, after dividing by its own condition's observed peak. Under a single resistance $R$ and capacitance $C$ per condition, write $T=(2\pi RC)^2$. A single positive gain exists exactly when

$$
\max_i l_i^2(1+f_i^2 T)\le\min_i h_i^2(1+f_i^2 T).
$$

Every pair of lines gives a half-line for $T$. Intersecting these with the nonnegative axis yields the feasible interval. For **common constant** $C$, the resistance ratio $r=R_Y/R_X=\sqrt{T_Y/T_X}$ lies between the two extreme quotients. Allowing separate constant capacitances turns this into a bound only on the ratio of time constants.

| Absolute allowance per peak | Smallest ratio | Largest ratio |
|---:|---:|---:|
| 3% | 3.320 | 3.806 |
| 5% | 2.515 | 4.851 |
| 7.5% | 2.005 | 6.640 |
| 10% | 1.596 | 9.350 |

[Computed intervals](../../projects/charging/results/contact_phase_fixed.csv). A ratio of one requires approximately 14.85% of peak, and a ratio of twenty approximately 15.16%. This strong restriction depends on holding capacitance constant. [C70](README.md) permits a different common real capacitance at every frequency. Its ratio at 5% has infimum 2.389 and no finite upper bound. This analysis does not reconstruct the authors' fitting procedure.

## C72 · Keep capacitance free across frequencies

Retain positive real gains $g_X,g_Y$, frequency-independent resistances and common positive $C_i$ at each frequency. Assume optical intensity follows stored charge with a common phase reference. Let $p_i=(f_i X_i)^{-2}$ and $q_i=(f_i Y_i)^{-2}$ for adjusted amplitudes. The resulting intervals are denoted by minus and plus superscripts. Infinite upper endpoints are permitted. [C70](README.md) gives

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

At fixed $k_i$ the difference increases with $r$. For fixed $r$ it peaks at $k_i=r-1$. For the low-ratio family maximize at $r=5$, clipping 4 into the allowed $k_i$ interval. For the high family minimize at $r=20$, testing both ends after clipping to $[0,399]$. If the range extends past 399 use zero as a conservative lower bound. At unity the difference vanishes. At 0.4 Hz and 5% the unrestricted $k_i$ interval is approximately 4.709–45.349. A common instrumental phase offset and delay cancel in the paired difference at one frequency. A change in optical transfer or clock alignment between acquisitions would not cancel.

[All frequencies](../../projects/charging/results/contact_phase_windows.csv) · [Paired deletions](../../projects/charging/results/contact_phase_deletions.csv)

| Peak allowance | Best sampled frequency | Guaranteed gap at that frequency |
|---:|---:|---:|
| 3% | 0.4 Hz | 24.94° or more |
| 5% | 0.4 Hz | 17.50° or more |
| 7.5% | 0.2 Hz | 10.71° or more |
| 10% | None certified | Inconclusive |

At 5% the 0.2 Hz difference bounds are 41.70° from above for the smaller ratio and 59.06° from below for the larger one. Delete each **other** frequency pair, recompute the peaks, and retain the target amplitudes. Across these 15 deletions for each target, the gap stays above 16.37° at 0.4 Hz and 16.24° at 0.2 Hz. This is internal sensitivity. It does not test transfer to a different particle. The maximum constant-capacitance ratio can reach 6.49 among deletions, so five is a chosen comparison boundary rather than a universal limit.

### Loss and scope of the prediction

Real $C_i$ varying independently is a pointwise description. It need not form a causal circuit across all frequencies. To examine common dissipation, add $\eta_i R_X$ in series in both conditions, with $0\le\eta_i\le m$, retaining a common reactive impedance and optical proportionality to integrated current. The effective ratio becomes $(r+\eta_i)/(1+\eta_i)$. The intercept becomes $b_i=b(1+2\eta_i/(r+1))$. For $r\ge20$, relax to $b\le b_i\le s b$, $s=1+2m/21$. Divide the lower intercept constraints by $s$ and use $s b_+$ in the upper ratio bound. Use $(20+m)/(1+m)$ as the lower effective ratio. For $r\le5$ use the universal difference ceiling $\arcsin(4/6)$, about 41.81°.

[Loss sensitivity](../../projects/charging/results/contact_phase_loss.csv). With 5% amplitude error and $m=0.5$, the guaranteed gap remains above 10.42° at 0.4 Hz and 14.13° at 0.2 Hz. For $m=1$, 0.4 Hz becomes inconclusive while 0.1 Hz retains over 10.18°. This relaxation can lose separation before the models actually overlap. Separate reactive changes, parallel losses and condition-dependent optical phase shifts are outside these bounds.

## Independent check

Use new particles and record paired amplitudes **and** phases at the same settings before and after the contact change. Fix 0.4 and 0.2 Hz before seeing outcomes, calibrate phase drift, repeat unchanged controls and estimate the error model. Recompute the bounds from each particle's amplitudes before revealing its phases. Report all outcomes, including particles whose amplitude constraints already exclude a family or whose intervals overlap. The 17.50° value belongs to the original amplitude record.

~~~sh
export NIU_WORKBOOK=/tmp/niu.xls
python3 projects/charging/scripts/contact_phase.py "$NIU_WORKBOOK"
python3 projects/charging/tests/test_contact_phase.py
~~~

Use the [workbook and verification steps](README.md) from C70. The script checks four aggregate files. Its interval calculations use fractions on exported decimals, with square roots and angles evaluated in floating point. The independent programs require NumPy and SciPy.
