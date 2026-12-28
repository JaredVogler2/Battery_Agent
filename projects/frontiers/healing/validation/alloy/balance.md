# One cell, two lithium inventories

[Question](README.md) · [Source definitions](sources.md) · [Exact arithmetic](alloy.py) · [Paired electrodes](coupled.py) · [Independent linear programs](verify_lp.py)

## Weighing and conversion

Use $k=F/(3.6 M_\text{Li})=3861.885$ mAh/g Li, with Faraday constant in C/mol, and $c_X=XF/(3.6M_\text{Si})$ mAh/g Si. Define $p_X=XM_\text{Li}/(M_\text{Si}+XM_\text{Li})$. Let $r$ be grams of negative active material per gram of positive active material, $f$ the alloy mass fraction in the negative active material, and $p$ the lithium mass fraction within the alloy. All returns $D$ and stocks $S$ are in mAh per gram of positive active.

Interpret the 18 and 5.4 mg composite weights in the [source](sources.md) by allowing fractions $a,b$ of the two recipe solvents to remain when a sample was weighed. The active masses in mg are

$$m_+=18(1.5)/(1.762+0.8a),\qquad m_-=5.4/(1.816+1.7b).$$

Thus $r$ lies between 0.100228 and 0.282159 to six decimals under these assumptions. Dry gives 0.194053, both wet 0.145734. No solvent effect is inferred. The range treats mixture recipes as representative, the electrolyte and fiber masses as given, and printed total loads as exact. A different denominator needs a new ratio. A shared heavier positive denominator would reduce the implied stock per gram. Changing denominators across cells can also change the observed difference.

Initial alloy charge $S=k r f p$ is an **upper accounting amount** assuming one electron per Li. This is enough to bound the extra contribution from extra mass at common $p,r$ even if the host is unknown. It does not bound a change in the fraction of preexisting Li that becomes available. All elemental fractions refer to the mixture before cycling.

## How much else must change?

Write the balance as $D=I+S-L$. Here $I$ counts the first charge supplying the negative and $L$ the terminal unreturned inventory, including irreversible reactions and any unused reserve, in a closed one-electron model. The question is whether $H_i=D_i-S_i$ can be nonincreasing down the list. A significant increase in $H$ would require an increase in $I$, a decrease in $L$, a missed source or a measurement issue. A fit places no independent constraint on those terms.

Let the [printed data](table1.csv) admit independent display intervals $[D_i^-,D_i^+]$ of half a mAh/g and $[f_i^-,f_i^+]$ of 0.0005. A stated no-alloy control uses exactly zero mass. Truncate negative outputs to zero. These are sensitivity choices, with no statistical coverage. For fixed $p$ and independent $r_i\in[r_l,r_h]$ the exact residual intervals are

$$L_i^*=D_i^- - kp r_h f_i^+,\qquad U_i^*=D_i^+ - kp r_l f_i^-.$$

A nonincreasing selection exists exactly when $L_j^*\le U_i^*$ for every $i<j$. Necessity follows from ordering. For sufficiency take $H_i=\max_{j\ge i} L_j^*$. Each such $H_i$ can be realized because the continuous products $r_i f_i$ fill their intervals. Choose $D_i$ as small as allowed while keeping $D_i-H_i$ above the lower stock and recover $r_i,f_i$ by factoring the implied product. The [constructed paths](paths.csv) also have nondecreasing $S$.

* The least **additional absolute** allowance per row equals half the largest positive pair violation. For a **fractional** allowance relative to the rounded value, divide each positive violation by $D_j^-+D_i^+$ and take the maximum. This follows by expanding the intervals. Enforcing nonnegative output cannot create a new violation since $r_h f_j^+\ge r_l f_i^-$. The two perturbations are alternatives. A common multiplicative calibration error is a different model.
* With one shared loading, each pair is easiest to explain at the largest permitted $r=R$. For the closest fit allowing unequal loadings put $s=\min r_i/\max r_i$. At fixed $s$ any feasible fit stays feasible in the residual-interval test on $[sR,R]$ by the same monotonicity. Require
  $$s f_i^- \le f_j^+ -(D_j^- - D_i^+)/(kpR).$$
  Intersect all such restrictions with $r_l/R\le s\le1$, including those with a zero left coefficient. The largest $s$ gives the smallest possible spread $1/s$. A constructed fit at this boundary certifies sharpness.

For the retained-feed case $p=0.44/0.815$ and $R=0.282159$ the 11.8–12.5 comparison binds the additive threshold at **6.64686** and the loading spread at **1.23811**. The fractional threshold is **3.23448%**. For a common dry ratio and the named phase, comparing 0 to 12.5% instead sets the additive threshold at 9.88241. These are mathematical limits on the specified nuisance variables, independent of the number of replicates. [All 21 pairs per case](differences.csv) · [Results](slacks.csv)

## A closed first cycle

Assume the negative consists only of Li and Si by mass, with all the Li initially in the active inventory. Suppose Li can redistribute over every silicon atom and reaches at most $X$ Li per Si. Total negative storage and free room satisfy

$$N=r c_X(1-p f),\qquad G=N-S=r c_X(1-p f/p_X).$$

A negative $G$ rejects the starting state. An overfilled component is not clipped before summing. Let $c_+=285.902$ mAh/g oxide per Li per formula, $a_+$ the oxide mass fraction in the nominal coated active mass and $y$ the assumed largest terminal Li per formula. The positive can send $P=0.7a_+c_+$ and accept $M=(y-0.7)a_+c_+$ above its initial stock. Use $X=3.75$, $y=1$, $a_+=1$ unless otherwise stated. These are conditional ceilings. They make no assertion about a mandatory crystal state.

