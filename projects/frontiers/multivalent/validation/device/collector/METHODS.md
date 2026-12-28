# F18 collector · Repeated demand, local depletion and contacts

[Decision](README.md) · [Backing and other controls](BACKING.md) · [Inputs](SOURCES.md)

## 1. A requirement that does not need the electrical model

Take discharges and intervening effective returns as local stock densities per unit area. After discharge k the cumulative requirement at x is

~~~
Aₖ(x) = Σᵢ₌₁ᵏ dᵢ(x) − Σᵢ₌₁ᵏ⁻¹ rᵢ(x).
~~~

With no lateral movement, side source, capacity ceiling on recharge or inter-step change of stock, the smallest admissible starting distribution is maxₖ Aₖ pointwise. A uniform initial deposit must cover the spatial supremum. This is a test for avoiding local depletion under the specified profile. When a region actually dries out its current can redistribute and capacity may still be delivered. The calculation no longer represents that state.

For a stripping-first history of n+1 equal draws q, write dᵢ = q Dᵢ and rᵢ = q ηᵢ Pᵢ, where D and P are nonnegative densities of mean one and 0 ≤ ηᵢ(x) ≤ 1. Let angle brackets average over area, overbars average over n steps, Δ = mean of D₂ through Dₙ₊₁ minus mean of η₁P₁ through ηₙPₙ. Taking the first and last checkpoint alone gives for initial mean stock M

~~~
M ≥ q [1 + n ⟨(Δ)₊⟩].
⟨(Δ)₊⟩ ≥ max( ⟨|D̄ − P̄|⟩/2, 1 − ⟨mean(ηP)⟩ ).
~~~

The first comparison uses ηP ≤ P and the common normalization of D and P. The second uses the signed mean deficit. The first line is sharp for stationary profiles when the starting distribution can be chosen. Average mismatch can hide a transient bottleneck. In two bins take each discharge as (½,½), then deposits (1,0) and (0,1). Average mismatch vanishes but initial stock must total at least 1.5 in these units. See `initial` in [mismatch.py](mismatch.py).

**Symmetric-cell implication.** M = 1, q = 0.9, n = 499 give (M/q−1)/n = 0.000222668. The 1,000 alternating sign runs in [measured.json](measured.json) set the nominal n. Charge in each run is assumed from the reported protocol. A time trace of cell potential cannot assign metallic Mg participation, effective q, return direction or reserve to this precision. Even matched profiles with peak ratio g need η ≥ 1−[M/(qg)−1]/n for a uniform preload and constant return. A result above one rules out that particular combination at the first strip. [matching.csv](matching.csv) uses the one-dimensional profiles below, separately from the S33b test. For a common sheet A, change deposition strength to cA. For z = cI/I′ one gets z′ = c−A z², z(0)=0, and (log I′)′ = A z. Thus the ratio of deposition to stripping densities is monotone in position for a given c, increasing for c>1. A single crossing suffices to integrate the positive deficit. The threshold column searches changes up to +100%.

The distinct offset bound in [opposite.csv](opposite.csv) allows arbitrary starting placement. For a uniform sheet with full ideal opposite edge contacts, same linear response both directions and a change δV of the signed terminal imbalance, the normalized difference at centered position x is

~~~
δj/J = [δV/(2ρJ)] sinh(kx)/sinh(kL/2),    k = √(Rsheet/ρ).
~~~

Integrate on the positive half to get total variation |δV| tanh(kL/4)/(2ρJ kL). The nominal symmetric-stock budget allows about 22–23 µV at 9 A/m². This is a *change* between direction-normalized profiles, distinct from the per-direction error below. Additional stock, exchange with the other electrode, accessible electrolyte or variable Mg participation can relax the constraint. [sensitivities.csv](sensitivities.csv) treats any extra as fully accessible initially in mAh/cm². Its largest example, 2.144, corresponds approximately to 100 µL × 0.4 mol/L × 2F/3.6 per 1 cm². Actual electrode area and speciation matter.

## 2. Model and a worst-history result

