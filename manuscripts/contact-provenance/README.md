# Which contact ratio can be read from the published curves?

**C79–80 · 28 December 2026 · Exploratory audit of an optical impedance control**

[Plan and extension](PLAN.md) · [Analysis](../../projects/charging/scripts/contact_provenance.py) · [Tests](../../projects/charging/tests/test_contact_provenance.py) · [Image alignment](../../projects/charging/results/contact_provenance_alignment.csv) · [Fit parameters](../../projects/charging/results/contact_provenance_fits.csv) · [Pixel sensitivity](../../projects/charging/results/contact_provenance_bounds.csv) · [Capacitance bounds](../../projects/charging/results/contact_provenance_retention.csv)

## Decision

The public measurements reproduce the displayed fits closely. The ratio visible in the fitted lines is about **3.6 in characteristic times**. Niu et al. report about **20 in particle resistance** for the same before/after comparison. The distinction matters. Equal, frequency-independent capacitances would make those ratios equal. Other capacitance assumptions can yield the same plotted magnitudes at a resistance ratio of 20.

There is a quantitative way to test one such explanation. Allow a common real capacitance to vary freely with frequency and permit independent optical gains. At 5% of each observed peak, a resistance ratio of at least 20 requires **at most 16.3%** of the 0.01 Hz capacitance to remain at 1 Hz. Independent evidence of at least half remaining would cap the resistance ratio at **9.82**. Both limits are sharp within this amplitude model. They need no digitization or fitted curves.

Keep the source estimate as an attributed result. For independent use of a numerical resistance ratio, seek the original fit parameters, amplitudes before normalization, calibration and information about storage versus frequency. Additional dissipative components can change the inference. No claim about an error by the authors or an electrode-scale benefit follows.

