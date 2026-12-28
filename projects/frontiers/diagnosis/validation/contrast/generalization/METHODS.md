# How much of the current is observable?

[Results](README.md) · [Source, rights and replay](SOURCES.md) · [First plan](PLAN.md) · [Reserve plan](RESERVE.md) · [Access sequence](SEAL.md)

## Marker matching

Use seconds from the beginning of each selected discharge, voltage in V averaged over twelve series cells of a string and current in discharge-positive mA. Integrate trapezoids on source timestamps, including signed regenerative current. Use the same linear interpolation of time and cumulative voltage and charge at each marker. The primary C marker is the first consecutive pair crossing from at least the level to below it. On W each integer-second phase within a nominal 1,800 s period yields its first descending crossing between consecutive occurrences of that phase. Average crossing times and cumulative readings over the phases present on both legs, separately at each level. Require 90 or more shared phases at each level. On C→W use all valid W phases at each level. Thus the exposure is a **difference of averages of cumulative integrals**. It can differ substantially from the integral between two averaged timestamps. It has the same linear weights for every current channel within one comparison. The method has no measured phase synchronization guarantee. Its phases refer to time since stage onset.

A usable branch needs every cell reading within 2–4.5 V, finite, and a single relevant stage with strictly increasing timestamps and no gap over 2 s. [First literal readings](literal.csv) flag six inadmissible branch traces, the [reserve](reserve/literal.csv) two. [Predictions](predictions.csv) and [reserve predictions](reserve/predictions.csv) retain all intended comparisons and phase counts. A missing stage, unavailable landmark or nonpositive span or exposure precludes an estimate. The raw W sensitivity ignores phase and uses the C crossing rule. The earlier pulse detector, tested separately in [pulse_check.py](pulse_check.py), is used on these mean cell voltages without retuning. Its matched charge scores are descriptive, limited to its own eligible subset.

## Error identities for the clock

Let $H_i$ be hours between landmarks, $J_i$ their V h, $Q_i$ this branch's mAh, $R_i$ the average mAh of the three strings in those same windows and $M_i=I_* H_i$. The fixed scale $I_*$ is 640 mA for C and C→W, and 804.081066074 mA for W (the mean adapted discharge demand, including negative intervals). Write

$$G_i=(Q_i-R_i)/J_i,\quad g=G_2-G_1,\qquad
\widehat g=(M_1-M_2)/J_*.$$

Here $J_*$ belongs to the shorter leg, with the first used for ties. Zero and the fixed 3.7 V clocks use no meters. The latter compute $I_*(t_1-t_2)/(3.7\min(t_1,t_2))$ using discharge-start-to-3.50 times or the two spans. The integrated controls replace $M_i$ by $R_i$ or one third of the pack column's charge, and take exposure on the lower-charge side. They share some channels with $g$. A rotated label uses the next branch meter (1→2→3→1) on the original branch's windows.

The timing error decomposes exactly as

$$\widehat g-g=
\frac{Q_1-Q_2}{J_*}
+\frac{(M_1-R_1)-(M_2-R_2)}{J_*}
+(1-J_1/J_*)G_1+(J_2/J_*-1)G_2.$$

These are the columns `charge`, `timing` and `scales` of [pairs.csv](pairs.csv), [reserve copy](reserve/pairs.csv). Their signed sum gives the error up to table rounding. Their mean absolute values need not add. A change in measured charge can involve polarization or movement of the apparent states, load, sampling and calibration. The identity does not separate those causes.

For the exploratory [common-error audit](common.py), allow an arbitrary shared additive adjustment to the predictions within each block and load. The L1 loss of the adjusted predictions is minimized at a median of the observed residuals, since moving a trial adjustment changes every absolute loss with slope ±1 until it reaches a residual. Taking that minimum per block then weighting by available string count gives the sharp error floor for this correction class. A single shared prediction instead has floor equal to the mean absolute deviation of the labels from their block median. Even knowing the labels, a common correction cannot change the within-block ordering. Subtracting the block mean prediction, an available control, gives W MAEs of 3.87 and 4.99 mS. The no-change controls gave 3.05 and 4.49. These limits apply to the stated predictor classes only.

## Blind branch and sparse meter tests

Use $g_{\rm nom}=(Q_2-M_2)/J_2-(Q_1-M_1)/J_1$ as the meter-only target on the reserve. The current estimators simply substitute estimated charges for $Q_i$. Use $T_i$ for the pack-column mAh and $P_i$ for the sum of the two other branches. If $\widehat Q_i=T_i-P_i$, subtracting $Q_i$ leaves the closure discrepancy $\Delta_i=T_i-3R_i$. The prediction error is exactly $\Delta_2/J_2-\Delta_1/J_1$. A repeatable discrepancy per V h cancels, whereas a shift across protocols can dominate. A much larger absolute discrepancy could be invisible to this change metric. Neither the two other branch channels nor the pack column enters $g_{\rm nom}$. Unknown dependencies introduced by the recording system can remain.

