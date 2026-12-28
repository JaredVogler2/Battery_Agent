# Measurement, ambiguity and exact calculations

[Results](README.md) · [Source ledger and replay](SOURCES.md)

## Signal and controls

On ordered samples of an isolated discharge, seek a drop of at least 100 mV and a rise of at least 100 mV 25–38 s later. Require a drop of at least 10 mV 120–150 s after the first drop and retain the largest drop in this window. Use the voltage immediately *before* that later step. Separate accepted first drops by at least 250 s. A marker is available only after the 150 s search closes. The repeated pulses in this dataset support this rule. The selected voltages need not be equilibrium voltages. A different waveform or logging convention can invalidate the method.

At each first downward crossing of a chosen level in this sequence, linearly interpolate between the two bracketing markers. Interpolate elapsed hours $h_i$, the cumulative integral $j_i=\int V\,dt$ in V h and, for current controls, $D_i=-1000\int I\,dt$ in mAh, with $I$ in A and $t$ in hours. The sample integrals use trapezoids and retain repeated timestamps. A voltage-only comparison substitutes $I_*h_i$ for $D_i$, where $I_*$ is the externally supplied effective terminal current. Timing and current delivery can differ because of load steps, sign changes, interpolation, recording differences or an incorrect scale.

Let $a,b$ denote two discharges and use $\Delta$ for the interval from a high to low voltage. In the matched accessible-charge model,

$$\Delta D_a+g_a\Delta j_a=\Delta D_b+g_b\Delta j_b.$$

If either conductance is zero, $d=\Delta D_a-\Delta D_b$ reveals the direction. For $d\ge0$ the difference $g_b-g_a$ is $d/\Delta j_b$. For $d<0$ it is $d/\Delta j_a$. Both exposures must be positive. Switching the two observations negates the answer. For $g_b>g_a>0$ and the correct sign, the first expression instead reads $g_b-g_a\Delta j_a/\Delta j_b$. Under a constant voltage $V$ and terminal current $I_*$ this attenuates the change by $I_* /(I_*+g_a V)$. Equal time and voltage can conceal a shared background. Initial mismatch cancels only when its charge equivalent is constant across the two landmarks.

The symmetric clock control uses total time $h$ to 3.50 V and $I_*(h_a-h_b)/(3.7\min(h_a,h_b))$. Other controls use the same formula with interval times at 3.7 or 3.75 V, or forward-only denominators. The symmetric methods all use the signs of measurements, with labels consulted only for scoring. [signed.py](signed.py) evaluates the regular and skipped pairs separately. Strong transitions use $|g_b-g_a|\ge10$ mS. The score at threshold $\tau$ counts a miss if $\mathrm{sign}(g_b-g_a)\hat g<\tau$ on a strong transition, a false crossing if $|\hat g|\ge\tau$ otherwise. The compatible threshold giving fewest misses with no false crossing must exceed the largest absolute weak reading. Here those maxima are 7.958 and 8.157 mS for the two-state and symmetric start clocks. Four and fifteen directed strong readings, respectively, fall at or below those values.

The absolute-reference analysis uses $g_a=0$ from the experimental design. [reference.py](reference.py) selects the last earlier ordinary trace, independently of the recorded voltage. Predictions remain signed in [ordinary.csv](ordinary.csv). To compare with the earlier study, [verified.csv](verified.csv) computes MAE after flooring negative readings at zero, including `MAE_strong` on 95 nominal loads of at least 10 mS and `MAE_all` on all 513 comparisons. The untruncated errors, worst individual and second-largest strong errors and sign bias are separate fields. [analysis.py](analysis.py) also compares the very first sample and unverified previous trace. The latter is loaded on return transitions, where flooring negative results artificially favors an absolute prediction of zero. Do not confuse those results with [signed changes](direction.csv).

