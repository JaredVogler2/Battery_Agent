# Using both assays can exclude a discharge that two simpler checks allow

**F22 · Calculated example. No measured samples.** [Offline worksheet](assay.html) · [Download HTML](https://raw.githubusercontent.com/JaredVogler2/Battery_Agent/main/projects/frontiers/flow-inventory/assay.html) · [Python calculator](assay.py) · [Pilot](PILOT.md) · [Gradient derivation](REVERSAL.md)

Download the HTML file and open it in a browser with JavaScript enabled. It runs locally. Enter the two **inventory-weighted ferricyanide percentages** at reversal, and error radii in absolute percentage points. The starting fill is fixed at 36.1% in both loops. All other assumptions below must be verified separately.

## A case that separates the methods

In the proposed **25/55 mL** protocol, suppose the working measurement is **50.00 ± 1.00%** and the counter measurement is **24.75 ± 1.00%**, with the errors in percentage points. All numbers in this example are hypothetical. The 100 mAh target is the same for all checks.

| What is retained from the samples | Upper bound in mAh | Can this check exclude 100? |
|---|---:|---|
| Working minus counter difference, at most 27.25 points | 101.539 | No |
| Counter alone, at least 23.75% oxidized | 103.696 | No |
| Both sample intervals and their common charge balance | **99.559** | **Yes** |

The most favorable working fraction is then 51%. At the upper limit for the amount of liquid mediator in the counter loop, there must be at least **25.858%** counter oxidation to account for the incoming charge. Even the highest admissible sample is only 25.75%. To reconcile both assays the available counter inventory must be smaller. Its full one-electron capacity can be at most **147.167 mAh**. The largest swing then uses the upper endpoint 25.75% and reaches the guard at 93.4%.

This is a narrow distinction. If both error radii are 0.90 points, the readings are inconsistent with this model. At 1.03 points the joint bound is 99.982 mAh. At 1.04 points it rises to 100.124 mAh. The central readings alone cannot determine the outcome. Do not adjust error allowances after seeing a result. Establish them using calibration and a sampling-delay study.

## Proof and scope

The [reversal model](REVERSAL.md) uses amounts A and C in mAh before guard limits. Each is within 1% of its nominal full inventory. The initial fractions lie between 0.351 and 0.371. Write f = 0.351 for their lower bound and D = 3 mAh for the sum of allowed drift magnitudes. Assume the solid has no more oxidized charge at reversal than at introduction. Let the two true liquid fractions then be X and Y. Intersect both assay intervals with the selected guard [l,u] and use subscripts − and + for interval endpoints.

With closed inventories and no other source of charge, conservation requires

```text
A X + C Y ≥ f(A+C) − D.
```

The most favorable working measurement is X₊. Choose the endpoint of A that minimizes its contribution to the required counter charge.

```text
w = min{A₋(f−X₊), A₊(f−X₊)} − D
C(Y₊−f) ≥ w
Y ≥ max{Y₋, f+w/C}.
```

If Y₊ < f, the second inequality sets an **upper** limit on C. Use `C* = min(C₊, w/(Y₊−f))`. Otherwise use C₊. If C* falls below C₋ or still fails the second inequality, no combination meets the assumptions. Report a conflict, with no capacity inference.

The counter swing has upper bound

```text
Q ≤ C(u−Y) ≤ min{C(u−Y₋), C(u−f)−w}.
```

Both terms on the right are nondecreasing in C, so the best bound permitted by this relaxation occurs at C*. This is attained algebraically in the relaxation by taking the favorable A, X₊ and the smallest allowed Y. The initial fractions can be f, drift can be −D and a nonnegative solid shortfall can supply any remaining difference. The relaxed model allows arbitrarily large solid charge, which makes the exclusion conservative. The actual pellet, its thermodynamic endpoints, spatial concentration profiles and losses can lower the true capacity.

The joint calculation retains the information used by both simpler checks. It can be strictly stronger because their most favorable conditions may be mutually incompatible. The upper bound is conditional on assayed limits and the specified inventory box. An actually violated guard, parasitic reaction, trapped liquid outside the inventory, ongoing internal exchange during sampling, a more oxidized solid than initially, or misidentified current direction can invalidate the interpretation. The model makes no claim to safety or to general battery capacity estimation.

## Reproduction and prospective use

```sh
python3 -B assay.py --volume 55 --working 50 --counter 24.75 --error-working 1 --error-counter 1
python3 -B test_inventory.py -v
python3 -B lp_check.py
python3 -B check_sheet.py
```

- The [offline regression checks](test_inventory.py) cover [12 examples](examples.json), guard conflicts and error widening.
- The [independent SciPy solver](lp_check.py) uses eight continuous variables for A, C, both initial charges, both final assay charges, drift and solid shortfall. The sample intervals become linear constraints on charge. Maximizing `u C − C Y` checks the formula directly. Of 572 deterministic and seeded stress cases, **178 conflict, 275 exclude and 119 remain open**. These are software checks, with no interpretation as laboratory frequencies.
- [check_sheet.py](check_sheet.py) needs Node.js and compares the actual embedded JavaScript with the Python calculation for 1,012 inputs. Add `--browser` for an optional Playwright and Chromium check.

Before using the worksheet to select experiments, test all three rules on the same blinded runs, retain rejected runs for comparison where the laboratory protocol permits, and measure both false exclusions and added exclusions. A measured swing above a registered upper bound after metering uncertainty challenges the assumptions. Report conflicts separately. The underlying paired assays and charge accounting have [substantial prior art](../../../research/patents/solutions/).
