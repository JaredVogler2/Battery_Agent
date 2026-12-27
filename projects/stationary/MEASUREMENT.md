# Where would one more duration measurement help most?

**S07 · 27 December 2026 · Exploratory design analysis**  
[Shape constraints and energy accounting](AUXILIARY.md) · [Archived measurements](results/cold_cycles.csv) · [Calculation](scripts/measurement.cjs) · [Reproduction](../../tools/README.md#finite-particles-and-storage-measurements)

**Result.** Any common duration from six through seven hours minimizes the largest possible remaining uncertainty in the CY minus LFP input difference under the S06 assumptions. With a continuous external load of 1.71 mW per cell, worst-case width falls from **17.70 to 12.43 Wh per delivered kWh**. The remaining worst case is near 3.28 h. This identifies a measurement priority, without assigning the winner in advance.

## Question and data

Use the second constant-power pair at 10 °C for four high-power CY sodium-ion cells and four HAIDI LFP cells in [Rehm et al.](https://doi.org/10.14459/2024mp1762675). [Attribution and changes](REPRODUCE.md) cover the CC BY 4.0 data. The [S06 finding](AUXILIARY.md) at six hours motivated this follow-up. We inspected all historical values before selecting the hypotheses, loads and illustrative error allowance.

Suppose one additional measurement at a common duration $z$ in 2–8 hours provides input $I$ and output $O$ in Wh for every cell. Assume exact timing and fixed prior observations. Consider exact new readings or absolute errors up to $e=0.0004$ Wh on **each** new energy value. The error allowance is hypothetical. It is separate from errors in historical data, calibration, duration control or sample selection.

Admissible curves interpolate the historical points and have nondecreasing $I$, nondecreasing concave $O$, nonincreasing convex loss $D=I-O$ and nonincreasing $O/t$. If no such curves fit new data, reject the assumptions. For one discharge per day and common external power $p$ mW per cell, group input cost is

$$
1000\left(1+\frac{\bar D+0.024p}{\bar O}\right)
$$

in Wh per delivered kWh. Bars denote arithmetic means across cells. The quantity of interest is CY cost minus LFP cost. Its uncertainty at target $t$ is the width of the feasible range. For each $z$, maximize that width over all consistent future readings and all $t$ in 2–8 h. We seek $z$ minimizing this worst case. No probability model for future outcomes is used.

| $p$ (mW/cell) | Worst width now | After a 6–7 h observation | Reduction | Lower bound if $z\le5$ h |
|---:|---:|---:|---:|---:|
| 0 | 17.24740 | 12.13264 | 29.66% | 15.18001 |
| 1.71 | 17.69897 | 12.42926 | 29.77% | 15.55087 |
| 4.42 | 18.41460 | 12.89935 | 29.95% | 16.13860 |

The widths are in Wh per delivered kWh. [Full results](results/measurement_design.csv) give worst-case durations of about 6.135 h before and 3.284 h after. A particular future reading can shrink the range further. The guarantee concerns the worst possible reading and excludes statistical sampling error.

## A lower bound for every choice

**If $z\ge5$.** The penultimate observed duration for every cell lies strictly between 4 and 5 h. At any target in 2–4 h the two extreme [S06 constructions](AUXILIARY.md) only change one interval ending before 5 h. They can coincide at the new measurement. Thus the entire maximum width over 2–4 h survives in the worst case. Call it $F(p)$.

**If $z\le5$.** For each cell take the S06 low-cost completion at seven hours. Retain its value at five hours, then draw a second completion directly from there to the last observation. The two agree at all earlier times. We check both against the shape conditions. Swap the two completions between cell groups to construct opposite outcomes. At seven hours their cost difference spans the last column above, exceeding $F(p)$. The [eight pairs of witnesses](results/measurement_witnesses.csv) contain the constructed five- and seven-hour energies. They are simulated completions.

## Why an observation in 6–7 h suffices

In each last interval $[a,b]$, the excess of output above its chord and the deficit of loss below its chord are nonnegative concave functions vanishing at both ends. For either function, if two completions agree at $z$ then their smaller value at $t$ is at least $\lambda$ times their larger value, with

$$
\lambda=\min(\rho,1/\rho),\qquad
\rho=\frac{(t-a)(b-z)}{(z-a)(b-t)}.
$$

For $t\le z$, compare the larger at $t$ to its value at $z$ using the chord to $b$. Then compare the other value at $z$ back to $t$ using the chord to $a$. Their factors multiply to $\rho$. Exchanging endpoints gives the other case. If readings have error, two completions consistent with one reading can differ at $z$ by at most $2e$ in output and $4e$ in loss. The second chord multiplies this discrepancy by at most one.

For each interval $[x,y]$ in 5–8 h of width 0.01 h, use the smaller of $\lambda(x,7)$ and $\lambda(y,6)$ per cell. This lower bound $\lambda_*$ covers every $z$ in 6–7 h since $(t-a)/(b-t)$ is increasing. Use the chord's $D^+,O^-$ at $x$ and the S06 opposite extreme $D^-,O^+$ at $y$. Monotonicity bounds the full spans by $d_0=D^+-D^-$ and $s_0=O^+-O^-$. Bound the remaining differences per cell by

$$
r=\min(d_0,(1-\lambda_*)d_0+4e),\qquad
s=\min(s_0,(1-\lambda_*)s_0+2e).
$$

With $d=\overline{D^+}+0.024p$ and $o=\overline{O^-}$, a group width is at most

$$
1000\left(\frac d o-\frac{d-\bar r}{o+\bar s}\right).
$$

This uses the largest possible numerator and smallest denominator for the high cost. The bound increases with $d$ and decreases with $o$ for $d\ge\bar r$. Add both group bounds. [All 900 interval calculations](results/measurement_bounds.csv) are recorded. At loads 0 and 4.42, the 5–8 h bounds with reading error are at most 11.87854 and 12.53520. The 4–5 h prior widths are below 6.236 and 6.681. All lie below the respective early witnesses at 3.2842363938 h.

**Between the reported loads.** At fixed target the prior width is affine in $p$ and its supremum over targets is convex. The late upper bound on each interval, the early witness and the seven-hour construction are affine too. Checking both endpoint loads therefore separates these bounds for all $0\le p\le4.42$. The full early worst case $F(p)$ is unavoidable and no later target can exceed it after the proposed measurement. This proves optimality on that load interval under the stated constraints. Durations outside 6–7 h might tie.

**Numerics and decision.** To bound a prior maximum, start at the S06 breakpoints and recursively split intervals. Each group's greatest admissible cost on the left minus least on the right bounds its width throughout because cost is nonincreasing in time. Stop when this upper bound summed across groups is within $10^{-7}$ Wh/kWh of the best feasible value or below it. Computations use floating point. The separation between the late and early bounds exceeds 0.25 Wh/kWh at both endpoint loads.

Retain six hours as the first candidate. Check whether matched timing, calibration, common starting inventory and repeatability are achievable. A new cell lot or uncertain historical readings would require re-estimation. The residual near 3.28 h suggests a second candidate, whose joint optimality is unresolved. No new cell was measured.
