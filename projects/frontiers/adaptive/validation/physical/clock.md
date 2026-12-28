# Testing a time-only inventory against a slower discharge

[Summary](README.md) · [Source audit](sources.md) · [Calculations](physical.py) · [Parent model](../first-stop.md)

## The slower discharge can be translated to a later fast start

Use time in hours, current in A and charge in Ah. First discharge at 1 C to 1.5 V. Reset the origin at that cutoff. Let $F(t)$ be the charge made accessible for the second discharge by elapsed age $t$ if unused, with no separate history or current effect. After resting $h$, a test at $r$ ends on the first equality between $F(t)$ and $r(t-h)$. A recorded charge $q$ puts this stop at $T=h+q/r$. The observations do not measure $F(h)$.

A successful slow test at $s<r$ delivering $c$ after rest $h_s$ implies an exact virtual fast test. Set

$$
D=1/s-1/r,\qquad z=h_s+cD.
$$

The fast demand starting at $z$ lies strictly below the slow demand until they meet at $h_s+c/s$. They have the same first stop, without any slope condition. The converse need not hold. A fast prefix alone cannot guarantee that the higher earlier slow demand succeeded.

For the experimental 0.2 C readout take $c=0.858788$, $s=0.68$, $r=3.4$ and $h_s=5$. The equivalent fast start is 360.620 min, and the actual slow stop is at 375.775 min. This uses the published rated capacity and the plotted total minus plotted first discharge. The second-discharge marker itself gives about 0.8614 Ah. Both readings are checked. [Stops](stops.csv) · [Source markers](zhang.csv)

## First-stop witnesses and the extra shape test

The five measured 1 C readouts grow over rests from 10 to 120 min. Their slopes in corrected stop coordinates, starting with the 10–20 min interval, are about 341, 285, 85 and **6.05 mAh/h**. The next secant required by the slow readout is **119.30 mAh/h**. Joining all six $(T,q)$ points gives a common nondecreasing inventory with late acceleration. Join the origin to the first point and hold constant beyond the final point. All trials meet it for the first time at their reported endpoints. The initial segment has slope about 0.881 A, faster than the slow discharge, but the slow test starts long after that segment. Without the optional zero anchor, a flat start reduces the required speed to 0.341 A and the existing [surface solver](../surface.py) fits with zero penalty.

Now add the **extra** condition that recovery speed cannot increase. A concave $F$ through fast endpoints $(T_i,q_i)$ has nonincreasing secants. At fixed fast rate, the slope in true stop coordinates is $k/(1+k/r)$ where $k=(q_j-q_i)/(h_j-h_i)$, a monotone transformation. Therefore every earlier fast pair bounds the virtual reading by

$$
c\le q_j+k(h_s+cD-h_j).
$$

For $kD<1$ this gives the forward ceiling $(q_j+k(h_s-h_j))/(1-kD)$. Compute the smallest ceiling across earlier pairs using only the training data. The 60–120 min pair predicts **0.383874 Ah** or less for the slow test. Ignoring the change of readout duration gives 0.381135 Ah. Both are too small. [predictions.csv](predictions.csv) also tests the paper’s **simulation** markers as a distinct control. The modeled fast plateau would predict at most 0.357 Ah by this criterion. Its modeled slow reading is about 0.910 Ah. This discrepancy can arise even within the paper’s mechanistic calculation. A single concave inventory is more restrictive than their transport model.

For a rate-dependent inventory let only the **fast** branch be concave. At the observed slow stop $T_c=h_s+c/s$, the fast branch is at most

$$
q_j + \frac{k}{1+k/r}(T_c-h_j-q_j/r).
$$

Subtracting that quantity from $c$ gives **0.470687 Ah**. A larger slow reading changes its own stop time, so this difference and the 0.474914 Ah forward prediction error answer distinct questions. A nonnegative rate penalty bounded by $K$ Ah/A requires $K\ge0.470687/(3.4-0.68)=0.173047$ Ah/A. This is conditional on the shape and matched-state assumptions.

The gap is sharp. Continue the last fast secant to the slow stop and then hold constant. Shift the whole slow trajectory up by exactly the gap. This represents instantaneous rate dependence even at the first cutoff. Linear interpolation in current gives a surface between the two rates. To fit the parent solver’s speed restriction with no imposed zero at age zero, extend the first measured secant backward from minute 13.5 to the origin on each branch. This gives a positive initial inventory, maximum slope 0.341 A and the same readings and rate gap. A shared zero at both rates would require a different construction. [paths.csv](paths.csv) gives the knots, [readouts.csv](readouts.csv) the delivered charges. The tests check every prefix and an alternative common trajectory.

A weaker sensitivity check compares only two secants. Let the fast branch’s average rise after the last fast stop and through the slow stop be no more than $M$ times the preceding fast secant. At the central values $M$ must reach **19.71** to avoid a positive gap. With independent ±20 mAh errors, the lower bound falls to **2.43**. [acceleration.csv](acceleration.csv) gives the trade-off, holding clocks and currents exact. A prolonged delay followed by a second release is not ruled out.

## What the error bars mean

