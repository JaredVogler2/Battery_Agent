# How much of the final release could still be hidden?

[Overview](README.md) · [Evidence](observations.md) · [Estimator](endpoint.py) · [Tests](test_control.py)

## A test that uses only the history so far

Let F(t) be cumulative net addition of one element to liquid per dry gram including liquor still in the powder. Set an independently validated upper inventory T. Consider the deliberately restrictive model

```
F(t) = ∫ (1 − exp(−kt)) dμ(k),    μ ≥ 0,   ∫ dμ = T.
```

Any unused inventory is at k = 0. Allow an effectively instantaneous fraction at the first contact as a limit. The model covers heterogeneous irreversible first-order sites with constant kinetics in a fixed bath. On a regular grid it also covers **separate equal contacts** if each site class retains the same fraction x in [0,1] after each stage. Equal duration alone does not ensure this. Reprecipitation, appreciable saturation, changing pH, changing access to internal surfaces, induction, surface transformation or pause-dependent rates can break it. Without a restriction of this type an arbitrary delayed pool can start releasing after the last observation and the only general lower share is F(t)/T.

At equal spacing h the increments dⱼ are moments of a nonnegative distribution with weight (1 − x) and x = exp(−kh). Cauchy–Schwarz therefore requires dⱼ² ≤ dⱼ₋₁ dⱼ₊₁. Use lower and upper measurement bounds to veto any violation. Also test monotonicity and concavity of cumulative values on all observed subsequences. Passing these tests cannot establish stationarity. They can **reject** it without observing the future.

**Measured veto.** [Hartmann Fig. 2](../evidence.md) at 90 °C gives B, C, D = 131.094, 145.956, 144.531 mM Li at 10, 15 and 20 minutes. Even without a 5-minute sample, the 5–10 increment is at most B. Thus, for a common absolute half-width e, require

```
max(0, C − B − 2e)² ≤ (B + e)(D − C + 2e).
```

At e = 1.28 the left side exceeds the right by **1.095 mM²**. For any smaller e the veto remains, or the observations already violate monotonicity. At this same e the last-pair lower share below is **94.9263%** for T = 178 mM and H = 60 min. Widening the measurement boxes or inventory cap enlarges the feasible set. Increasing H can only decrease a given history's share. Hence for *every* e ≥ 0, T ≥ 178 mM and H ≥ 60 min, **this 20-minute history either fails the veto, is infeasible or cannot certify 95%**. This conclusion avoids the paper's disputed 4/5 minute timestamp. It assumes the later nominal times and the plotted centers. [Thresholds](challenge.csv) are sensitivity calculations on that one trace, not independent trials.

## Last two observations

Write A = F(s), B = F(t), 0 < s < t < H. The remaining inventory T − F is log convex by Hölder's inequality. Thus the largest possible F(H) is

```
U = T − (T − B) [(T − B)/(T − A)]^((H−t)/(t−s)).
```

For B = T take U = T. Feasibility requires A ≤ B ≤ G(A) with G(A) = T[1 − (1 − A/T)^(t/s)], by Jensen's inequality. Conversely choose rate k = −log[(T−B)/(T−A)]/(t−s) and mass (T−A) exp(ks), assigning any remaining mass to instantaneous release. The mass is ≤ T precisely under the stated constraint. This attains the bound including the limit cases. It proves sharpness for the last pair alone.

For boxes A ∈ [a₀,a₁], B ∈ [b₀,b₁], restrict to [0,T], require positive B and minimize B/U on max(a₀,b₀) ≤ B ≤ min(b₁,G(a₁)). For each B choose the smallest feasible A = max(a₀,G⁻¹(B)), maximizing U. Above G(a₀), U = T[1 − (1 − B/T)^(H/t)]. Its concavity from zero makes B/U nondecreasing. Below that switch U = T − (T − B)^v/(T − a₀)^(v−1) with v = (H−s)/(t−s). The derivative of B/U has sign U − B U′, nondecreasing since −B U″ ≥ 0. Bisection and the endpoints suffice. This part uses floating point for sensitivity studies.

For [the 90 °C history](replay.csv), e = 1 mM makes the last two measurements compatible with a very flat curve and gives the erroneous 96.94% prediction before the veto. Errors below 0.7125 mM make that pair incompatible. A model that simply ignores the sign of the reversal would miss this warning.

## Three equal-spaced observations