Both analyses include separate least-squares affine calibration and a nearest-centre classifier on the other cells of the same chemistry, including the weaker doses. Each nominal target has one median centre. Ties select the smaller signed target. The signed calibration sees only the other cells' adjacent changes. The additional controls in [verified.csv](verified.csv) use up to two, three, four or seven earlier ordinary references and take a median of the estimates, or combine two estimates by minimum, maximum or mean. For instance a median over the last four available ordinary comparisons gives zero false and one missed at 7.5 mS but raises strong MAE to 1.824. Such choices were explored on the same data.

## Voltage placement and a three-state certificate

For a known ordinary reference, let $Y_i=D^a_i-D^b_i$ and $J_i=j^b_i$ at levels $v_i$. An offset $\beta$ absorbs a common difference in initial charge. Model a shift of apparent voltage due to the shunt by $gR v_i/1000$ V. Linearizing the reference curve gives

$$Y_i=\beta+gJ_i+\lambda p_i+e_i,\qquad p_i=10^{-3} v_i(-dD^a/dv)_i.$$

Use a secant to neighboring states, one-sided at the window edges. Physically $\lambda=gR$ for a single resistance $R$ in ohms and conductance in mS. We also allow $\lambda$ to be independently signed and unrestricted. This protects against one specified shape of error. Higher-order deformation, state-dependent resistance, temperature, hysteresis and timing distortion can invalidate it.

With $z_i=J_i-\bar J$, [instrument.py](instrument.py) returns $\hat g=z^TY/z^T(J+Rp)$, cancelling $\beta$. Its worst amplification of independent charge errors of size $E$ at fixed regressors is $E\lVert z\rVert_1/|z^T(J+Rp)|$. It reports half the range of the resulting residuals as the smallest possible maximum residual after recentering the intercept. The pulse proxy divides the median matched reference voltage jump by the assumed 4.725 or 4.2 A step. The first measured step medians are 4.7303 and 4.2559 A, respectively, so this is an approximation even before polarization effects. The [controls](scores.csv) include $R=0$, fixed values, the test rather than reference jump, projection of $p$ as an extra free linear regressor, and the uncentered fit suppressing the offset. The crude `short` control converts the paired difference at 45 s before the landmark into a rate using mean differential capacity. It errs by 34.46 mS on large additions with unverified adjacent baselines. A fixed 40 mΩ over 4.00–3.60 V actually gives slightly lower pooled MAE than the reference pulse proxy, 1.58 vs 1.61 mS. The earlier 3.90–3.50 V two-state test gives 2.04 mS using refreshed ordinary references. Extending the upper state to 4.00 V gave 1.47.

For a **fixed** candidate $g$, the exact residual cost at freely varying $\beta,\lambda$ is

$$C_g=\min_{\beta,\lambda}\lVert Y-gJ-\beta{\bf1}-\lambda p\rVert_\infty
=\max_{w^T{\bf1}=w^Tp=0,\ \lVert w\rVert_1\le1}|w^T(Y-gJ)|.$$

One direction follows by annihilating both nuisance terms. For the converse, if the residual box around $Y-gJ$ misses the span of the nuisances, a separating linear functional must vanish on that span. Normalize it by its 1-norm. This yields a strict violation for every smaller bound, so equality holds. Within a fixed sign orthant the norm is linear. More than three nonzero weights permit a two-sided perturbation preserving the two equalities and norm and cannot be extreme. Check pairs where $p_i=p_k$, and triples $(i,k,l)$ with weights proportional to $(p_k-p_l,p_l-p_i,p_i-p_k)$. Normalize by the sum of absolute weights. The no-template case requires pairs alone. For a fixed allowance $E$, intersect $|w^TY-gw^TJ|\le E$ over these witnesses and $g\ge0$ to obtain the full feasible conductance interval. A zero-exposure witness can itself prove inconsistency. [shift.py](shift.py) and [shift.csv](shift.csv) record both certificates and intervals.

A related linear readout can minimize the worst error subject to eliminating both nuisances. Choose the above witness maximizing $|w^TJ|$ and divide by $w^TJ$. The optimal norm is $1/\max |w^TJ|$, since every eligible unbiased linear estimator renormalizes to such a contrast. Singular geometry gives no estimator. This [design comparison](design.csv) uses fixed measured regressors. At 4.00–3.60 V the worst gain drops from 1.529 to 1.183 mS/mAh against free-shift least squares and strong MAE from 3.035 to 2.559. At 4.00–3.50 V gain still falls from 0.708 to 0.513 but mean error *increases* from 1.844 to 1.959. Neither beats the simple two-state estimate there. Minimizing amplification cannot compensate for a wrong model.

