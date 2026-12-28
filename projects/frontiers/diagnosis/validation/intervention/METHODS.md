# Which load changes are informative?

[Study](README.md) · [Sources and replay](SOURCES.md)

## From current balance to identifiability

Let $D$ denote net terminal delivery in mAh, including negative contributions from regeneration, $H$ the discharge hours and $J>0$ the terminal voltage integral in V h. With added parallel conductance $d$ and unknown background $g$ in mS, the effective depletion is $D+(g+d)J$. The instrument cannot distinguish starting inventory, terminal polarization, other sinks, load mismatch or measurement error without independent information.

**Known off.** When a verified ordinary discharge reaches the marker after delivering $D_0$, matching its effective depletion to a later run gives $g=(D_0-D)/J$. Substituting $D=I_* H$ and $J=3.7 H$ gives the voltage clock. With equal currents and a constant background $b$ already in the reference, the ideal reading for a further change $g$ is instead $g K/(K+b)$, where $K=I_*/3.7$. Equal readings can hide an arbitrarily large sustained background unless separately bounded.

For $R=H_0/H$ and an assumed $R=(1+g/K)w$ with $1-e\le w\le1+e$, the compatible interval is $[K(R/(1+e)-1),K(R/(1-e)-1)]$ intersected with the nonnegative half-line. Empty means the assumptions conflict. A fitted uniform error covering all given nominal targets is $\max |R/(1+g/K)-1|$. This is a retrospective diagnostic. [Clock intervals](clock_bounds.csv)

**Known increment.** Let $a$ be the lower load and $b$ the higher. Define $X=J_a-J_b$, $Y=D_b-D_a+dJ_b$. If effective mismatch is bounded by $E$ mAh and increment error by $u$ mS, a proposed $g$ fits exactly the independent closed budgets when

$$ |Y-gX|\le E+uJ_b. $$

The free mismatch can oppose the error in $d$ up to the sum of their radii. The signed central estimate $Y/X$ has gain $J_b/|X|$ on increment error. If $X=0$, all backgrounds or none fit. Declare abstention on a zero denominator. Two candidate loads separated by $s$ have disjoint observation bands iff $s|X|/2>E+uJ_b$. Failing this uniform guarantee does not imply every observation is ambiguous.

In the [primary +50 comparison](pairs.csv) the median gain was 4.38 and at +10 it was 20.06. For each increment, we retrospectively set $E$ to the largest observed absolute mismatch at nominal labels, assuming exact increments. The smallest common budgets, 64.74 and 214.56 mAh respectively, also allowed the competing background in 6 and 30 pairs. Re-estimating the +50 budget without each target cell left 24 correct singletons, five ambiguous and **one wrong singleton**. This illustrates the risk of transferring extrema. [Checks](budgets.csv) · [Code](bounds.py)

## An exact limit for any number of rates

This additional result followed the paired comparison. Take the effective rates

$$ k_i = D_i/J_i+d_i>0. $$

In a reduced experiment, fix these rates and observe the positive exposures $J_i$. An unknown common effective charge $C>0$ is allowed independent multiplicative variation per episode,

$$ (k_i+g)J_i=Cw_i,\qquad 1-\rho\le w_i\le 1+\rho,\quad 0\le\rho<1. $$

No independence in a statistical sense is required. Every point in this uncertainty box is admissible. For actual observations let $m,M$ be the minimum and maximum of the left sides. The smallest feasible $\rho$ is $(M-m)/(M+m)$, attained at $C=(M+m)/2$. Every observation matters to this fitted cost.

**Uniform separation theorem.** For two possible backgrounds $l<h$, write $r_i=(k_i+h)/(k_i+l)$ and $S=\max_i r_i/\min_i r_i$. There exists a single exposure vector compatible with both backgrounds exactly when

$$\rho\ \ge\ \rho_* = \frac{\sqrt S-1}{\sqrt S+1}.$$

Since $r_i$ decreases in $k_i$, **only the smallest and largest rates enter this boundary**.

*Proof.* Let the two explanations have capacities 1 and $c$ by choice of units. Their interval predictions for each $J_i$ overlap iff $c \in [r_i/L,r_i L]$, where $L=(1+\rho)/(1-\rho)$. A common $c$ exists iff $S\le L^2$. At equality choose $c=\sqrt{\max_i r_i\min_i r_i}$ and take the larger of the two lower exposure bounds at each rate. This constructs the same record under both backgrounds. Enlarging the tolerance preserves it. [Witness and checks](span.py)

This is a result for a particular reduced observation model. It applies directly to controlled rates under its assumptions. In measured histories $D_i/J_i$ can depend on the voltage trajectory and load. The [empirical replay](span.csv) **conditions on those ratios**. It does not prove that an electrochemical cell can realize every constructed waveform or that extra measurements never help. Random noise averaging, within-discharge dynamics, coupled errors, calibrated capacity or other sensors change the problem.

**Two rates.** For fixed $K$, known added dose $d$ and exposures proportional to time, the predicted time ratio is $A_g=1+d/(K+g)$. Treat direct ratio error instead as a multiplier in $[1-e,1+e]$. With independent fractional uncertainty $p$ in the increment under each explanation, set

$$ A=1+\frac{d(1-p)}{K+l},\qquad B=1+\frac{d(1+p)}{K+h}. $$