Use a passive linear network or isotropic conducting sheets, with contact resistors, ideal tied outlets and an equipotential counter-side reference. Areal stripping resistance ρ relates current density to local overpotential. J is the imposed areal mean current. All currents and driving voltages have been sign-normalized to the active direction. The deposition resistance may independently change to ρ/c with **one common** c ∈ [1−ε,1+ε] on each return. Other conductances remain fixed. Terminal imbalance is introduced separately. In particular this is **not** a bound for independently drifting local resistance.

Let u_c be potential relative to reference at unit terminal potential. On a sheet of conductance G the equation is −div(G grad u_c)+(c/ρ)u_c=0, with no reaction term on passive metal and equal/opposite currents (u_BP−u_Cu)/r_c over overlaps. Free edges are insulated. The normalized local profile is g(c)u_c where g(c)=1/⟨u_c⟩ and the average covers reacting area only. The actual terminal drop for mean J is ρJ g(c)/c. With reaction right up to an outlet, g is the supremum of local current divided by J. A positive insulating clearance between reaction and outlet can defeat lower bounds using this fact.

Equivalently, with unit mean source density d and conserving longitudinal, transverse and contact currents,

~~~
g(c) = minimum [ ⟨d²⟩ + c × conductor dissipation/(ρ J² area) ].
~~~

Here d is normalized by J, and the conductor dissipation uses currents scaled to J. The quadratic power identity follows by subtracting the physical currents from any admissible flow. The cross term reduces to boundary potential times net current difference, hence zero. Consequently g is increasing and concave as an infimum of affine functions, g(0)=1 by continuity on connected finite-resistance designs.

For each discharge checkpoint use common mass units, D cumulative demand, P cumulative **effective** return before the draw, B=D−P and F=B+εP. Assume B ≥ εP. Write g=g(1), g₋=g(1−ε), u=u₁.

1. For c ≤ 1 the maximum principle gives u_c ≥ u and g(c) ≥ g₋. For c ≥ 1 it gives u_c ≥ uᶜ ≥ u¹⁺ᵋ. Indeed the convex power uᶜ is a subsolution of the c equation, by the chain rule and the supporting tangent inequality at contact resistors. This argument works on resistive graphs as well.
2. Therefore the local deficit is at most the larger of (Dg−Pg₋)u and g(Du−Pu¹⁺ᵋ). The second increases on [0,1] since D ≥ (1+ε)P, so it is at most gB. The first reaches Dg−Pg₋ at u=1. This value is actually required in the limit at a contacted reacting boundary if all returns choose c=1−ε. The upper bound still holds with an inactive clearance.
3. Concavity gives g(F/B) ≤ g + (P/B)(g−g₋) and g−g₋ ≤ ε(g−1). Hence the worst required uniform stock H at that checkpoint satisfies, for a contacted rim,

~~~
B g(F/B)  ≤  H = B g + P(g−g₋)  ≤  B + F(g−1).
~~~

Take the maximum across checkpoints. The trial electrical flow only needs to bound g(1) once. Optimizing F/B in the lower bound avoids giving a competitor an overconservative trial flow. These are stock bounds conditional on this reaction law, including the whole deposited charge in the return model. They do not prove a prescribed return can be electrochemically realized.

**Why the horizon matters.** The formula above fails outside B ≥ εP. Normalize each draw to one. Connect a terminal patch of area fraction .999 to a remote patch of area .001 by conductance .001 in units of the total uniform reaction conductance. With 500 draws, 499 full returns and c=1.01 the remote normalized initial requirement is **1.74155**. Extrapolating B+F(g−1) would give only **1.00300**, because g=1.00050 misses that small isolated patch. The [two-node test](test_collector.py) reproduces this counterexample. In this regime retain the interior maximum of Du−Pu¹⁺ᵋ. It occurs at u=[D/((1+ε)P)]^(1/ε). A valid upper bound takes the larger of B+F(g−1) and g D εu/(1+ε). This is why the S33b result cannot be used blindly for the separate 500-cycle challenge.

