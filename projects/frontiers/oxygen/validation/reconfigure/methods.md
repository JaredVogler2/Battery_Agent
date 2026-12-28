# F19 · Coverage, balance and a lower bound on switching mass

[Results](README.md) · [Input data and replay](sources.md) · [Circuit algebra](routing.py)

## 1. Coverage in the equal-string model

For $N$ cells, state $s$ uses $p=N/s$ parallel paths, each with $s$ in series. All cells carry the same discharge current $I$. Only divisors of $N$ are possible. More generally any steady unit-current flow through ideal, identical, equally oriented cells and ideal connecting nodes decomposes into edge-disjoint paths. Positive voltage rise excludes directed cycles and the same terminal voltage forces identical path lengths. Additional converters, intentional voltage dissipation enabling different lengths or deliberate idling are outside this model.

With ideal-voltage reserve $g$, each state covers the closed interval $[(48+g)/s,(70-g)/s]$. Ordered states $a<b$ can overlap only when $(48+g)b \le (70-g)a$. The largest symmetric reserve at a transition is $(70a-48b)/(a+b)$, achieved at $118/(a+b)$ V per cell. The endpoints also require $4.3s_1\le70-g$ and $2s_k\ge48+g$. [Exact search](coverage.csv) considers all $s\le35$ where any coverage is possible, then the shortest overlap chain for each eligible $N$ in increasing order. An independent check merges intervals. A value `>1000` means no witness through the search cap. The study's 1 V guard is an allocation for all errors including settled voltage drop. The data do not qualify this allocation.

## 2. Contact graph and circuit identities