For a sparse subset of target samples $S$ and any fully observed carrier $Z$, use the current reconstruction

$$\widehat X=Z+\mathcal L_S(X-Z),$$

where $\mathcal L_S$ is piecewise linear interpolation in time from those samples. Direct interpolation uses $Z=0$. The other choices are pack/3, mean of the two peers and pack minus both peers. All interpolants reproduce the sparse readings. The `_at` controls substitute those readings only on sampled rows, leaving the original carrier on others. Sparse columns get exactly the same target measurements, so all their differences are on hidden rows. This is offline gap reconstruction with future endpoints, with no demonstrated hardware sampling or power saving. Eligible voltage windows can weight the sparse samples differently from their count fraction.

For constant per-leg channel offsets, the reconstruction error $\widehat X-X$ is invariant because linear interpolation reproduces constants. For general $X,Z$, this error is precisely the interpolation error on the difference $X-Z$. If that difference is $K$-Lipschitz over a gap of length $s$, the absolute pointwise error at elapsed fraction $f$ is bounded by $2Ksf(1-f)\le Ks/2$ by weighting the distances to the endpoints. There is no assumption of smooth Hall signals in the empirical scores. When a load step is common to multiple channels, the difference may be easier to interpolate. Unshared timing or transients can reverse any advantage. The observed W MAE of 11.69 mS when interpolating against pack minus the peers even exceeds direct interpolation's 9.58 mS.

See [leg aggregates](reserve/legs.csv), [change estimates](reserve/contrasts.csv), [summaries](reserve/comparison.csv) and [blocks](reserve/comparison_blocks.csv). Grid 0 starts on row 0 and repeats every 64 rows. Grid 32 shifts the regular samples by 32 rows. Both include first and last. The `_full` rows use whole stages without marker selection. The unfilled controls do not depend on the grid. Each absolute cut counts signals on either side. `miss10` includes a wrong sign on a measured change of magnitude at least 10 and `false10` counts a signal at or above 10 on a measured magnitude below 10. Suffix `75` means 7.5, while `75at10` screens at 7.5 against a 10 mS target. Use each mode separately since they can reuse the same discharge.

## Sharp interval-mean uncertainty under current conservation

This exploratory check concerns the physical interpretation of the original share target $g$. For each window let $k=\Delta/H$ in mA. Allow bounded additive corrections $u_0$ to the total current and $u_1,u_2,u_3$ to the branches, each in $[-\eta,\eta]$. These are **errors of the resulting window means**. Linear conservation with no missing current paths requires

$$u_1+u_2+u_3-u_0=k.$$

Thus $\eta\ge |k|/4$ is necessary and sufficient. Use the larger floor across the pair. To bound a particular branch relative to the corrected mean, set $y=u_1+u_2+u_3$. Then $y$ ranges over $[-3\eta,3\eta]\cap[k-\eta,k+\eta]$. At fixed $y$ the largest correction to the branch share is

$$\min(\eta,y+2\eta)-y/3.$$

This follows by giving the other two branches their lowest feasible sum. The expression rises until $y=-\eta$ and falls thereafter. Project $-\eta$ onto the feasible interval to get its maximum $U(k)$. The minimum is $-U(-k)$ by sign reversal. Every endpoint is attained. With $c_i=H_i/J_i$, the sharp corrected change interval is

$$[g-c_2U(-k_2)-c_1U(k_1),\quad g+c_2U(k_2)+c_1U(-k_1)].$$

Each leg is independent in this calculation. [integrity.py](integrity.py) inverts these nested intervals numerically to find the smallest allowance admitting zero. [First](integrity.csv) and [reserve](reserve/integrity.csv) tables also show the interval with 10 mA slack above the pair's conservation floor. For example, in block 195 branch 1 the measured C change is −13.06 mS and the floor is 42.11 mA. At 52.11 mA the interval reaches −2.11 mS, below the original magnitude cut. Zero first enters at 54.08 mA. This construction cannot diagnose which channel caused the discrepancy. It assumes a closed current boundary and does not enforce a single calibration on all overlapping windows.

## Separate ranking stress test

Hold the recorded estimates fixed and perturb just the reference branch current by up to $e$ mA per leg. The half-width on $g_{\rm nom}$ is $r=e(c_1+c_2)$ for independent mean offsets, or $r=e|c_1-c_2|$ for a single offset on both legs. For predictions $a,b$, the worst gap $|a-z|-|b-z|$ over the target interval is attained at an endpoint, because this function is constant outside the two prediction values and monotone between them. Independent choices across pairs allow exact averaging of these worst gaps. The shift is to the reference used for scoring. Reprocessing the sparse inputs under a common offset would instead leave their meter-matching errors invariant as above.

For subtraction versus pack/3, [uncertainty.csv](reserve/uncertainty.csv) gives worst mean gaps of −1.58 and −1.53 mS at independent 2 mA errors on C and W. At 5 mA they reach +0.016 and +0.201 mS. Both stay negative even at a shared 50 mA allowance. These are conditional stress tests, with no assertion that the assumed offsets bound the equipment.
