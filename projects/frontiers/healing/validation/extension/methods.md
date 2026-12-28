# From visible shell to charge and energy limits

[Results](README.md) · [Source reconstruction](sources.md) · [Plan](plan.md)

The numerical ranges below are deterministic consequences of assumptions. They do not cover all causes of experimental or specimen variation. Reported precision in the CSV files is for replay. No statistical population of discs can be inferred from figures showing one trace per condition.

## An outer-layer test

Use $F=96485.33212/3.6$ mAh/mol and molar masses 28.085 and 6.94 g/mol for silicon and lithium. A host at $\nu$ Li/Si has charge $c=F\nu/(1000 M_{\rm Si})$ mAh per mg of initial Si. At 3.75 this is about 3.58. Lithium alone contributes at most $h=F/(1000 M_{\rm Li})$ mAh/mg. Assume one electron per released Li.

For compact initially spherical particles of diameter $d$, let $f$ be the fraction of initial silicon atoms in the converted shell. Let $\alpha$ be its volume per Si atom divided by that of the original silicon. Retain the original atomic density in the unconverted core. With concentric, nonporous phases, conservation of Si atoms gives the final thickness

$$
t=\frac{d}{2}\left[\left(1+(\alpha-1)f\right)^{1/3}-(1-f)^{1/3}\right].
$$

The core volume is $1-f$ and the final particle volume is $1+(\alpha-1)f$, both relative to the initial volume. For $\alpha\ge1$, thickness increases strictly with $f$. [inventory.py](inventory.py) inverts the expression by bisection. If every initial diameter is at least $d$, the same maximum converted fraction bounds any total Si-weighted mixture. If some fraction $w$ of the mass is finer than $d$, granting complete reaction to all of it yields $f_{\rm needed}\le w+(1-w)f_{\rm max}$. Thus even completely reacting fines would have to represent at least 9.9% of Si mass in the 5 nm, 1 µm crystal-density example. Such fines have not been ruled out.

