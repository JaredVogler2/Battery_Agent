# Can a transient moment distinguish two NMC811 powder histograms?

**Exploratory working paper · C42 · 27 December 2026**

[Analysis](../../projects/charging/scripts/size_moments.py) · [Exact model results](../../projects/charging/results/size_moments.csv) · [Offline tests](../../projects/charging/tests/test_size_moments.py) · [Transient theory](../path-spread/) · [Channel assumptions](../diffusivity-bins/)

## Finding

A single normalized moment of an ideal uptake transient can reject some particle-size models. For the two published histograms studied here, placing all particles at their channel labels predicts a 1.68% lower moment for B. Yet unknown diameters within channels permit a reversal **even if the two powders have identical conditional size distributions within every channel**. Under that shared assumption B can exceed A by at most 0.073%. If their distributions can vary independently, B can exceed A by 29.57%.

These are bounds on a model prediction. No transient was measured for this analysis.

## From a transient to a size statistic

For a normalized surface concentration step let $A(t)$ denote volume-averaged uptake, $I_k=\int_0^\infty t^k[1-A(t)]\,dt$ and $\tau$ the diffusion time of a spherical domain. [C41](../path-spread/) derives

$$
K=\frac7{10}\frac{I_1}{I_0^2}=\frac{E\tau^2}{(E\tau)^2}.
$$

Under constant scalar diffusivity within each powder and diameter $d$ representing the diffusion path, $\tau=d^2/(4D)$. Thus $K=K_0=E d^4/(E d^2)^2$. Different positive constants $D_A,D_B$ cancel separately. This invariance contrasts with the sensitivity of the [fixed-duration uptake comparison](../diffusivity-bins/) to their ratio. $K_0$ is one plus the squared coefficient of variation of $d^2$.