We use a conventional series/parallel model, related to the topology literature including [Ji et al.](https://doi.org/10.1016/j.est.2020.101213). Number cells consecutively and take the union of boundaries after every multiple of any selected $s$, excluding the pack ends. All other connections remain fixed. Each boundary has an edge to the positive rail from the left group, one from the negative rail to the right group, and a series join. At a string boundary only the two rail edges conduct. Otherwise only the join conducts. Each such edge carries either 0 or $I$. The far ends are counted as common connections. The output current changes with the state, $p I$, even when the input current per cell is constant.

[Paths](paths.csv) gives contact counts and resistance sums for the heavier reference. A bank with relative width $k$ has electrical resistance $(b r+w)/k$, where $r$ is the transistor scenario, $b=2$ for opposed devices or $b=1$ in a one-way relaxation, and $w$ is a copper resistance. For an isolated string path the resistance multiplier is $\sum 1/k$. Use integer witnesses in [routing.py](routing.py), digit order by increasing boundary and negative tap, join, positive tap. These were found by exploring binary choices over a few integer widths for each edge, minimizing total width plus a weighted linear cost of state multipliers with within-state equality constraints. The reported witnesses need no solver or optimality assumption. [Tests](test_reconfigure.py) check the selected edges and exact rational resistance sums. Equal theoretical drops on identical cells are necessary for exact passive current sharing. This model neglects shared rail gradients, lead inductance and real variation.

| Contacts | N | Device packages | $w$, mΩ | Path multipliers, high to low state of charge |
|---|---:|---:|---:|---|
| Light bilateral | 120 | 240 | 1 | 1, 3/2, 9/4, 7/4 |
| Light bilateral | 240 | 490 | 1 | 1, 2, 13/6, 5/2 |
| Heavier bilateral | 120 | 300 | 0.4 | 1, 1, 5/4, 5/4 |
| Heavier bilateral | 240 | 618 | 0.4 | 1, 1, 4/3, 2 |

Doubling all widths of the heavier network halves its modeled resistance. The single-polarity relaxation uses the heavier widths, $b=1$, $w=0.7$ mΩ. When the join is open it sees nearly the whole bus. When a rail contact is open its internal node lies between the rails in the intended steady state. These fixed blocking polarities can cease to hold during interruption, charging, shorts or reversal. Body diodes allow unintended paths. Counting one transistor per unit width credits only the static discharge state. No live commutation or protection logic is derived.

With $q_s$ measured Ah per cell in state $s$ and $d_i$ the sum of these Ah over states using edge $i$, the additional heat is $I\sum_i d_i R_i$ Wh with $R$ in Ω. The useful output from terminal energy $E$ per cell is

$$
U=0.98\left(NE-I\sum_i d_i R_i\right)-C,\qquad
C=(0.50\sum q_s/I+0.030)N/120.
$$

The common 2% reserve applies to both sides. $C$ charges electronics in W over hours and a transfer allowance in Wh. This is a hypothetical differential cost, paid externally or downstream. Any effect on the cell current would break the replay. The ordinary peer gets $U_c=0.98N[E-(1-\eta)T]$, with $T$ the energy per cell outside its bypass range. In [inputs](inputs.csv) we also minimize $T$ over 12–35 fixed series cells, since all smaller or larger values fall outside the band over essentially the whole profile. There is no scaling burden or auxiliary debit to that peer.

At common mass $M$ plus conventional routing mass $m_c$, beating the peer on Wh/kg permits at most $m_c+(U-U_c)(M+m_c)/U_c$ grams of new routing. The [alternative table](alternatives.csv) subtracts modeled copper and devices from this allowance. A positive margin on mass does not replace the separate energy test. For $U>U_c$, independent scale errors about both readings must each be below $(U-U_c)/(U+U_c)$ to preserve sign without further assumptions.

## 3. Lower bound that allows every handover schedule

Consider **these fixed contact graphs** and the same voltage reserve. Each conducting bank has two opposed sets of identical MOSFETs. Even allowing continuous sizing, $n_i$ devices total must present at least $4r/n_i$ in series resistance because equal parallel allocation between the opposing sets minimizes the sum. With copper mass $c_i$ g of length $\ell$ m assigned to the bank, the additional resistance is at least $K\ell^2/c_i$ by uniform cross section. Here $K=0.017241·8.96$ in Ω g/m² using 20 °C copper. The model assigns each bank a distinct effective conductor. It omits common current paths and does not lower-bound a different graph, shared conductors or a different conductor length.

Let $m_d$ be device mass, $M_b=\sum_i(m_dn_i+c_i)$ and $S=\sum_i\sqrt{d_i}$. Apply Cauchy–Schwarz jointly across devices and wires. The resulting debit after common reserve satisfies

$$
L M_b\ \ge\ D=0.98I\left(\sqrt{4r m_d}+\ell\sqrt K\right)^2 S^2.
$$

If only devices are counted the required number must exceed $0.98I·4rS^2/B$, where $B=0.98N(1-\eta)T-C$ is the energy margin before resistances. Requiring a strict Wh win needs $M_b>D/B$ when $B>0$. For a simultaneous Wh/kg win let $\lambda=U_c/(M+m_c)$ in Wh/g. Any non-bank hardware mass $m_0$ must satisfy

$$
m_c-m_0 > \min_{x\ge D/B}\left[x+\frac{D/x-B}{\lambda}\right].
$$

The minimizing argument is $\max(D/B,\sqrt{D/\lambda})$. [Centered thresholds](hardware.csv) vary $m_d$ and $\ell$. The conventional illustrative allocation is 345 or 690 g. At the 99% early comparison, the minimum occurs at $D/B$.

**Strengthen the bound using equal drops.** For any state with identical cells and equal current, each path has the same total external drop. Thus we can replace the real path charge $q_s$ by any nonnegative virtual $y_{sj}$ with sum $p_s q_s$ across paths $j$, leaving the total calculated external heat unchanged. If there are omitted nonnegative path losses, the counted part after reweighting still gives a lower bound when the *total* paths match. This argument requires fixed resistances across states for the modeled contacts. Use $d_i(y)$ in place of $d_i$ and define

$$
S_*(q)=\max_{y\ge0:\ \sum_j y_{sj}=p_s q_s}\ \sum_i\sqrt{d_i(y)} .
$$

It suffices to produce a feasible redistribution, with no claim that it maximizes the score. [Code](flexibility.py) multiplies each path's weight by the sum of inverse square roots of its bank charges then renormalizes each state, repeating 32 times. It makes the final weights rational, allows seven last decimal units of input rounding and rounds each root down. Larger lower bounds are stronger. In particular, the electricity calculation has **not** changed the physical current.

**Why this covers every choice of handover.** $S_*$ is concave in the vector $q$. A convex combination of two feasible allocations is feasible for the combined $q$ and each square root is concave. Group the measured charge increments by their sets of admissible states. We allow each group to split arbitrarily, even discontinuously. The possible $q$ form a sum of scaled simplices. Any minimum of a concave function over this polytope is attained at some vertex. Each vertex uniquely maximizes some linear functional with distinct state coefficients. That functional sends each entire group to its highest-priority admissible state. Thus checking all 24 priority orders suffices. Here there are seven groups, three with two choices and four fixed. The tests independently check all eight unsplit assignments. We take the smallest certified lower score across vertices, then square it.

[Schedule bounds](flexibility.csv) show both unweighted and equal-drop cases. On cycle 5 at 240 cells the lower score rises from 365.68 to 382.81 in square-root Ah units. In the 125 °C case this raises the mass floor from 634.6 to 695.4 g. At 100 °C allowing 120 g of other hardware against 690 g leaves 570 g, short of 626.8. All values depend on the stated fixed losses, material and geometry. A 125 °C scenario derived from a maximum curve is a **resistance stress**. It does not establish an actual minimum on individual devices. We also minimize the light network's linear heat expression over the same vertices. It still loses cycle 5 against 99% at 60, 100 and 125 °C even before adding any further transfer penalty.

## 4. Balance and earliest cutoff

For $p$ parallel strings with common incremental resistance $R$, let $V_j$ be terminal volts at desired current $I$ and assume local linearity. At total $pI$, $i_j-I=(V_j-\bar V)/R$. With $s$ cells per path and independent per-cell offsets bounded by $e$, the worst absolute error is $2se(p-1)/(pR)$, attained by one extreme against $p-1$ opposite extremes. With independent path resistance deviations ±$d$ alone and nominal total $R$, the largest fractional error is $2(p-1)d/[pR-(p-2)d]$ by putting one low resistance against the rest high. [Tolerance cases](tolerance.csv) use the heavier 100 °C network, plus 0.5–2 mΩ illustrative incremental cell resistance. In 16s15p at 1 mΩ/cell the ±1% current requirement permits only ±0.0815 mV of arbitrary independent cell offsets, or separately ±2.31% variation in the contact portion.

A scalar offset set summing to zero with absolute values ≤1 mV admits an ordering keeping every prefix within ±1 mV by taking a term of opposite sign to the current sum. Then any contiguous group has error ≤2 mV. This bound only persists for profiles sharing that ordering, for example proportionally scaled offsets. Arbitrarily changing mismatch or temperature defeats the assumption. These are fixed-state local tests. Current errors integrated over a discharge further change the state of charge.

For a synthetic half-young, half-old mixture, repeating pairs balances any even string at equal passed charge. For 120 cells, a mean voltage in $(69/20,49/12)$ requires 15-cell strings under the nominal reserve criterion. With two distinct voltages differing by $\Delta$, each string has an odd number of cells, so the lowest open external path voltage at the prescribed current is at least $|\Delta|/2$ **below** the mean. Even allowing arbitrary instantaneous nonnegative series drops to equalize, at least $4\int|\Delta|\,dQ$ Wh must be lost on eight paths. For fixed membership there is a pair differing by at least one cell of each class. Constant resistance offsets cannot match a varying $\Delta$. To keep both currents within fractional error $\epsilon$ at all these equal-charge states in the fixed-slope model requires $R_i+R_j\ge\mathrm{osc}(\Delta)/(2\epsilon I)$, by subtracting the two operating points. This gives 694 mΩ at 1% for cycles 5 and 400. These two traces form an engineered stress. Actual cell-to-cell variation is unknown.

**Independent completion bound.** One weak cell exhausts at $q=Q-\delta$ where $Q$ is healthy capacity. Let $E(q)$ denote healthy energy so far, $T$ healthy energy below 3 V, and $V_w$ any loaded weak profile in [2,4.3] V. For 240 cells there are 224 cells outside the affected 16-cell string. Give the weak string its own full-time buck/boost interface to a common bus at $\max(48,16V_{\text{healthy}})$. The healthy strings enjoy ideal bypass when possible. After the affected string stops, the remaining strings service a variable load through completion. A sufficient condition for this alternative to beat synchronous first-stop even at zero switching loss, cancelling the common reserve, is

$$
224[E(Q)-E(q)]>(1-\eta)[224T+15E(q)+4.3q].
$$

The final term upper-bounds the entire affected converter input. We need no ordering of weak and healthy voltages. For separate receiving ports the affected converter need only process its low-voltage portion. Replace $15E(q)+4.3q$ by $\int_0^q 1_{\{15V+2<48\}}\min(48,15V+4.3)\,dQ$. [Records](records.py) splits all voltage crossings and integrates the difference backwards to equality using bisection within one segment. [Cross-check](test_reconfigure.py) independently evaluates the common-bus formula forwards. These conditions concern the initial-to-final service envelope and assume conventional converters able to sustain the stated efficiency. They say nothing about maximum instantaneous power or about a system that can retire only the weak cells.

## 5. Handoffs are separate physical constraints

[Handoff table](handoffs.csv). At a transition from $a$ to $b$ in series let $\Delta V=(b-a)118/(a+b)$. Ignore parasitics for the immediate comparison. A capacitor $C$ needs at least $C\Delta V/(NI/b)$ seconds to rise at the prescribed new current if the load can pause. Maintaining a constant old current load in a gap permits at most $C(V_{\rm old}-0.24-48)/(NI/a)$ seconds. These are different favorable limiting cases. For a direct connection through a single resistor, restricting the initial current requires $R\ge\Delta V/(NI/b)$ but a 0.24 V settled drop requires $R\le0.24/(NI/b)$. The bounds conflict. No fixed resistance alone solves this simple step. Stored-energy support, safe switching, off-state device stresses including floating nodes and every fault path remain unverified. Neither the capacitor example nor a nominal 100 V device rating qualifies live operation.