At h, 2h and 3h observe cumulative A, B, C. Let N ≥ 4 be the endpoint in units of h and m₀…m₃ = T, T−A, T−B, T−C. These are ordinary moments of x in [0,1]. To maximize release at N, minimize m_N. The following uses the classical Gaussian quadrature construction. See [NIST DLMF §3.5(v)](https://dlmf.nist.gov/3.5#v).

1. Let D = m₀m₂ − m₁². For D > 0 solve for the monic quadratic q(x) orthogonal to 1 and x. Its coefficients in x² − αx + β are α = (m₀m₃ − m₁m₂)/D and β = (m₁m₃ − m₂²)/D.
2. Check 0 < A ≤ B ≤ C ≤ T, m₁m₃ ≥ m₂² and A(C−B) ≥ (B−A)². Equivalently the 2 by 2 moment matrices of x and 1−x are positive semidefinite. In the inner product on 1,x with Gram matrix given by m₀…m₂, projected multiplication by x is self-adjoint between zero and identity. Its characteristic polynomial is q. Thus both roots are in [0,1]. They are distinct because the image of 1 is x and D > 0. Projecting 1 on their normalized eigenvectors yields nonnegative squared weights summing to T. Weighted moments reproduce m₁ through m₃ by orthogonality. The code abstains at D = 0.
3. Take the cubic remainder p of x^N divided by q². It interpolates x^N and its derivative at both roots. The Hermite remainder is a nonnegative fourth derivative at an intermediate point times q(x)²/24. Hence p(x) ≤ x^N on the entire interval. The resulting upper bound
   ```
   F(Nh) ≤ T(1 − p(1)) + p₁ A + p₂ B + p₃ C
   ```
   is attained by the two-root distribution. This proves the sharp lower share C/F(Nh) under the model.

**Uncertainty.** For a fixed p, maximize the right side divided by C. Use y = g c + b + δ for reported value y, shared positive recovery g, shared signed residual blank b and independent |δ| ≤ εy. A common blank represents a residual offset after subtraction on the same reporting basis. The independent term must cover any variable blank. Multiplying numerator and denominator by g gives a ratio affine in each uncertainty individually with positive denominator. Its maximum lies at a corner, even with the volume products below. Compute this exactly using rational arithmetic. If the maximizing corner is itself a feasible moment sequence, recompute p there and repeat. Any step gives a valid conservative bound. If equality is attained at a feasible point the result is sharp for the stated box model. Otherwise mark tightness unproven. A feasible center is required even if the larger box might pass. Nonpositive blank-adjusted lower readings or unqualified controls cause abstention. No rounding of the final numbers is used for the decision.

## Why add the middle measurement?

[Five synthetic histories](twins.csv) share W₅ = 43.7078, W₁₅ = 50.3925 and W₆₀ = 51.4209 µmol/g from the previous [70_front thought experiment](../streams.csv). Assume T ≤ 200 µmol/g for designing the challenge. The nominal [feed](../inventory.csv) gives 191.15 under the earlier assumptions. A real test needs a fresh upper bound, not the observed final removal. Each history has two mobile pools plus inert remainder. Fix a fast remaining fraction x, vary a second fraction y, solve the linear mass equations at 5 and 15 minutes and bisect y to reproduce the synthetic hour. No future point is passed to the estimator.

| x per five minutes | W₁₀, µmol/g | Actual share at 15 | Minimum share from W₅,W₁₅ | Minimum after adding W₁₀ |
|---|---:|---:|---:|---:|
| .050 | 48.8821 | 98% | 65.35% | 83.70% |
| .100 | 49.2082 | 98% | 65.35% | 89.89% |
| .120 | 49.3923 | 98% | 65.35% | 94.14% |
| .125 | 49.4505 | 98% | 65.35% | 95.62% |
| .130 | 49.5175 | 98% | 65.35% | 97.43% |

For x = .05 a second mixture fits **the same first three values exactly** yet reaches 60.206 µmol/g by the hour. Greater precision cannot eliminate that ambiguity. For x = .13 with ±2% shared gain and ±0.05 µmol/g shared blank, the critical independent W error is between 0.09156% and 0.09157% of each cumulative report. At x = .125 it falls below 0.024%. See [precision](precision.csv). Even if the first mixture is favorable, the method has to distinguish tiny differences between large totals.

Use L₁₅ = 187.455 µmol Li/g from the same simulation. Limit R = L−2W at separation to 100 µmol/g. Under ±0.5% Li error, ±2% element gains and ±0.05 µmol/g element blanks, at x = .13 and 0.05% W error the R ceiling is 93.626. If Li release is independently concave through a delay τ and starts from zero, then L(15+τ) ≤ L(15)(1+τ/15). Assuming nondecreasing W, a **30 s delay** raises this conservative R ceiling to 100.036, failing the test. [Latency stress](monitor.csv). Without an independent delay bound, only the pilot interpretation is appropriate.

## Measure separate stages instead

In a distinct proposed experiment, take twelve **identical** five-minute contacts as the full reference. Reuse the synthetic totals to isolate measurement conditioning, with midpoint L₁₀ set halfway between L₅ and L₁₅. For each element let cᵢ be stage-end mM, vᵢ fresh mL/g, hᵢ retained mL/g and h₀ = 0. The net addition at stage i in µmol/g is

```
nᵢ = vᵢ cᵢ + hᵢ₋₁ (cᵢ − cᵢ₋₁).
```

This follows from measured output plus held amount minus incoming hold. Summing n gives the needed cumulative observations. It assumes ideal mixing, corrected displaced volumes and no unmeasured solids, solvent loss or carryover. The positive concentration coefficients in the final total permit simultaneously maximizing Li and minimizing W at common volume corners. Use separate gains ±2%, blanks ±0.01 mM, Li error ±0.5%, W error ±1%. For the x = .13 case W readings are 8.742, 1.523, 0.239 mM or 1,607, 280 and 44 mg/L before dilution. The W blank allowance is 1.84 mg/L. The [related patent measurements](../../tungsten/sequence.csv) at 19–195 ppm show a relevant concentration scale only.

A possible diagnostic of h uses a validated, nonadsorbing liquid tracer in a **separate matched branch**. Let y be the ratio of next-stage to current liquid tracer concentration, with tracer-free fresh solution and no unmeasured transfer. Then y = h/(h+v) and h = vy/(1−y). Use nominal y = 1/21 and allow each concentration a relative error τ, bounding the ratio by y times (1±τ)/(1∓τ). Adjacent ratio boxes are relaxed to independence, so reported tightness concerns those boxes. At τ = 1% this allows about 2% error in each ratio. At the third reading a marker added only in stage one is diluted about 441-fold. The error budget must include dilution, background, matrix, adsorption, exchange, and any mismatch between diagnostic and active branches. No tracer has been qualified. An unmeasured tracer interaction invalidates this estimate. Prefer direct gravimetry with density, solids loss and holder corrections if adequate.

| Proposed volume control, 5 mL/g fresh and 0.25 mL/g held | Minimum W share | R upper, µmol/g | 95% and R ≤ 100 |
|---|---:|---:|---|
| Both exact | 95.598% | 94.86 | pass |
| Fresh ±0.02, hold ±0.05 mL/g | 92.392% | 95.83 | fail |
| Both ±0.002 mL/g | 95.441% | 94.92 | pass |
| Fresh ±0.02, marker τ = 1% | 95.036% | 95.30 | marginal |
| Fresh ±0.02, marker τ = 2% | 94.713% | 95.36 | fail |

[Full results](stages.csv). At x = .125 even exact volumes and zero independent W error with the stated common errors fall short. The apparent improvement with separate contacts pertains to measuring incremental release under a changed solvent schedule. Neither the earlier single bath nor the earlier 5 + 10 + 45 minute refreshed protocol has these kinetics by assumption. Only prospective closure and held-out full trajectories can qualify a prediction.


### Try the filter press before a tracer

A cheaper challenge comes from Oda's [US12113196B2 Table 1](oda.csv). Its five entries have **4.9–5.1 mass% water** after filtration. The examples include an actual 6 kg Ni-rich powder batch before the addition of W. They give a physically reported moisture scale. They are neither independent process repeats nor a measured precision specification for the target Li-rich oxide.

Translate the printed range plus half a last digit to water fraction w = 0.0485–0.0515. On a wet-cake basis water per mass of oven residue equals w/(1−w). To stress reporting basis also allow w as a dry-basis ratio. If oven residue per input mass is 0.96–1.01 g/g, liquid density 0.99–1.02 g/mL, and solute mass fraction 0–2%, multiply the water ratio by the residue yield and divide by density times solvent fraction. These chosen ranges give **0.04565–0.05652 mL/g** of hold. They assume measured mass loss is water and all that water is exchangeable. Bound moisture and retained solvent independently. Using a central 0.05/0.95 mL/g and widening symmetrically to cover both extremes gives ±0.00698 mL/g.

[Recalculation](cake.csv) uses unchanged synthetic release, fresh volume ±0.02 mL/g and the same concentration errors above. At x = .13 the W share floor becomes **95.238%**. The original 0.25 mL/g hold with the same *absolute* uncertainty gives 94.869%. The difference is small and depends on fixing absolute assay quality. Less carryover reduces the subtraction of solute already present in the cake. It also lowers the last W concentration to 34.21 mg/L. Doubling independent W error to 2% reduces the floor to 94.624%. Extending the moisture range by ±0.25 percentage point still passes at 1% W error. Extending it by ±0.50 point fails. The x = .125 case fails throughout.

This is the most promising equipment comparison to make first. Compare ordinary and more complete separation under matched contact and press-hold times. Check that compression, release during transfer, evaporation, particle carryout and renewed solution do not change the profile or invalidate the stationarity test. Reject the design if the claimed moisture and solute error bounds cannot be measured in situ or on demonstrably matched test portions. There is no evidence here that equipment giving a drier cake also improves the final cell.