**Measured sequence compression.** For S33b assume return after draw i equals η times that draw, 0 ≤ η ≤ 1. Let Qᵢ be specific capacity and Cᵢ preceding cumulative capacity, both in mAh/g. Set K = 0.0058 g/cm² divided by 2.205… mAh/mg. Then B = K[Qᵢ + (1−η)Cᵢ], P=KηCᵢ. Every Qᵢ/Cᵢ with i > 1 exceeds 0.02119, so ε ≤ 0.021 is admissible. The 48 interior (C,Q) pairs lie below the chord from (0,455.981) to (20430.776,443.343), by at least 0.46156 mAh/g. [collect.py](collect.py) checks this in decimal arithmetic before saving the endpoints. Every objective of form Q + λC thus reaches its maximum at **cycle 1 or 50**. This applies to the exact middle expression and our upper bound. Using those endpoints alone in a necessary lower bound is always conservative. The crossover λ is 0.0006185766. At η=.99, cycle 50 gives B=1.70324 and F=2.23517 mg/cm². Neither the programmed return nor the transferred loading is measured on that specimen.

**Alternative charge ledger.** Infer inputs from capacity divided by reported CE, testing same-index and following-index assignments. With input Cⱼ′ following discharge dⱼ, constant fraction α becoming locally available and no accessible extra Mg, each prefix must satisfy α Σ Cⱼ′ ≤ Σ dⱼ just after that return. The tightest bound uses returns through 9 (same) or 3 (following), giving maximum α of 0.88841 or 0.87057. Maximizing α minimizes every remaining deficit. At this value [collect.py](collect.py) checks all 50 checkpoints with P=α times cumulative input, ε=.01, finds B−εP positive throughout and verifies B and F both attain their maximum at discharge 50. Thus only the last row is needed to evaluate this upper bound. [recharge.csv](recharge.csv) also records the largest prefix excess if α=.99, in mg of Mg equivalent per cm². Additional reserve, variable return or different source labels change the conclusion. Input duration and energy may differ even at the same effective return.

## 3. A geometric certificate for tapered lines

[allocation.py](allocation.py) uses a 30 × 40 mm face. Split the length into k=1 or 2 symmetric portions ℓ=L/k, each ending at its own external bus of width b=1 mm/k. Let s=x/ℓ run from the free end or symmetry plane to the bus. In each pitch p=W/N take signed transverse coordinate y from the line center. The Cu area fraction f(s)=a+Dₛ s increases linearly. The symbol Dₛ now denotes the change in area fraction. R and rₘ are BP and metal sheet resistances respectively, r_c the specific BP-to-Cu contact resistance. A feasible **trial**, deliberately simpler than the actual current distribution, uses uniform reaction J.

* In BP the axial sheet current is zero. Transverse sheet current divided by J is y(1−1/f) inside the overlap and y−sign(y)p/2 elsewhere. Transfer into Cu at J/f in the overlap.
* Within Cu the sheet current divided by J is (ℓs/f, s y Dₛ/f²). Its divergence supplies 1/f. It is tangent to the tapered sides because the side slope is ±pDₛ/(2ℓ). The strip end injects uniformly across the base.
* In the external bus let z run from a free side or symmetry plane toward the nearest full-depth outlet, over span h=W/(2m) for m equally spaced centered contacts. Each span has an integer number of pitches. Set w(z)=1/f(1) across each base and zero otherwise. At depth v into the bus take normal current divided by J as ℓw(z)(1−v/b), along-bus current divided by J as (ℓ/b)∫₀ᶻ w. This accounts for entry and turning. Squared cumulative width averages to h²/3 + p²[1−f(1)]/6 by integration over each pitch.

Adding the trial powers gives g−1 ≤ E, with all integrals over s from 0 to 1 and S the bus sheet resistance.

~~~
ρ E = rₘ ℓ² ∫s²/f + r_c ∫1/f
    + p²/12 [ R ∫(1−f)² + rₘ Dₛ² ∫s²/f ]
    + S ℓ/b [ h²/3 + p²(1−f(1))/6 ] + S ℓ b/[3 f(1)].
~~~

The integrals are elementary, with ∫1/f=log[f(1)/a]/Dₛ and ∫s²/f=(Dₛ/2−a+a²∫1/f)/Dₛ² when Dₛ>0. For straight lines use the continuous limits 1/a and 1/(3a). The nominal taper gives dimensionless terms 0.046891 axial, 0.001425 transverse, 0.001071 contact and 0.003337 bus. At 2.9 A/m² the additional loss is at most ρJE=0.212 mV, compared with the intrinsic uniform reaction drop. This is a sufficient bound, without microscopic local heating or damage predictions. The [design sweep](choices.csv) uses 4–320 lines in multiples of four, minimum width 5 µm, base 6–100 µm at 1 µm increments subject to pitch. The rounded 120-line design is illustrative. Real line-edge, transferred-film and weld masses are absent.