The [Zeilinger et al. 298 K structure](https://doi.org/10.1021/cm402721n.s003) contains 60 Li and 16 Si atoms in 1220.5 Å³. Compared with eight Si atoms in a [5.431 Å diamond-cubic cell](https://doi.org/10.1038/s41598-018-38112-2), this gives $\alpha=3.810$. This is a reference phase. An HRTEM image of an amorphous interface is not a density measurement. Setting $\alpha=1$ fictitiously assigns the layer the full Si atomic density of pure silicon even after inserting lithium. The 4.4 stress uses this already generous convention.

A separate shape test uses a bound on **final** area. For convex particles, each inward parallel surface has no more area than the outer surface by monotonicity of convex surface area under inclusion. Integrating inward to depth $t$ bounds the layer volume by $At$. Equivalently use the coarea formula for distance from the boundary. Summation works for any collection of such particles. If $Q$ mAh is recovered from a layer no richer in Li per volume than the above crystal,

$$
A\ \ge\ \frac{Q N_A}{F t}\frac{1220.5\times10^{-30}}{60}
$$

in m² for thickness in metres. Divide by the initial grams of Si. The necessary 34.7 m²/g at 5 nm becomes 26.7 at 6.5 nm. Strongly nonconvex, internally cracked or porous grains require accounting for internal participating area and may evade this geometry. The same bound works if every surface at inward distance $s\le t$ is independently bounded by $A$. A BET area in isolation is not a reaction-depth measurement. The four projected fields in Wang Fig. S3 cover approximately 0.94–1.43 µm in colored area-equivalent diameter under our thresholds. These are selected **field** measurements. Some fields show several objects. They cannot establish an initial size distribution, a minimum size, or the absence of internal area. [Table](geometry.csv)

## Paired terminal charge

Let $A_j$ and $T_j$ be net terminal input through endpoint $j$ on control and treated cells, in the same positive-active mass units. Charge is positive and discharge negative. Define $D_j=A_j-T_j$. If the treated negative initially carries $L$ more charge, the difference of their charge inventories at $j$ is

$$
L-D_j-(P_{T,j}-P_{A,j}),
$$

where $P$ is cumulative consumption other than storage. This requires consistent charge counting and no other unmetered input. Set the differential consumption to zero as a restricted null. Further require the inventory difference to stay between 0 and $L$, as would be the case for a bounded additional store on an otherwise common trajectory. This is equivalent to $0\le D_j\le L$ for every $j$. If the difference only runs down, $D_j$ must be nondecreasing. No requirement of a physically unidirectional current in every electrode is implied by the first model.

For fixed $L$, the least uniform cumulative residual allowing a nondecreasing depletion is

$$
\max\{0,\ -\min_j D_j,\ \max_j D_j-L,\ \tfrac12\max_{i<j}(D_i-D_j)\}.
$$

The first three terms enforce the box. The last enforces ordered intervals of radius equal to the residual. Sufficiency follows by taking the running maximum of zero and the lower ends of the intervals. For unrestricted replenishment omit the last term. [checks.csv](checks.csv) gives 0.0837 mAh/cm² at the central readings for either half-cell reserve scaled to 0.85 mg Si/cm². The robust lower bound of 0.0560 follows already from half the least downward step on charge three. Changing loss, altered access to ordinary silicon, unequal positive states or a different pressure and specimen history are legitimate alternatives. The equality of losses is a strong assumption.

### Shared axes and efficiencies

[Fig. S8 readings](activation_readings.csv) give the charge and discharge widths $c,d$ from the common zero, the shared span 455 px for 250 mAh/g NCM83 and the printed efficiency $e$. Each end is allowed ±3 px. The common origin moves ±1 px, the span ±2 px. Efficiency rounded to 0.01 percentage point gives $e_\pm=e\pm0.00005$. The central input is discharge divided by efficiency. The direct input reading is a sensitivity. All central implied endpoints lie within 3 px of the directly read values.

At a fixed axis let charge and discharge lie in $[a,b]$ and $[p,q]$. The lower and upper charge are $\max(a,p/e_+)$ and $\min(b,q/e_-)$. For discharge they are $\max(p,e_-a)$ and $\min(q,e_+b)$. To minimize net input take the smallest charge and highest efficiency, and reverse them to maximize it. [sequence.py](sequence.py) checks that these corners actually attain both bounds for these data. They need not do so on other figures. Extremal net and charge bounds move in the same direction with each common origin and scale. Cumulative limits at a charge endpoint use all preceding nets and that charge. Discharge endpoints use all nets through that cycle. Marginal differences between endpoints do **not** add to the cumulative extrema. The direct sensitivity independently combines charge and discharge endpoint intervals, deliberately relaxing calibration correlations.

An independent [linear program](verify_lp.py) chooses each arm's common scale $z\in[250/457,250/453]$ and scaled origin error $|v|\le z$. Each reading of width $x$ becomes $(x-3)z-v\le Q\le(x+3)z-v$. It enforces $e_- Q_c\le Q_d\le e_+ Q_c$ jointly. All 24 endpoint and step extrema agree. With $0\le D_j\le L$ imposed jointly, the smallest feasible $L$ is **0.29066 mAh/cm²**. This is slightly above the marginal lower bound on the final difference.

Use the reported 10.20 mg/cm² of positive active mass for scaling, also consistent with the 10.178 annotation in Fig. 5c. If this were instead 10.20 mg/cm² of positive *composite*, rescale absolute differences by 0.7. Wang's nominal N/P is consistent with $0.85\times2500/(10.20\times175)=1.19$. The half-cell 1:10 Li:Si is approximate. The nominal Li feed per full-cell disc is unverified. Using only an endpoint pixel error of ±3 and the same ±1/±2 axis allowances, the half-cell reading spans 0.550–0.563 mAh. The reported 0.57 is outside. Either specimen differences, plot precision, rounding or reporting could matter. No discrepancy here independently assigns a phase.

## A coupled mass constraint

Let $m=s+l$ be total binary mass, silicon plus Li. For an outward target $D$, released share $p$, first input $Q$, reserve ratio $R$ and accessible share $u$ of **net inward** room, require two independent tests

$$
p h l\ge D,\qquad u(c s-hl)\ge RQ .
$$

The admissible Li mass lies between $D/(ph)$ and $(mc-RQ/u)/(h+c)$. The smallest feasible total mass is $RQ/(uc)+(D/p)(1/h+1/c)$. At fixed ratio $r=l/s$, the smallest total mass is $(1+r)\max\{RQ/[u(c-rh)],D/(phr)\}$ if $rh<c$. These are exact arithmetic screens for the model. True access, release and other chemistry could change with mass. An initial stock tied up irreversibly before use cannot simply be counted twice. These tests use fresh matched witnesses and place all initial Li in the host for the inward test.

[windows.csv](windows.csv) uses marginal upper readings for the stress case. Maximal initial input and maximal $D$ need not occur together. This choice protects both specifications across the stated range. [recovery.csv](recovery.csv) uses the smallest total mass and gives half the Li interval width times the 8 mm disc area in µg. A zero width may be an empty interval. Check the adjoining endpoints. [kim.csv](kim.csv) uses the higher of input estimates from [F17](../consistency.csv), reported materials energy and fixed delivered energy. The demonstrated half-cell return per Si mass has **not** been transferred as a proven result. The case only borrows the dimensionless target $0.307835/2.274544$.

## Separating relative rate response from monotone decline

Let $y_i$ denote observed discharge at rate $k(i)$ with interval $[a_i,b_i]$. For the weaker comparison the unknown slow baseline $B_i$ at the intervening rates lies between the lower bound on the return marker and the upper bound on the preceding slow marker. A block's mean $y_i/B_i$ is therefore at least its mean lower discharge divided by the upper baseline and at most its mean upper discharge divided by the lower baseline. This test allows the rate response to change every cycle. [discrimination.csv](discrimination.csv) also solves for a symmetric expansion of these baseline ranges sufficient to erase the bound. It does not prove such a rebound occurred.

The more restrictive test assumes a common response per rate and nonincreasing slow baseline throughout. For a multiplicative response set $Y=\log y$, $H=\log B$, $p_k=-\log(y/B)$. For the additive comparison set $Y=y$, $H=B$, $p_k=B-y$. Write $[l_i,u_i]$ for the transformed reading intervals. Fix $p_{0.1}=0$ and require nondecreasing penalties with rate. Baseline feasibility is equivalent to

$$
p_{k(j)}-p_{k(i)}\le u_i-l_j\quad(i<j).
$$

Necessity follows from $H_i\ge H_j$. Sufficiency follows by choosing $H_i=\max_{j\ge i}(l_j+p_{k(j)})$. The [solver](rates.py) treats each inequality as a directed edge from $k(i)$ to $k(j)$. A negative cycle means no fit. With shortest distances $d$ and slow node 0, the exact interval for $p_k$ is $[-d(k,0),d(0,k)]$. Each endpoint is attained by taking all potentials to be respectively negative distances to 0 or distances from 0, by the triangle inequality. Independent cells can realize opposing extremes. [Optional optimization](verify_lp.py) instead fits all 25 latent baselines per cell explicitly. Feasibility of exact marker centers fails. About one pixel of tolerance restores it. The primary three-pixel and five-pixel calculations allow uncorrelated marker shifts. An entire block of five on one trace is one exposure history.

## Energy limits

Let $e$ be integrated Wh/kg of positive active material, $a$ its areal mass in mg/cm², $m$ the total masses per area of both electrodes, and $k$ all other repeating and allocated mass. Then delivered energy is $ae/1000$ mWh/cm². Specific energy is $ae/(m+k)$ Wh/kg, requiring $k\le ae/E-m$ at target $E$. A negative limit denotes a shortfall before adding any other layers. For Wang count $a/0.70$ positive composite. For Ji count nominal composite $M=40$ or $115$, $a=0.70M$. Their stated N/P convention gives $s=a(150/3600)\mathrm{NP}$ mg Si/cm², with total negative $s/0.6+0.2(3.6)s/h$ under the assumed 20% preload. [Alternative columns](energy.csv) omit the added Li entirely. [np_target.csv](np_target.csv) checks gross N/P against energy and inward capacity separately. [active_fraction.csv](active_fraction.csv) instead keeps active material fixed and solves for its necessary mass fraction.

The pellet-inclusive column assigns the entire reported separator to the active footprint. For Wang that is 200 mg on an 8 mm active diameter, despite the 15 mm pellet. For Ji it is 80 mg on 10 mm. These laboratory assemblies differ strongly from the thin repeat implied by a 300 Wh/kg target. Additional collectors and fixture mass are excluded even in that column.

### The most generous return-only bound

Give the new negative pure silicon, perfect extraction and capacity $c$ mAh per mg. Keep the original positive and output profile. For discharge $q$ mAh/g active and total positive composite $M$,

$$
k\le a e/E-M-aq/(1000c).
$$

The shared horizontal scale matters. The right side equals $a/E$ times the integral of $V-E/(1000c)$ against specific discharge, minus $M$. The shifted voltage is positive throughout. Therefore the upper step calculation in [quadrature.py](quadrature.py) uses the **upper** endpoint $q_+$ in both terms. The separate looser calculation uses the lower return with the high energy. Both exclude 6.366 mg/cm² in the 115 mg case even at 4.4 Li/Si. At the favorable 0.3 mA/cm² corner the shortfall is 0.640 mg/cm². An alternative source would have to supply at least $0.640c=2.69$ mAh/cm² even if it added no mass, **if** this revised stack achieved the target. There is no evidence the actual specimen did so. At the reported composition and N/P 2, even the unphysical cost-free preload gives at most 292.9 Wh/kg in that case. [Redesign checks](redesign.csv)

## Equal current and late-cycle checks

The two areal-current grids in Ji Fig. 6E and F do not intersect. Do not interpolate a central estimate. Assume per-face energy cannot increase as discharge current increases along these labelled rate conditions. This excludes arbitrary shifts in preparation, cutoffs, specimen or charging that could reverse that ordering.

* Near a common specific current, 0.42 mA/cm² on 28 mg active equals 15.00 mA/g and 1.2 on 80.5 mg equals 14.91. The smaller loading is tested slightly harder. Anywhere between those currents its favorable ordering in Wh/kg survives other mass below **11.79 mg/cm²** under the adverse reading and independent N/P extremes. The central observed tie at 23.34 uses the two neighboring currents, without an exact match.
* At the **same** total 1.2 mA/cm², bracket the medium face between measured 0.84 and 2.1. For two equal-current parallel medium faces on the same footprint, bracket each 0.6 by 0.42 and 0.84. Compute the mass per face at equal Wh/kg as $k=(e_1 m_2-e_2 m_1)/(e_2-e_1)$, using **areal** energies $e_1,e_2$ here. The [tie intervals](crossovers.csv) are 1.19–30.66 mg/cm² and 7.91–37.00 mg/cm² respectively. Below the lower endpoint the medium option wins on Wh/kg. Above the upper endpoint the high loading wins. The parallel case assumes equal sharing and identical per-face costs. Even twice the upper medium areal energy, 29.72 mWh/cm², is below the lower high-loading 31.18. The specific-energy advantage would not deliver the same total work.
* Fig. 6D labels 2C charge and 0.5C discharge. The prose refers to 2C on both. The late marker near cycle 150 gives 3.15 mAh/cm², about 95% relative to the plateau near cycle 24 and 78% relative to the first marker. At the 4.1 V ceiling for every delivered coulomb, the center gives 292 Wh/kg of electrodes and the high reading 302 at N/P 2. Even this upper reading leaves just **0.27 mg/cm²** for everything else at 300. Use [late.csv](late.csv) as a ceiling, without assigning the 150-cycle result to another rate.

## Timing control

For the [Sanders measurements](nmr.csv), define plotted plated-Li integrals $A,B,C$ during constant voltage, late in open circuit and after discharge. The reported fraction $(A-B)/(A-C)$ is a change in arbitrary signal units. For independent row uncertainty ±$p$, rows increasing downwards $y_A<y_B<y_C$, and ordered bands, the extremes are $(y_B-y_A\pm2p)/(y_C-y_A)$ by direct differentiation. Both readings and both marker methods give at least 30% before discharge under ±3 px. The changes **within open circuit alone** on the plated trace are only 3 and 5 px and can lose their sign under that allowance. The disordered Si signal falls by 27 and 29 px within the same interval. Even the electrolyte signal declines by 9 and 10 px. Dividing the plated readings by the electrolyte readings gives different estimates, not a calibrated normalization. The signal window includes possible chemical exchange, relaxation, differential visibility and fitting effects. A metal peak disappearing early cannot itself demonstrate external reversible return.
