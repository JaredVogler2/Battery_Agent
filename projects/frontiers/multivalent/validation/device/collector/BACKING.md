# What if the current collector is an ultrathin coating?

[Decision](README.md) · [Main repeated-history proof](METHODS.md) · [Material inputs](SOURCES.md)

These are secondary tests. They use the same nominal length L=40 mm, width W=30 mm and reaction resistance ρ=13.863385 Ω cm² unless varied. The first calculations remove the supporting BP sheet from the longitudinal conductance credit. The Mg is an inventory, with no parallel conduction credit. This challenges a nearly depleted support. A continuous Mg film could make a separate current-spreading layer unnecessary. The thickness optimization assumes the reported small-film conductances survive on a different substrate.

## Peak versus mean and an exact discrete coating design

Let normalized s run from free edge to full collecting edge. Longitudinal current normalized by J L is I(s), with I(0)=0 and I(1)=1. Local normal current divided by mean J is I′. In the linear reaction model

~~~
I″ = A(s) I,    A = L² Rsheet/ρ,    g = max I′ = I′(1).
~~~

Conservation and Ohm's law give the equation. The positive solution is convex. Constant A gives g=√A coth√A. With fixed reaction profiles the usable fraction of a uniform deposit through first exhaustion is 1/g. The additional collector-induced loss in terminal voltage is ρJ(g−1). These are complementary restrictions. A small *average* penalty alone does not enforce local survival.

**Lightest film for required fraction h.** Choose any sequence of layers from a finite menu with Cu thickness tᵢ and coefficient Aᵢ. Set y=I/I′. Then y(0)=0, y′=1−Aᵢ y² and y(1)=1/g. For λ>−min tᵢ define

~~~
C(y) = min over i with 1−Aᵢ y²>0 of (tᵢ+λ)/(1−Aᵢ y²).
~~~

On [0,h], tᵢ+λ ≥ C(y)y′ even for a backward trajectory. Set C=0 beyond h. Integrate to obtain ∫t ds ≥ ∫₀ʰ C(y)dy−λ whenever y(1)≥h. Equality holds by following the minimizing layers in order and choosing λ so the sum of transit lengths ∫dy/(1−Aᵢ y²) equals one. [transport.py](transport.py) uses pairwise intersections and a one-dimensional search. It checks agreement of the lower bound and realized design. If the lightest already suffices it wins. If the fastest cannot suffice, the target is impossible within the menu. At exact fastest utilization take the cheapest fastest layer everywhere.

At h=.9 the nominal 27/57/118 nm Cu menu needs **68.08 nm** mean, arranged 10.37/17.27/12.36 mm from the far edge. Of the three uniform choices only 118 nm suffices. Allowing continuous thickness and a different resistivity curve can erase that advantage. A constant additional 3 nm Ta is charged at 0.00501 mg/cm² for these coatings. The original Si substrate is assumed replaced. [frontier.csv](frontier.csv) records all prices and lengths.

**Joint mass minimum.** With m₀ ideal Mg mass for a single discharge, Uₘ=0.000896 mg/cm² per nm and M=m₀/Uₘ, minimize ∫t ds + M g. The physical I minimizes ∫(I′²+A I²) ds under the endpoints and the value equals g by parts. Minimize jointly by setting V(I)=minᵢ[tᵢ+M Aᵢ I²]. For V+λ>0

~~~
M I′² + V = M [I′−√((V+λ)/M)]² + 2 I′√[M(V+λ)] − λ.
~~~

The last two terms integrate to an endpoint bound, attained by solving I′=√((V+λ)/M). Choose λ to traverse 0 to 1 in unit length. [joint.py](joint.py) integrates each segment analytically. For the 3.02876 mAh/cm² initial activation demand, mean Cu is 90.17 nm and g=1.08226. Including Ta, thin BP and a bus, dry negative mass is **2.3964 mg/cm²**. An ideal-edge example of 175 regular 1 µm × 20 µm Cu lines at 18 nΩ m costs only 1.55915 + 0.82436 = **2.3835**. The discrete coating advantage is conditional. [cases.csv](cases.csv) also uses the B g(F/B) lower bound and B + F(g−1) upper bound for the 50-cycle tests. For repeated histories the gap is retained. The price of a tab is omitted in ideal-edge electrical tests.

An auxiliary relaxation at fixed average sheet conductance G gives a check on any coating-only optimization. Write A=L²/(ρG). Width and length averaging with Cauchy gives the lower functional ∫I′² + A(∫I)². For A≤6 its minimum has I=(1−b)s+b s², b=3A/(12+A), and value 1+b. For A>6 impose I≥0, giving I=0 through 1−d then I=[(s−1+d)/d]², d=(6/A)^(1/3), with value 2/d. The latter satisfies the Euler equation on the positive set and the inequality where clamped. Equality in the electrical relaxation would allocate conductance proportional to I. `smooth` in [transport.py](transport.py) is this ideal limit. It allows zero conductance and unrestricted grading.

## A sufficient current guard and damage

