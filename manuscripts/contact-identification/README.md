# When the same optical signal permits two different resistances

**C73–76 · 28 December 2026 · Methods study and single-particle case**

[Plan](PLAN.md) · [Mathematical proofs](bounds.md) · [Source audit](../contact-provenance/) · [Finite diffusion](../contact-diffusion/) · [Earlier prediction](../optical-controls/phase.md)

**[Finite electrical test, C103–105, C107](../contact-band/)** · Two frequencies can now test the large-ratio explanation without a lower rate cutoff. The result needs a ceiling on rates, an independent constraint on the unresolved real impedance or a limit on total dispersion.

## Finding

Can timing tell whether a particle's resistance fell fivefold or twentyfold? Two passive circuits give **exactly the same complex response at 0.2 and 0.4 Hz** in both conditions. Each also fits all 32 published amplitudes within 5% of the corresponding observed peak. The two circuits use only two additional relaxation times each. The earlier predicted phase gap depends on the assumed loss mechanism.

There is still a constraint on the particle. Under a common finite distribution of passive relaxations, every twentyfold or larger interpretation requires the effective series capacitance in the slow limit to exceed **7.2169745 times** its fast limit. A circuit with one relaxation comes within 0.0000002 of this lower bound. Independent electrical measurements could test this prediction.

These are results about what the measurements can distinguish. No paired phases were reported for the comparison, and no particular circuit has been established for the particle.

## Experiment and model

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* **13**, 2316 (2022). See [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf) §§11–12 and [workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls), Supplementary Figure19, C2:D17 and F2:G17. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transform reported amplitudes into circuit examples and inequalities.

Use all 16 frequencies from 0.01 to 10 Hz for a Prussian blue particle in the potassium study. Let $X$ indicate enhanced contact after vacuum drying and $Y$ weak contact before drying. Divide each arm by its observed maximum and allow absolute error $e$ on each normalized entry. Clip lower bounds at zero. The main allowance $e=0.05$ and three stresses are sensitivity choices. There is no measured noise distribution here. The [source audit](../contact-provenance/) distinguishes the fitted time ratio near 3.6 from the authors' reported resistance ratio near 20.

Set $s=if$ with $f$ in Hz. Absorb $2\pi$ into the scale and normalize the coefficient of the blocking capacitor to one. Write

$$
Z_j(s)=R_j+\frac{1}{s}+\int_{(0,\infty)}\frac{d\mu(t)}{s+t},
\qquad H_j(s)=\frac{g_j}{sZ_j(s)},\qquad r=\frac{R_Y}{R_X}.
$$

Assume linear response, $R_Y\ge R_X>0$, constant positive optical gains $g_j$, and a common finite nonnegative measure $\mu$. Light tracks integrated current. A mass $w$ at rate $t$ represents a parallel resistor and capacitor in series with the other elements, with time constant $1/(2\pi t)$. The common term has no constant series resistor. The residual resistance $R_j$ is the high-frequency limit and may include charge transfer. The scale does not give ohms without calibration.

Define $W=\int d\mu$ and $J(f)=-f\,\mathrm{Im}\,Z_j(if)$. The effective series capacitance $C_s$ is proportional to $1/J$. Then

$$
J(f)=1+\int\frac{f^2}{t^2+f^2}\,d\mu(t),\qquad
\frac{C_s(0^+)}{C_s(\infty)}=1+W.
$$

The limits follow by dominated convergence. $W$ measures dispersion of inverse capacitance. It does not measure energy delivered by a battery. The two arms share storage within each explanation. The competing explanations may have different storage spectra.

## C73 · Exact agreement at the proposed frequencies

Choose the same gains and the same resistance difference $R_Y-R_X$ in competing explanations. Lower both resistances by $\Delta$ to reach ratio 20 from the smaller ratio. Use the [alternating residues](bounds.md) to offset that change with positive relaxations at specified frequencies. Rational arithmetic checks equality of both complex denominators and every amplitude interval.

| Frequencies matched exactly | Ratios | Modes per circuit | Largest error, % of peak | $W$ at smaller / larger ratio |
|---|---:|---:|---:|---:|
| 0.4 Hz | 5 vs 20 | 1 | 4.951 or less | 3.09 / 11.94 |
| 0.2 and 0.4 Hz | 5 vs 20 | 2 | 4.951 or less | 4.38 / 22.19 |
| All 16 | 3.6 vs 20 | 16 | 4.293 or less | 4.53 / 1,296,548 |

[Examples](../../projects/charging/results/contact_matching_fits.csv) · [Predicted lags](../../projects/charging/results/contact_matching_phase.csv)

In the two-frequency example the smaller-ratio circuit has $R_X=7.21410$, $R_Y=36.07050$. The larger-ratio values are $28.85640/19$ and 20 times that. Both use gains 1.044390 and 1.050494. The four rates in ascending order are 0.093188, 0.245529, 0.591043 and 2.19771 Hz. The odd positions belong to the smaller ratio. Both circuits predict the same weak minus enhanced lag, **19.74° at 0.2 Hz and 18.97° at 0.4 Hz**. Even reading the individual phases perfectly at these two frequencies would leave this pair tied.

