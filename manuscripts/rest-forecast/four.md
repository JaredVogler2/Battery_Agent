# When a fourth voltage reading helps

C101 · A separation for bounded errors · 28 December 2026

## Result

Use the [C95–96 model and notation](bounds.md) with a one-volt absolute mode budget, a free constant offset, errors bounded by 0.5 mV on each reading, and no applied current. Predict true voltage at 5 s. Let $R_j(H)$ be the best worst-case error using the present at 4 s and $j-1$ earlier readings of choice within the last $H$ seconds. Let $R_\infty(H)$ allow the entire interval. The following **strict bounds** are in mV. Each row applies to every risk in that row.

| History $H$ in seconds | Risks | Lower | Upper |
|---|---|---:|---:|
| 2 through 2.3 | $R_3$ | 5.9695947178 | 5.9695947179 |
| 2 through 2.06894933 | $R_\infty$, $R_4$ | 5.9695947178 | 5.9695947179 |
| 2.069 | $R_\infty$, $R_4$ | 5.9695946718 | 5.9695946719 |
| 2.3 | $R_\infty$, $R_4$ | 5.6117642180 | 5.6117642181 |

Through 2.06894933 s of history in this table, a fourth observation can improve the guarantee by less than $10^{-10}$ mV. At 2.069 s the gain exceeds $4.59\times10^{-8}$ mV. The same rule remains available through 2.3 s, where a new four-reading design improves the guarantee by more than 0.35783 mV, about 6%. Even changing both earlier times cannot close the gap with three readings. These are mathematical guarantees at exact clock times. The first difference is far below practical meter resolution. The brackets do not locate an exact point of first strict improvement.

The [verifier](../../projects/charging/scripts/rest_four.py) checks rational witnesses for both sides. Its three-reading lower bound requires the present. We make no claim here about three freely placed observations omitting the present.

## Why all earlier pairs are covered

Write the two earlier lags as $0\le x\le y\le2.3$. If $y\le2$, the C96 continuous-history lower bound applies. Its three-reading upper bound remains available for every $H\ge2$. For $y\ge2$ the key is to allow a different pair of hidden signals for different choices of the two lags. No single pair need hide at every possible observation time.

Use rates 0.084, 0.457 and 1.34 per second. The signed amplitudes below are normalized by the initial budget. In each row the same witness covers both specified ranges.

| Range of $x$ | Range of $y$ | First | Second | Third |
|---|---|---:|---:|---:|
| 0 to 1.2 | 2 to 2.1 | 0.372347684 | −0.288982796 | 0.324709520 |
| 0 to 1.2 | 2.1 to 2.2 | 0.376014618 | −0.290982404 | 0.319042978 |
| 0 to 1.2 | 2.2 to 2.3 | 0.380192300 | −0.293268938 | 0.312578762 |
| 1.2 to 2.3 | 1.2 to 2.3 | 0.339461626 | −0.250069320 | 0.246298856 |

For each row write $h(z)=\sum_i w_i G_z(k_i)$. The absolute masses sum to at most one. The verifier checks $0\le h(z)\le0.001$ over the union of the two intervals. It tests their endpoints and isolates both derivative roots with rational sign brackets. Each row gives $0.5+1000\sum_i w_i F(k_i)>6$ mV. Thus two opposite signals can produce three zero readings while their targets are more than 12 mV apart. The argument also covers deterministic adaptive sampling with a mandatory present reading. Follow the all-zero observation path and choose its corresponding witness.

## Four observations and a continuous lower bound

For history $H$ use
$$
 U(4)+c\Delta_X-d\Delta_Y+e\Delta_H,\qquad \Delta_z=U(4)-U(4-z).
$$
For $H=2.3$ the lags $X,Y$ are approximately 0.705200 and 1.836041 s and $(c,d,e)$ is about $(3.137612,1.196618,0.405730)$. The present coefficient $1+c-d+e$ is positive. The true worst error in mV is
$$
 0.5+c+e+1000\|F-cG_X+dG_Y-eG_H\|_\infty .
$$
The maximum includes the fourth stationary rate, even though the first three nearly determine the result. The derivative has five exponential terms and at most four zeros. The verifier isolates four. For $8<x\le96$ it bounds $e^{-x}$ by enclosing $e^{-x/12}$ as in C96, rounding outwards at 60 decimal places and taking twelfth powers.

To generate candidates, enforce alternating equal residual magnitudes and zero derivatives at three rates. For a signed unit-mass budget with signs $+,-,+$, require $h(X)=h(H)=0.001$, $h(Y)=0$ and $h'(X)=h'(Y)=0$. These eleven equations leave the last residual extremum to be checked. The solver output is only a starting point for the exact proof.

For each of the two specified lengths the verifier checks the weighted increments on the entire interval using its two stationary points and endpoints. Rescale and shift as in C96 to produce two signals indistinguishable even with continuous noisy history. Compare this lower bound with the four-reading upper bound. The shorter interval ending at a lag of 2.06894933 s uses the C96 witness with that endpoint. Monotonicity in available history gives the intermediate bounds.

[Reproduce the certificates](../../projects/charging/REPRODUCE.md) · [Related extrapolation and sampling results](../../research/prior-work.md) · [Tests on recorded voltages](README.md). This extension is a model result developed after the archive comparisons. A [subsequent check](rounded.md) reuses the original cells. We have not tested the four-reading rule on new cells.