## Sharp bounds on cumulative bypass

Fix an assigned conductance $g>0$. Let $t_i=g(J_i-J_0)$ and $T=t_n$ in mAh. Let $x_i$ be unknown cumulative diversion including the free starting offset. A partial shunt with conductance anywhere in $[0,g]$ permits increments

$$0\le x_{i+1}-x_i\le t_{i+1}-t_i.$$

The sought fraction is $(x_n-x_0)/T$. This is the voltage-weighted fraction of nominal bypass over the matched interval. Any feasible path can be realized in this mathematical model by a constant fraction in each subinterval. The model allows neither an over-strength branch nor negative bypass. An unknown **static** placement term is independent of this path. Actual switching could change the shape or amplitude at every marker, which lies outside this version.

For known $\lambda,p$ set $L_i=Y_i-E-\lambda p_i$ and $U_i=Y_i+E-\lambda p_i$. Reachable values propagate by

$$[\ell,u]\longmapsto [\max(\ell,L_{i+1}),\,\min(u+t_{i+1}-t_i,U_{i+1})].$$

An empty intersection rejects that model. Equivalently every $L_i\le U_k+\max(0,t_i-t_k)$. Necessity follows by adding the increment bounds. Sufficiency follows by taking the pointwise maximum of $L_i-\max(0,t_i-t_k)$ over $i$ as the trajectory at $k$. Each contributing function obeys the two increment inequalities, hence so does the maximum. For feasible bands the sharp minimum and maximum spans are

$$S_-=\max(0,\max L_i-\min U_i),\qquad
S_+=\min(T,T+\min_i(U_i-t_i)-\max_i(L_i-t_i)).$$

For the minimum choose start $\min U_i$ and end $\max(\min U_i,\max L_i)$. Propagate backwards taking the largest of the earlier lower bounds, that start and the value needed to reach the next point. For the maximum choose start $\max_i(L_i-t_i)$, then take the lesser of the next reachable ceiling and the smallest future upper bound. The pairwise constraints ensure feasibility. These trajectories attain the formulas, which bound every path by monotonicity and the prefix caps. Convexity gives intermediate spans. [occupancy.py](occupancy.py) supplies the witnesses and [no-shift checks](bounds.csv). In particular cell 46 episode 28 is infeasible in the central no-shift meter model at its cell-excluded allowance. An empty set is a model conflict, never evidence of zero bypass.

For free $\lambda$ with exact template, the pairwise tests are linear inequalities on one scalar. With template intervals $p_i\in[p_i^-,p_i^+]$, split the sign and set $u=|\lambda|$. Subtract the maximum possible $\lambda p_i$ from the lower observation and the minimum from the upper. These bands are affine in $u$ and exact for **independent** template intervals. For each sign the feasible $u$ form an interval. Minimize $S_-$ and maximize $S_+$ there by examining finite endpoints and intersections where an active lower or upper line can change, including those after subtracting $t_i$. Between them the unclipped objectives are affine. Clipping at zero or $T$ cannot improve on both endpoints. On an unbounded last ray include intersections with these clipping limits. [responsive.py](responsive.py) returns both extreme paths. The exact-template signed-amplitude problem is convex. With template boxes the result gives sharp extrema even if the two sign ranges are disconnected.

A quicker necessary test follows from the residual cost. For fraction $f$ the cumulative bypass has range $fT$ and the missing bypass has range $(1-f)T$. After centering each in its range,

$$2(C_0-E)_+/T\le f\le 1-2(C_g-E)_+/T.$$