The last example needs an extreme 100 kHz mode. It proves a possibility in the model class. It provides no evidence that such a mode is present. Convex interpolation of the two impedance models in that row preserves all complex samples and realizes every intermediate ratio. Other phase data could rule out both examples.

## C74 · What does it cost to hide a resistance change?

At distinct frequencies $f_i$, with common gains across explanations and identical blocking coefficients, exact agreement requires

$$
W_{\rm high}\ \ge\ \Delta\left(\sum_i\sqrt{2(a+\sqrt{a^2+f_i^2})}\right)^2
$$

if all rates are at least $a\ge0$. The coefficient is sharp for interpolation alone. When $a=0$, strictly positive rates approach the infimum. With that endpoint the costs per unit shift are **0.8** at 0.4 Hz, **2.3314** for the pair and **550.1081** for all 16. For the last row's particular shift the required strength is at least 7,122.45 before imposing any amplitude data. This bound depends on the absolute shift, which a ratio alone does not determine.

[Rate dependence](../../projects/charging/results/contact_matching_limits.csv) · [Noise checks](../../projects/charging/results/contact_matching_noise.csv). Exact matching is sensitive to noise. Suppose the complex impedance difference is at most 1% of the resistance shift at every frequency. Applying a bound to eight well-separated readings still forces $W_{\rm high}/\Delta\ge114.706939$. Using all 16 at once in the same inequality gives only zero. This is a weakness of that particular inequality. Keeping extra data never enlarges the feasible set. The 1% here refers to impedance disagreement between models, distinct from the 5% optical allowance.

## C75 · What do the amplitudes alone require?

Allow every positive finite spectrum and free gains. Minimize $W$ subject to $r\ge20$ and the measured amplitude intervals. The first column of bounds excludes **every** spectrum up to that value. The next gives one feasible spectrum at $r=20$.

| Peak allowance | Excluded through $W$ | Feasible $W$ | Modes in example |
|---|---:|---:|---:|
| 3% | 9.4 | 14.73342381 | 2 |
| 5% | 6.2169745 | 6.216974677665 | 1 |
| 7.5% | 3.7719943 | 3.771994411352 | 1 |
| 10% | 1.7807820 | 1.780782135951 | 1 |

[Bounds](../../projects/charging/results/contact_storage_cost.csv) · [Proof parameters](../../projects/charging/results/contact_storage_proof.csv) · [Example phases](../../projects/charging/results/contact_storage_lags.csv)

At 5% the example has $R_X=2.783720254132$, rate 0.628830119021 Hz and gains 0.985767625355 and 1.256906363871. The 0.4 Hz lag difference is 29.04°. The proof uses only four frequencies for the exclusion and all 16 for feasibility. The extra digits quantify the mathematical bracket on the exported decimals. They do not represent experimental precision. The wider 3% interval remains unresolved.

## C76 · A way to challenge the twentyfold interpretation

Obtain independent bounds $0<a\le t\le b$ on the relevant rates and measure reactive impedance on that particle. At $f_L\le a/k$ and $f_H\ge kb$ with $k>1$, each kernel in $J$ is at most $1/(1+k^2)$ at the low end and at least $k^2/(1+k^2)$ at the high end. Under relative error at most $\eta$ in each reading,

$$
\frac{\widehat J(f_H)}{\widehat J(f_L)}
\ge\frac{1-\eta}{1+\eta}
\frac{1+W k^2/(1+k^2)}{1+W/(1+k^2)}.
$$

The right side increases with $W$. With $k=5$, $\eta=0.02$ and the 5% optical allowance, **a measured ratio below 5.41049 would exclude every $r\ge20$** under these assumptions. For $k=10$ the threshold is 6.47617. Multiply each negative imaginary impedance by its own frequency before taking the ratio. A larger result alone cannot confirm a resistance ratio.

[Measurement scenarios](../../projects/charging/results/contact_storage_window.csv). Check phase calibration, blocking behavior, background and whether both conditions have the same $J$. A common multiplicative instrument scale cancels. A whole cell can include unrelated impedances. This test needs a particle-specific measurement or a validated separation. Without independent rate limits a very fast mode can mimic a resistor over a finite band. The [homogeneous diffusion models](../contact-diffusion/) have infinite total spectral strength and require their own analysis. If drying changes capacity, optical dynamics or diffusion, revisit all shared-response assumptions.

## Reproduce

See the [proof and verification instructions](bounds.md) and [prior-work assessment](../../research/prior-work.md). The sharp constant may have precedents in rational approximation with prescribed poles. The main applied result pairs exact agreement with a separately checkable lower bound on dispersion. These are retrospective model tests. The proposed electrical comparison has not been performed.