[Li et al., *Quantifying the electrochemical kinetics of battery positive-electrode crystal facets*](https://doi.org/10.1038/s41467-025-65068-5), *Nature Communications* (2025), identify isotropic A and anisotropic core–shell B in [Supplementary Figure 17, p. 18](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM1_ESM.pdf). Reuse the [C38 reader](../../projects/charging/scripts/channel_order.py) on the [numerical workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx), sheet **Supplementary Fig. 17**, A3:B102 and D3:E102. Normalize the 100 volume percentages separately by their totals of 100.00% and 100.01%. The article carries [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). No separate permission for a modified workbook was identified. We provide code and aggregate analysis only.

Use C40's hypothetical geometric channel edges with exterior log spacing continued. Treat masses as fixed. In squared diameter $X=d^2$, the interior edges are products of adjacent labels. These are rational when read as decimals. We allow arbitrary probability laws including atoms in each closed interval $[l_i,h_i]$. With open edges the same outer limits hold by approximation.

## Sharp individual ranges

| Powder | Channel labels | Minimum | Maximum |
|---|---:|---:|---:|
| A | 1.800327 | 1.586312 | 2.093621 |
| B | 1.770089 | 1.563257 | 2.055439 |

The ranges overlap from about 1.586312 to 2.055439. With independent distributions the joint region is the entire rectangle, giving $K_B/K_A$ from 0.746676 to 1.295734. Here $K_A,K_B$ refer to the two size predictions.

**Minimum.** Write $m=EX$, $v=EX^2$ and let $Y$ be the projection of a positive constant $c$ into the interval of each channel. Choose $c$ satisfying $E[Y(Y-c)]=0$. This is a continuous nonincreasing piecewise linear equation in $c$, with a root between the extreme edges. For any allowed $X$ coupled by channel,

$$
E[(Y-c)(X-Y)]\ge0,\qquad E[YX]\ge c EX.
$$

The first inequality follows from projection and the second from the root equation. Cauchy–Schwarz gives $v/m^2\ge c^2/EY^2=EY^2/(EY)^2$. Setting $X=Y$ attains the minimum.

**Maximum.** At any fixed conditional mean, the largest second moment comes from an endpoint split by convexity of $x^2$. Moving mass from $l_i$ to $h_i$ increases $v$ by $(l_i+h_i)$ times the increase in $m$. For a fixed total mean, allocating increments first to the largest slopes therefore maximizes $v$ by exchange. Each segment of this upper envelope starts at $(m,v)$ with slope $s=l_i+h_i$. On that segment

$$
\frac{v+s(x-m)}{x^2}
$$

is maximized at $x=2(m-v/s)$ clipped to the segment. This permits a fractional split of the active channel. A sweep of the segments gives the exact maximum. Mixing conditional laws of the two optimizers and using continuity fills the whole interval.

The program independently certifies the resulting maximum at $(m_*,v_*)$. With $c=v_*/m_*$ and channel probabilities $w_i$ it checks the exact identity

$$
\sum_i w_i\max\{l_i^2-2cl_i,h_i^2-2ch_i\}=-v_*.
$$

By convexity this implies $v\le 2cm-v_*\le v_*m^2/m_*^2$ for every feasible distribution. The last inequality follows by completing the square.

## What a shared conditional distribution adds

Suppose the conditional law of $X$ is the same for A and B in each channel, while their volume shares $a_i,b_i$ differ. An empty channel in one powder imposes no restriction on the other. Individual ranges remain unchanged. Write $m_j=E_jX$, $v_j=E_jX^2$ and

$$
R=\frac{K_B}{K_A}=\frac{v_Bm_A^2}{v_Am_B^2}.
$$

The minimum lies between **0.96144299881 and 0.96144299883**. The exact maximum rounds to **1.00072665126**. The [CSV](../../projects/charging/results/size_moments.csv) gives rational endpoints, with a minimum bracket of width $10^{-11}$. A maximizing shared distribution gives $(K_A,K_B)\approx(1.82499534,1.82632148)$, reversing the label comparison. Continuity gives all intermediate ratios. A feasible ratio alone does not prove that a specified pair of moments is feasible.

### Support reduction

The feasible conditional moment regions are compact. At an extremum of $\sigma\log R$ with $\sigma=1$ for the maximum and $-1$ for the minimum of $R$, the law in each channel must be supported on maximizers over that interval of

$$
f_i(x)=\sigma[(b_i-q a_i)x^2-2z(b_i-p a_i)x],
\quad p=m_B/m_A,\quad q=v_B/v_A,\quad z=v_B/m_B.
$$

Indeed, vary that law infinitesimally toward any point mass. Multiplying the directional derivative by $v_B$ gives the value of $f_i$ there minus its current conditional average. At a maximum all such derivatives are nonpositive.

Enclose $p,q$ by extremizing $E_B X^k-t E_A X^k$ for $k=1,2$. Each channel chooses an endpoint by the sign of $b_i-ta_i$. At a zero of the extremized expression, $t$ equals the endpoint ratio. The implementation updates $t$ to the selected ratio until the exact residual vanishes. Bound $z$ by separate extrema of its numerator and denominator. To force one endpoint of $f_i$, check the sign of its derivative throughout the box or, for convex $f_i$, the sign of its endpoint difference. After dividing by the interval width, both tests use expressions affine in each variable separately. Checking corners suffices. Fix forced endpoints and repeat.

Only two channels remain unresolved for each direction on these data. Strictly negative curvature forces a singleton, parameterized by a position between the endpoints. Strictly positive curvature forces support on the endpoints, parameterized by the share at the upper end. These descriptions still allow both pure endpoints.

### Exact polynomial certificates

For the two unresolved coordinates in $[0,1]^2$, each $m_j$ is affine and each $v_j$ has degree at most two. A claimed bound $r$ is valid if

$$
\sigma\left(r v_A m_B^2-v_B m_A^2\right)\ge0
$$

on the entire square. The code converts this polynomial to tensor Bernstein degree $(4,4)$ using coefficients $\binom{i}{k}/\binom{4}{k}$ for a power $x^k$ at index $i$, and the corresponding factors on the second axis. Nonnegative coefficients imply nonnegative values by the basis functions. Subdivide unresolved squares at midpoints, alternating axes, with rational arithmetic. The upper certificate succeeds on the original square with bound equal to a feasible corner. For the lower one, an exploratory interior coordinate on an edge gives a feasible witness. Subtracting $10^{-11}$ from its ratio yields a certificate in 22 rectangles. This verifies the global bound independently of how that coordinate was found.

## What could discriminate the models?

The following examples are hypothetical. A reported uncertainty interval must include all applicable measurement and tail errors.

* A value of $1.570\pm0.005$ is compatible with B alone among the two size models. A value of $2.075\pm0.005$ is compatible with A alone.
* Measurements $1.80\pm0.01$ for A and $1.84\pm0.01$ for B fit each marginal range. Their smallest ratio is $1.83/1.81>1.00073$, excluding a shared conditional distribution under the model.
* If only the conditional mean $E(\tau\mid d)=d^2/(4D)$ holds, then $K-K_0=E[\operatorname{Var}(\tau\mid d)]/(E\tau)^2$. A lower measurement limit above a powder's maximum therefore bounds this extra spread from below by the excess. Without the conditional mean assumption the excess has no such interpretation.

For observed integrals bounded by $0<L_0\le I_0\le H_0$ and $0\le L_1\le I_1\le H_1$, a conservative interval for $K$ is $[0.7L_1/H_0^2,\,0.7H_1/L_0^2]$. The missing late tail matters disproportionately in $I_1$. [C41](../path-spread/) gives tail bounds conditional on an upper diffusion time.

**Decision.** Use the moment as a consistency check. A measurement in the overlap cannot distinguish the two histograms on its own. Before interpreting an exclusion, test the assumed edges, unrounded coarse tail, active-volume weighting, path geometry, common surface step and time coverage. The input diameters describe agglomerates. Texture, connected paths and surface kinetics can change their relation to diffusion time.

## Reproduction

Download the workbook outside the repository. C38 checks SHA-256 **425f649f8aedf8b31b41b349989284c5884e36a7662838056ac4aa32be286f24**. Only the second command needs openpyxl, tested with 3.1.5. Add --write to regenerate the CSV.

~~~sh
python3 projects/charging/tests/test_size_moments.py
python3 projects/charging/scripts/size_moments.py --workbook /path/to/41467_2025_65068_MOESM5_ESM.xlsx
~~~