These limits can be weaker because the same displacement and the ordering constraints must hold over the whole trajectory. In [duty.csv](duty.csv) the trajectory calculation tightens the lower limit on 45 additions per channel and the upper limit on one. The central 46/22 meter upper bound is attained at a negative $\lambda$ of −11.07, which corresponds to a −0.554 Ω coefficient if divided by nominal mS. This permissive challenge has no interpretation as a physical resistance measurement. Capping $|\lambda|/g$ at 0.12 Ω, still above the central pulse proxies, lowers its limit to 35.24%.

### Allowances and stress

For each tested cell, compute $C_g$ at the other NCM811 cells' assigned doses, with the same channel, states and template convention. Use the largest value as $E$. This uses 196 or 210 assignments and includes earlier and later tests. The limited `same_dose` control uses only 14 or 15 others. This empirical comparison offers no prospective error guarantee. An anomalous cell can dominate the allowances for all other cells. No independence, coverage probability or exchangeability claim is needed.

For episodes on cells 46 and 53 [stress.csv](stress.csv) keeps the pulse indices fixed. Widen the crossing location between the first interpolated crossings of level plus and minus 3 mV. Check endpoint values and every intervening marker. For trapezoidal integration allow the true value on each elapsed interval to lie between the adjacent samples, then widen current by ±1 mA plus 0.1% of its absolute magnitude and voltage by ±3 mV. At each prefix the quadrature allowance sums half the absolute adjacent change times elapsed hours. Current uses 1.001 times this sum plus elapsed hours times 1 mA and 0.001 times the integral of absolute current in mA. The stress assumes no hidden overshoot, unchanged event correspondence and the original timebase. These are assumed tolerances. They do not cover all possible reconstructions.

Take the outer difference of charge boxes. For uncertain $J_i$ use upper increments $g(J_{i+1}^+-J_i^-)$, divide the smallest span by $g(J_n^+-J_0^-)$ and the largest by $g(J_n^--J_0^+)$. Clip to [0,1]. This **outer relaxation need not be attained** because the same landmark may contribute different values to different intervals. The template perturbations in [duty.csv](duty.csv) are separate hypothetical relative errors on $p$ and do not guarantee coverage for recomputed derivatives. Budgets remain at their central calibration. [envelope.csv](envelope.csv) also tries ±5% nominal conductance without the template. At 19 mS with widened observations on cell 46 the upper bound rises to 67.75% under that no-shift budget.

## An observation collision

Consider a compressed voltage reader retaining only the count of accepted events, each event's time, availability, rest voltage and time-mean voltage from the start. These suffice to reconstruct the integrated-voltage timing estimator for a given earlier ordinary reference. Cell 46 episodes 21 and 22 have the same count. Maximal differences are 1 s, 1 s, 2.790 mV and 1.1691 mV respectively. See the [complete marker comparison](collision.csv). With independent report errors bounded by ±0.5 s for each time, ±1.395 mV for rest voltage and ±0.585 mV for mean voltage, the two lists admit the **same componentwise midpoint**. A reader given this common report and a common earlier ordinary reference cannot both distinguish the two nominal labels and guarantee error below 10 mS on each. The result concerns the compressed reports and these tolerances. It does not assert identical raw waveforms, consistent errors generated by a single analog sensor, identical immediate predecessor files or known delivered branch currents.


## Drift control

[drift_guard.py](drift_guard.py) uses comparable 3.90 and 3.50 V states. For each record form $m=\Delta D/\Delta h$, the upstream mean current in mA. The coverage check is $|m_a-m_b|/I_*$ for adjacent records. The largest value in the 405 alternating NCM811 pairs sets the exploratory criterion. At limits of 2%, 3% and 5%, falling back to integrated charge still leaves one crossing on the fixed series. At 10% five remain. As a weaker timing check, the archived current-defined NCM811 markers have nominal phase 375 s modulo 358 s. Use the maximal absolute departure from that grid across both records and the three available confirmation times. The largest departure on alternating NCM811 is 5 s. That threshold flags 113 fixed comparisons yet leaves nine crossings using the meter fallback. These exploratory rules and fixed trajectories cannot establish sensitivity to true changes in an aged cell. The [departure table](departures.csv) records all fixed pairs crossing either threshold of 10 mS or exceeding 1% current mismatch.
