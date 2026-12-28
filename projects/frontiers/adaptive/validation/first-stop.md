# Which capacity readings can come from one recovery history?

F20 · [Results](README.md) · [Exact arithmetic](inverse.py) · [Design for fast readouts](design.md)

Use hours for time, percentage points of a common reference for charge, and points per hour for rates. A curve $F$ is nondecreasing, takes values in $[0,Q]$ and satisfies $F(t)-F(s)\le L(t-s)$ for $t\ge s$. There is no prescribed initial value. Each reading is on a fresh specimen with this same unspent inventory.

At start $h_i$ begin consumption $d_i(t)=r_i(t-h_i)$ at positive rate $r_i$. Stop at the **first** equality with $F$. Equality at the start means zero delivered charge even if $F$ rises steeply thereafter. Continuity and the finite cap guarantee a stop. The recorded interval for the delivered charge is $[l_i,u_i]$, with $u_i$ optionally absent. Exact time, rate and cap are used in this part. The fast case in [design.md](design.md) admits uncertainty in these settings.

## A lower reading is an entire successful prefix

Put $T_i=h_i+l_i/r_i$. The lower reading requires

$$
F(t)>d_i(t)\quad (h_i\le t<T_i),\qquad F(T_i)\ge l_i .
$$

A single ceiling $F(s)\le y$, where $0\le y\le Q$, implies $F(t)\le A(s,y,t)=y+L(t-s)_+$, using $x_+=\max(0,x)$. The cone $A$ allows this prefix exactly when

$$
y\ge k_i(s)=l_i-\min(L,r_i)(T_i-s)_+,
$$

with **strict** inequality if $s<T_i$ and $r_i\le L$. For $s\ge T_i$ use the endpoint. For $s<T_i$ and $r_i>L$, the greatest demand relative to the cone occurs at $T_i$. For $h_i\le s<T_i$ and $r_i\le L$ it occurs at $s$, where a tie stops the experiment. For $s<h_i$ and $r_i\le L$ the test is automatic because $k_i(s)<0$. A zero-length prefix causes no problem. Also require every $l_i\le Q$.

This strictness matters even with noiseless data. $F(t)=\min(t,1)$ passes through $(1,1)$ at the end of a putative unit-speed test starting at zero. The actual reading is zero. That test can deliver one unit at slope limit one only if $F(0)>0$.

## Upper witnesses do not compete

For each finite upper reading $j$, form

$$
S_j=\{s\in[T_j,h_j+\min(u_j,Q)/r_j]\mid
  (s,d_j(s))\ \text{allows every prefix}\}.
$$

The set may have multiple pieces. Split at every $T_i$, check singletons, and intersect the resulting open segments with linear inequalities, preserving the endpoint flags. This is a finite rational calculation for rational input.

**Feasibility criterion.** After the cap check, every $S_j$ must be nonempty. This is sufficient. Necessity follows by choosing the actual first stops. For sufficiency choose any $s_j\in S_j$ independently and take

$$
F(t)=\min\left(Q,\min_j A(s_j,d_j(s_j),t)\right).
$$

The minimum retains the required monotonicity and slope bound. Every term respects every successful prefix, including strict inequalities since there are finitely many terms. The curve is at or under demand at each selected instant, so by continuity that trial stops no later. Its own prefix rules out any stop before $T_j$. The selected instant need not coincide with the first stop. With no finite uppers, use $F=Q$.

## Sharp bounds at a target time

For any $T\ge0$ define

$$
a=\max(0,\max_i k_i(T)),\quad
b=\min\left(Q,\min_j\sup_{s\in S_j}A(s,d_j(s),T)\right).
$$

The lower endpoint is included exactly when $(T,a)$ allows all prefixes. The upper endpoint needs an attaining witness for every limiting supremum. For each piece the function inside the supremum is convex, so compare its two ends. Also test a midpoint for a constant open piece. These formulas include unobserved times before the first and after the last reading.

To realize an allowed $y$ between the endpoints, add $(T,y)$ as a ceiling. In each $S_j$ choose a point with $A(s,d_j(s),T)\ge y$. This is a union of two linear tests. The constructed minimum equals $y$ at $T$. Conversely every actual curve satisfies the bounds by the prefix and stop conditions. This proves sharpness including the endpoint flags. [Witness anchors](anchors.csv) retain exact fractions, with index zero denoting the target. Evaluate the minimum above including the target anchor. The replay checks the first crossing independently against the flat and rising parts of every term.

## An exact speed threshold for the six plotted readings

For disjoint strictly increasing charge bands at ordered starts and a common rate $r$, put $\Delta_{ij}=l_j-u_i$ for $j>i$. The least compatible speed is

$$
L_{\min}=\max_{j>i}\frac{\Delta_{ij}}{h_j-h_i+\Delta_{ij}/r}.
$$

The actual endpoint secant is increasing in the difference of delivered charges. Each pair therefore requires at least the displayed slope. The maximum is strictly below $r$. At that speed, the [fast case](design.md) reduces to floors at $T_j$ and ceilings at $h_i+u_i/r$. For $i<j$ their pairwise tests are exactly the displayed inequalities. Within-trial and reverse-time pairs are automatic. This proves existence at the bound. In all ten settings the **one- and two-hour pair** sets the limit. See [minimum.csv](minimum.csv).

Without an independently justified speed ceiling, the inferred 81-minute interval can span the entire gap between the first lower and second upper reading. In these settings 81 minutes is after every first endpoint and before every second start. A constant curve through the first test followed by a rise before hour two can realize either extreme, with the rise placed on the relevant side of 81 minutes. Subsequent tests can be joined between the non-overlapping endpoints and following starts. At zero marker tolerance this gives **11.46 to 41.67 points**. Constraining a slope from below using the data does not establish an upper bound.
