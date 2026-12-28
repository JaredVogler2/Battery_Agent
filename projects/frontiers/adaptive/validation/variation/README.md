# What if every battery specimen recovers differently?

F20 · [Parent study](../) · [Exact proof](theory.md) · [Physical checks](evidence.md) · [Planner](planner.py) · [Independent verification](crosscheck.py)

**Improving a clock cannot make unmatched cells interchangeable.** Suppose each fresh specimen's unspent accessible charge can differ from a common reference curve by up to one percentage point at any age. In the [81-minute example](../endpoint.md), four tests with an independent ±60 s end timestamp now leave a **4.83-point** worst-case interval for the reference. Charge alone leaves **6.10**. Identical specimens would give 2.84 and 4.12.

These are deterministic design calculations. The reference need not be a population mean. Errors can all point in the same direction. No actual specimen spread, safe restart time, experimental storage gain or novelty has been established.

## Three findings

1. **An exact adjustment for specimen differences.** For a current reference interval [a,b] wider than 2u, plan on the smaller interval [a+u,b−u] as if specimens were identical. Add 2u to that optimum width. If b−a ≤ 2u, no number of new specimens helps in the worst case. This holds for any finite adaptive budget with the stated fast meter. Adding u to the charge-meter error instead can falsely exclude a possible reference. [Counterexample](theory.md#why-charge-error-is-different)
2. **Finite clock accuracy now has a decision test.** A rational calculation decides whether a requested width is achievable, including intermediate end-clock errors left between earlier bounds. In a deliberately difficult two-trial case, the prior interval of possible optima was 35.520–36.359 points. The exact optimum rounds to **35.95854**. A separate calculation projects continuous stop times and charges to check the only winning first start. [Certificate](theory.md#two-trial-certificate)
3. **The physical inference can change.** Six lithium–sulfur readings from [Zhang et al.](https://doi.org/10.1016/j.electacta.2016.10.032) rule out one shared recovery curve with nonincreasing speed at the plotted centers. They allow such a reference curve if individual accessible-charge histories can depart from it by **48.03 mAh** either way. Allowing different image-reading errors on the two figures lowers that threshold to **31.87 mAh**. These are minimum allowances under a model. Actual variability is unknown. [Witnesses and limits](evidence.md)

## When the end clock matters

![Limiting width against end clock error for two priors](clock.svg)

All values below are worst-case interval widths after up to **six** new trials. Here each column reaches its own limiting width. A smaller value is better. The clock measures end age from a known common recovery origin. A reconstructed timestamp from the original charge report does not supply the assumed extra observation.

| Scenario | Charge only | ±60 s end | ±30 s end | Exact end |
|---|---:|---:|---:|---:|
| 0–100 points, u = 1 point | 6.100 | 4.825 | 4.825 | 4.825 |
| Lan marker prior, u = 1 point | 4.875 | 4.667 | 4.034 | 4.034 |
| Zhang marker prior, u = 32 mAh | 99.83 mAh | 99.83 mAh | 96.63 mAh | 96.63 mAh |

For the Zhang example, improving the timestamp from ±60 to ±30 seconds recovers 3.20 mAh of resolution under the assumed meter. Reducing the mismatch budget by 2 mAh would be worth 4 mAh if that tighter tolerance could be established for all the readings. Measure reproducibility of the initial state and recovery with a common clock and independently calibrated current. The reading-error budgets and prospective meters in [these comparisons](evidence.md) are illustrative.

[Clock thresholds](thresholds.csv) · [All budgets and first starts](schedules.csv) · [Arbitrary-rate inversion on six Lan markers](lan.csv) · [Zhang shape thresholds](concavity.csv)

## Run offline

Use Python 3.10 or later in this directory. The code uses the standard library and sibling F20 files.

~~~sh
python3 -B tables.py
python3 -B test_variation.py
~~~

For a specified goal, call `Game.decide(a,b,n,width)`. A passing result includes a nominal start in hours if another trial is needed. With the actual report call `observe` on the full parent band, including previous anchors. Recompute its limits at the target and plan again with one fewer trial. [Example](theory.md#using-the-planner). The optimization charges for specimens only. Starts are specimen ages, so a later decision can use a younger fresh specimen. The code does not operate equipment.
