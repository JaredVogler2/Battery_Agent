# Selected relaxations of lithium vacancies near tungsten

[Plan](plan.md) · [Extension after inspecting the rankings](extension.md) · [Controls for electrostatics](review/) · [Archived coordinates and force logs](opt/) · [Separate powder balance](../wash.md)

This is an exploratory model archive for F19. It is separate from the quantitative test of how powder mass enters the reported capacity. Its predictions supply no experimental evidence for the treatment, a site population or a particular phase.

## What was completed

[CHGNet](https://doi.org/10.1038/s42256-023-00716-3) weights 0.3.0 and r2scan are related predictors. The substrate is the ordered Li₂MnO₃ structure [COD 1514066](https://www.crystallography.net/cod/1514066.html) from [Lee et al.](https://doi.org/10.1088/0953-8984/24/45/456004), used under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The calculation replaces one specified Mn by W and compares deleting Li atoms at specified sites of the ideal lattice. The two models, the multiple sites and the replicated cells are dependent comparisons.

- [Fixed positions](fixed_pairs.csv) cover all 496 pairs of Li removals in the smaller cell, per model, evaluated in both host and W structures. [Ranges](fixed_ranges.csv) and [precision checks](numeric_controls.csv) accompany them.
- [Selected calculations](selected_runs.csv) record 52 fixed-cell local optimizations in the 2×2×2 repeat and 20 in the 3×3×3 repeat. The files in [opt](opt/) retain iteration energies and forces, final coordinates, reference site labels and hashes in the index. Each maximum final force is below 0.03 eV/Å.
- [Preselected differences](primary_contrasts.csv) compare a near pair with its translated counterpart. Subtract the same near-minus-far difference in the host. For interlayer removals in the smaller repeat the values change from −1.015 and −0.758 eV at fixed positions to −0.336 and −0.202 eV after local relaxation. For the larger repeat the final values are −0.389 and −0.249 eV. Differences across models and repeats caution against interpreting a ranking as site occupancy.
- The [separate interaction analysis](review/) shows that a simple electrostatic term reproduces much of the fixed ranking. Its four-site comparisons are exploratory. The [complete relaxed scan](extension.md) remains unfinished. There is no complete relaxed pair ranking or independent electronic confirmation in this archive.

## Offline replay

Run from this folder using Python 3.12 and the standard library. These checks read the stored predictions. They verify inventory, geometry, hashes, force thresholds, table arithmetic, symmetries and comparison models.

~~~sh
python3 -B model_audit.py
python3 -B test_models.py
python3 -B review/periodic.py
python3 -B review/quartet.py
python3 -B review/test_review.py
~~~

## Optional recomputation

Use an isolated environment with CHGNet, PyTorch, pymatgen, ASE and NumPy. The [model loader](network.py) pins checkpoint hashes and CPU settings. The full original library environment has not been pinned. Versions and numerical differences may affect the optimizer. Use an empty output folder and preserve disagreements. No weights are distributed here.

~~~sh
python3 -B network.py
python3 -B relax.py new-results/opt --size 2 --group primary
python3 -B relax.py new-results/opt --size 2 --group explore
python3 -B relax.py new-results/opt --size 2 --group single
python3 -B relax.py new-results/opt --size 3 --group primary
python3 -B model_audit.py --folder new-results --write
~~~

The [optimizer](relax.py) uses fixed lattice vectors and ASE LBFGS, maximum step 0.1 Å, force threshold 0.03 eV/Å and up to 140 steps. The [remaining queue](enumerate_relaxed.py) supports slices and disjoint jobs for a future full scan. It is outside the present verification.
