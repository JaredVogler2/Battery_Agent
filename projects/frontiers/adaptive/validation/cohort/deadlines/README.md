# Why five destructive assays need widely separated recovery origins

F20 · 28 December 2026 · [Assumptions](../plan.md) · [Prior data](../../variation/evidence.md) · [Proof checks](certify.py)

For the hypothetical Zhang-scale experiment, any five-assay guarantee of a 100 mAh reference diameter requires at least **166.4178 minutes** from first to last recovery origin. This lower bound allows adaptive placement within that span, ideal nominal start resolution and exact end observations after a 60 s lag. A sufficient plan has four groups separated by 95 minutes for a **285 minute** span, with integer-second commands and ±30 s end stamps. The [follow-up](../span/) tightens these bounds to 196.828034 through 266⅓ minutes. These times describe the spread of recovery origins. Elapsed time to the final report is longer.

## Physical model

The six historical intervals reuse the [figure audit](../../physical/sources.md) of [Zhang et al., Electrochimica Acta 219 (2016)](https://doi.org/10.1016/j.electacta.2016.10.032). The charge history is a monotone function in [0, 3.4] Ah of age since a prior cutoff. Its speed is bounded by $L=0.5$ Ah/h, with ±32 mAh uniform variation on each fresh specimen. The target age is $T=5.5$ h. After [trimming the prior](../../variation/theory.md) by $u=.032$ Ah at each end, its inner interval is $[a,b]=[.448208588\ldots,.968788]$ Ah and the inner goal is $d=.036$ Ah.

A first stop occurs when demand catches the unspent inventory. Demand is constant within each trial at a hidden rate in $[r_-,r_+]=[.6732,.6868]$ A. No information, including actual start, is available until the charge and end report arrives after a lag between zero and $\tau=60$ s from the true stop. The charge error is ±10 mAh. Actual start is within ±60 s of the issued command. Errors can differ between trials. Use hours and Ah in the formulas, $A=L/r_-$, $B=L/r_+$, $D=.020$, $j=L\delta$, and $x=L(T-h)$ for nominal age $h$. Commit no later than $h-\delta$.

These tolerances and unperturbed histories are assumptions. The original Li–S figures do not establish these error bounds, independence from the readout rate, stable reference inventory or a repeatable origin. All campaign calculations are offline tests of the model.

## Independent positive certificates

The following schedules pass without using any late data after the group's decision. The numerical margin is the **uncapped extension of the upper endpoint** beyond $b$ at the original lower endpoint $a$. It cannot be read as tolerable extra meter error.

| Group sizes | Gap, min | Span, min | Limiting inequalities in each group | Margin, mAh |
|---|---:|---:|---|---:|
| 2 / 1 / 1 / 1 | 95 | 285 | SS / R / R / R | 0.982262 |
| 2 / 2 / 2 | 97 | 194 | SR / RR / RR | 0.203433 |
| 2 / 2 / 3 | 88 | 176 | SS / SS / RRR | 30.094071 |
| 5 / 5 | 91 | 91 | SSSSS / RRRRR | 3.945074 |
| 4 / 7 | 88 | 88 | SSSS / RRRRRRR | 6.470074 |

For this upper guarantee take $\delta=60.5$ s around the unrounded nominal start and round to the nearest whole second. A real commitment deadline at that second minus 60 s is never earlier than the model deadline. Keep the unrounded age for inference. Define $x_* = Ab-d+j+(1-A)D$. The next group cannot need a commitment before its age $T-(x_*+j)/L$. Thus at inter-origin spacing $P$, prior reports through true end age $T+s/L$ are available with $s=L(P-\tau)-x_*-j$.

An affine continuation $G(v)=m v+C$ certifies the next groups whenever the current inner upper endpoint does not exceed $G$ of the inner lower endpoint. Initialize with $v+d$. For a proposed active lower edge $p$, take

$$
X(p)=G(p)-(1-B)p-j-(1-B)D,\qquad x=\min(X(p),x_*).
$$

The [two-world charge and clock inequalities](../../variation/crosscheck.py) exclude a child with low endpoint $v\ge p$ and upper endpoint $y>G(v)$ after a received report whenever
$R(v)=v-(1-A)G(v)+j+(1-A)D<x$.
We deliberately relax the receipt deadline in that test. Silence at the deadline implies the reference inventory there is at least $r_-(T+s/L-h-\delta)-u$. A low target $v-u$ allows at most $v-u+s$ there. This excludes such a child whenever $S(v)=A v+j-(1-A)s<x$.

The next edge is $\min(R^{-1}(x),S^{-1}(x))$, omitting silence for the last group. Each hit covers a **half-open** range including the left edge up to the next edge. An equality in the weak silence bound therefore causes no gap. If the last edge is reached, the parent's upper endpoint already satisfies the continuation. All needed lower constraints up to $G^{-1}(b)$ are at most $x_*$, so clipping can only apply on the final useful step.

[certify.py](certify.py) expands all words of those two inverse maps for a whole group, then applies $G$. Their minimum gives the next certificate since all maps increase. In these five cases a single word attains the minimum on the relevant interval for every group after the first. The code checks by comparing affine functions at both endpoints. Only the original $a$ matters for the first group. This provides a scalar policy on all branches independent of the parent's piecewise interpolation code. The group rule is in increasing lead order, so the physical order of tests is reversed. A symbol in the table names a limiting inequality, with R for a report and S for silence. It does not predict which events will occur.

We also test each step directly by eliminating both worlds' physical charge, time and inventory variables, then $p,v,y$, retaining strict inequalities for the lost child and open right edge. All **130** projected counterexample systems are empty. The check uses the existing generic Fourier–Motzkin engine and physical polygons, independent of the scheduling implementation. The tests compare unrounded starts with [Campaign](../campaign.py) at full and narrowed posteriors. The upper certificates concern compatible inputs. They do not validate rejection of all impossible logs.

## A three-round obstruction with a delayed adversary

For the lower bound use the true $\delta=60$ s, continuous nominal choices, and let the controller see **exact** ends. Fix the lag to the allowed 60 s maximum. Grant any number of concurrent channels. Let

$$
c=.684,\qquad M=.8878,\qquad
t_* = h-\delta+(c+D)/r_+ .
$$

Use identical future specimen histories $G$ with target in $[c,U]$, where $U$ is either $b$ or $M$. Require the same prefix up to $t_U=T-(U-c)/L$. It is the constant $c$ clipped between the old prior curves, and reaches $c$ at $t_U$. The old upper envelope there is at least $U-L(T-t_U)=c$ and the old lower envelope is below $c$. After that age all targets through $U$ remain possible by rising at any suitable speed up to $L$, clipping to the old prior. The two reference alternatives can differ from their respective $G$ by shifting down or up by $u$ and clipping again. Thus an inner ambiguity greater than $d$ really loses the full 100 mAh goal.

### Enforce a delay without easing the search problem

If $t_*<t_U$, the earliest fast stop is on the known prefix and can always be returned as a fixed uninformative result. Otherwise the adversary can require all stops at or after $t_*$ while retaining the ordinary exact-end pair test. To prove this, consider two targets for which a common report exists under the current history. The [common-report construction](../../endpoint.md) still applies with the extra prefix and any previous point anchors. The prefix is simply a fixed band before $t_U$. A previous exact end and charge box restrict the common curve by point anchors at that end.

If the two chosen curves meet the same end before $t_*$, at $t_*$ both charges are at most $c+D$ because the earliest fast demand has already caught them. Both are at least $c$. Both can reach this end, as the latest slow demand there is at most $c$ by $D/r_+\le 2\delta$. Report $c+D/2$. This substitution works for each query in a batch on the same curves. After conditioning, the new prior remains a band, since delay is a restriction on the observed end alone. A discarded query on the known prefix has no need for this substitution. Thus every informative response takes at least

$$
E=(c+D)/r_+ + \tau = 62.50262085\ldots\ {\rm min}
$$

from its latest legal commitment. A decision made earlier only increases that delay.

### Discard an early pilot or postpone the first information

Call an action a pilot here if $t_*\le t_M+D/L$. On the $U=M$ family all such actions can return a common result. If $t_*<t_M$ use the fixed prefix. Otherwise every charge at $t_*$ is in $[c,c+D]$ and can read $c+D/2$. All other actions on either family can be kept silent until at least the absolute time

$$
t_1=t_M+D/L+\tau = 308.944\ {\rm min}
$$

from the first origin. The other origins are nonnegative. Follow the policy up to $t_1$ with no informative report. If it commits any pilot before $t_1$, select the $M$ family upon the first such commitment. One test is now spent without any information. All earlier commitments were nonpilots and can still be kept silent through this selection. If no pilot was committed, retain $U=b$ with all five tests. These two alternatives avoid assuming the policy had to announce a batch size in advance.

### Stop counting commitments that cannot affect the guarantee

Write $\sigma$ for the allowed span of origins and

$$
t_2=T-\frac{Ac-(1-A)(d-D)+2j}{L}
    =267.53140820\ldots\ {\rm min}.
$$

Any commitment after $\sigma+t_2$ has $x<Ac-(1-A)(d-D)+j$. This is strictly below the late separating threshold for every lower target $v\ge c$ and gap $d$. Grant the controller all results of earlier commitments. If the posterior still has width greater than $d$, later commitments cannot repair it. More precisely, a late action at lower target $v$ can preserve a slightly wider pair. Choose one common later report keeping an interval wider than $d$ and repeat for the finite remaining budget. The late match is the latest slow low end and satisfies the enforced delay when needed. This argument does not require a uniform positive spacing between remaining actions.

If $\sigma<t_1+2E-t_2$, every useful commitment lies before $t_1+2E$. Group them before $t_1$, in $[t_1,t_1+E)$, and in $[t_1+E,t_1+2E)$. No action within any group needs to return an informative result before its right endpoint. Prescribed uninformative reports can be simulated. Give all group outcomes before choosing the next group, allow arbitrary start ages, and allow sizes to depend on earlier results. This relaxation has at most three nonempty rounds.

### Check even that stronger oracle

For an affine necessary continuation $G$, a fixed batch of $k$ cannot expand it past $G((R^{-1}\circ X)^k(v))$ with $R,X$ as above, ignoring the lead cap and silence. A larger interval leaves a strictly losing pair with a common report for every batch action. This is the increasing-upper-bound case of the [interval-hitting proof](../../review/theory.md). The delay construction above allows those reports under the restricted experiment. To permit adaptive sizes, take the maximum of the resulting lines over every first group size $1\ldots n$ with the corresponding remaining budget and depth, also including the trivial $v+d$. That maximum is convex. Its secant between $c$ and $b-d$ is an affine upper bound, used recursively. This intentionally grants any slack introduced by the secant to the controller.

At $c$ the three-round oracle with five tests reaches at most **968.686793 mAh**, below $b=968.788$ mAh. With four it reaches at most **887.735603 mAh**, below $M=887.800$ mAh. Both cases fail by exact rational inequalities. Consequently

$$
\sigma \ \ge\ t_1+2E-t_2 \ =\ 166.4178335009\ldots\ {\rm min}.
$$

This bound addresses deterministic worst-case guarantees and the same assumptions about independent errors and silence as the positive certificates. Observing the actual demand, receiving asynchronous status messages or treating a spread of cell responses probabilistically changes the game.

## Verification

Run `python3 -B test_deadlines.py` and `python3 -B certify.py` here with Python 3.10+ and the sibling F20 files. The tests include delayed and undelayed physical stops, prefix and pilot cases, old-constraint compatibility, and comparisons against all preassigned orders of up to three groups at budgets four and five. The [earlier review](../../review/sources.md) covers parallel search and related prior work.
