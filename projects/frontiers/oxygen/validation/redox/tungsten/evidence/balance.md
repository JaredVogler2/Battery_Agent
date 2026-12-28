# Composition and defect accounting

[Decision](README.md) · [Inputs](../../wash_icp.csv) · [Substitution solver](defect.py) · [Multiphase solver](twin.py)

## Restrict the substitution claim first

Use F and P for pristine and either treated powder in Ying Table S2. All amounts are per 0.540 Mn in that powder. In this **restricted** test W entering any host transition-metal site displaces one atom of the same element out of the assayed material. All other host transition metals remain. Additional W is Li₂WO₄ using Li from the initial oxide. No other source of Li, sink of Li, proton uptake, oxygen change or secondary host phase is allowed. Removed salt can leave with Li released from the host. This test idealizes the defect diagram. The paper itself describes multiple phases.

Let t, N, C be W substituting Mn, Ni, Co, and s be W retained as salt. Assign Mn⁴⁺, Ni²⁺, Co³⁺ and W⁶⁺. Let g be the fraction of the excess positive charge balanced by removing Li. The rest requires electronic compensation somewhere. It does not specify which element reduces.

```text
n = 1 + t / 0.540                 initial units per final unit
W = t + N + C + s
Ni_P = n Ni_F − N                Co_P = n Co_F − C
Li_P = n Li_F − g (2t + 4N + 3C) + 2s
2s ≤ g (2t + 4N + 3C).
```

For the Mn-only, full-vacancy branch, Li_P − Li_F = (1.204/0.540 − 2)t + 2s. This is nonnegative. At t = 0.0125 and s = 0, the normalized Li **rises** by 0.00287. At the measured Li the implied host loss would instead be 0.05687, leaving **0.03187** beyond the two-vacancy term. Ni would be only 0.13506 and Co 0.13813 compared with 0.140 and 0.135. If displaced Mn remains in the sample, n need not rise. Mixed host phases, selective metal losses or analytical errors also change these equations. [Pure branches](pure.csv) include out-of-model calculations with unfunded salt Li explicitly marked.

### Exact interval calculation

Allow every non-Mn ratio independently ±ε of its printed value. The optional rounding stress adds half the last digit in absolute units. These are sensitivity assumptions. Mn is the normalizer. For fixed t, requiring overlap of the two Ni boxes gives

```text
Nmin = max(0, n Ni_F_low − Ni_P_high)
Nmax = n Ni_F_high − Ni_P_low
```

and similarly for C. Sites excluded by hypothesis also have upper bound zero. Intersect with t ≥ 0 and t + Nmin + Cmin ≤ W_high. Define a net loss D = g(2t + 4N + 3C) − 2s. Its minimum occurs at Nmin, Cmin and maximum available salt. For maximum D choose the largest total T = N+C = min(W_high−t, Nmax+Cmax), take N = min(Nmax,T−Cmin), and use s = max(0,W_low−t−T). More host W always helps and Ni displacement removes the most Li. The achievable D values form an interval by convexity. Intersect it with [0,∞) and [n Li_F_low − Li_P_high, n Li_F_high − Li_P_low].

Distributing the maxima and minima gives a finite list of affine constraints on t. Intersect the half-lines and bisect ε to the first feasible box. The [independent LP](lp_check.py) retains all four W pools and three separate incoming cation amounts.

| Permitted host sites in washed powder | ε at g = 1 | ε at g = 0.5 | ε at g = 0 |
|---|---:|---:|---:|
| Mn | 1.778% | 1.832% | 2.336% |
| Co | 2.941% | 2.941% | 4.425% |
| Ni | 4.406% | 5.121% | 7.206% |
| Any combination | 1.778% | 1.812% | 2.080% |

At g = 0 no Li is released for retained salt in this model. The unwashed coated material already requires 2.06% ratio stress for either Mn-only endpoint, driven by Ni. Half-digit rounding plus ±2% ratio errors admit both endpoints for mixed sites after washing. Neither a ranking of possible errors nor a first feasible box is a probability. [All thresholds](thresholds.csv) · [Feasible Mn ranges](intervals.csv)

