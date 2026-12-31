# F19 referee check · Can ordinary electrostatics explain the W result?

**It explains much of the headline ranking.** Starting with the undoped host energies and a published dielectric constant, an electrostatic model that has never seen a W energy also places **all 36** first-shell pairs first and selects the same fixed-coordinate winner as both learned potentials. It substantially overpredicts the gap. The more selective experimental question is whether W changes the energy cost of **which two sites are empty together** beyond its separate effects on each.

[Sources and priority limits](sources.md) · [Timing of the comparison choices](PLAN.md) · [Parent plan](../plan.md) · [Evidence on compensation](../evidence/) · [Reproduce](#replay)

## The more discriminating calculation

Each configuration removes two neutral Li from ordered Li₂MnO₃ with and without W replacing Mn 1. Use total energies per supercell at the same lattice. The [original atom numbers](../crystal.py) refer to the 2×2×2 primitive repetition before deletion. Define

$$
 S_{ij}=E_W(ij)-E_H(ij)-E_W(\emptyset)+E_H(\emptyset),\qquad
 R(a,b,c,d)=S_{ad}+S_{bc}-S_{ac}-S_{bd}.
$$

Here $H$ is the undoped host and $\emptyset$ means both Li remain. Each site enters once with either sign. Every constant and every additive site effect cancels, even an arbitrary local W–vacancy potential. So do Li reservoir energies. In every row the two positive pair separations are 2.859 and 2.870 Å and the negative ones 4.937 and 4.969 Å. Translating all four sites preserves each displacement vector modulo the periodic cell, including its orientation and the crystallographic site types. A difference between rows therefore cancels any additional pair interaction that depends only on these properties. Order the sites by the four roles shown below.

| Primitive translation | a, b, c, d | Within 3 Å of W | R, meV, 0.3.0 | R, meV, r2scan |
|---|---|---|---:|---:|
| 000 | 17, 19, 28, 33 | all | 102.55 | 91.26 |
| 101 | 22, 24, 31, 43 | none | 26.67 | 35.95 |
| 010 | 19, 17, 26, 37 | a, b | 96.46 | 74.32 |
| 001 | 18, 20, 27, 35 | c, d | 40.07 | 47.87 |

**D = R(000) − R(101) gives +75.88 and +55.31 meV.** The relative penalty for the shorter pairings increases near W. This rules out the exact description $S_{ij}=c+a_i+a_j+b(s_i,s_j,\Delta r_{ij})$ for these *fixed-coordinate model tables*. The $s$ denote crystallographic types. The conclusion includes any spatially uniform anisotropic change in pair screening. Host-only double differences are +0.045 and 0.000 meV respectively. Translation symmetry would make them zero in exact arithmetic for the same state.

**A counterexample to interpreting D as a particular chemical effect.** Define $n$ as the number of first-shell vacancies in a pair. A spatially varying pair term $(u+vn/2)G_{ij}$ alone can reproduce R(000) and R(101) exactly. Here $G$ is a periodic Coulomb kernel defined below. The four-term combination of G is 0.211018 Å⁻¹. Fitting just those rows gives $(u,v)$ = (0.1264, 0.3596) or (0.1704, 0.2621) eV Å. These are constructed effective coefficients. They need not correspond to actual local permittivities.

**J = R(010) − R(001) gives +56.39 and +26.45 meV.** Every pair now has **exactly one near site**. In 010 it is in the transition-metal layer, in 001 it is in the Li layer. The count-based counterexample predicts J = 0, as does *any* $b(s_i,s_j,\Delta r_{ij},n)$ plus arbitrary separate site shifts. The model residual depends on more than the number near W. Which site is near, exact distance to W, spatially varying screening, strain, electronic redistribution, repeated W images and learned short-range interactions all remain possible. J alone gives no absolute preference for one layer.

[All eight translations, host term and failed count prediction](quartet.csv) · [Arithmetic](quartet.py). The result is exploratory. The starting quartet was selected near the largest absolute fixed R among 378 choices (nine sites choose four, three pairing differences). I inspected all eight translations before choosing 101 and then 010 versus 001. These share data, geometry and trained model ancestry. The two models are correlated. No significance test or independent material replication follows.

### Error budget and next test

D and J each use eight distinct shift energies with coefficients ±1. Thus any approximation in the corresponding canceled class must miss **at least one** of those shifts by at least $|D|/8$ or $|J|/8$, respectively. For J this is **7.05 or 3.31 meV** in the two tables. The triangle inequality gives the same sufficient strict error ceiling for preserving sign under arbitrary errors on each of the eight shifts. If assigning errors per underlying host and W energy separately, use $|J|/16$, **3.52 or 1.65 meV**. The corresponding ceilings for D are **4.74 or 3.46 meV** per energy. These limits concern numerical comparisons. They cannot certify accuracy of a potential against nature. A force threshold by itself supplies no such energy bound.

The [test plan](PLAN.md) records the positive signs proposed for local relaxation in both weight sets. The numbers above use fixed positions. The complete relaxed series was pending at this review stage. Apply the same labels to **initial** sites and confirm no exchange or reconstruction. A different final motif defeats that assignment. Repeat tighter optimizations, check both host translations, compare spin states, electron localization and force convergence with independent electronic calculations, then test a larger cell with the same physical local geometry. Phase, charge and magnetic solutions must be comparable. A failed sign, unresolved tolerance or dependence on a metastable branch substantially weakens the ordering interpretation. Even positive relaxed signs would concern energies conditional on this imposed defect inventory.

The [selected local optimizations](../selected_runs.csv) already give a smaller secondary check. Ideal twofold symmetry fixing W maps (19,44) to (23,34). Assuming equivalent states, $S_{19,44}-(S_{19,23}+S_{34,44})/2$ cancels additive shifts. At the selected starts this is −3.65 and −14.43 meV, after local optimization −19.27 and −12.91 meV. Only one of the two mixed pairs was used. It lacks the translated control and could change under symmetry breaking. [Results](mixed.csv)

## What an ordinary field explains

A formal W⁶⁺ for Mn⁴⁺ substitution contributes +2, and each missing Li⁺ contributes −1 relative to its occupied site. For the periodic Green function in Å⁻¹, use direct vectors $L$, reciprocal vectors $k$ containing $2\pi$, volume $V$ and splitting parameter $\alpha$.

$$
 G(r)=\sum_L\frac{\operatorname{erfc}(\alpha|r+L|)}{|r+L|}
 +\frac{4\pi}{V}\sum_{k\ne0}\frac{e^{-|k|^2/(4\alpha^2)}\cos(k\cdot r)}{|k|^2}
 -\frac{\pi}{V\alpha^2}.
$$

The W-specific shift up to a constant within one composition is $K h_{ij}$, where $h_{ij}=-2(G_{1i}+G_{1j})$ and $K=14.399645/\epsilon$ eV Å. Self, background and configuration-independent terms cancel in comparisons between placements. The same-charge vacancy–vacancy term cancels from the W-minus-host shift in this rigid scalar model. The full formal-charge score for a W-bearing pair is $-\phi_i-\phi_j+G_{ij}+h_{ij}$ up to a constant and scale, where $\phi_i$ sums the other ideal host ions at i with Li +1, Mn +4 and O −2. These are geometry controls, without electronic relaxation or any fitted bond interaction.

**Ranking in the 2×2×2 cell.** Nine Li sites are inside 3 Å of W. The other 23 are beyond 4 Å. Among 496 pairs, 36, 207 and 253 have two, one and zero sites in this shell. The gap below is the lowest outsider minus the highest two-near energy. Parent energies are from [0.3.0](../mp.csv) and [r2scan](../transfer.csv), respectively.

| Fixed W pair score | Two-near among lowest 36 | Winner | Gap in eV |
|---|---:|---|---:|
| All formal charges | 27 | 19–23 | negative, unknown scale |
| Learned host plus field, electronic ε = 4.75 | 36 / 36 | 34–44 | +0.2123 / +0.2596 |
| Learned host plus field, static ε = 17.69 | 15 / 22 | 34–44 | −0.1743 / −0.1511 |
| Learned W energies | 36 / 36 | 34–44 | +0.0405 / +0.0145 |

The hybrid uses every undoped host pair cost and no W fit. The scalar ε values come from [Hoang's undoped calculations](sources.md#defect-chemistry-and-arrangements). Electronic screening is the closer reference at fixed ions. Using the static response at fixed positions is a deliberate stress. In this hybrid complete separation requires $K>1.7763$ or $1.5622$ eV Å. This follows by requiring the W-adjusted host cost of each near pair to fall below each outsider and taking the largest required K. The rigid shift $h$ itself perfectly separates all three shell counts, just as the learned **shifts** do. Both choose 19–23 for the lowest shift. Absolute W energies and shifts answer different questions. [All ranking checks](shell.csv)

Fitting K on the single prescribed interlayer fixed contrast (27,28) versus (31,32) gives 2.451 and 1.829 eV Å. After removing a constant across all 496 pairs the RMS residual is 28.6 and 23.2 meV respectively. That scale matters relative to the gaps. For all 36 two-near pairs $S_{ij}-S_i-S_j$ is positive, +38.8 to +105.9 and +22.1 to +70.9 meV, with $S_i$ defined by the same cycle for one removal. This is a **change** in nonadditivity relative to the host. Vacancy attraction cannot be inferred from favorable W shifts.

**Transfer check.** For the two prescribed interlayer translations after relaxation the static reference gives −0.3373 eV versus −0.3365 and −0.2016 eV in the small cell. For the larger cell it gives −0.4790 versus −0.3894 and −0.2487 eV. The close first match fails to carry across sizes and weights. The intralayer/interlayer contrast ratios in the relaxed tables are 1.550 and 1.505 (2×), 1.311 and 1.344 (3×). The isotropic field gives 1.150 and 1.073 by size. A homogeneous uniaxial screening tensor with normal-to-in-plane ratio 0.85 gives 1.509 and 1.299. This exploratory value was chosen after seeing the ratios. The test rescales Cartesian z normal to the layers by $1/\sqrt{0.85}$ in both lattice and displacements and divides the resulting G by $\sqrt{0.85}$. It illustrates ambiguity in a layer comparison. No dielectric tensor was measured. [Contrasts and predictions](controls.csv)

## Claim boundaries and priorities

1. **Plausible model result.** Under imposed substitution and Li deletion in an ordered periodic host, both fixed learned potentials contain an environment-dependent relative cost of vacancy placement that survives additive-site, uniform pair and, for J, neighbor-count controls. A novel material mechanism remains unverified. [Zhang, Ying, Hao and earlier analogues](sources.md) already cover nearby physics. Full texts and SI for Zhang 2022 and Hao 2026 remain priority checks.
2. **Chemistry still open.** Li₃₂Mn₁₅WO₄₈ requires two electrons relative to Mn⁴⁺, W⁶⁺, Li⁺ and O²⁻ assignments. Reduction on Mn alone would give mean Mn +3.867. Li₃₀Mn₁₅WO₄₈ permits those ideal formal charges but does not determine them. A missing O²⁻ has the wrong effective sign to compensate W⁶⁺ on Mn⁴⁺ by itself. Coupled reduction, oxygen excess, cation loss, polarons and proton exchange remain possibilities. A neutral delithiation cycle does not compare defect populations across Li chemical potentials.
3. **Dose and structure differ.** W occupies 6.25% of model metal sites (2×) or 1.85% (3×). [Ying Table S2](../../wash_icp.csv) gives 0.0125/(0.540 + 0.140 + 0.135 + 0.0125) = 1.51% W among these assayed metals after washing. Phase partitioning can change the local fraction substantially. Ni/Co, surfaces, spinel, neighboring W and salt are absent from the model. XANES alone cannot identify two host vacancies per W.
4. **First physical gate.** Split matched lots before and after washing. Include W-free thermal and wash blanks, Li₂WO₄ admixtures and a separately characterized incorporation standard. Constrain W site and grain-boundary fractions by W-edge local structure and sectioned microscopy, then combine Li-sensitive neutron occupancies, quantitative ⁶Li NMR with recovery controls, proton and oxygen assays and spatially resolved Mn valence with [phase mass balance](../evidence/). Mean site occupancies cannot resolve pair correlations. Testing short-range order would require independent sensitivity to joint W/Li environments, for example validated local spectral or diffuse scattering predictions that distinguish vacancy arrangements at the measured dilution from a random or multiphase mixture. Reject the specific material interpretation if substitution or compensating host vacancies are absent. Keep a separate [delivered-energy test](../../yield/). No inference of a migration barrier, oxygen retention, wash benefit, equilibrium order, patentability or better cell follows from this analysis.

## Replay

Run in this folder with the Python standard library. The independent arithmetic imports the parent geometry and reads existing tables, without invoking a potential or electronic calculation.

~~~sh
python3 -B periodic.py
python3 -B quartet.py
python3 -B test_review.py
# Optional when a complete relaxed pair table exists
python3 -B quartet.py --relaxed /absolute/path/to/table.csv
~~~

The optional table needs columns `weights,stage,i,j,host_eV,W_eV` with all 496 distinct pairs per model, weights `0.3.0` and `r2scan`, stage `relaxed` or `final`. The first two scripts compare against archived CSVs. Use `--write` separately for deliberate regeneration. The kernel uses integer cubes ±4 and ±9 for direct and reciprocal sums at α = 0.30 Å⁻¹, checked against ±5 and ±11 at 0.38 Å⁻¹, discarding reciprocal amplitudes ≤10⁻¹⁸ Å⁻¹. Fractional displacements are rounded to eight decimals. Agreement within 10⁻⁹ Å⁻¹ checks summation stability at those coordinates only. The tests also expand D and J directly against [parent energy cycles](../fixed_pairs.csv), verify ordered displacements and check the nulls on synthetic data.