## Public record

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* (2022). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9051208/), Eqs. 1–4. Article license [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This audit converts amplitudes and raster positions into new aggregate results. No source images, review text or raw data are reproduced. No author endorsement is implied.

* [Supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf) section 11, printed p. 16, Figure 19, and [peer review file](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM2_ESM.pdf) PDF pp. 27–28, response to question 5, Figure R15, describe the same individual Prussian blue particle before and after vacuum drying. Both report an approximately twentyfold decrease in $R_{\rm NP}$ and label the responses normalized. The review response refers to supplementary section 11. These are two presentations of one comparison. The particle resistance may include interfacial contact and charge transfer.
* [Workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls), sheet `Supplementary Figure19`, rows 2–17, columns C/D for enhanced contact $X$ and F/G for weak contact $Y$. Retain the exact exported frequencies including 1.99566085069691 Hz. The sheet labels amplitudes in intensity units. Their values agree with the normalized display. No unnormalized pair of amplitude scales, two resistance values or fitted curves are given in these columns.
* Supplement sections 12 and 14 give the circuit and an optical calibration based on the Fig. 1c particle and an assumed complete conversion. That calculation cannot by itself restore the two S19 normalizing divisors. We found no pair of division factors or resistance-fit records in the S19 or R15 descriptions. We do not assume that the Fig. 1c particle is the S19 particle.

## C79 · Reconstructing the plotted fits

Use the magnitude of a single pole, motivated by Eq. 4 with constant positive capacitance $C$ and frequency-independent positive optical gain $g$. Write the divisor used to plot each series as $N$. Then

$$
A(f)=\frac{H}{\sqrt{1+(f/f_c)^2}},\qquad
H=\frac{gC}{N},\quad \tau=RC=\frac{1}{2\pi f_c}.
$$

Fit each arm by unweighted least squares in displayed amplitude. At each trial frequency eliminate $H$ by projection onto the unit-height curve. Bracket sampled derivative crossings on a 0.05-decade grid from $10^{-4}$ through $10^2$ Hz and refine by bisection. Repeat at fixed $H=1$. This is a reconstruction. The authors' exact fitting weights, normalization process and parameter constraints are unknown. $f_c$ here denotes the half-power frequency of this pole, distinct from an intersection of asymptotic regimes.

| Data fitted | $H_X,H_Y$ | $f_X,f_Y$ in Hz | $\tau_Y/\tau_X=f_X/f_Y$ | Ratio with unit heights |
|---|---:|---:|---:|---:|
| Workbook | 1.000, 1.001 | 0.0669, 0.0187 | 3.57 | 3.56 |
| S19 central trace | 1.000, 1.001 | 0.0668, 0.0187 | 3.56 | 3.56 |
| R15 central trace | 1.000, 1.001 | 0.0666, 0.0187 | 3.56 | 3.56 |

The workbook fit gives 2.38 and 8.49 s. Its largest absolute residuals are 0.032 and 0.024 in normalized amplitude. Conversely the S19 line fits predict the 16 measurements in each arm with root mean square errors of 0.017 and 0.015. Fitting the workbook directly predicts the S19 line centres within 0.7 pixel at every retained column and R15 within 1.8 pixels. A different scalar normalization can change $H$ without changing a free-height time estimate.

### Raster check and precision

Extract native RGB and apply the separate PDF soft mask. Use zero-based pixel centres from the upper left. S19 is PDF page 18, object 125, 693 × 483 pixels. R15 is page 28, object 78, 708 × 490. Approximate 0.01 and 10 Hz tick centres are 147 and 665.5 for S19, 149 and 673.5 for R15. Unit and zero amplitude are rows 18.5 and 393.5 for S19, 19.5 and 399.5 for R15. Interpolate log frequency and linear amplitude.

Use blue minus red for enhanced and the opposite for weak. Require a difference of at least 90 on the 0–255 scale after masking. All 32 projected workbook positions in S19 and 30 in R15 have ink of the expected colour within four pixels in each coordinate. The two exceptions are weak-contact R15 at 4 and 8 Hz in the compressed tail. Overlapping points, lines and JPEG colours limit this check. Proximity cannot authenticate individual dots.

Scan from 47 pixels left of the 0.01 Hz tick up to 1 Hz, excluding columns within six pixels of a workbook frequency and masking the legend. Use the midpoint of the top and bottom coloured pixels of each stroke. This leaves 266 columns per arm for S19 and 270 for R15. Smooth adjacent pixels are not independent replicates.

Give each column a horizontal tolerance of one pixel and the midpoint a vertical tolerance of 1.5 pixels. For each resulting box $[f_-,f_+]\times[y_-,y_+]$, set $z=1/f_c^2$. Require

$$
y_-^2(1+z f_-^2)\le H^2\le y_+^2(1+z f_+^2).
$$

Comparing every lower with every upper projects to an interval of admissible $z$. Divide the weak and enhanced intervals and take square roots. These are deterministic sensitivities to chosen extraction rules. The bounds permit independent displacements at each column. They do not estimate measurement uncertainty.

* The free-height central S19 interval is **3.37–3.77** and R15 gives **3.42–3.70**. Using the entire stroke plus one pixel on each axis gives S19 **3.15–4.03**. Lowering the threshold to 55, excluding nine pixels around markers and expanding the stroke by two pixels gives **2.96–4.29**. The CSV also raises the threshold to 130 with eight pixels excluded.
* Without a pole, bound the frequency where the displayed amplitude crosses 0.5 by the latest definitely higher and earliest definitely lower boxes, assuming a decreasing trace. The central S19 ratio of crossing frequencies is **3.32–3.79**. This is a statement about the display level alone.

## C80 · What would a resistance ratio of 20 require?

Write $r=R_Y/R_X$ and $\rho=f_X/f_Y$. For separately constant capacitances, $C_X/C_Y=r/\rho$. Thus $r=20$ would require about **5.6 times** as much capacitance after drying. With equal optical sensitivity and drive it also requires $N_X/N_Y=(r/\rho)(H_Y/H_X)\approx5.6$. Neither change is measured here. These amplitude data alone cannot decide between gains, scales and capacitance.

Alternatively, take the *same* positive real $C(f)$ in both arms. For every $r\ge\rho>1$ the following pointwise construction gives the two fitted pole magnitudes exactly at all positive frequencies. With arbitrary $C_0>0$, use

$$
C(f)=\frac{C_0}{\sqrt{1+(f/f_X)^2(r^2-\rho^2)/(r^2-1)}},\qquad
2\pi R_X C_0=\frac{1}{f_X}\sqrt{\frac{\rho^2-1}{r^2-1}} .
$$

Take $R_Y=rR_X$ and effective gains $H_i/C_0$. Substitution into $A=g_{\rm eff}C(f)/\sqrt{1+(2\pi fRC(f))^2}$ gives the stated poles. At $r=20$ the workbook pole fit implies $C(1)/C(0.01)\approx0.068$ in this construction. A real, frequency-dependent pointwise parameter does not establish a causal material response. This example matches magnitudes only.

### Sharp test using the workbook alone

Following [C70](../optical-controls/), rescale each observed arm by its own measured peak. Allow every entry to move independently by an absolute $\epsilon$ in these units, retaining positive fitted amplitudes. Require a common real $C_i$ at frequency $f_i$, two constant positive gains, two constant resistances and no extra series element. For adjusted amplitudes define

$$
p_i=(f_i X_i)^{-2},\quad q_i=(f_i Y_i)^{-2},\quad
q_i=a(p_i+B),\quad B=(r^2-1)c,
$$

where $a=(g_X/g_Y)^2$, $c=(2\pi R_X/g_X)^2$ and $p_i-c=(f_i g_X C_i)^{-2}$. Gains include rescaling. Superscripts $-,+$ indicate inverse-square interval endpoints, allowing infinity when the amplitude interval reaches zero.

Let $L=0.01$ Hz, $H=1$ Hz, $P=p_L^+$, $S=p_H^-$ and $d=(L/H)^2$. Subtract the constraints at $L$ and any companion $j$ with $P>p_j^-$ and $q_L^->q_j^+$. Then

$$
a\ge a_*=\max_j\frac{q_L^- - q_j^+}{P-p_j^-},\qquad
B\le B_*=\frac{q_{j_*}^+}{a_*}-p_{j_*}^- .
$$

The maximizing companion is 0.08 Hz at 3% and 5%, then 0.05 Hz at the larger allowances. For $r\ge20$ set $c_*=B_*/399$. When $c_*<S<P$, the last fraction increases with $c$ and

$$
\left(\frac{C_H}{C_L}\right)^2
=d\frac{p_L-c}{p_H-c}\le d\frac{P-c}{S-c}
\le d\frac{P-c_*}{S-c_*}.
$$

Conversely $C_H/C_L\ge1/2$ requires $c\ge c_{50}=(S-4dP)/(1-4d)$, hence $r\le\sqrt{1+B_*/c_{50}}$. This implication follows by cross-multiplying the exact ratio with $p_H>c$, including when $c\ge S$.

| Per-arm allowance | Maximum $C_H/C_L$ at $r\ge20$ | Maximum $r$ if $C_H/C_L\ge0.5$ |
|---:|---:|---:|
| 3% | 0.127 | 6.89 |
| 5% | 0.163 | 9.82 |
| 7.5% | 0.250 | 15.20 |
| 10% | Unbounded | 22.91 |

The code verifies attainability with rational arithmetic on decimal renderings of the exported numbers. Use $a_*,B_*$ and either $c_*$ or $c_{50}$. At every frequency intersect the $p_i$ band with $[q_i^-/a_*-B_*,q_i^+/a_*-B_*]$ and $(c,\infty)$. All are nonempty and allow $p_L=P$ and $p_H=S$ for the finite optima. At 10% and $r=20$, $p_H$ can approach $c$ from above. The unbounded case allows a large nonmonotone capacitance. No smoothness, causality or passivity beyond positive real parameters is enforced. The 5% budget is illustrative. Hidden series dissipation, condition-dependent storage and phase shifts merit separate tests.

## Replay

Save the three linked files outside the repository. SHA-256 checks enforce these versions.

| File | SHA-256 |
|---|---|
| S19 workbook | `65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b` |
| Supplement | `3e7e2d6f43422fc21c422223a7dfa51451eeca46771835ef411a354e5db5a968` |
| Peer review | `ad2f4cc38e83c0442e23a0d38c0aa10482b0398dde37abf9eb5846e626871090` |

Use Python 3, xlrd 2.0.1 and PyMuPDF 1.26.6. Native JPEG decoding can vary by library. The optional full-source tests also use SciPy 1.17.0 to check the fit independently and solve primal linear programs on both sides of finite capacitance thresholds.

```sh
export NIU_WORKBOOK=/path/to/41467_2022_30058_MOESM3_ESM.xls
export NIU_SUPPLEMENT=/path/to/41467_2022_30058_MOESM1_ESM.pdf
export NIU_REVIEW=/path/to/41467_2022_30058_MOESM2_ESM.pdf
python3 -B projects/charging/scripts/contact_provenance.py "$NIU_WORKBOOK" "$NIU_SUPPLEMENT" "$NIU_REVIEW"
python3 -B projects/charging/tests/test_contact_provenance.py -v
```

The script verifies the four aggregate CSVs byte for byte. Add `--write` to regenerate. Without `NIU_REVIEW` the tests use only the standard library. The fit CSV retains guard digits for replay. Experimental precision and digitization precision are both much lower.
