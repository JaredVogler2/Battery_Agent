# When must the energy threshold come first?

**A45 · Exploratory mathematical supplement · 28 December 2026**

[Plan after observing A43](https://github.com/JaredVogler2/Battery_Agent/blob/c50c3c0/projects/ageing/ORDER_PLAN.md) · [Study, credit and reuse](README.md) · [Calculation](../../projects/ageing/scripts/order.py) · [All candidate pairs](../../projects/ageing/results/duque_order.csv) · [Tie examples](../../projects/ageing/results/duque_witness.csv)

## Result

At the observed Samsung 1C endpoints, allow errors up to 24 mA and 2 mV at **each** sample. Fix the sample times and discharge spans. Both 80% events must occur in every case under these errors. Four histories force an earlier energy event. Two allow ties. **None permits capacity first.** A separate error range for each event misses one strict conclusion because Ah and Wh share the same current samples.

| Case | Earliest possible Ah bound | Latest guaranteed Ah bound | Latest guaranteed Wh bound | Strict by separate bounds | Joint result |
|---|---:|---:|---:|---|---|
| BCNP1s | 1241 | 1391 | 1204 | Yes | Wh first |
| BOOST | 1348 | 1460 | 1310 | Yes | Wh first |
| CC | 1385 | 1498 | 1310 | Yes | Wh first |
| CC2 | 1166 | 1354 | 1204 | No | Wh first |
| NEGPulse | 1010 | 1245 | 1048 | No | Tie possible at 1010 |
| RESTPulse | 710 | 823 | 785 | No | Tie possible at 710 |

The [protocol PDF](https://borealisdata.ca/api/access/datafile/646538) gives instrument specifications for the original four cells. Apply them as a scenario across all six. A bound places no probabilities on errors. In particular, a constructed tie need not be likely.

## Proof

Write $T=0.8$, $a=0.024$ A and $e=0.002$ V. Let $h$ denote elapsed hours, $z=\sum V_i\Delta t_i$, and $Q,W$ denote reported right-endpoint integrals using positive discharge magnitude. With each current and voltage positive even at the lower extreme, the following enclose all possible true totals,

$$
Q^\pm=Q\pm ah,\qquad W^\pm=W\pm az\pm eQ^\pm.
$$

Crossings require two successive ratios strictly below $T$ with the same initial visit in the denominator. For each metric, the first pair whose upper bounds fall below $T$ times the baseline lower bound guarantees observation by that pair. No pair can occur before the first two consecutive lower bounds falling below $T$ times the baseline upper bound. Using weak inequalities for possible events enlarges the set conservatively.

Now suppose a particular charge pair starts at index $j$. Let $q$ be the unknown baseline charge and subscript 0 denote the baseline. Necessarily

$$
L=\max(Q_0^-,Q_j^-/T,Q_{j+1}^-/T)\le q\le H=Q_0^+.
$$

At baseline let $d,D$ denote the minimum and maximum of the measured voltage minus $e$. Let $B=W_0+az_0-eQ_0^+$ be work at maximum current and minimum voltage. For every admissible realization baseline work is at least

$$
F(q)=\max\{W_0^-+d(q-Q_0^-),\ B-D(H-q)\}.
$$

To see this, take each sample at minimum voltage. Starting at minimum current, each added Ah contributes at least $d$ Wh. Starting at maximum current, each removed Ah costs at most $D$ Wh. Both bounds increase with $q$. For any $i<j$, an upper bound on work in excess of the energy threshold is therefore $W_i^+-TF(L)$.

For either $i=j,j+1$, charge is capped at $Tq$. At maximum voltage each Ah removed from the maximum-current trace costs at least $c_i=\min V_i+e$, with the minimum taken over that trace. Thus an upper bound on the same excess is

$$
\max_{q\in[L,H]}
\left\{ W_i^+ - c_i[Q_i^+-Tq]_+ - T[W_0^-+d(q-Q_0^-)]\right\}.
$$

We deliberately use only the first baseline bound here. Evaluate both ends and the clipped kink $Q_i^+/T$ since the function is piecewise affine. The current increase used to raise charge cannot be independently assigned a different voltage-weighted contribution.

For **each** feasible charge pair, two adjacent negative upper bounds with starting index below $j$ suffice for a strict energy lead. If the two bounds at $j,j+1$ are both negative, energy can cross no later than charge. These are sufficient conditions and need not be sharp. The implementation expands rounded charge and voltage inputs by $10^{-7}$ in their respective units and work anchors by $(2+V_{\max}+e)10^{-7}$ Wh using numeric values in V to cover the slope corrections. It requires an extra $10^{-7}$ Wh sign margin. This is a numerical safeguard for the nine-decimal archive.

## Checks and counterexamples

CC2 illustrates the gain. Its earliest candidate Ah pair starts at 1166. Reaching that early requires high initial Ah, hence high initial Wh. The Wh pair beginning at 1129 must already qualify with at least **0.001048 Wh** margin. The margin is small relative to potential unmodeled systematics. Later candidate pairs also force a prior energy event. Across all cases, all three cohort definitions and all candidate pairs, the smallest bound forcing both Wh readings below threshold at the Ah pair is 0.04807 Wh.

For a constructive tie add the listed baseline current change to discharge magnitude, subtract 2 mV from baseline voltage and add 2 mV to all later voltages. Decrease discharge magnitude by 24 mA on the two indicated visits and increase it by 24 mA on all other later visits.

| Primary case | Initial change, A | Two reduced visits | Both events |
|---|---:|---|---:|
| NEGPulse | −0.003419278 | 1010 and 1048 | 1010 |
| RESTPulse | +0.023411277 | 710 and 748 | 710 |

Reintegrating the same current for Wh and Ah produces these ties. The [witness table](../../projects/ageing/results/duque_witness.csv) includes the alternate baselines and thermal exclusions too. All three cohorts give the same joint classification. Checking the no-later direction was an additional analysis after finding possible ties. The test cannot cover unrecorded samples, starting-state changes, physical controller thresholds, or calibration errors beyond the assumed range. Repeat with independently measured current and energy and explicitly model missing checks.