Disjointness requires $A(1-e)>B(1+e)$, equivalently $e<(A-B)/(A+B)$. For $p=0$, this ratio-error boundary equals $2\rho_*/(1+\rho_*^2)$. The per-discharge capacity tolerance and time-ratio tolerance have different units of comparison. If $l=0$ and $h=d$, put $x=d/K$. The ratio limit is

$$ e_*=\frac{x^2}{2+4x+x^2}. $$

Thus the useful discrimination shrinks quadratically for small equal increments and target gaps. In a known-off comparison between background labels 0 and $d$ the corresponding limit is $x/(2+x)$. At fixed gap $h$ and $l=0$, **no finite increased probe size** can guarantee distinction for $e\ge h/(2K+h)$. Below that ceiling the probe must exceed $2eK(K+h)/(h-e(2K+h))$. This mathematical bound gives no permission or recommendation to increase physical load.

For $K=720/3.7$ and exact +10 mS, the direct ratio tolerance is 0.1196% and the per-discharge capacity tolerance is 0.0598%. At +50 they are 2.134% and 1.067%. Using actual $D/J$ instead gives median per-discharge boundaries 0.0620% and 1.0934% in [span_scores.csv](span_scores.csv). For the three-record test the two possible nominal starts were 0 or $5/3$ mS and successive increments $5/3$ mS. Cycles (9,10,16) and (10,16,18) share episodes. Either the outer pair or the entire triple gave the true nominal label a smaller fitted cost in just 16 of 30 comparisons. None gave a fitted cost below its uniform boundary.

## Measurement and controls

* [Pairing](comparison.py) uses the [prior landmark extraction](../challenge/MEASURE.md). Series 1, 2 and 3 run from origin to 3.90, 3.60 and 3.50 V. Series 3-1 subtracts the first marker from the third. `full` runs to the last supplied discharge sample. The four increment choices match Table S5. For each pair, the other-cell constants are separate medians of ordinary $D$, $H$ and $D/H$. `single` uses the ordinary charge minus observed charge over observed exposure. `single_clock` uses only the two durations and calibrated current with 3.7 V. `single_V` replaces its denominator by actual exposure. `clock` and `pair_V` make these substitutions in the known-increment formula. `fixed` uses measured charge with $3.7H$. `calibrated` fits an intercept and slope on the other cells' first-episode deficits using the same dose comparison. The midpoint guess has no signal input. Scores retain negative readings for bias and raw absolute errors. Binary errors use inclusive thresholds, without abstentions in the dynamic primary sample.
* Constant-current comparisons pool different rates within chemistry. Population controls therefore have a weaker basis there. Leg times in this sensitivity are differences of archived totals rounded to the nearest second, since the two aggregate files have different decimal precision and the residual is under 0.00002 s. Without this correction, equal-duration pairs would have spurious near-zero denominators. At +50 mS, two of 64 NCM811 fixed-voltage ratios are undefined and six actual exposure differences are negative. The actual-exposure MAE exceeds 2,000 mS. This is an ill-conditioned measurement. Exclude the duplicated cell 30 ordinary slot at 200 Ω and cell 7 ordinary 30 Ω with a failed endpoint, omitting any contrast requiring a missing record.
* [Voltage replay](voltage.py) follows [the event plan](VOLTAGE.md). A detection becomes available at the first sample strictly after the 150 s search window. Interpolate the pre-step timestamps and cumulative voltage between the bracketing events. The input is a segmented discharge with a valid start, stored order for repeated timestamps and no file attributes. `aligned` reuses the voltage anchors with measured current and exposure. In cell 55 cycle 20 at 9,324 s the voltage stepped from about 3.528 to 3.493 V as logged current changed from zero to −0.0267 A. The next current sample was −0.607 A at the same timestamp. A current trigger below −0.4 A chose the later row and hence an earlier apparent crossing. This accounts for some apparent voltage advantage over unaligned metering. The first- and last-row 1 Hz stress tests interpolate linearly after collapsing duplicate times. They cannot reconstruct unsampled transients.
* [Calibration](calibration.py) uses an affine fit or the nearest other-cell median for each allowed label, breaking ties toward the smaller label. Fitting uses only the stated group and scope. The strong-only fit is given the target range. The retrospective oracle is [the earlier monotone dynamic program](../validation.py) applied to the signed scalar reading. Scores on the same cell or sharing a reference are dependent.
* [Reference refresh](change.py) compares positions six onward with all six consecutive times and the initial time present. First, previous, median of five and fourth-smallest of five require no labels during replay. The fourth-smallest stays in the ordinary range when up to three earlier discharges are shorter and all others ordinary. Four identical shorter episodes displace the reference. For fixed-load histories the target is **change from the cell's fixed assignment**, always zero. Scoring excluded 67 incomplete windows out of 5,035.
* [Rate comparison](rates.py) uses the ordered six programmed currents indexed 1 to 6. For pair or triple weights $w$, solve $g=-\sum_i w_iD_i/\sum_i w_iJ_i$. Pairs use $(1,-1)$. Triples at $a<b<c$ use $((c-b)/(c-a),-1,(b-a)/(c-a))$. These remove any intercept and slope in effective capacity versus programmed current. Curvature, history or actual current variation can defeat cancellation. At 1.10, 1.65 and 2.20 A the median estimate was +77.65 mS and 22 sweeps on each cell crossed 10 mS. The slowest triple gave a median +0.035 mS but a minimum −22.20 mS. Changing from tester counters to integrated currents gave the same crossing counts for both triples. All 15 pairs gave zero positive crossings at 10 mS and many large negative errors. [Per sweep](rate_tests.csv)
