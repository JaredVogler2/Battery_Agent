# An independent check before relying on five specimens

[Study and source data](README.md) · [Log checker](gate.py) · [Failing synthetic pair](example.csv)

**First attempt to disprove the assumptions.** Finding a 100 mAh interval is of little practical value if probes change recovery, cells are too different, or the assigned times cannot be achieved. This protocol describes a possible laboratory study. No new physical data were collected. All currents, ages, counts and tolerances below are study choices motivated by a specific model. Qualified personnel would have to check cell limits, safety and equipment first.

## A proposed first pass

1. **Exercise clocks and missing messages on a simulator.** Record true command, physical start and stop, delivered charge and receipt on independent synchronized channels. Verify monotone time, absolute origin accuracy, command and delivery delay, charge integration, and communication health. Introduce a delayed data message, a lost message and an interruption of demand. Late reports need a certified bound. With a missing heartbeat, a lost result or an out-of-range event, decline the pending inference. Retain the failure. Log reference readings even if they are hidden from the controller.
2. **Check specimen exchangeability before buying a full comparison.** As a screening design use three independent lots as blocks. Within each, randomize one fresh specimen to each of four combinations of two nominal readout ages (240 and 270 minutes) and two readout currents (0.68 and 3.4 A). Match initial history, temperature, age, loading and first discharge. Use the 1 C conditioning history, 30 °C, 1.5 V cutoff and 3.4 Ah scale only where genuinely comparable to [Zhang](../../physical/sources.md). Balance fixture position and operator order. These 12 cells give an initial cross-rate and between-lot challenge. They do not prove repeatability or suffice for a population guarantee. Check comparability at actual **end** ages. If the rates leave disjoint age bands, add age-shifted matched-end controls using the first-pass timing estimates in a separate block. Do not infer a rate effect from staggered ages alone.
3. **Run a new blinded block only if the model survives.** Preselect five fresh specimens by a recorded rule independent of recovery readings. Before seeing outcomes, select a conservative cutoff window from independent timing work. Keep hidden the extra current, start and telemetry channels used for audit. Verify actual gaps before each decision, retain late packets, count any missed window or instrument fault as a protocol deviation, and release the entire log for independent replay. Repeat across independently prepared lots. Draw a predeclared cutoff-time acceptance rule for the controller. Never discard a valid result because it worsens the conclusion.
4. **Use independent reference cells.** Add a separate group of matched specimens with readout ages chosen in advance to put observed stops on both sides of 330 minutes, informed only by the first pass. Use the log checker on these withheld observations alone. Compare its accessible-charge range with the five-cell forecast and check all observations jointly after unblinding. A disjoint result challenges the common model. A broad overlap is inconclusive. A strong test needs narrow independent limits. Matching the model's own re-used inputs cannot validate it.

Include same-rate replicates, rate-matched blanks or independent load metrology as appropriate, and report dispersion of true cutoffs, meter drift, temperature, pellet or pouch history and exclusions by lot. Different rates and lots can help detect confounding. The operational definition remains model-dependent because a destructive discharge consumes the quantity of interest.

## Reading the logs

Use one row per specimen, in the [example format](example.csv). Time is in seconds after the first actual cutoff. The age of interest is 19,800 s. Enter the nominal start and absolute timing radius, bounds on the constant actual current in mA, observed end and timestamp radius, delivered mAh and its absolute error radius. The timestamp is the measured end, distinct from message receipt. With a separately measured actual start use that age and its certified error. Calibrate separately. The checker does not infer calibration.

~~~sh
python3 -B gate.py
python3 -B gate.py example.csv
~~~

The first command reuses the exact six historical reading intervals. The minimum symmetric mismatch on these six is zero, even though larger mismatches are possible. At the assumed ±32 mAh allowance the 330-minute limits are 416.208588 and 1000.788 mAh. The synthetic example has two readings of 735 and 835 mAh with equal nominal end age, ±10 mAh charge and ±30 s timestamp uncertainty. Even under favorable errors the difference left for specimen variation is at least $100-20-500/60$ mAh. The checker finds a minimum allowance of **35.8333 mAh per cell**. It rejects the 32 mAh hypothesis.

## Why this is the minimum

Here $L=500/3600$ mAh/s. Assume a nondecreasing reference curve with maximum slope $L$, range 0 to 3,400 mAh. Each specimen can differ by at most $u$ at every time and obeys the same shape constraints. Probe demand must grow strictly faster than the bound. A reading gives a rectangle in charge $q$ and end age $t$. Intersect with

$$
 h-j+3600q/r_+\ \le t\le h+j+3600q/r_- .
$$

All charges are in mAh, currents in mA. This polygon exactly captures the independent start and constant-current bounds. Empty intersections are protocol failures. At smallest charge $l_i$ take its latest feasible end $p_i$. At greatest charge $h_i$ take its earliest end $s_i$. The necessary reference constraints are

$$
 F(p_i)\ge l_i-u,\qquad F(s_i)\le h_i+u .
$$

Indeed as charge increases even the latest feasible end increases with slope at most $3600/r_-<1/L$. The same holds for the earliest. These are also sufficient. Along a line between these two extremal polygon points, the continuous difference $F(t)-q$ must attain a value in the allowed mismatch band. Shift the reference by that difference with the appropriate sign and clip at the physical limits to create a specimen passing through that point. Faster demand ensures a first stop there.

A monotone slope-bounded curve through all these inequalities exists exactly when the lower envelope fits the upper envelope. Equivalently

$$
 u_{\min}=\frac12\max\big(0,\max_{i,j}\{l_i-h_j-L\max(0,p_i-s_j)\}\big).
$$

Necessity follows by comparing each lower with each upper constraint. For sufficiency take the maximum of zero and all $l_i-u-L\max(0,p_i-t)$ as a function of time. It meets every upper bound and gives the smallest feasible reference at any age. The minimum of the capacity cap and all upper extensions gives the largest. This simplification uses independent specimens with a shared **bound** on departures, and no assumptions of a common signed error or a common controller offset. A conflict falsifies the joint assumptions. It does not uniquely diagnose cell variation.

## What would change the decision?

- Any empty polygon, required mismatch above 32 mAh, independently observed slope or monotonicity failure beyond uncertainty, current-dependent result inconsistent with the common trajectory, or timing failure sets aside the present guarantee for that setting.
- Passing these checks supports a larger blinded study under that protocol. It cannot prove that every future trace will stay in the allowed band.
- Report all preparation and validation cells, channel occupancy and elapsed time. The comparison of 5 and 50 is a **conditional count of probes for a single estimation problem**, excluding validation cell costs. It does not predict a 90% total development-cost saving.
