# When a later cutoff contradicts an earlier successful pulse

[Summary](README.md) · [Measured points](knap.csv) · [Source audit](sources.md) · [Exact solver](pulse.py)

## Assumption under test

Let $F(t)$ be the cumulative charge that could be made available by age $t$ in the absence of a previous stop. Every trial has the same nondecreasing continuous $F$. Its only input is elapsed time from the first pulse. All demand is cumulative, including charge already spent. The first equality between demand and $F$ ends the experiment. The authors stopped on voltage. A mismatch can be a failure of that inventory interpretation. The test does not require a rate law, concavity or a small derivative bound.

The Knap measurements are especially useful because they fix the on-current within Fig. 4. Consider pulse size $b_i$ Ah, nominal current $I=0.68$ A and rest $w_i$ hours between pulses. Starting at zero with a pulse, the first time to have delivered $q$ Ah on an uninterrupted schedule is

$$
t_i(q) = q/I + n_i(q) w_i,\qquad
n_i(q)=\max(0,\lceil q/b_i\rceil-1).
$$

If $q$ lands exactly at a pulse boundary, count only pauses **before** it. Let $d_i(t)$ denote demand. Treat demand beyond an observed stop as the programmed continuation. It is used only to test what could have been reached.

Suppose A ends at $q_A$ and B delivers more. At $t_B(q_A)$ the stock must still exceed $q_A$. Therefore

$$
q_B>q_A \quad\Longrightarrow\quad t_B(q_A)>t_A(q_A).
$$

A tie fails. Testing only the order of **final** times misses ties within a successful discharge. At 2.05 Ah reference, the 0.20 Ah/120 min and 0.10 Ah/60 min cases reach the former’s 2.486 Ah together. The latter’s nominal final stop comes about 64 minutes later. The equality at the former cutoff still rules out that larger reading. This example is sensitive to reading error. [Every failing ordered pair](pulse_pairs.csv)

For the main 0.20 Ah/60 min (A) and 0.05 Ah/10 min (B) comparison, the active term $q_A/I$ cancels. The contradiction survives unknown common current scale, and also a clock counting only cumulative rest. Even a supply depending arbitrarily on cumulative throughput, but nondecreasing with both time and rest at fixed throughput and on-current, has the wrong ordering at $q_A$. This last statement presumes the same state law, no dependence on pulse history and the same on-current at both comparisons.

## A sharp interval test for all pulses

Assume each terminal charge lies in $[l_i,u_i]$ and the upper inventory cap is high enough to accommodate them. For each trial $j$ independently find **one** $z_j\in[l_j,u_j]$ such that, for every $i$,

$$
z_j\ge l_i \quad\text{or}\quad t_i(z_j)>t_j(z_j).
$$

The actual endpoints supply necessary witnesses. For sufficiency construct

$$
F(t)=\min\left(Q,\min_j\left[z_j+I\max(0,t-t_j(z_j))\right]\right)
$$

with $Q\ge\max_i u_i$. If $z_j\ge l_i$, that term exceeds all demand strictly before trial $i$ reaches $l_i$. Otherwise it exceeds demand when $i$ first reaches $z_j$, having begun its rise strictly earlier. Thereafter demand rises at most at $I$ and cannot catch this term. Thus every lower prefix succeeds and every trial has a stop by its own upper witness. The chosen upper witness can differ from the realized stop. This proof uses a freely chosen time dependence, or any allowed rise limit at least $I$. Rejection applies to any nondecreasing inventory even without a derivative cap.

The same comparison also characterizes an unrestricted **cumulative-rest** clock. Replace $t_i(q)$ with $n_i(q)w_i$. These ordered comparisons agree because $q/I$ cancels. On the finite set of cumulative-rest labels before each upper endpoint, assign the smallest $z_j$ whose witness label is at least that label, defaulting to $Q$. Interpolation between labels yields a continuous nondecreasing stock. For a successful lower prefix every term below $l_i$ disappears strictly before $i$ reaches that term’s charge. This covers the no-pause control too.

For equal rates the clock order is constant between pulse edges. [pulse.py](pulse.py) partitions each candidate range at the lower bounds and all pulse multiples. It checks endpoints and one interior point per open interval. It independently replays the first crossing against every cone. A single cone can be caught only before or at its own anchor because its subsequent slope equals the on-current.

## Size of the discrepancy

Use the estimated centers in [knap.csv](knap.csv). Keep the uninterrupted reference $C$ fixed and assign each pulse result an independent ±$e$ points of $C$. For $e<1.5909$, B must deliver more than A. For any shared $C$ in 2.00–2.10 Ah and these errors, A must take at least eleven pauses to reach its endpoint. B reaches that charge after at most 49 pauses. Thus B reaches it earlier despite the strict condition. At $e=1.5909$ all 14 readouts and the continuous reference admit a common clock. This number is half the 3.1818-point difference of the rounded centers. It is a deterministic sensitivity threshold, with no implied metrological precision.

* [pulses.csv](pulses.csv) gives nominal durations and explicit witnesses at three reference values.
* [reference_cells.csv](reference_cells.csv) certifies the whole reference interval. Each charge bound is a constant multiple of $C$. Its order relative to every other bound is fixed. Only its position relative to a pulse edge can change the decision. The script checks 65 such boundary points including the limits and all 64 open regions individually.
* [pulse_stress.csv](pulse_stress.csv) permits reference drift. For center readings $p_B,p_A$ in points, independent fractional shifts $d$ of each reference leave at least $(p_B-e)(1-d)-(p_A+e)(1+d)$ points difference, expressed relative to a common baseline. At $e=0$, $d\approx1.35\%$ can erase the ordering. At $e=1$, about $0.50\%$ can do so. This is a possible escape for the pair, without establishing a joint fit. The timing stress uses the smallest possible A pause count and largest possible B count to A’s charge, then shortens all A pauses, lengthens all B pauses, and puts the currents at opposite extremes. It presumes synchronized origins. If actual currents differ, the result still tests a rate-independent clock. A model sensitive to those differences needs an independent bound on the current effect.

## How much dependence on pulse size would suffice?

Keep the central readings exact. Allow separate inventories $F_b(t)$ for the three pulse sizes with a common bound $D$ on their spread at each elapsed time. Include the same continuous control within each size group. For a trial $i$ delivering $q_i$ at $T_i=t_i(q_i)$, and a trial $j$ at $T_j$, define $D_{ij}=0$ for equal sizes and $D$ otherwise. Necessarily

$$
d_i(\min(T_i,T_j))\le q_j+D_{ij}.
$$

The inequality is strict when $T_j<T_i$, since $i$ is still running. For sufficiency take the preceding cone construction separately for each size, using the anchors $(T_j,q_j+D_{ij})$. Earlier successful demand lies below every term, and trial $i$ meets its own term at its endpoint. The spread is at most $D$ by comparing corresponding terms in the minima. The script checks strictness and replays every stop.

At 2.05 Ah, the smallest $D$ is **0.0652269 Ah**. The A/B pair attains the bound because B has already stopped by A’s cutoff, with more charge delivered. At 2.00 and 2.10 Ah the spread is again 3.1818 points. [Anchors and replays](pulse_ranges.csv) use the same nominal control for all three sizes. This is an existence proof for three functions. It does not identify a unique function, predict a new pulse size, assign a mechanism or account for the cost of maintaining a particular duty cycle.