## Why the two powders can tie

Now admit a different layered host composition, a spinel shell LiₓMn₂O₄ with 0 ≤ x ≤ 1, and Li₂WO₄. Make no assumption that pristine powder converts to this product without losses. Assume each W on a host Mn site is compensated by two vacancies, two reduced Mn, or their linear mixture. A necessary test for distinguishing them is whether the same bulk measurements can admit both endpoints, even with the same number of spinel units.

Let w be total W, s the salt amount, h = w−s positive host W, z spinel units, r total Mn³⁺ and e host Mn³⁺. Let Q be the formal charge assigning all Mn⁴⁺, with Li⁺, Co³⁺, Ni²⁺ and W⁶⁺. Let N be total cations and A = Q/2−N. For the washed powder Q = 4.095, N = 2.0025, A = 0.045. Neutrality sets total O to (Q−r)/2, a computed requirement on this normalization.

* The shell has xz = r−e Li because its mean Mn valence is 4−x/2. Subtract 4z+4s oxygen and (2+x)z+3s cations to isolate the layered host.
* In that host the number of potentially occupied octahedral sites equals the oxygen count. Empty sites are A−s+r/2−2z−e. Set these equal to 2h−e. Hence **2z = A−s+r/2−2h**, independent of how the charge is split.
* Both e = 0 and e = 2h fit exactly when r ≥ 2h and z ≥ r, with enough host atoms. Equivalently 2h ≤ r ≤ 2(A−s−2h)/3. A feasible r requires **s ≥ (5w−A)/4**. At the nominal limit s = 0.004375, r = z = 0.01625, the two shells have x = 1 and 0. All cation and charge checks pass. Thus this threshold is attained.
* For composition errors, evaluate the required fraction at the Li, Co and W interval corners. Its expression is max(0, [3W − Mn − Co/2 + Li/2]/[4W]). Ni²⁺ drops out. The [table](salt_limit.csv) concerns this specified family, without fitting the existence of the phases.

The [central pair](witness.csv) takes s = 0.00625, r = 0.015. The common neutral host before substitution has Li 1.160, Mn 0.51250, Ni 0.140, Co 0.135 and O 1.9475. Replacing 0.00625 Mn and changing the compensation is sufficient to generate both cores. Total solid mass is 88.930 g per normalized mole. The implied spinel volume fraction excluding salt is ~3.3%, illustrative only, using a = 8.1 Å, Z = 8 for spinel and Table S1 volume 100.302 Å³ per three layered O₂ units. A concentric shell on 300–500 nm spheres would be 1.68–2.81 nm thick. A few selected micrographs cannot quantify this fraction. Structural stability, actual site selectivity, synthetic accessibility and reaction pathways remain untested.

## Decision rule

Independently determine host W h, total reduced Mn equivalents r relative to +4 and spinel Li ℓ. Within this model **D = r − ℓ − h = e − h** is −h for vacancies, +h for reduction and zero for equal shares. A bound crossing zero leaves the majority unresolved. Also verify the implied spinel units, O, remaining site count and 0 ≤ e ≤ 2h. A violation rejects the model. A positive or negative sign alone does not prove the corresponding pure endpoint.

In the half-salt example a separation of 0.0125 Li in the shell is **0.975 mg Li/g powder**. An illustrative budget of ±0.005 in total mean Mn valence, ±0.0015 spinel Li (0.117 mg/g), ±0.00025 total W and ±0.001 salt W gives an adverse radius of 0.00545 in D. The central endpoint margin is only **0.00080**. Widening the Mn error to ±0.01 alone removes it. These targets require independent validation with known mixtures. Calibration drift, incomplete extraction, paramagnetic broadening and phase selectivity enter this budget. [Bench stresses](bench.csv)

Even the full 0.00625 midpoint distance corresponds to only 0.0446 in Ni valence, 0.0463 in Co valence, 0.003125 O or ~71 ppm H if an omitted species carries that much charge. These equivalents illustrate how little additional chemistry can break the model. The smaller remaining margin is more demanding still. Measure these terms or report the assignment as unresolved. The preceding [Li/H and fines controls](../../fractions/) are relevant.
