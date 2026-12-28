# Can finite diffusion conceal a twentyfold change in particle resistance?

**C77–78 · 28 December 2026 · Exploratory single-particle reanalysis**

[Plan](PLAN.md) · [Code](../../projects/charging/scripts/contact_diffusion.py) · [Tests](../../projects/charging/tests/test_contact_diffusion.py)

**The answer depends on the geometry and amplitude uncertainty.** Under common finite diffusion before and after drying, a twentyfold resistance ratio needs just over **5.138% of peak** amplitude error in a slab and **7.177%** in a sphere. The two thresholds are each bracketed to 0.001 percentage point. At 7.5%, the slab even allows arbitrarily high ratios while the sphere excludes all ratios from 23 upward. These results test models of one particle. The experiment provides no calibrated error budget for choosing between the scenarios.

## Measurement and comparison

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang, [*Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors*](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* **13**, 2316 (2022). [Article](https://pmc.ncbi.nlm.nih.gov/articles/PMC9051208/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM1_ESM.pdf) §§11–12 and [source data](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls). The article carries [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This study transforms the published amplitudes into new model comparisons and bounds. Only aggregates and model parameters appear here.

Supplementary Figure19, C2:D17 and F2:G17, gives 16 paired frequencies from 0.01 to 10 Hz for the same Prussian blue particle in the potassium study. Use all exported frequencies, including 1.99566085069691 Hz. Enhanced contact $X$ follows vacuum drying, weak contact $Y$ precedes it. The authors report about a twentyfold drop in the particle resistor, which can combine contact and charge transfer. The figure labels amplitudes normalized despite intensity-unit headers. Divide each condition by its own observed peak and allow separate positive gains. The score is the largest absolute residual across both normalized arms. Each row can move separately. These are internal fits to a selected comparison.

[C69–70](../optical-controls/) found that an arbitrary common real capacitance at each frequency admitted any sufficiently large ratio at 5% error. [C71–72](../optical-controls/phase.md) found a maximum of 4.851 under constant capacitance. We impose the amplitude **and** dissipation implied by a common diffusion equation. A real, frequency-dependent capacitance alone omits the dissipative part, so that comparison has different constraints.

## C77 · Two blocking diffusion models

Assume linear response, constant diffusivity $D$, uniform surface flux, no leakage at the back of a slab or the center of a sphere, and optical modulation proportional to integrated current. Let $T=L^2/D$ with slab thickness or sphere radius $L$, chemical capacitance $C$, $\omega=2\pi f$, $u=i\omega T$ and $z=\sqrt u$ with positive real part. The diffusion impedance is $Z=B(u)/(i\omega C)$. With $C$ absorbed into the gains the charge transfer functions become

$$
H_j=\frac{g_j}{B(u)+i\omega\tau_j},\qquad
\tau_j=R_jC,\qquad r=\tau_Y/\tau_X .
$$

Here $T$ and both $\tau_j$ are in seconds. Use a common $T,C$ and geometry. The ratio equals the resistance ratio only under that assumption. A change in $C$ invalidates that equality, and changing the diffusion kernel violates the shared-response assumption. With dimensionless distance $\xi$ from the blocking plane or center, the diffusion solutions are proportional to $\cosh(z\xi)$ and $\sinh(z\xi)/(z\xi)$ respectively. Dividing surface concentration by volume average gives

$$
B_1=z\coth z,\qquad B_3=\frac{u}{3(z\coth z-1)}.
$$

Both approach 1 at zero frequency. These are classical finite diffusion solutions. See J. Crank, *The Mathematics of Diffusion*, 2nd ed. (1975), chapters 4 and 6, and Song & Bazant (2013), *Effects of Nanoparticle Geometry and Size Distribution on Diffusion Impedance of Battery Electrodes*. Neither geometry establishes the actual access routes of a cuboid crystal.

[Search results](../../projects/charging/results/contact_diffusion_fits.csv), in percent of peak. The entries are achievable numerical fits. Optimization over $T$ is exploratory.

| Weak / enhanced ratio | Constant capacitance | Slab | Sphere |
|---|---:|---:|---:|
| 1 | 14.848 | 14.051 | 14.051 |
| 3 | 3.538 | 3.539 | 3.538 |
| 5 | 5.247 | 2.687 | 2.714 |
| 10 | 10.455 | 3.513 | 4.731 |
| 20 | 15.158 | 5.1383 | 7.1775 |
| 100 | 20.236 | 6.783 | 10.044 |
| Free | 2.686 | 2.680 | 2.680 |

For amplitudes $a_i$ and denominator magnitudes $d_i$ within an arm, a gain exists at allowance $e$ iff all $(a_i-e)d_i\le(a_j+e)d_j$. Thus the exact cost is $\max_{i,j}(a_i d_i-a_jd_j)/(d_i+d_j)$. Search the resistance time using a crossing of opposing ordered-pair costs, then refine the best of 181 log-spaced diffusion times from $10^{-4}$ to $10^4$ s. For a free ratio search the arms separately at common $T$ and check the ordering. The proofs below do not rely on the search locating a minimum. For example the slab fit at 20 has $T=6.574$ s, $\tau_X=0.415$ s and $\tau_Y=8.303$ s. Only their combinations enter the response, so the fit supplies neither an absolute resistance nor a diffusion coefficient.

## C78 · What is forced and what is attainable?

[Exact exclusion checks](../../projects/charging/results/contact_diffusion_certificates.csv) · [Finite parameter examples](../../projects/charging/results/contact_diffusion_witnesses.csv)

| Condition | Slab | Sphere |
|---|---:|---:|
| Necessary at 5% | $2.50<r<18.7$ | $2.50<r<10.8$ |
| Verified examples at 5% | 2.52, 5, 18.5 | 2.52, 5, 10.6 |
| Excluded for every $r\ge20$ through | 5.138% | 7.177% |
| Verified at $r=20$ by | 5.139% | 7.178% |
| At 7.5% | Every $r\ge1000$ passes | Every $r\ge23$ fails |

The examples do not assert connected feasible sets. For the slab's unbounded family, hold $\tau_Y,T$ and the gains fixed. Reducing $\tau_X$ from $\tau_Y/1000$ toward zero increases every enhanced amplitude monotonically because $\Im B\ge0$. Both endpoints pass even at 7.3%. Every finite ratio along that path uses strictly positive resistances.

**Phase consequence.** At 7.5% both geometries admit ratios 5 and 20. For either geometry, on the previously studied 0.4 Hz point, the predicted weak minus enhanced lag $\Delta$ satisfies

* $1\le r\le5$ implies $\tan\Delta<0.375$, hence $\Delta<20.557^\circ$.
* $r\ge20$ implies $\tan\Delta>0.45$, hence $\Delta>24.227^\circ$.

The gap exceeds 3.67°. The 20-fold examples predict about 29.24° and 31.04° for slab and sphere. Common clock and phase shifts cancel in the difference. The source supplies no paired S19 phase, and a change in delay between acquisitions could overwhelm the gap. These are predictions under diffusion, separate from the real-capacitance predictions of C72.

[Frequency sensitivity](../../projects/charging/results/contact_diffusion_sensitivity.csv). Recompute peaks after trimming. Keeping frequencies through 1 Hz still excludes $r\ge20$ at 5% for both models. Through 0.5 Hz the slab reaches 3.67% at 20 while the sphere still excludes it. Deleting one frequency pair at a time, the slab search finds 5% fits at 20 in two of 16 cases, removing 0.01 or 0.8 Hz. None is found for the sphere. Only the indicated exclusions have continuous certificates. The particular tighter thresholds, unbounded family and phase separation were investigated after the initial fits.

## How to check the continuum bounds

Put $\beta=2\pi T$, $t_j=2\pi\tau_j$, so $d=|B(i f\beta)+ift|$. For $m=1,3$ we use

$$
B_m(u)=1+\frac2m\sum_{n\ge1}\frac{u}{u+p_n}.
$$

For the slab $p_n=n^2\pi^2$ follows from the product for $\sinh z/z$. For the sphere $p_n$ are the squares of the positive roots of $\tan x=x$. The normalized entire function $3(z\cosh z-\sinh z)/z^3$ has the product $\prod_n(1+u/p_n)$. Indeed its zeros are the nonzero radial Neumann eigenvalues with reversed sign in $u$, by the regular radial solution above. The function has order $1/2$ in $u$ and value one at zero, giving the genus-zero product. Logarithmic differentiation gives the stated expansion.

Consequently $\Re B\ge1$, $\Im B\ge0$ and for $x=f\beta>0$,

$$
|\partial_{\log x} B(ix)|\le\Im B(ix)\le d,\qquad
|\partial_x B(ix)|\le B'_m(0)=1/[m(m+2)] .
$$

The first follows by taking each derivative's modulus. The second uses the sum of the zero-frequency derivative bounds. On a box $[l,h]$ with midpoint $c>0$ and $l>0$, the ratio of $d$ at any point to its central value, in either direction, is at most

$$
q_i=\min\{\max(c/l,h/c),\,1+f_i(h-c)/[m(m+2)]\}.
$$

Use only the second bound on the initial box $[0,2^{-14}]$, centered at zero. Integrating the same bounds on $B$ itself gives $|B-B_c|\le(q_i-1)|B_c|$.

**Rational check.** Use $\widehat B_i$ at the center accurate to $\eta=10^{-7}$ in complex modulus. Since $d\ge1$, every feasible gain requires, for all ordered pairs,

$$
(a_i-e)_+^2|\widehat B_i+if_i t|^2
\le
\left[(a_j+e)q_iq_j(1+\eta)/(1-\eta)\right]^2
|\widehat B_j+if_j t|^2 .
$$

The difference is quadratic in $t$. Floating point proposes a pair violated on $[0,c_*]$ and another on $[c_*,\infty)$, possibly a single contradiction for all $t$. Rational endpoint and vertex tests verify strict positivity. To exclude $r\ge r_0$ it also suffices to force $t_X>c_*$ and $t_Y<r_0c_*$. Interchange arms and invert $r_0$ for the low group. Otherwise bisect the box. Failure to cover a box stops verification.

For phase, when amplitude alone gives no contradiction, similarly enclose $t_Y$. At fixed $y=0.4t_Y$, $B=U+iV$, the tangent is

$$
\frac{(1-1/r)y U}{U^2+(V+y/r)(V+y)}.
$$

It increases with $r$ since the enhanced lag decreases. Evaluate the ratio boundary, vary $U,V$ within $(q_i-1)(|\Re\widehat B|+|\Im\widehat B|)+q_i\eta$ of their estimates, retaining nonnegativity. Use favorable endpoints independently in numerator and denominator. Cross multiplication leaves a quadratic sign test on the bounded $y$ interval.

**Numerical enclosures.** For $x\le400$ evaluate $C_0=\cosh z$, $S=\sinh z/z$, $V_0=3(C_0-S)/u$ by 61 terms, then use $C_0/S$ or $S/V_0$. The coefficients relative to the $C_0$ series are $1/(2n+1)$ and $3/[(2n+1)(2n+3)]$. The tail is below $6\times10^{-45}$ by the factorial ratio. Each downward step at scale $10^{44}$ loses less than $10^{-44}$, propagated through subsequent terms by at most $\cosh(20)$ per step. Thus each series error is below $10^{-30}$. The script checks denominator modulus at least 0.5 and numerator modulus at most $10^{10}$ before rational division.

For $400<x\le655360$, use $\coth z=1$ with error bounded by $2/(e^{2\Re z}-1)<2\times10^{-12}$. Here $20<|z|<810$, so even after multiplication by $z$, or division in the sphere formula with $|z-1|\ge |z|-1$, the kernel error stays below $\eta$. The real and imaginary parts of $z$ use integer square root at the same scale. Rational witnesses bound each predicted magnitude between $g(1\pm\eta)/|\widehat B+ift|$.

For $\beta\ge65536$, even the lowest frequency has $|z|>25$. The same hyperbolic cotangent bound and $1/|z|<0.04$ place either kernel within 5% of $z/m$ in relative modulus of the complex error. Adding $ift$ preserves that bound. The ideal denominator grows by at least $\sqrt2$ between the first two frequencies. Thus their predicted second-to-first amplitude ratio is at most $(1.05/0.95)/\sqrt2$, too small for the enhanced data even at 7.5%. This closes the infinite tail.

## Decision and verification

Keep the dependence on geometry and the paired phase test. Prioritize measured noise and independent phase and contact data on the same particles before interpreting a fitted resistance. Drying could also change accessible volume, interfacial kinetics or diffusion. Nothing here distinguishes those changes or establishes a battery-level improvement.

The script reuses the [S19 extraction](../../projects/charging/scripts/optical_controls.py) and pins SHA-256 **65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b**. Certificates use the shortest decimal strings of decoded workbook numbers. Offline tests use Python 3.10+, NumPy and SciPy, including independent modified Bessel functions and gain linear programming. Source replay adds xlrd 2.0.1. Run from repository root with the linked workbook stored outside the repository. Add the write flag only to regenerate CSVs.

~~~sh
export NIU_WORKBOOK=/path/to/41467_2022_30058_MOESM3_ESM.xls
python3 -B projects/charging/scripts/contact_diffusion.py --workbook "$NIU_WORKBOOK"
python3 -B projects/charging/tests/test_contact_diffusion.py
~~~
