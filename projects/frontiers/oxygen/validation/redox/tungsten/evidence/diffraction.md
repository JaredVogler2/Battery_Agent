# The 19.03° shoulder and a test for host W

[Decision](README.md) · [Primary sources](sources.md) · [Calculations](diffraction.py) · [Standards](standards.csv)

## What is actually measured?

[Ying et al.](https://doi.org/10.1126/sciadv.aei9538) report a graphite standard, Cu Kα λ = 1.54178 Å, refined layered c = 14.2176 → 14.2344 Å (SI Table S1), and a shoulder at 19.03° (Fig. S3). Their surface FFT assignments use cubic Fd−3m spinel. The Results text specifically gives **(−1 1 2)** for the shoulder.

Our native [S3 readings](S3_points.csv) put the primary (003) maxima at 18.7640° and 18.7425°. The observed displacement of −0.0215° agrees with the −0.0223° expected from c/3. Both peaks sit about +0.041° above their simple Bragg positions. We use the stated angles and also stress a common offset. This difference could include instrumental or wavelength conventions and the distinction between a peak maximum and a refined parameter. There is no raw scan here for a new calibration. Lattice expansion by itself cannot locate W or quantify vacancies.

Using a straight chord from 18.949° to 19.160° as a diagnostic background, the W trace rises ~10 pixels (~2.8% of the main peak height) near **19.034°**. The untreated trace does not rise above the chord in this interval. This supports the graphical reading. It does not separate overlapping phases, assign significance or establish a phase fraction. [Peak positions](XRD.csv)

## An exact indexing exclusion

For conventional cubic indices the F-centering amplitude factor is

```text
1 + (−1)^(h+k) + (−1)^(h+l) + (−1)^(k+l).
```

This vanishes for mixed parity, including (−1 1 2), regardless of atomic scattering factors. Bragg's law also gives d = 4.6634 Å at 19.03°. Assigning that d to (−1 1 2) requires a = d√6 = **11.423 Å**, inconsistent with the measured LiₓMn₂O₄ standards. The printed assignment cannot be a conventional kinematic Bragg reflection of the stated F-centered phase. A different indexing basis would require an explicit transformation. Broken centering, diffuse scattering, other phases and a typographical error are separate possibilities.

For a possible **(111)** instead, a = 8.0773 Å or 8.0949 Å after the common-offset stress. The [independent chemical-delithiation series](https://doi.org/10.1016/j.jssc.2011.03.019) gives a from 8.033 to 8.2404 Å. Thus the position is physically plausible for Li-poor spinel. This is a hypothesis for checking the underlying scan. It does not independently establish (111).

| Printed local spacing | a from cubic indexing | d needed for a = 8.0773 Å | Fractional correction to d |
|---|---:|---:|---:|
| Fig. 1D (222), 2.43 Å | 8.418 Å | 2.332 Å | −4.04% |
| Fig. 1D (400), 2.15 Å | 8.600 Å | 2.019 Å | −6.08% |
| Fig. S2C (311), 2.54 Å | 8.424 Å | 2.435 Å | −4.12% |

The [local spacings](shell.csv) differ among themselves and from an unstrained single phase giving this shoulder. Recalibrating S2C by the ratio of c/3 to S2B's layered 4.83 Å, assuming a shared local scale and no host strain, still needs −2.4%. Different particles, size, orientation, distortion, calibration and heterogeneous chemistry remain possible. The local evidence for a changed surface is separate from the powder indexing problem.

## Which peak should be checked?

If 19.03° were (111), then (311), (222) and (440) are predicted at 36.907°, 38.612° and 65.352°. These lie only 0.023°, 0.035° and 0.084° from permitted reflections of the reported layered cell. The (400) at 44.885° is 0.060° from a candidate line of the separate Lee monoclinic reference cell. The (511)/(333) family near 59.461° falls within 0.087° of a permitted Li₂WO₄ position. [Candidate overlaps](reflections.csv) use metric distances and centering only. A permitted index may be very weak or absent by further symmetry or structure factor. Lee and the salt reference are comparison cells. Neither is a fit to the actual sample.

The apparently isolated **(220) at 31.322°** is an instructive trap. We expanded all 192 supplied symmetry operations in each of four reference structures. The 16 Mn terms in its structure factor sum to **zero**. The coherent Li term is −8x and the O term only about −0.6 to −0.7 times their respective atomic scattering factors. Using constant atomic numbers solely as a size check, the squared-amplitude ratio to (111) falls from ~0.020 at x = 1 to 0.00084 at x = 0.07. A second ionic proxy leaves both small. These are not powder intensity predictions. Form factors, disorder, multiplicity, texture, line broadening and instrument response matter. A missing (220) alone would be weak evidence against Li-poor spinel. [Exact site sums and proxies](site_sums.csv)

**Test a joint fit.** Collect the raw high-resolution pattern with internal calibration, uncertainty, explicit Kα treatment and matched W-free, salt and layered controls. Fit the complete cubic family with a common lattice and size/strain model, then compare held-out reflections with and without spinel. Constrain the salt separately. Confirm local metrics on several cross-sectioned particles using an independently calibrated lattice scale. An unresolved (111) shoulder cannot set x.

To illustrate why, interpolate a between the Mukai x = 0.10, 0.55, 1.00 reference phases. The two [bulk-equivalent models](balance.md#why-the-two-powders-can-tie) predict (111) at **18.696° and 19.104°**. Matching the shoulder would take about −1.74% and +0.38% change in a, respectively. This conditional comparison favors a more delithiated shell only if that interpolation transfers and strain is small. The [Berg neutron records](https://doi.org/10.1016/S0167-2738%2801%2900894-3) give a = 8.155 Å at several different refined Li occupancies, including 0.64(9) and 0.22(16). Composition estimates and possible phase mixtures have uncertainties. These records do not define a universal invertible a(x). [Strain sensitivity](strains.csv)

## Direct site contrast beyond the shoulder

For the layered R−3m average cell, put a fraction u of the **host W** on the transition-metal-rich 3b sublattice at z = 1/2 and the rest on 3a at z = 0. W-sensitive diffraction across an absorption edge changes the host structure factor of an R-allowed reflection by

```text
ΔF = 3 w Δf_W [(1−u) + u (−1)^l]
```

in this origin convention, for w W per O₂ unit under equal displacement-factor and fixed-coordinate assumptions. The half-salt example gives w = 0.00642, hence an even-l coefficient of only 0.0193 per unit Δf. The signed odd/even coefficient ratio is 1−2u. This is a **signed amplitude prediction**. Measured intensity is proportional to |F|². Fit multiple resolved even and odd reflections jointly with phases, absorption, energy-dependent factors, displacement parameters and reference mixtures. Never divide raw peak intensities to estimate u. Compare with W local coordination standards and separately measure any W-bearing spinel. Even a well-established 3b signal would not distinguish displacement of Mn, Co, Ni or transition-layer Li without further site information. A low-symmetry ordered domain may need a different model. [Predicted contrast](resonant.csv)