## 4. Fair lower bounds, opposite edges and energy

Collapse every cross-section across the width. Discard all transverse, contact and bus dissipation. By Cauchy, reaction and axial energy cannot be smaller than for width-averaged reaction and parallel sheet conductances. With t the mean equivalent Cu thickness in nm and r its resistivity in nΩ m, the parallel G is bounded by 1/R+t/r. For constant cross-section and either ideal short edges or their symmetric halves, the resulting minimum g(c) is x coth x with x²=c ℓ²/(ρG). Thus for a uniform preload the negative mass excluding the common BP and bus is at least

~~~
max over checkpoints   min over t≥0   [0.000896 t + B x coth x],    c=F/B.
~~~

The objective is convex in t since x coth x = 1 + Σₙ≥₁ 2x²/(x²+π²n²). [joint.py](joint.py) bisects the derivative. This covers arbitrarily fine regular lines, even giving the competing metal perfect contact for the electrical relaxation. It requires a reacting boundary reaching the outlet for the stock comparison. A ballast, clearance, spatially tuned reaction or steered preload can evade that comparison. For the one-edge tapered **lower** bound, each of 2,048 longitudinal slices receives its largest width. The resulting profile is solved by transfer matrices. Bounds still use the full actual Cu mass.

**Differential drive.** For symmetric opposite outlets perturb the normalized driving voltages by ±δV/2. Odd symmetry leaves total J unchanged. By the maximum principle the normalized stripping disturbance is bounded by z=|δV|/(2ρJ) and that of the deposited profile by (1+ε)z. At each checkpoint the worst-case additional requirement is at most [D+(1+ε)P]z. At a contacted boundary the adverse signs with c=1−ε require at least [D+(1−ε)P]z extra on top of the balanced lower bound. A common current magnitude is assumed. The perturbations are far below the common drive, so the individual reaction signs persist. For the straight dual witness also bound extra odd-mode dissipation by testing a linear potential interpolation along L in both sheets and constant potentials in the buses. At unit area the extra voltage loss is ≤(δV/2)²[4G/L²+1/(3ρ)]/J, by minimum Dirichlet energy. Even and odd modes are orthogonal. [imbalance.csv](imbalance.csv) covers this term. The size of δV is hypothetical. Ordinary passive shared connections with no offset need no such budget. Arbitrary manufacturing asymmetry is outside this argument.

**Energy comparison.** Let U be mean voltage after uniform intrinsic losses but before collector losses, X common mass per area, m sufficient candidate mass, M competing lower mass, and V a candidate loss upper bound. At equal output charge, (U−V)/(X+m) > U/(X+M) iff U(M−m)/(X+M)−V > 0. [controls.csv](controls.csv) takes the smaller of regular and 25 µm foil M, U=1 V and X=40 mg/cm². The one-edge taper allows X up to about 72.39 in that comparison. [limits.csv](limits.csv) gives individual sign-changing brackets and bisected zeros. A missing zero means the bracket did not give the requested crossing. A negative margin loses a sufficient test. It does not prove the competing device delivers more. Common voltage, inputs, dwell, reaction law, material and charge assumptions need direct testing.

**Cross-check.** [check.py](check.py) independently meshes one symmetric half-pitch with linear triangular elements, lumped currents and a perfectly conducting short edge. A shared layer handles perfect contact, distinct coincident nodes handle finite contact. The finest grid (384 axial × 48 transverse per material region) gives initial utilizations 0.636805 for the six lines, 0.953556 for the taper and 0.968909 for the dual straight witness. The six-line series gives 0.636735. The corresponding robust Mg plus Cu estimates 3.15844, 1.94886 and 1.85206 mg/cm² are ideal-edge checks. Real tabs are excluded from that mesh. [Tests](test_collector.py) independently integrate the finite-bus work terms, solve 50 random networks with passive nodes, exercise profile controls and compare stored outputs. All bounds are analytic within their assumptions. Numerical evaluations use ordinary floating-point arithmetic.