As a nonlinear stress replace the reaction law by j=(Vₜ/ρ)sinh(η/Vₜ) with Vₜ=RT/F=25.693 mV at 298.15 K. Here η denotes local overpotential. For j≤J/h its derivative is bounded by c/ρ with c=√[1+(ρJ/(hVₜ))²]. Drive an ideal edge at the potential giving J/h locally. The Riccati equation now has coefficient A times the actual normalized derivative ≤cA. Scalar comparison guarantees mean current at least (J/h)/g(cA).

In this guard only, use an idealized one-dimensional bus of sheet resistance S=0.0015 Ω and width b=1 mm. Any current in a passive path is bounded by total input. Under reflection symmetry the current and path length both halve at a centered outlet, or quarter for two tied quarter-point outlets. Set H=S W² L/b times 1, 1/4 or 1/16 for an end, center or two contacts. At cap potential on the tab, if the actual mean is ≤J then bus deficit is ≤HJ. Set the whole collecting edge at the lowest allowed potential. By monotonicity this decreases the solution. The edge current remains at least J/h−cHJ/ρ and the comparison above applies. Thus a sufficient condition for delivering J without exceeding J/h is

~~~
h [g(cA) + c H/ρ] ≤ 1.
~~~

This is a guard on the specified frozen model, without entry resistance, microscopic contact or a finite-width tab. A failed inequality is inconclusive. For the upper resistance interpretation of the film measurements and J=9 A/m², the minimum mean Cu meeting this sufficient guard at h=.9 with a centered outlet is 86.41 nm. A rounded 5/10/25 mm design, 91.375 nm mean, reaches a guarded **1.049 mA/cm²**. Replacing it with 8/12/20 mm misses this guard at 0.9 mA/cm² with a centered tab, though two ideal taps suffice. [certificates.csv](certificates.csv) · [measurements.csv](measurements.csv)

A severe localization example in [damage.csv](damage.csv) keeps BP at 457 Ω per square in parallel everywhere. Delete the coating over a transverse band adjacent to the bus. A **10 µm** gap reduces initial linear utilization from 92.47% to **82.42%** on the 5/10/25 design. A 100 µm gap at the far edge changes it by less than 0.001 percentage point. Multiplying intact sheet resistances of the copper by 1.2 reduces the centered guard from 1.174 to **0.465 mA/cm²**. Film stability near the contact matters more than spatially averaged conductance in this example.

## Exact regular stripe control

[sparse.py](sparse.py) models periodic parallel straight lines with perfect BP contact and an ideal collecting edge across both materials. The potential φ normalized to the edge solves −div(G grad φ)+φ/ρ=0 with unit Dirichlet edge and other edges insulated. Area mean U=1/g. With x measured from the bus, expand 1−φ in sine modes of k=(n+½)π/L. For each mode take out its constant-forcing Fourier coefficient. On each region i of a symmetric half pitch of transverse length ℓᵢ and conductance Gᵢ the remaining amplitude u solves

~~~
−Gᵢ u″ + (Gᵢ k² + 1/ρ)u = 1/ρ.
~~~

Let bᵢ=1/(1+Gᵢρ k²), μᵢ=√[k²+1/(ρGᵢ)], Tᵢ=Gᵢ μᵢ tanh(μᵢℓᵢ). Interface continuity gives w=(T₁ b₁+T₂ b₂)/(T₁+T₂). The mean within each region is bᵢ+(w−bᵢ)tanh(μᵢℓᵢ)/(μᵢℓᵢ). Average by width to obtain ūₙ. Then 1−U=Σ 2 ūₙ/(kL)². Because ūₙ≤min(1,1/(Gminρ k²)), the omitted tail from n=N is bounded by the smaller of 2/[π²(N−½)] and 2L²/[3π⁴Gminρ(N−½)³]. `regular.csv` uses 512 terms and rejects an unresolved threshold. It reports the first passing line count for each family and also the six-line reference.

For pruning, averaging G gives an optimistic longitudinal utilization. Separately grant each stripe perfect conduction and solve in the gap. Let a and b be the one-dimensional potential profiles from the side wall and the bus in the gap, each with unit potential on its own driven side. Then a+b−ab is a supersolution, since applying the reaction operator returns ab/ρ≥0. Average it in the gap and credit the metal width fully. Both optimistic controls must pass before evaluating the series.

## Inventory stress across other demands

[budgets.csv](budgets.csv) uses the 0.5 mAh/cm² F-BP assay and the [parent profiles](../profiles.csv) at 5.8 mg CuS/cm². For n returns assign the first n fractional deficits from F-BP to each repeated draw q. Require q(1+Σ[1−CEᵢ])g/2.205… in mg/cm² under identical normalized deposition and stripping profiles and uniform loading. Include the first subsequent draw. The cost would drop by the last column with perfect pre-patterning of the deposit. For the 3.02876 mAh/cm² activation demand and n=40 the required Mg alone is at least 3.9763 mg/cm². Adding only a thin BP layer and bus gives 4.8007. The corresponding ideal 25 µm foil needs a 94.58% mean return against that demand. The 5/10/25 coating needs 96.71% to stay lighter. This deliberately transfers the measured deficit from a **different** asymmetric excess-counter experiment. No conclusion about irreversible Mg loss or useful full-cell cycle count follows.
