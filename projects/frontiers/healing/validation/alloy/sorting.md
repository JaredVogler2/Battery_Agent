# How much is an alloy assay worth?

[Study](README.md) · [Balance](balance.md) · [Physical inputs](sources.md) · [Validation against voltage profiles](pairing/) · [Patent comparison and sensitivity](pairing/art/)

**In this calculation, two preset blends recover about 1.1 Wh/kg.** That small benefit is worth pursuing only if the assay also prevents failures or reveals a systematic variation in lithium recovery. A shift of about 14 mV in mean voltage can cost the whole gain. These calculations design tests. They cannot establish operating limits.

## Test the proposed capacity against both electrodes

Start with a target first return $D$ for **every** possible incoming charge $q$ in $[q_l,q_h]$. Here all charge is in mAh per gram of nominal positive active material. Use the dry active mass ratio $r$ and a nominal alloy fraction $f$ with absolute error at most $\delta$. Require the actual blend to remain in [0,1]. Use the [earlier definitions](balance.md) for initial positive supply $P$, extra room $M$, charge per gram of Li $k$, Si capacity $c_X$ and limiting Li mass fraction $p_X$.

Take the alloy Li mass fraction between $p_-=0.480965$ and $p_+=0.539877$, spanning two mass conventions. These are hypotheses about possible stocks. They are neither process data nor validated confidence limits. Assume fractions $\alpha$ of the initial stock and $\eta$ of the incoming charge are available for return. Allow use of only a fraction $u$ of initially free negative room. All three are design parameters that require measurements.

The positive must pass $q_h\le P$ and $D\le M+q_l$. A [negative-only screen](screening.csv) appears to admit 26.63–63.43 wt% alloy at $X=3.75$ and dry masses for 245 back over a 149–200 input band, with perfect access. Even pure uncoated oxide ending at one Li cannot accept 245 at the low end. Its limit is **234.77**. The 149 number was a discharge measurement. Its use here as a hypothetical low input shows the danger of substituting one for the other.

For the negative, define

$$
 A=\frac{(D-\eta q_l)_+}{\alpha k p_-},\qquad
 B=\frac{q_h}{u c_X},\qquad \beta=\frac{p_+}{p_X}.
$$

Both constraints are tight at corners of the uncertainty box. Low stock and a light blend constrain release. High stock and a heavy blend constrain room. Hence

$$
 \delta + A/r\le f\le\min(1,(1-B/r)/\beta)-\delta .
$$

With positive denominators and both positive-side tests passed, the smallest permissible ratio is

$$
 r_*=\max\left(\frac{A}{1-2\delta},\frac{B+\beta A}{1-2\beta\delta}\right).
$$

At $D=245$, $q=170$–190, $\alpha=0.50$, $\eta=0.90$, $u=0.75$, $\delta=0.0005$, $X=3.75$, $y=1$ and 95% oxide within the nominal active material, this gives $r_*=0.182191$. At dry $r=0.194053$ the [window](targets.csv) is **51.10–56.54%**. At fully wet weights it is empty. The positive supply has only 0.125 mAh/g to spare. Dropping the oxide share to 94% eliminates every blend.

At 95% of the dry ratio, [the margins](margins.csv) in mAh/g are as follows.

| Alloy in negative active | Return above target | Inward room above request | Test |
|---:|---:|---:|---|
| 50.0% | −6.48 | 26.81 | Too little recoverable stock |
| 54.5% | 1.22 | 1.82 | Check both small margins |
| 62.5% | 14.92 | −42.61 | Too little inward room |

## Let charge move and optimize energy per mass

Keep width $W=q_h-q_l$, and allow at most $E=\xi P$ to be extracted. For fixed $r,f$, the best upper end is

$$H=\min(E, u c_X r[1-\beta(f+\delta)]).$$

Reject $H<W$. The maximum output that survives the band is

$$\min(H-W+M,\ \eta(H-W)+\alpha k p_-r(f-\delta)).$$

It is the lower envelope of four lines. Checking endpoints and all in-range intersections suffices. [target.py](target.py) returns the entire maximizing interval. [bounds.csv](bounds.csv) varies the oxide mass fraction, extraction, final occupation and input spread. The experiment still has to establish whether a band in that position can be reached.

There is also an energy certificate for varying $r$. Hold mean voltage fixed. Write $a=\beta/(\alpha k p_-)$ and $b=1/(u c_X)$. Dropping the positive part only weakens the necessary lower bound on $r$. Minimize the resulting affine expression in $q_l$ over $[0,E-W]$ to get

$$
r\ge\frac{aD+bW+\min(0,(b-a\eta)(E-W))}{1-2\beta\delta}.
$$

Whole dry mass is fixed mass plus a positive coefficient times $r$. [stack.py](stack.py) checks that substituting this bound leaves a strictly positive mass intercept even before the separator is counted. Output divided by that lower mass bound increases with output. In the cases certified, $D=E-W+M$ attains the affine bound with a feasible blend, solving the joint problem. Changing voltage or utilization with loading invalidates this proof.

