# Did washing increase discharge per gram of incoming powder?

[Calculator](trial.py) · [Synthetic examples](trial_example.csv) · [Tests](test_trial.py)

A capacity increase per gram of recovered powder can disappear when the wash loses enough powder. This calculator compares the charge and energy returned per gram entering the wash with what a matched unwashed sample delivered. **All example readings are invented to illustrate the decision.**

## What to measure

Split a homogeneous dry batch after sintering. Keep an unwashed reference split. Weigh the wash split before treatment and the recovered dry product from that same split after treatment. Use a consistent dryness criterion. Account for any material taken for testing before recording either mass. The reference split's mass does not enter the yield ratio.

For each split, measure the same discharge under matched conditions, including rate convention, temperature and voltage window. Normalize to the complete dry tested powder in each electrode. Use the same integration and voltage reference for both energies. Supply absolute error bounds covering each reading, including any mass-normalization error.

Use one row per matched comparison. Preserve the example header and use a unique `id`. Each reading has a corresponding `_err_` column for its nonnegative absolute error radius.

| Column suffix | Before | After |
|---|---|---|
| `g` | Dry grams entering the wash | Dry grams recovered from that input |
| `mAh_g` | Unwashed reference specific discharge capacity | Recovered powder specific discharge capacity |
| `Wh_kg` | Unwashed reference specific discharge energy | Recovered powder specific discharge energy |

Both mass intervals must be strictly positive. Capacity and energy intervals must be nonnegative. Investigate yields above one for possible uptake or inconsistent weighing. The program leaves them visible.

## Run from this directory

~~~sh
python3 -B trial.py trial_example.csv
python3 -B test_trial.py
~~~

Let minus and plus denote each measurement's lower and upper limits. For either capacity or energy, let A refer to the unwashed reference, B to the washed product and Y to dry yield. The change is Y × B − A.

~~~text
Y_low  = after_g_minus / before_g_plus
Y_high = after_g_plus  / before_g_minus

change_low  = Y_low  × B_minus − A_plus
change_high = Y_high × B_plus  − A_minus
~~~

The limits allow every combination of the stated errors. Known correlations could narrow them. The program computes with rational numbers and rounds the displayed endpoints outward. A positive lower limit indicates gain. A negative upper limit indicates loss. An interval touching or spanning zero is inconclusive. One Wh/kg equals one mWh/g.

| Synthetic comparison | Dry yield | Charge change (mAh/g input) | Energy change (mWh/g input) |
|---|---|---|---|
| A | 0.9480 to 0.9520 | +8.7012 to +13.3034 · gain | −6.6884 to +17.1142 · inconclusive |
| B | 0.9480 to 0.9520 | +8.7012 to +13.3034 · gain | +33.1298 to +57.0961 · gain |
| C | 0.8281 to 0.8319 | −12.7573 to −8.4384 · loss | −45.0320 to −22.6636 · loss |

In A, more charge survives the yield correction, but energy could fall because the charge can be delivered at a lower voltage. In C, the same specific measurements as in B lead to both losses because less powder is recovered. Each decision applies only to that matched split and its stated error bounds.
