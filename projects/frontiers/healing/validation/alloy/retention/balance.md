# Separating retained and consumed inventory

[Results](README.md) · [Implementation](inventory.py) · [Assay calculations](study.py) · [Tests](test_retention.py)

## Conservation and its limits

Use positive magnitudes of full-cell charge $I_i$ and discharge $D_i$ in Li-equivalent capacity per gram of positive active material. Set $B_0=0$ and $B_i=\sum_{j=1}^i(I_j-D_j)$. Let $P$ be starting negative-side inventory, $H_i$ the reduced inventory immediately after charge and $R_i$ the residual after discharge, with $R_0=P$. Residual includes electrically isolated reduced material. Its future recovery is a separate question. $L_i$ cumulates irreversible sinks outside that reservoir, with increments $\ell_i^+,\ell_i^-\ge 0$ during charge and discharge. $L_0=0$. The model is

$$H_i=R_{i-1}+I_i-\ell_i^+,\quad R_i=H_i-D_i-\ell_i^-,\quad R_i+L_i=P+B_i.$$

This assumes a closed reservoir, matched current integrals and one transferred electron per counted Li. If $R$ denotes only silicon, bound all untracked stores and reactions separately. Plated metal, reversible interphase redox, overhang, delayed release from inactive regions, external charge or discharge current unsupported by the target reservoir can all defeat a silicon-specific inference. Calling an irreversible sink SEI requires independent evidence.

Two directional inequalities apply to any $a<b$.

1. $R_a\ge B_a-B_b$. A later net export requires earlier stock. The largest positive later draw is a floor on what must have been available at $a$.
2. $H_a-H_b\ge G_{ab}=D_a-D_b-(B_b-B_a)$. Sum the discharges from $a$ through $b-1$ and subtract the charges from $a+1$ through $b$. To obtain the true charged-stock decrease, add all intervening nonnegative sinks. This derivation allows sinks on either side of a cycle.