During charge let $q$ enter active negative storage and $h$ go into an inactive sink, with $0\le h\le B$. During discharge grant perfect availability of any active lithium. The four conditions are $q\le G$, $q+h\le P$, $D\le S+q$ and $D\le M+q+h$. They imply the exact ceiling

$$D_\mathrm{max}=\min\{S+G,\ S+P,\ M+P,\ M+G+B\}.$$

To see sufficiency, take $q_\mathrm{hi}=\min(P,G)$ and $h=(D-M-q_\mathrm{hi})_+$. Then $q=\max(0,D-S,D-M-h)$ works, with the smallest possible sink. This is an inventory witness. It need not meet a cell's voltage, time, thermal or mechanical limits. The first three conditions can prevent **any** sink amount from repairing a proposed output. If $B=0$, $D_\mathrm{max}=\min(S,M)+\min(P,G)$.

For fixed $r$, stock fraction $w=pf$ and $D\le M+P$, feasible $w$ are exactly

$$
\frac{(D-P)_+}{rk}\le w\le
\min\left(f,\ 1-\frac{D}{r c_X},\
 \frac{c_X-(D-M-B)_+/r}{c_X+k}\right).
$$

The lower bound comes from extra supply. The upper bounds come from composition, total storage and inward room. In the dry, bidirectionally ideal model at $X=3.75$, all seven **center** readings admit a common alloy $p$ in [0.15872, 0.50841] after rounding the bounds here. The retained feed at 0.53988 fails. The named alloy at 0.48096 passes this weak test even though it fails the stronger monotone-residual test. A zero-return device does not require accepting any charge in this calculation. [Sensitivity](fits.csv)

For the 74% cell, $D=237$ requires $h\ge33.62$ under the retained-feed assumptions. An initial spectator amount $s$ outside active Si changes $(S,G)$ to $(S-s,G+s)$ **only** if no Si is tied up. In that case a spectator and subsequent loss can trade one for one in the last inequality, subject to the other constraints. The excess feed relative to Li₁₅Si₄ alone corresponds to 62.95 mAh/g at this loading. Side products consuming Si as well, external electrolyte exchange, gas, positive parasitic return or mixing mass errors need different models. In particular, oxygen redox cannot by itself create missing Li atoms.

## How to separate amount from starting alloy

Hold total negative active mass fixed. In two independently characterized binary stocks with atomic ratios $X_1,X_2$, substitute $f_2=f_1p_{X_1}/p_{X_2}$ and fill the balance with elemental silicon. Both **the Li mass and the Si mass** match. The table uses ideal phases. Replace the mass fractions by assays of the actual lots. Verify the phases and residual metal separately.

| Arm | Alloy | Mass % in active | Total Li wt% | Overall Li/Si | Alloy share of solid volume |
|---|---|---:|---:|---:|---:|
| A | Li₁₅Si₄ | 11.8000 | 5.675 | 0.2435 | 20.92% |
| B | Li₁₅Si₄ | 12.5000 | 6.012 | 0.2589 | 22.03% |
| C | Li₁₇Si₄ | 11.7367 | 6.012 | 0.2589 | 21.03% |
| D | Li₁₇Si₄ | 11.0795 | 5.675 | 0.2435 | 19.97% |

The calculated volume share is $(f/\rho_X)/(f/\rho_X+(1-f)/\rho_\mathrm{Si})$. The ideal densities in g/cm³ are 2.329 for Si, 1.178 for Li₁₅Si₄ and 1.163 for Li₁₇Si₄ from formula units per cell and [published crystal volumes](sources.md). Porosity, interphase growth, particle packing and expansion can change those fractions. C matches B in elemental inventory and misses A in crystalline alloy share by only 0.108 percentage point. Neither feature ensures matching contact area. [Unrounded comparisons](paired.csv)

For a two-by-two experiment compare B with C and A with D at fixed inventory. Compare B−A with C−D for the interaction of loading and starting material. Their nominal atomic ratios straddle 0.25. They no longer do so under the retained-feed interpretation. Neither 0.25 nor the 11.8% patent boundary is evidence of a phase transition. Confirm the compositions after pressing and storage. If the phases have already equilibrated, a starting-structure comparison needs different information.

**Resolution targets.** In [stress.csv](stress.csv), let the printed 11.8 and 12.5 bands stand, allow ±2 mAh/g extra per output, restrict the incoming difference to at most 2 mAh/g, and give each dry ratio ±1%. Even allowing the stock fraction to range independently between the two mass interpretations, the extra dose can account for only 9.356 of the minimum 14 mAh/g increase. Thus $L$ would have to fall by at least **2.644** in the stated balance. The first-input restriction needs a real measurement.

For a fresh B−C comparison allow independent ±1% relative assay and loading errors and ±0.0005 on each nominal fraction. These permit a stock mismatch up to **2.175**. With the same two output errors and input-difference restriction a return difference strictly above **8.175 mAh/g** would require another term to change. At the high end, give the 74% case the same display and output errors, ±1% on the retained-feed assay and ratio, and allow $X$ through 3.8 and $y$ through 1.01. At least **15.21 mAh/g** still needs diversion or another explanation. At 4% relative tolerances both low and high instrumental guarantees disappear.

All limits apply to specified cells under bounded errors. Replicate independent lots and cells in randomized blocks, keep an unchanged positive and pressure schedule, and obtain blinded duplicate assays, first-charge integrals and absolute mass recoveries. Establish between-cell dispersion before using these thresholds to design a powered population study. Preserve all nonworking cells in the report. The [independent assessment](audit/) explains how current from the sulfide and an input shift can confound a conclusion about active Si.