These are worst-case budgets. For readings $a,b$ at starts $h_a<h_b$, allow independent ±$e$ Ah, ±$j$ h and a fixed calibration per rate. Put $a_-=\max(0,a-e)$, $b_+=b+e$, $c_-=c-e_s$ and $h_b^-=h_b-j$. The most permissive positive pair slope is

$$
k_+=\frac{b_+-a_-}{h_b-h_a-2j}.
$$

Use pairs with positive time separation. Set $D_+=1/s_{\min}-1/r_{\max}$. For the forward slow ceiling use $b_+,k_+,h_b^-,h_s+j,D_+$ in the preceding formula, with $k_+D_+<1$. For the required rate gap at the true slow stop use

$$
\frac{c_- - b_+ - k_+(h_s+j+c_-D_+-h_b^-)}{1+k_+/r_{\max}} .
$$

Take the largest lower bound and zero. At the stated pair condition the gap increases with the true slow charge. Writing the expression as $c_- - [b_+ + k_+(h_s+j-h_b^-+c_-/s_{\min})]/(1+k_+/r_{\max})$ shows why the highest fast and lowest slow currents are adverse. The unit tests enumerate the 256 corners of the active triple. Independent variation of the actual fast current between trials would need further bounds on rate effects.

At exact currents and clocks, **50.231 mAh** of independent error per reading still fails a necessary inequality. With **50.232 mAh**, move each reading to its lower endpoint and transform the slow one to its corresponding fast start. Take the least nondecreasing concave majorant including the origin. A point $(h,q)$ on this polygon maps to $(h+q/r,q)$ in elapsed time. The resulting concave common curve stays inside every reading band and passes direct prefix replay at both rates. These certificates bracket the sharp threshold for the rounded numbers. The controlling pair has changed to 30–120 minutes. The precision describes the algorithm. Instrument uncertainty remains unknown.

If the only error is the slow arm, it must be overestimated by at least 0.4749 Ah to meet the forward ceiling. Neither the captions nor the plots establish repeatability, so no probability is assigned. [All scenarios](sensitivity.csv)

## How to schedule the missing readout

With exact values, a 1 C trial beginning at the virtual start must recover exactly the slow reading under a common clock. For uncertainty, use the slow lower bound $c_-$ and target a **nominal** fast start of

$$
h_* = h_s+2j+c_-D_+ .
$$

The two clock margins prevent an earlier fast start or a later slow start from breaking the guarantee. If the new fast result were below $c_-$, the slow demand at that instant would have been higher. Either the slow test had already stopped with more than the fast reading, contradicting monotonicity, or its successful prefix rules out equality for the fast test. Thus $c_-$ is a lower bound. This implication needs no concavity.

On a concave fast branch, the actual reading is bounded above by the smallest $b_+ + k_+(h_*+j-h_b^-)$ across pairs. Subtract one new meter allowance from the common lower bound and add one to that fast ceiling before comparing reports. [sensitivity.csv](sensitivity.csv) includes both reports. With ±20 mAh, ±1 minute and ±1%, the guaranteed gap is about 222 mAh. With ±40 mAh, the intervals overlap. If the historical state cannot be reproduced, the contrast is unresolved regardless of timing precision.

## The reference cycle control

[Maurer et al.](https://doi.org/10.3390/wevj9020034) plot $g=100(Q_{4,\mathrm{pre}}+Q_{4,\mathrm{post}}-Q_2)/Q_{0.2}$. The relevant post-rest charge in these units is $y=g+B$ with $B=100(Q_2-Q_{4,\mathrm{pre}})/Q_{0.2}$. Within one rate and depth of discharge assume $B$ and normalization are fixed across pauses. $B$ may be large at partial depth. It cancels from all differences. No negative post-rest charges are inferred. A common additive offset can make the readings nonnegative, subject to any independently established cap.

For increasing starts at the same rate, an earlier test must stop strictly earlier. Otherwise at the later test’s stop the earlier demand is higher and its prefix impossible. Hence a nondecreasing inventory requires nondecreasing $g$. This condition also suffices without further cap or speed constraints. Interpolate the translated charges at their stop times. The segment slopes are below demand, so the first crossings occur where required.

The least uniform error for monotonicity is half the largest downward inversion, or zero. The running maximum of the lower endpoints attains it. For monotonicity plus concavity, take the least nondecreasing concave majorant of the gains at their starts. Half its largest vertical excess is necessary and sufficient because the majorant commutes with vertical translation. The translated slopes in stop time preserve the slope order.

As a separate diagnostic permit a declining stock. If the gain changes at secant $k$ points per hour of **rest**, the corresponding secant per hour of **elapsed time** is $k/(1+k/r)$. If $k\le-r$ no single continuous time trajectory works because stops would be out of order. Otherwise piecewise interpolation attains the maximum required rise and decline rates. [groups.csv](groups.csv) assumes $r=100$ times C-rate in points/h for this calculation only. At 20% depth and 0.2 C the largest required decline is about 10.36 points/h. The inversion test itself does not depend on that rate convention.

The full-depth series includes a plotted +0.275 point at zero rest. At an exact first cutoff with an immediate same-rate restart one would expect zero **second** discharge. The nonzero difference from the reference cycle illustrates why the distinction matters. Excluding the zero point changes the steepest inferred rise from 12.92 to 7.39 points/h. No rate comparison pools different pre-rest histories.
