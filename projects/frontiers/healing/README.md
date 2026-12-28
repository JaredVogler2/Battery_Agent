# Can the extra binder account for the capacity advantage?

[Read the F07 follow-up](next/) · [All five follow-ups](../round-two.md)

F02 · Self-healing and degradation reversal · 28 December 2026

**Result.** In a published comparison of two silicon electrodes, the formulation with 25% self-healing binder retains a capacity advantage over the 10% formulation even after counting the extra binder mass. At cycle 100 we estimate about **961 versus 462 mAh per gram of dry coating** under the silicon normalization described below. A test on binder and carbon controls could distinguish extra charge stored outside silicon from greater silicon utilization. Neither explanation by itself establishes repair.

## Evidence from the published cells

[Yuca et al.](https://doi.org/10.1021/acsomega.5c04052) show healing of an externally cut gel and recovery of a current path outside the cell (Figs. 2, 4), cycling of silicon composite half-cells (Fig. 6) and fibers in cracked regions (Fig. 8). Table 2 and the supplement give the following mass percentages.

| Coating | Silicon | Self-healing binder | Carbon nanotubes | PVP |
|---|---:|---:|---:|---:|
| Si-SHC10 | 70 | 10 | 12 | 8 |
| Si-SHC25 | 55 | 25 | 12 | 8 |

The supplement uses silicon mass to set current, reports an average silicon loading of 0.8 mg/cm² and describes a lithium-metal counter electrode. We interpret Fig. 6d's mAh/g as per gram of silicon. The plotted denominator is implicit. If it already counts all solids, use the apparent columns directly and redo the component balance. Table 1 lists the 100-cycle entry at 0.2C, the text says C/10. We compare the curves in the same panel without asserting an exact rate, per-cell loading or energy density.

[Pixel samples](pixels.csv) · [All ten comparisons and limits](bounds.csv) · [Calculation](healing.py) · [Independent linear programs](test_healing.py)

| Nominal cycle | SHC10 dry | SHC25 dry | Ratio | Ratio with adverse pixel choices |
|---|---:|---:|---:|---:|
| 10 | 1,377 | 1,859 | 1.35 | 1.20 |
| 50 | 794 | 1,375 | 1.73 | 1.47 |
| 100 | 462 | 961 | 2.08 | 1.67 |

Capacities use mAh/g of dry coating, excluding foil and electrolyte. For each tenth cycle we take a seven-column neighborhood centered on the labeled tick on row 493 in the 696 by 518 image. Index from zero at the upper left. Map row 489 to zero and 273 to 5000 mAh/g. Select blue and magenta pixels by the thresholds in the script, excluding the legend. Use the median row as center. Stress the comparison with the highest blue and lowest magenta samples plus a further two pixels of vertical uncertainty in each adverse direction. The cycle-100 SHC25 center is about 1748 mAh/g of silicon. The reported 1706 falls in our window. Nearby cycles can enter the window. These are deterministic reading sensitivities, without estimates of cell-to-cell variation.

## A bound that can be challenged

Let $Y_j$ be the plotted charge per silicon mass, $s_j$ and $b_j$ the silicon and SHC fractions. Component-specific contributions in mAh per gram of each component satisfy

$$
s_jY_j=s_jq_j+b_jB_j+0.12 C_j+0.08 P_j.
$$

Assume additive nonnegative contributions with all three non-silicon terms individually capped at $K$ per gram of that component. Allow them to differ by formulation. The sharp lower bound on $q_{25}-q_{10}$ is

$$
\max(0,Y_{25}-0.45 K/0.55)-Y_{10}.
$$

Set the SHC10 nuisance contributions to zero and make those in SHC25 as large as its total permits. For positive observed contrast the cap at which equal silicon contributions first become possible is $K_*=(Y_{25}-Y_{10})0.55/0.45$. The smaller the cap, the more the data require silicon to contribute.

* Under the adverse pixel choices the minimum $K_*$ across the ten windows is approximately **1047 mAh/g** at cycle 100. The largest is near 1499 at cycle 20. At $K=1000$ all ten comparisons require a positive silicon advantage, at least 38 mAh/g of silicon. At $K=1500$ the adverse readings allow equality at every window, narrowly at cycle 20. The caps are hypothetical.
* If each non-silicon component has the same per-gram contribution across the two formulations at a given cycle, charge attributed to SHC has the highest contrast per unit of either charge budget. Fill it first, then the nanotube and PVP terms in any order since their fractions do not change. The adversarial bound at cycle 100 with $K=1000$ then increases to 467 mAh/g of silicon. The independent programs in the tests also check cases where a component is limited by available charge.

The bounds exclude arbitrary interactions outside this accounting. Electrolyte decomposition, metal-counter-electrode effects, different reaction products, mass errors and changes in active area could affect the attribution. Both central series decrease monotonically over the ten windows. A model that simply loses different amounts of usable silicon at each interval fits all these samples with no return of previously lost silicon. Better initial contact, slower damage and genuine reconnection are distinct explanations.

## What to measure next

Run matched controls for the non-silicon blend on both formulations. Quantify charge per gram of those solids with confidence limits and check how much a silicon surface changes that charge. In the 25% formulation a joint cap on the **average** non-silicon contribution would also suffice for the independent bound. Hold total silicon loading fixed and compare a binder with reversible links against a matched non-repairing control. Track the same particle contacts before separation, after separation and after rest, alongside reversible charge and a matched undamaged control. Predefine recovery as a lost contact that returns with additional reversible charge beyond rest effects. An outside-cell conduction demonstration alone cannot decide this question. [Yang et al.](https://scispace.com/papers/capacity-recovery-by-transient-voltage-pulse-in-silicon-1ql2p23t9bhw) provide a precedent for reactivation of isolated silicon-containing particles by a different method.

## Sources and reproduction

Neslihan Yuca, Ömer Suat Taşkın, Emre Güney, J. García-Alonso, D. Maestre and B. Méndez, [Multifunctionalized Conductive Polymers for Self-Healing Silicon Anodes in Li-Ion Batteries](https://pmc.ncbi.nlm.nih.gov/articles/PMC12332679/), ACS Omega (2025), Fig. 6d, Tables 1–2 and supporting information, Cell production. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) applies to the digitized points and derived tables. Changes include color extraction, mass normalization, calculation and stress tests. No endorsement implied. This is exploratory secondary analysis.

Use Python 3.11+, SciPy and NumPy. The optional replay needs Pillow. From this directory run

~~~sh
python3 -B test_healing.py -v
export YUCA_SOURCE=$(mktemp -d)
for f in PMC12332679.1.xml ao5c04052_0006.jpg ao5c04052_si_001.pdf; do
  curl -fsSL "https://pmc-oa-opendata.s3.amazonaws.com/PMC12332679.1/$f" -o "$YUCA_SOURCE/$f" || exit 1
done
python3 -B test_healing.py -v
~~~

The script verifies the three file hashes before recovering the graph. Composition and normalization are manually audited. To intentionally regenerate use the source directory with the --source and --write options on healing.py.