Use $\xi=0.90$, $y=0.95$, $W=20$ with the other trial assumptions. We get $D=219.014$, $q=151.112$–171.112, $r=0.164271$ and $f=54.463\%$. At 15.3235 mg/cm² positive active, the target is 3.3561 mAh/cm². Count 18 mg positive composite, $1.816r$ times positive active mass for negative composite per matching area, and both foil shares. In the extended design, multiply negative and separator areas by 1.0608 and allow no energy from the overhang. Count half an Al foil and 23/44 of the larger Cu foil per positive face. The aligned comparison counts half of each without extra area.

* The printed test's peak, using dry mixture weights, gives 3.754 mAh on 88.4 mg before the foils. Even the 4.8 V upper voltage throughout would give only **203.85 Wh/kg**. At 3.6 V it gives 152.89.
* For the derated case in the extended design at 3.6 V, a 15 µm sheet at 1.64 g/cm³ gives **396.59 Wh/kg** before packaging. A 400 target permits at most **13.51 µm** before packaging. With hardware occupying 10% of final mass, even a zero-mass separator misses 400. The measured 7.9 mg/cm² membrane mass borrowed from a different cell gives **300.09 Wh/kg** including that 10%, if loading is exact.
* [Mass and voltage cases](stack_rows.csv) exclude packaging. [Maximum separator mass and minimum voltage](design_rows.csv) allow three package shares. For an allowance $h$ as a fraction of final mass, multiply the unpackaged specific energy by $1-h$. A negative allowable mass rejects a target. All mass allowances for tabs, enclosure, restraint and thermal management have to fit inside the assumed overhead or reduce the result.

## Choose one of a few blends after one assay

Suppose a report $\hat p$ satisfies $|\hat p/p-1|\le e$. Do not clip the report. Stop on reports inconsistent with the declared range. Given $z=\hat p$, the true fraction lies in

$$[l(z),h(z)]=[\max(p_-,z/(1+e)),\min(p_+,z/(1-e))].$$

For this section put $a=A p_-$, $b=B$ and $s=p_X$. The conditional feasible fraction interval above uses $A=a/l(z)$ and $\beta=h(z)/s$. With any fraction adjustable after the assay, the exact minimum guaranteed loading is

$$
\max\left\{\frac{a}{p_-(1-2\delta)},
 \frac{s b + a\min(p_+/p_-,(1+e)/(1-e))}{s-2p_+\delta}\right\}.
$$

The physical blend limit is worst when $l=p_-$. Both the largest $h$ and the largest ratio $h/l$ occur at $z=p_+(1-e)$, proving the second term. An easier but sometimes suboptimal command $f=w_c/\hat p$ gives actual Li fraction between $w_c/(1+e)-p_+\delta$ and $w_c/(1-e)+p_+\delta$. Check the physical blend cap at the smallest report separately. [assay.py](assay.py) solves these inequalities and tabulates [the proportional rule](adapted_cases.csv) and [allowable assay errors](tolerances.csv).

For a finite set of preset fractions each recipe covers true stocks in

$$\left[\frac{a}{r(f-\delta)},\frac{s(1-b/r)}{f+\delta}\right].$$

The experiment uses positive $a,b$ and $f>\delta$. A report is covered exactly when the entire conditional interval fits inside. Start at $z=p_-(1-e)$. Choose the smallest $f\ge\delta+a/(r l(z))$ allowed by the recipe grid. This gives the largest possible upper endpoint $U$ for any recipe covering $z$. Reject if the weighing cap or room test fails. If $U\ge p_+$ finish. Otherwise move to $z'=U(1-e)$ and repeat. Both sides cover a shared boundary. Failure to advance at an interior cut is terminal.

**Why the fewest recipes?** Coverage on the report axis is an interval because both conditional endpoints are nondecreasing. Replacing the first interval in a cover by the farthest-reaching one cannot leave a gap. Apply the same exchange at every new boundary. Feasibility increases with loading because both stock and room increase. [sorter.py](sorter.py) therefore brackets the optimum by binary search. [choices.csv](choices.csv) gives adjacent failing and passing ratios on a grid of $10^{-8}$. An independent test enumerates combinations of recipes on a coarse grid.

### A falsifiable manufacturing comparison

Consider the derated case at 3.6 V with the 7.9 mg/cm² separator mass, extended foils and 10% final mass overhead. Let the assay and the loading ratio each have independent ±1% relative error. Design the chemistry at the light limit $r$ and use $1.01r/0.99$ for energy at maximum mass.

| Control | Light limit, approximately | Wh/kg at heavy end |
|---|---:|---:|
| Best single blend, freely chosen | 0.164271 | 299.28 |
| Two blends in 0.5 percentage point steps | 0.159820 | 300.39 |
| Any number of continuously adjustable blends | 0.155118 | 301.57 |
| Rounded two-blend trial | 0.160000 | 300.34 |

For the [rounded trial](trial_bins.csv) with nominal loading ratio $0.160/0.99$, choose 56.0 wt% alloy if the reported alloy lithium mass fraction is below 0.510 and 53.5 wt% otherwise. The smallest return and room margins across the two bins are **0.126 and 0.192 mAh/g**, respectively. The positive-side design has no excess at the chosen derated limits. Dropping mean voltage from 3.600 to about 3.596 V consumes the rounded trial's excess over 300. See [why small changes in utilization also matter](pairing/art/). Neither the assay precision nor the charge window has been demonstrated on these stocks. For any practical decision, prioritize resolving these errors over refining the last recipe digit.