These are endpoint differences on a cumulative charge axis. The method of endpoint slippage has substantial precedent. [Rodrigues](https://doi.org/10.1149/1945-7111/ad9fe3) shows why electrode slopes can mix apparent side-reaction contributions, especially with Si. Our question is whether a given explanation is *possible* under bounded inventory and stated current assumptions. A positive $G$ is compatible with a transient rate limitation even if there is zero irreversible loss.

[Asres et al.](https://doi.org/10.1021/acs.chemmater.5c02476), Eqs. 3b–c, split liquid Si/graphite half-cell cycling into an initial loss plus subsequent terms $I_i-D_{i-1}$ assigned to SEI and $D_{i-1}-D_i$ assigned to trapped Li. On $a+1,\ldots,b$ these sum to $-G_{ab}$ and $D_a-D_b$. If $\ell^-=0$, the second sum equals the change in residual only if $H_a=H_b$. The authors give NMR evidence for their chemistry. We challenge importing the partition into different solid full cells. In preloaded PPMA11 the imported SEI term on cycles 11–100 is **−8.34**. The physical sign fails even without a rate change in this interval.

## Exact histories

For the bounds in [replay.py](replay.py) impose $0\le R_i\le H_i\le U$ and also $0\le L_i-L_{i-1}\le I_i$. The latter restricts net sinks in each cycle. The two inequalities above need neither this restriction nor a known $U$. For $0\le P\le U$, every feasible history satisfies

$$
L_i^{\min}=\max\left(0,\max_{1\le j\le i}(P+B_j+D_j-U)\right)
\le L_i \le
\min\left(\sum_{j=1}^i I_j,\ P+\min_{j\ge i}B_j\right)=L_i^{\max}.
$$

The cap on $H_j$ forces the lower bound, since $H_j\ge R_j+D_j$. Nonnegative future residual and the cycle sink limits force the upper bound. If the bounds cross at any step, the history is infeasible. Otherwise **both sequences are attainable simultaneously across time as two separate paths**. Put all incremental sink on charge. The running maximum can rise by at most $I_i$ because $R_{i-1}\le U$ on that path. The suffix minimum can rise only when the previous minimum occurred at $i-1$, by at most $B_i-B_{i-1}\le I_i$. The throughput cap handles a nonzero opening stock at step one. Both paths then give $H_i=D_i+P+B_i-L_i$ in range. [Tests](test_retention.py) independently enumerate losses on both half-cycles for 6,561 short integer input/cap combinations.

### Why one sample can fail

Use Jun S40 through cycle 100. For a concrete pair of counterexamples adopt the nominal dense-Li stock 74.95, $U=1.6\times196=313.6$ as a scenario from the reported N/P and C-rate base. The largest zero-sink demand is 293.48. These scenario capacities need independent verification. Each row below matches all electrical pairs. Numbers are $R_{10}\to R_{100}$ in mAh/g NCM.

| Given measurement in both preloaded cells | Post-10 explanation | PVDF | PPMA11 | Extra PVDF sink |
|---|---|---:|---:|---:|
| $R_{10}=30$ | Absorb all net change in residual | 30 → 111.76 | 30 → 39.12 | 0 |
| $R_{10}=30$ | Equal endpoint residual | 30 → 30 | 30 → 30 | 72.64 |
| $R_{100}=90$ | Absorb all net change in residual | 8.24 → 90 | 80.88 → 90 | 0 |
| $R_{100}=90$ | Equal endpoint residual | 90 → 90 | 90 → 90 | 72.64 |

Scale the upper sink path uniformly through cycle 10 to reach the required state. Thereafter hold the sink constant, or add the increments of the upper path. The replay checks every state and incremental loss. Intermediate splits follow by convexity. These are feasibility witnesses. A single final sample with known initial stock could settle the *total* sink since assembly, which is a different question.

## Assay decision

For the preloaded arms, define $T=W_{\rm PV}-W_{\rm PP}$, $W=B_{100}-B_{10}$, and $X=(R_{100}-R_{10})_{\rm PV}-(R_{100}-R_{10})_{\rm PP}$. The extra PVDF sink on this interval is $T-X$. Each initial stock cancels, including dose mismatch. This cancellation does not remove the influence of actual dose on aging.

Estimate $X$ by four independent inventory readings with absolute error at most $u$ each, including sampling and sample-to-sample variation. Let $e$ bound remaining differential nuisance. Allow all signs. If $X_{\rm obs}+4u+e<T_{\rm low}/2$, a majority of the excess is a sink. If $X_{\rm obs}-4u-e>T_{\rm high}/2$, a majority is retained. Else keep the split open. Use zero as the boundary on $T-X$ to test the sign alone.

* [Assay sweep](assay.csv) varies capacity by ±0.00005 and CE by the indicated absolute percentage points on every row, evaluates the extrema of $I-D=q(100/\mathrm{CE}-1)$ jointly, then separately allows independent ±2% scale per arm. These are deterministic stresses. At ±0.05 points, $T$ spans 61.514–83.686 with scale. With $u=6$ and $e=5$ the majority tests require $X_{\rm obs}<1.76$ or $X_{\rm obs}>70.84$ approximately. Use the full precision inequalities near a limit. No assay is assumed to meet this target.
* At 11 mg NCM/cm², $u=6$ corresponds to **0.066 mAh/cm²**, about **2.46 µmol Li/cm²** or **0.32 µm** of dense Li. Require independent matched sacrificial groups or validated nondestructive repeats at both endpoints, equal discharge limits and relaxation, missing-cycle checks, known binder fractions, calibrated mass and blinded quantitative phase accounting. Repeat in independent fabrication batches. A dose-by-binder interaction additionally needs matched voltage windows across preload states.
* Compare calibrated quantitative lithium NMR against a separately validated chemical balance. Include matrix blanks, transfer and oxidation controls, metal and alloy references, recovery standards, non-Si phases, and visibility of inactive Si domains. Jun S38 establishes an alloy signature before cycling. It also labels an oxidation signal from transfer. Neither it nor the [Li half-cell signals](evidence.md#why-the-half-cell-assays-do-not-settle-the-split) calibrates these four post-cycle quantities. Without closure the result stays an electrical contrast.

## The patent pair

In the [original audit](../audit/), take differences as 12.5 minus 11.8 wt% alloy. Here the audit's total withheld is $R+L$. Its **reduction** is $Y=\Delta D-\Delta I-\Delta P$. Under the [parent study's](../) common-loading and feed assumptions with rounded inputs, $\Delta D\ge18$ and $\Delta P\le4.71$. If a new measurement independently bounds effective $\Delta I\le5$, then $Y\ge8.29$ mAh/g. To force a majority into reduced permanent loss, the residual reduction plus all uncertainties must be below half that floor. For an observed zero, errors up to 1.5 per arm and an additional 1 on the contrast give at least $8.29-2(1.5)-1=4.29$ permanent improvement, above half. That per-arm target is only about 0.023 mAh at 15.3 mg positive mass. Units must match the original normalization and the uncertainty must include cell differences. This is a proposed decision threshold. The patent lacks both the input bound and the residual measurements. With the audit's alternative $\Delta I=16.48,\Delta P=2.52,\Delta D=19$, the total reduction is zero.
