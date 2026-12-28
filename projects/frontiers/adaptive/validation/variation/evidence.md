# What the published measurements can test

[Summary](README.md) · [Mathematics](theory.md) · [Physical calculation](lithium.py) · [Tables](tables.py)

## A shape test on lithium–sulfur data

Teng Zhang, Monica Marinescu, Sylwia Walus and Gregory J. Offer, [Modelling transport-limited discharge capacity of lithium-sulfur cells](https://doi.org/10.1016/j.electacta.2016.10.032), Electrochimica Acta 219, 502–508 (2016). The authors conducted the experiments. We reuse the [audited figure positions](../physical/zhang.csv) with [source links, reading conventions and limitations](../physical/sources.md). This sensitivity calculation is retrospective.

The nominal 3.4 Ah pouch had a first 1 C discharge to 1.5 V at 30 °C. The reference age here starts at that cutoff. Use only experimental rows with first rate 1 C. From Fig. 4 take five 1 C second discharge readings directly. From the 300-minute arm in Fig. 3 take the **difference** between total and first discharge. The separate triangle gives 861.408 mAh for the final row. The difference gives 858.788 mAh. We use the latter throughout. Treat the rates and rest ages as exact for this exercise.

| Index | Rest, min | Readout, A | Center, mAh | End age, h |
|---:|---:|---:|---:|---:|
| 0 | 10 | 3.40 | 198.316 | 0.2250 |
| 1 | 20 | 3.40 | 261.427 | 0.4102 |
| 2 | 30 | 3.40 | 313.307 | 0.5921 |
| 3 | 60 | 3.40 | 356.879 | 1.1050 |
| 4 | 120 | 3.40 | 362.943 | 2.1067 |
| 5 | 300 | 0.68 | 858.788 | 6.2629 |

The digits preserve graphical calculations only. Initial inventory per trial, reset reproducibility, cell allocation, thermal state and current dependence remain uncertain. A different current and a longer rest in the final row are confounded. Allowing a separate specimen curve per trial here also models some history variation. The data do not say which produced any discrepancy.

### Sharp tolerance for a common concave reference

Require a nondecreasing concave reference $F$ in $[0,3.4]$ Ah with $L=0.5$ Ah/h and a free initial value. Each specimen is nondecreasing and has the same speed bound, with $|F_i-F|\le u$ at every age. The 0.5 A bound is an assumption above the largest successive central secant of 0.341 A and below all readout rates. The [earlier shape result](../physical/clock.md) uses different assumptions. Interpret the requested $u$ as the smallest **allowed** uniform mismatch permitting this reference. A rate-dependent response, a different speed cap or an actual nonconcave recovery can change the conclusion.

Let $l_i,c_i$ be lower and upper meter endpoints in Ah. Write $t_i=h_i+l_i/r_i$, $s_i=h_i+c_i/r_i$. By the fast report update the reference must meet floors $F(t_i)\ge l_i-u$ and ceilings $F(s_i)\le c_i+u$. A support line at each upper location must admit a slope $\lambda_j$ satisfying

$$
0\le \lambda_j\le L,\quad
c_j+u-\lambda_j s_j\ge0,\quad
c_j+u+\lambda_j(t_i-s_j)\ge l_i-u\quad\text{for every }i .
$$

Necessity follows by taking a supporting line to the concave curve and translating it upward to the ceiling. Conversely, choose any permitted slope for each ceiling. The minimum of the resulting lines and the capacity cap is nonnegative on nonnegative ages, concave, nondecreasing, speed bounded and satisfies all anchors. Every line can be chosen independently. The inequalities give affine lower and upper limits on each slope. Equating every lower and upper candidate and checking same-time inequalities gives the smallest admissible $u$ by a finite rational calculation.

For the central readings the decisive chord is the one joining 30 and 300 minutes of rest, evaluated at the **stop** after 120 minutes of rest. Its height exceeds that middle reading by 96.056 mAh. Moving the two outside reference values down and the middle value up each by $u$ closes at most $2u$. The [support lines](support.csv) prove sufficiency at that exact threshold. Using the broader image stress moves the binding chord's left end to 60 minutes.

| Allowed reading error, fast / slow, mAh | Minimum $u$, mAh | Chord indices |
|---|---:|---|
| 0 / 0 | 48.028 | 2–4–5 |
| 5 / 5 | 43.245 | 2–4–5 |
| 20 / 20 | 28.900 | 2–4–5 |
| 40 / 40 | 9.779 | 2–4–5 |
| 5 / 110 | 31.865 | 3–4–5 |

[Exact comparisons](concavity.csv) · [Actual admissible specimen histories](specimens.csv)

For each witness take $F(t)=\min_j(c_j^{*}+\lambda_j t)$ using the recorded intercepts and slopes, including the cap. Its own first stop is the smallest $(c_j^{*}+\lambda_j h_i)/(1-\lambda_j/r_i)$. Clip this charge to the allowed observation interval to get $q_i$. Shift the whole reference by $q_i-F(h_i+q_i/r_i)$ and clip to the physical inventory range. The shift magnitude is at most $u$ by the two anchor inequalities, and the new first stop is exactly $q_i$. The [tests](test_variation.py) check these shifts and recompute the binding chord by interpolation. Reading error changes possible **end ages**. Curve variation changes possible **levels at those ages**. This accounts for the difference from a simple sum of the error allowances.

### What a new clock would buy on that scale

For design only, drop concavity and retain the monotone speed cap. Use the parent interval implied by all six readings with ±5 mAh for Fig. 4 and ±110 mAh for the Fig. 3 difference. The [earlier source audit](../physical/sources.md) motivates these broad image scales. They are not cell-repeatability measurements. At 5.5 h the zero-mismatch prior is 448.21–968.79 mAh. In the tested mismatch range the endpoints simply expand by $u$ on each side. The identical-specimen interval used in planning remains unchanged, so the entire optimum width increases by exactly $2u$.

Suppose a future meter has demand 0.68 A ±1%, integrated charge within 10 mAh, actual start age within a minute and an independently bounded end age. For $u=32$ mAh, chosen just above the broad-stress shape threshold, charge-only measurements reach a 99.83 mAh width after five trials. A ±60 s end clock cannot improve this limit. An exact clock or one within 45.45 s reaches 96.63 mAh after six. A ±50 s clock gives 97.89 mAh. The published experiment does not validate this prospective meter, target age or error model. If the implied differences are rate effects, additional tests must include matched rest ages at both currents.

## Lan's different chemistry

[Lan et al., Advanced Science](https://doi.org/10.1002/advs.202400953), Fig. S11, [clock and normalization audit](../../README.md) and [marker coordinates](../../markers.csv). The existing [reader](../solve.py) maps vertical coordinate $y$ to $(551.5-y)100/432$ percentage points. We carry the earlier **hypothetical** treatment of horizontal labels as exact starts with ±1 percentage point on each charge. The reported figure does not establish that clock, a common capacity denominator, or a rate of 100 points/h. We use this rate for the anchor example and also show 50 points/h to expose slow-prefix cases. [Full inversion table](lan.csv)

With demand 100 and maximum recovery speed 20 points/h, the common-curve fit remains impossible even at u = 1 point but becomes possible at u = 2. At speed 65 with demand 100, the six anchors give 10.458–27.110 points at minute 81 before mismatch. As in the Zhang exercise, both prior edges expand by u over the tested range. At u = 1, the interval is 9.458–28.110. The separate wide-prior example starts from 0–100 without any old readings.

For the new measurements assume $Q=100$, $L=65$ points/h, demand 147 to 153 points/h, meter error ±0.25 point, start uncertainty ±60 s and independent end uncertainty. The wide prior gives the perfect-end floor with end errors up to 64.38 s at u = 1. With the Lan prior the perfect-end tolerance falls to 42.47 s. Above 65.76 s the narrow-prior asymptotic result matches charge alone. A better matched initial state and a better clock address different uncertainties.

The reported timing thresholds invert the inner limiting width from [the proof](theory.md). When the untruncated floors differ, exact-end performance holds through $(f_0(b-u)-2e)/(2L)$ hours, and no asymptotic benefit remains from $(f(b-u)-2e)/(2L)$ hours onward. Finite budgets can behave differently. [Thresholds](thresholds.csv) · [One through six future specimens](schedules.csv). The two width columns come from an exact fixed-goal decision and up to 22 bisections, rounded to eight decimal places for display. A first start refers to the upper goal before display rounding. Re-run the code for exact rational settings. The lower bound need not itself be feasible.

No cross-chemistry pooling or general physical law follows. In either system, predefine the error metric, track actual integrated current and origin age, and run independent matched replicates over several stop ages. A small spread at a few ages cannot by itself establish a uniform tolerance over the whole clock. Validate the model and its error budgets before using it to reduce a test campaign.
