# Discharge history under a fixed external resistance

[Findings](README.md) · [Plan](PLAN.md) · [Measurement decisions](MEASURE.md) · [Exploratory question](FOLLOWUP.md)

## Source and split

Binghan Cui et al., [*Long-sequence voltage series forecasting for internal short circuit early detection of lithium-ion batteries*](https://doi.org/10.1016/j.patter.2023.100732), *Patterns* (2023), [open text](https://pmc.ncbi.nlm.nih.gov/articles/PMC10318363/), [Zenodo V1.0](https://doi.org/10.5281/zenodo.7703318), [source folder](https://github.com/swhlqu/voltage_prediction_and_ISC_detection/tree/V1.0/NCM811_full_life_cycle_dataset). Accessed 28 December 2026. See Supplementary Note 1 and Tables S1, S2, S4 and S5, and the article's experimental description. [Supplement hash and training files](../SOURCES.md) · [Full-life names, Git blob IDs and direct URLs](sources.csv) · [SHA-256 and triplet counts](files.csv).

The reported graphite / NCM811 cells have 2.7 Ah nominal capacity. The authors describe charging to 4.2 V with a constant-voltage stage to C/5 and discharging nominally to 2.75 V on a LAND CT2001. The assigned resistor is external. Treat the published current as terminal current upstream of the branch. Under this model $g$ in mS times terminal voltage in V gives bypass current in mA. The files provide no independent meter of branch current or switching record. We cannot confirm persistence, actual resistance at temperature, charging history, pauses, or each cell's available inventory.

* Calibration uses the previous alternating **DST811** dynamic stress test records identified by [manifest](../source.csv), cells 37–52 excluding 45 due to duplicate files. Use all 210 ordinary discharges to set medians and all 420 for supervised fitting. The charge rates vary from 0.5C to 2C. Each cell experienced the loaded cycles in a specified sequence. The largest resistive loads came last. A fit can therefore learn differences in order or age. These are separate physical cells from the evaluation group.
* The 13 full-life files report nominal 1C charging with dynamic discharge. The ordinary control is cell 58. Cell numbers 59–70 follow the ordered Table S4 mapping from 10 through 800 Ω. Cell 66 identified the schema. We excluded this pilot from every development fit, headline comparison, witness count and retrospective floor calculation. Cell 67 has 300 triplets. The others have 400. All 5,100 triplets were extracted. Each column triplet starts a discharge with its own seconds, current in A and voltage in V. Units and order are interpreted from the article and matched load pattern. The CSV contains no header or independent cycle chronology. Relative ages and delays across cycles assume column order. There is no verification of intervening cycles.
* The 12 evaluated files contain 44,759,765 triplet observations, with no equal adjacent times. Calibration has 415,646 repeated timestamps. The maximum observed time step is 12 s in each set. A profile can contain positive regenerative current. The last voltage need not match a quasi-static cutoff. No ordinary charge trace accompanies these long records. No file identifiers, ordinal position, total lifetime, discharge endpoint or evaluation labels enter landmark prediction. We use cycle order to select prefixes and to describe the delay. A fixed-duration prediction is a different task.
* The public deposit and source tree gave us access to the measurements. We found no clear redistribution terms for the individual traces. This folder provides only identifiers, integrated quantities, diagnostics, model results and our own illustration. Consult the original source and terms for waveform access. [Prior public-data search and limitations](../extension/SOURCES.md#alternating-labelled-challenges). The current challenge tests a different protocol from the same laboratory.

## Landmarks and comparisons

[Extraction](extract.py) uses cumulative trapezoids $D=-1000\int I\,dt$ in mAh, $J=\int V\,dt$ in V h and elapsed time $H$ in hours. Current is positive into the cell. Find the last measured zero-current sample before discharge (absolute current below 0.05 A followed by current below −0.4 A). Take the first such sample and the first such sample after each downward transition past −4 A. The latter anchors follow a recurring heavy pulse. Interpolate cumulative quantities along successive anchors at the first downward crossing of 3.90, 3.60 and 3.50 V, starting the cumulative sums at record origin. Use a linear fraction in anchor voltage. The decision timestamp includes the confirming next sample. The anchors follow finite rest and can shift with polarization, hysteresis, resistance, age, temperature and hidden charge loss. They do not verify equal electrode states. Charge to the interpolated marker is a summary of a repeated profile.

All first 100 discharges reach all markers. At 3.50 V cell 64 loses 29 observations (including its last 20) and cell 67 loses nine. Three on cell 67 also miss 3.60 V. Report each horizon separately on available cases, with retained counts per cell. No extrapolation. Thus the last-20 comparison at 3.50 V has eleven cells and is subject to attrition. Its regression error averages 54.31 mS. At 3.90 V all twelve remain and the corresponding error is 69.54 mS.

[Point estimates](study.py) use one vote per cell. At each cumulative horizon let $Q$ and $H_0$ be the ordinary calibration medians of $D$ and $H$. The direct score is $(Q-D)/J$. Substitute $3.7H$ or $V_f H$ for $J$ as controls. For $u=(Q-D)/H$ the fitted $V_f=\sum u^2/\sum ug$ minimizes squared conductance error. It is a calibration coefficient, not constrained by the cell voltage limits. The duration control is $(H_0-H)(D/H)/(3.7H)$. Fit a linear intercept and slope to the direct score as well.

Difference cumulative observations to obtain the three **separate** window charges $D_i$ and exposures $J_i$. Denote ordinary development medians of individual window charges by $Q_i$. The local predictor is $(Q_i-D_i)/J_i$. Regress conductance on these local predictors with an intercept using only windows available by each horizon. [Calibration table](calibration.csv) gives the coefficients, medians and units implied above. Floor individual point predictions at zero, then take the median across available discharges. Compare with the median training label of 0.5 mS. Cumulative prefixes of 1, 5, 20, 100 and all available columns and a separate final block of 20 use the same development fit. [Integration sensitivity](sensitivity.csv) refits the controls under each alternative sample hold. For 20 records, the three-window regression changes from 8.686 to 8.677 or 8.678 mS average absolute error with the two endpoint current conventions. This agreement does not bound general within-step variation.

## Sharp elimination of unknown capacity

Let $x_{ci}=D_{ci}/Q_i$ and $y_{ci}=J_{ci}/Q_i$ for record $c$ and window $i$. Test whether corrected relative quantities can share a single accessible scale $k_c$ per discharge with error no larger than $e$ per window. This is a model assumption. All window values entering the calculation are positive. Thus for $g\ge0$ a nonnegative $k_c$ exists exactly when the range of $x_{ci}+g y_{ci}$ over windows is at most $2e$. Choose the midrange to attain the smallest error. This reduces the joint minimax problem to

$$
\min_{g\ge0}\ \max_{c,i<j}|a_{cij}+b_{cij}g|,\qquad
a_{cij}=(x_{ci}-x_{cj})/2,\quad b_{cij}=(y_{ci}-y_{cj})/2.
$$

Intersect the linear inequalities at fixed $e$. Bisection in $e$ yields the minimum to floating-point precision. For fixed $k_c=1$ use $a=x_{ci}-1,b=y_{ci}$. For testing each model use its largest required calibration error at the assigned labels, 8.306% free and 14.374% fixed. A reversed interval indicates infeasibility. These are empirical maxima without a coverage guarantee.

**Why zero wins.** In each of the twelve histories [a recorded pair](witness.csv) has $|a|$ equal to the largest zero-load discrepancy and $ab>0$. For every $g>0$ its discrepancy is strictly larger. That proves the unique optimum without relying on the iterative solver. Ten of eleven loaded histories have their witness on discharge one and the other on discharge two. Removing the first record still gives zero throughout. Removing the first five changes four estimates, reaching 95.9 mS on the nominal 1.67 mS cell. Least squares across contrasts over the full history returns zero on ten cells including the strongest load. The witness argument applies specifically to the maximum norm. It does not establish an impossibility for other observations or model classes.

For two putative conductances 0 and 10 mS, simultaneous compatibility requires $e\ge5\max|b|$ by subtracting the two inequalities. With given exposures this is sharp over possible positive charges. Set $x_{ci}=k_c-5y_{ci}$ with a large enough common within-record $k_c$. The two discrepancies then have opposite signs and equal size. [Intervals](intervals.csv) give this design limit as `indistinguishable_e`, as well as the two actual required tolerances `zero_e` and `ten_e`. The larger of the latter two is the exact tolerance needed to fit both on that observed history. The design limit ranges from 0.124% to 0.469% on the complete available prefixes. Reducing the error allowance to 1% makes **every** complete free-scale history inconsistent.

Only six full free-scale histories and two fixed-scale histories admit the nominal conductance at their calibrated allowances. On the 10 Ω case the permitted free-scale range ends at 39.15 mS, excluding the actual label of 100 mS. [First decisions and contradictions](progress.csv) record strict threshold decisions, first exclusion of a nominal label and first empty intersection. The free-scale bound briefly excludes 10 mS on the ordinary cell at discharge three, then becomes empty by discharge five. Empty intersections cannot be used as evidence. The fixed-scale bound first demands above 10 mS on two weak nominal loads at discharge one. A narrow estimate can reflect an incorrect model.

## Inventory, sampling and counter checks

Use the earlier [inventory theorem and measurement assumptions](../extension/METHODS.md) within each discharge, with the storage range reset independently over every unseen recharge. For each recorded sample interval allow interpolation between adjacent endpoint readings. For cumulative signed input $q=-D$, let $W$ be the trapezoidal absolute-current integral in mAh and $w=500\sum\Delta t|\Delta I|$ in mAh with hours and A. Use

$$
q^\pm=q\pm(0.001W+1.001w+H),\qquad
J^\pm=J\pm(\tfrac12\sum\Delta t|\Delta V|+0.003H).
$$

With nonnegative other losses the bound at positive exposure is $g\le(C+\Delta q^+)/\Delta J^-$ for every pair of checkpoints. Check zero first. Then bisect the largest $g$ whose maximum depletion in the path $q^+-gJ^-$ is at most $C$. Take the smallest upper bound across records. The primary cap is 120% of nominal, 3,240 mAh. At 2,700 mAh the 100 mS exclusion improves from eight to eleven cells but the 10 mS count stays zero. Both comparisons assume the specified cap includes all accessible charge and that unrecorded current within a discharge fits the budgets.

**Sampling stress, retrospective.** The median adjacent-endpoint current half-width $w$ at discharge end was 2.39 mAh in calibration versus 118.90 mAh in evaluation, about 0.10% versus 5.99% of delivered charge by median ratio. Retaining only the first or last sample per repeated timestamp on the same calibration discharges raised the median width to 149.09 or 148.70 mAh. A shift in timestamp treatment alone can change the uncertainty budget substantially. This experiment does not establish how Cui's long histories were processed.

Calibration records have a separate capacity column. It can reset within the dynamic profile. On each uninterrupted nonzero run of one sign, take the closing magnitude, use discharge-positive sign and sum signed completions up to each rest. Interpolate to 3.50 V as before. Require zero at run starts and nondecreasing capacity within active runs. Two of 420 traces failed these checks. On the remaining 418, the median absolute difference from integrated current was 1.28 mAh. Cell 48, record 23 differed by 7.37 mAh against a 6.56 mAh allowance before counter uncertainty. Individual counter rounding or resets can accumulate. This comparison uses the same instrument. There is no equivalent counter in the full-life data.

## Retrospective bound on a common floor

[Exploratory calculation](floors.py). Assume the effective quantity $D+gJ$ to 3.50 V is at least $L$ on each discharge. A floor on electrochemical depletion alone would need to deduct the largest allowed side loss before use here. Neither an upper bound on storage nor a nameplate capacity supplies this lower bound.

For exact summaries the largest floor compatible with all nominal labels is

$$
B=\min_{c,n}(D_{cn}+g_cJ_{cn}),
$$

where $c$ indexes cells and $n$ discharges. On one cell the floor needed to force strictly above 10 mS must exceed

$$
T_c=\min_n(D_{cn}+10J_{cn}).
$$

The inequality is necessary and sufficient under this lower constraint alone. If $L\le T_c$, the value 10 remains feasible. If $L>T_c$, at least one record contradicts every $g\le10$. The allowable interval is $(T_c,B]$. The figure reports $B-T_c$. Adding independent symmetric uncertainty $u$ mAh in each effective charge, and requiring compatibility and evidence for **every** realization, reduces the room by $2u$. Hence $u<(B-T_c)/2$ when room is positive. This is a requirement on total effective-charge precision, not merely current-meter accuracy.

For an unknown **common** current convention among left hold, right hold and trapezoids, minimize $B$ over the three alternatives and maximize $T_c$ over them. Keep the voltage integral and marker interpolation the same. For an independent measurement box, invert the signs of $q^\pm$ to obtain the delivered-charge limits. Keep pulse identification and time fixed. If each anchor voltage shifts by at most 3 mV, the first 3.50 V crossing in interpolated anchor index lies between the observed first 3.503 and 3.497 V crossings. Evaluate cumulative lower and upper paths at both ends and all enclosed vertices. Drop the record from this stress if a bracketing crossing is missing. Use lower endpoints for $B$ and upper endpoints for $T_c$. These rules are exact for independent summary boxes and conservative if errors or crossing times are coupled. Results apply to the interpolation convention. They do not prove that a true resting voltage crossed a physical threshold at the interpolated time.

## Relation to prior work

Cui et al. forecast voltage sequences and classify anomalies. Their inputs, outcome and time scale differ from this conductance comparison. [US-10908227-B2](https://patents.justia.com/patent/10908227), description accompanying Figs. 4D–4E, already combines capacity differences, durations and voltage in a short-resistance estimate. See the [claim comparison](../../../../../research/patents/international/diagnosis.md). This study substitutes discharge reference quantities where a matching charge trace is missing. These controls capture arithmetic ingredients without reproducing that patent's alignment or normality decisions. Related work includes [capacity-based internal short detection](https://doi.org/10.1016/j.est.2017.12.006), [error analysis in coulomb counting](https://doi.org/10.3390/en14144074) and [set-membership SOC estimation](https://doi.org/10.37394/23202.2022.21.1). None of the comparisons establishes novelty, safety performance or a unique mechanism.

## Replay

From this directory, use Python 3.11 or newer. Offline arithmetic and saved report checks use the standard library. With NumPy installed there is also an extraction test. Raw replay used NumPy 2.3.5 and pandas 2.2.3. Binary64 arithmetic uses rounded input aggregates and no directed rounding. The tests also enumerate comparison vertices, check capacity elimination directly and verify witness signs independently of the fitted estimates.

~~~sh
python3 -B test_challenge.py
python3 -B study.py
python3 -B floors.py
python3 -B figure.py
~~~

For optional source verification, `CUI_CHALLENGE_TRAINING` points to the V1.0 repository root with the two NCM811 DST subtrees as described in [F16](../SOURCES.md). `CUI_CHALLENGE_LIFE` points **directly** to its `NCM811_full_life_cycle_dataset` directory. Setting either variable activates its corresponding test. Alternatively run these separate commands.

~~~sh
python3 -B extract.py --training /path/to/voltage_prediction_and_ISC_detection
python3 -B extract.py --life /path/to/NCM811_full_life_cycle_dataset
~~~

`python3 -B extract.py --download` loads the 13 full-life files into memory one at a time, about 1 GB of network traffic, verifies sizes, Git blob identifiers, SHA-256 and the aggregate tables. There is no automatic network use in the test suite. Supply `--write` to the individual scripts only for intentional regeneration. The raw training and full-life checks are separate. [Training aggregates](training.csv) · [Life aggregates](life.csv).
