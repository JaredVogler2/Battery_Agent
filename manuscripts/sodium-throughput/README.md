# How much discharge energy survives the sodium additive's mass penalty?

**M07 and M08 · 28 December 2026 · Exploratory reanalysis of three hard-carbon full-cell comparisons**

[Analysis](../../projects/materials/scripts/sodium_energy.py) · [Tests](../../projects/materials/tests/test_sodium_energy.py) · [Earlier charge balance](../sodium-comparison/)

A sodium donor can raise capacity and add weight. Two comparisons published by Wu and colleagues use the same dose of 10 parts per 100 parts of base cathode. We infer different shares of the combined electrode mass, near 6.54% and 6.46%. A third comparison uses 15 parts and implies about 8.2%.

Counting this weight, the estimated cumulative discharge energy gain over cycles 4–100 ranges from **10.22–12.87% for NVP** to **26.48–28.73% for NFM** under a specified constraint on unreported voltages. NVP is especially sensitive. A 5.08% departure beyond neighboring energy-to-capacity ratios, applied adversely to both arms, suffices to erase the guaranteed gain. The measurements alone leave 93 cycles of energy per arm unresolved.

## Evidence and baseline

Di Wu, Yan Wu and colleagues, [*Discovering high-efficiency cathode presodiation additives for Na-ion batteries via high-throughput screening*](https://doi.org/10.1126/sciadv.aed4045), *Science Advances* 12, eaed4045 (2026). We inspected the [full article](https://pmc.ncbi.nlm.nih.gov/articles/PMC13178537/), [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC13178537.1/sciadv.aed4045_sm.pdf) and [Data S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13178537.1/sciadv.aed4045_data_s1.zip). Credit for the cells, measurements and two energy normalizations belongs to the authors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We extracted numerical columns, compared the mass conventions and calculated interval bounds.

Figure 4E–H (p. 7) compares hard carbon against O3 nickel iron manganese oxide (NFM), sodium vanadium phosphate (NVP) and P2 nickel manganese titanium oxide (NMT), each with and without sodium ferrate ($\mathrm{Na_4FeO_4}$, NFO). The untreated cells are the baselines. The authors distinguish energy computed using both electrodes with the additive from energy omitting its mass. Supplementary Text 4 (p. 55, experimental calculation) assigns 85, 10 and 5 parts to cathode active material, carbon and binder, then adds $x$ parts of NFO. The theoretical calculations for Figure 5 have a different recipe.

Data S1, sheet `Fig4`, gives five discharge energy checkpoints in rows 4–8. The initial 0.1 C comparison precedes the cycle 4, 20, 50 and 100 comparisons. We align the first with series index 1 for a capacity check only. The [checkpoint audit](../../projects/materials/results/comparison_energy_anchors.csv) preserves discrepancies between the bar and cycling capacities.

| Host | Energy columns, control / excluding / including NFO | Cycle and capacity columns, control / treated | Max absolute capacity discrepancy, mAh/g |
|---|---|---|---:|
| NFM | W / Z / AA | AB–AC / AE–AF | 0.0043 |
| NVP | AJ / AM / AN | AO–AP / AQ–AR | 0.0400 |
| NMT | AU / AX / AY | AZ–BA / BB–BC | 0.0200 |

For NVP the prose on p. 8 gives an initial change from 140.7 to 165.5 Wh/kg. Workbook row 4 gives 149.52 for control and 159.89 counting NFO, or 171.07 omitting it. We use the workbook consistently and leave the difference unresolved. Neither the common labels nor the capacity agreement establishes identical individual cells. The separate Figure 4D curves used in M05 are excluded.

## M07 · Can one fixed additive mass explain all five energy pairs?

Let $M$ be the mass of both electrodes excluding additive and $A$ the mass added. If a pair uses the same absolute discharge energy, the value $X$ omitting additive mass and $Y$ counting it must obey $X/Y=1+r$ with $r=A/M$. Treat each entry as uncertain by a common allowance $b$ in Wh/kg. For positive lower energies the feasible set is the intersection of the five intervals

$$
\left[\frac{X_i-b}{Y_i+b}-1,\ \frac{X_i+b}{Y_i-b}-1\right] \cap [0,\infty).
$$

Each lower endpoint must be at most every upper endpoint. Cross multiplication cancels the quadratic terms, so the smallest allowance here is

$$
b_*=\max_{i,j}\frac{X_iY_j-X_jY_i}{X_i+Y_i+X_j+Y_j}.
$$

All three hosts need a positive allowance. Each admits one common ratio within half a cent of Wh/kg per entry. This tests compatibility with rounding to hundredths. The allowance is a sensitivity assumption and gives no instrument accuracy.

| Host | $x$ | Minimum $b$, Wh/kg | $100 A/(M+A)$ at $b=0.005$, % | Conditional anode / base cathode mass |
|---|---:|---:|---:|---:|
| NFM | 15 | 0.002536 | 8.2022–8.2075 | 0.67761–0.67878 |
| NVP | 10 | 0.003538 | 6.5344–6.5385 | 0.42940–0.43036 |
| NMT | 10 | 0.002922 | 6.4560–6.4627 | 0.44734–0.44894 |

[Mass intervals](../../projects/materials/results/comparison_energy_mass.csv). If the counted base cathode mass is precisely the 100 recipe parts, the implied anode-to-base-cathode ratio is $(x/100)/r-1$. Uncounted components or a different cathode basis change this translation. NVP and NMT have disjoint mass-share intervals despite their common nominal dose. These are inferred normalization factors. Their agreement over cycles cannot establish physical retention of reaction products, measured anode weights or a negative-to-positive capacity ratio.

## M08 · What can sparse energy observations tell us about total delivered energy?

Use the common 0.33 C cycling comparison from cycle 4 through 100 inclusive. This avoids startup and the additional 100 NFM cycles. In each arm, $D_i$ is the reported cycling discharge capacity in mAh/g and $E_i$ is discharge energy in Wh/kg of the specified electrode pair. With fixed reference masses and aligned traces,

$$
k_i = E_i/D_i = \bar V_i\,m_{\rm capacity\ basis}/m_{\rm energy\ basis}.
$$

The numeric equality uses 1 mAh/g = 1 Ah/kg. The factor tracks mean discharge voltage within an arm, but comparing its level across mass conventions as a terminal voltage would be incorrect. Only four $E_i$ are available per arm in this window.

For each unreported cycle $n$ between successive energy observations $a,b$, impose an independent bound

$$
(1-\epsilon)\min(k_a,k_b)\le k_n\le (1+\epsilon)\max(k_a,k_b),\qquad 0\le\epsilon<1.
$$

At zero excursion this permits any path between the neighboring factors. A limited internal check is possible. Hiding cycle 20 or 50 one at a time leaves its observed factor inside the neighboring bracket in all 12 checks for control and NFO-inclusive arms. The four observed factors decrease within each arm. This does not verify the missing cycles.

Write $B$ for the sum of the four observed energies. Let $L,U$ be the sums of the 93 missing capacities multiplied by their respective lower and upper neighboring factors at zero excursion. The cumulative energy range is $[B+(1-\epsilon)L,B+(1+\epsilon)U]$. The smallest treated-minus-control difference equals

$$
p-\epsilon s,\quad
p=B_t+L_t-B_c-U_c,\quad s=L_t+U_c .
$$

The extremes are attainable in this model by choosing every missing treated factor at its lower bound and every missing control factor at its upper bound. Thus $p/s$ is the smallest common excursion permitting a tie here. Percentage gains use opposite endpoints of the two cumulative ranges. The bounds are sharp for the stated independent choices. A physical model coupling successive cycles could narrow them.

| Host | Cumulative gain counting NFO | Gain omitting NFO | Excursion permitting tie, counting NFO | Tie with input allowances | Worst margin at 10% excursion with allowances, Wh/kg |
|---|---:|---:|---:|---:|---:|
| NFM | 26.48–28.73% | 37.79–40.23% | 12.203% | 12.106% | +578.63 |
| NVP | 10.22–12.87% | 17.93–20.76% | 5.077% | 4.923% | −1073.84 |
| NMT | 22.70–25.15% | 31.18–33.79% | 10.648% | 10.471% | +90.50 |

[All cumulative ranges and tie calculations](../../projects/materials/results/comparison_energy_totals.csv). The first two gain columns use zero excursion and nominal inputs. Omitting the NFO weight raises even the lower gain above the upper gain obtained when counting it in every comparison. At 10% excursion the NVP interval permits a reversal as well as a gain.

The last two columns stress each capacity by ±0.05 mAh/g and each checkpoint energy by ±0.005 Wh/kg independently. The capacity allowance covers the observed bar-to-series discrepancies. To minimize a total, lower every energy, increase every checkpoint capacity in the denominators of $k$, and lower the other capacities. Reverse all choices to maximize it. The same choice optimizes all adjacent intervals sharing an endpoint. This sensitivity treats the two mass conventions separately, without imposing M07's simultaneous ratio constraint or estimating error probabilities.

## Decision and limits

The mass penalty matters throughout these records. Before treating the cumulative gains as empirical totals, obtain same-cell discharge Wh and weighed electrode masses, prioritizing NVP. Check the cycle labels and initial-energy discrepancy, then test the actual factors against their brackets and sum the measured energies directly. Different initial balancing, voltage windows and cell selection remain possible explanations for differences between arms. These calculations cannot isolate sodium compensation, estimate round-trip efficiency or predict lifetime energy per finished cell. There are no independent replicate statistics here.

## Reproduction

Python 3.10+ with the standard library. From the repository root, run the offline tests and optionally retrieve the primary data for byte-for-byte result verification.

```sh
python3 -B -m unittest discover -s projects/materials/tests -p 'test_sodium_energy.py'
curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC13178537.1/sciadv.aed4045_data_s1.zip -o /tmp/wu-data-s1.zip
python3 -B projects/materials/scripts/sodium_energy.py --source /tmp/wu-data-s1.zip
```

The [shared reader](../../projects/materials/scripts/sodium_comparison.py) checks SHA-256 for both the ZIP (`9e27a643ed50ed4d7b19076c53eef91251c21e61fe2149a8e927ab417f348af4`) and `aed4045_data_s1.xlsx` (`ae91ee1829ce442b90b6ed4c02cb1fb922864249b2412f443a0be8cd26d2ffaf`). Add `--write` to regenerate the derived CSVs. Decimal precision and output digits support verification only.
