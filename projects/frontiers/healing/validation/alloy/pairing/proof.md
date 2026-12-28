# A bound for any blend of measured positive electrodes

[What the bound rules out](README.md) · [Trace and mass definitions](methods.md) · [Code](blend.py) · [Independent continuous optimization](verify_lp.py)

A choice among the pure materials alone does not settle the blend question. A composite can use more than the electrical input to one component while leaving part of another component unused. We allow that reallocation. The following argument covers every **nonnegative proportion** of the profiles and all ways of dividing output between them under specified voltage assumptions. The support inequality is a standard concavity argument. The specific certificate, its limits and the source-data comparison are the results of interest.

## Fixed electrical input

Keep [Wang's nominal pretreated negative](art/) and measured electrical input $I=3.81538$ mAh/cm². A positive component $i$ has first extraction $a_i>0$ mAh/g, decreasing return profile $P_i(u)$ vs Li, and mass $g_i$ grams per cm². All are charged to their source endpoints. Let $q_i$ be their actual returns per unit area, $q=\sum q_i\le I$ and $\sum g_i a_i=I$. For $g_i=0$ impose $q_i=0$. The negative has nondecreasing profile $N(q)$ and cumulative cost $H(q)=\int_0^q N(t)\,dt$. All voltages can be weakly monotone.

For any potential $\lambda$, calculate each component's integral above it over the measured domain,

$$
B_i(\lambda)=\int (P_i(u)-\lambda)_+\,du.
$$

The positive energy is at most $\lambda q + \sum g_i B_i$. This follows by subtracting $\lambda$ from every delivered voltage and allowing every available positive surplus. The negative cost at $q$ is at least $H(x)+N(x)(q-x)$ for any $x$ on its domain. With $\lambda\ge N(x)$,

$$
E\le \lambda x-H(x)+\sum_i g_i B_i(\lambda)+(\lambda-N(x))(q-x)_+.
$$

Take the pure Al input-matched cell as reference. Choose $x$ as its capped return and $\lambda=P_{\rm Al}(xa_{\rm Al}/I)$. With a 2.0 or 2.4 V terminal cutoff, $x=I$. The last term vanishes. The Al reference attains the other inequalities, including sharing all of the available surplus with a single active component. This part requires no common bus voltage during discharge beyond the use of a single negative for the total.

### When the terminal cutoff binds

With a 3 V stop, $x=3.58855<I$. Now require a common positive terminal potential, nonincreasing during delivery, with $V\ge c$ for the terminal difference. This describes an ideal shared electrode following fixed component curves and using the highest accessible potentials first. If $q>x$, the last delivered positive voltage is at least $c+N(x)$. So is every earlier one. Put $d_i$ equal to the quantity per gram at or above $c+N(x)$ on profile $i$. Then $q\le\sum g_i d_i$ whenever $q>x$.

Write $w_i=g_i a_i/I$. These are nonnegative and sum to one. Convexity of the positive part gives

$$
(q-x)_+\le\left(\sum_i w_i (I d_i/a_i-x)\right)_+
\le\sum_i w_i (I d_i/a_i-x)_+ .
$$

At $x=I$ use zero directly. For these 3 V data every vertex has $d_i\le a_i$ so no further clipping is required. At each cutoff, the energy bound is now affine in the input weights. Total mass is also affine with positive vertex masses. If **each vertex's upper energy** divided by its own mass is at most the reference ratio, so is every mixture. This follows by multiplying by the masses before summing. It is essential to compare the upper energies, since the actual pure-component returns might not exhaust the available surplus.

### Nominal result

[All 18 calculations](certificate.csv) include the undoped potential with and without a mean correction. Use 85.13 wt% oxide, 3.28 mg/cm² separator, extended area, shared foils and a final 10% hardware allocation. With **unshifted** undoped potential, a more permissive comparison for the competitor, the bounds are as follows.

| Cutoff | Al reference and upper Wh/kg | Upper using Mo coefficients | Upper using undoped coefficients |
|---|---:|---:|---:|
| 2.0 V | 323.704 | 286.808 | 296.725 |
| 2.4 V | 323.704 | 286.808 | 296.725 |
| 3.0 V | 308.866 | 275.594 | 288.701 |

Thus there is no improvement from these blends at the assumed first electrical budget. Modified profiles, interactions, other active fractions or different charging endpoints require a new test. The 3 V result additionally excludes switching schemes that let a material finish earlier at a lower positive voltage. The 2 V result is already tight before any such restriction. All results use continuous, noise-filtered digitizations and ordinary double precision.

## Is the 50 wt% exclusion an artifact of reading a graph?

Drop the terminal cutoff and allow favorable shifts **simultaneously**. Bound the delivered positive potential by $P_i((u-\Delta_p)_+)+d_p$, permitting a constant initial extension for $\Delta_p$ mAh/g and the rest of the measured return up to the translated endpoint. Use the higher uncorrected O2 curve. Bound the negative potential below by $N((q-\Delta_n)_+)-d_n$. Uncertainties in positive charge $a_i$ and total electrical input $I$ are independent of the return shapes. Retain the original external dose mass and negative loading.

For this comparison use a tangent to the lower negative integral at $I_{\rm high}$. If its slope is $v$ and intercept $j$, then $\lambda\ge v$ gives

$$
E\le(\lambda-v)I-j+\sum g_i B_i,
$$

where the positive surplus is calculated on each upper curve. No credit for the negative is subtracted twice. At fixed inputs the vertex argument still applies. With a single component $g=I/a$, the ratio of the bound to mass is linear-fractional in $I$ for fixed $a$ and in $1/a$ for fixed $I$. Both have positive denominators. Consequently the largest bound occurs at interval endpoints. [blend.py](blend.py) checks all vertices for each potential from 2.40 through 3.61 V in 10 mV steps, then uses the smallest of the independently valid bounds. No grid on the blend fractions is involved.

| Scenario | Positive axis and charge ± mAh/g | Positive up / negative down, mV | Negative axis shift, mAh/cm² | Electrical input interval, mAh/cm² | 50% oxide films only Wh/kg | 50% with stack Wh/kg |
|---|---:|---:|---:|---:|---:|---:|
| Digitized | 0 | 0 / 0 | 0 | 3.815 | 286.62 | 218.45 |
| Small | 1 | 15 / 20 | 0.05 | 3.733–3.897 | 292.08 | 223.09 |
| Larger | 2 | 25 / 25 | 0.10 | 3.651–3.979 | 295.95 | 226.52 |
| Wide | 3 | 40 / 50 | 0.20 | 3.569–4.062 | 302.29 | 231.85 |

For the bare case even overhang disappears. This grants exactly opposing coatings, zero separator and zero support. At the largest error the bare calculation **cannot rule out** 300. An upper bound above a target does not imply that any physical device attains it. The electrical-input ranges follow the [coordinate test](art/challenge.csv). The other shifts are numerical stresses, without validated coverage or a model for material transfer. [Seven active fractions and two geometries](optimistic.csv)

## Independent check

[verify_lp.py](verify_lp.py) uses a different optimization. Normalize to one mg of final mass using a common positive variable equal to the reciprocal mass. Weight the area quantities, active masses, energy and charge variables by it. Then the mass equation, input equations, total return budget and interval constraints are linear. For each component add all tangent upper bounds on its **concave integrated energy** at every recorded knot, plus the measured input. If $F_i$ is the primitive, tangent $u$ gives

$$E_i\le P_i(u)q_i + [F_i(u)-uP_i(u)]g_i.$$

Similarly bound the convex negative integral below, with its own tangents. For 3 V, solve once below the reference discharge and once above with per-component threshold restrictions. Maximize net energy using SciPy HiGHS. The linear program grants more choices than the original curves. Agreement with an attainable pure cell checks tightness in the nominal cases. The numerical difference was below $4\times10^{-6}$ Wh/kg for both cutoffs checked and both O2 treatments. For the eight 50 wt% stresses its upper bounds differed by less than 0.001 Wh/kg from the price search. Numerical tolerances are distinct from physical accuracy.
