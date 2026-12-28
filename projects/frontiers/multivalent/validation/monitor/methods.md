# Source audit and calculations

[Study](README.md) · [Design note](PLAN.md) · [Detector routines](monitor.py) · [PDF extraction](inputs.py) · [Analysis](study.py)

## Replay

Use Python 3.11 or later with NumPy. Original-source checks additionally use PyMuPDF, SciPy and Pillow. Tested on Python 3.12, NumPy 2.3.5, PyMuPDF 1.26.6 and SciPy 1.17.0. Work from this directory. The standard tests need no network access.

```bash
python3 -B monitor.py
python3 -B test_monitor.py -v
export F18_MONITOR_SOURCE="$(mktemp -d)"
python3 -B study.py "$F18_MONITOR_SOURCE" --fetch
python3 -B test_monitor.py -v
```

Without `--fetch`, the study reads an existing cache. Each file must match its SHA-256. Use `--write` deliberately to replace the six derived tables and `python3 -B plot.py` to rebuild the figure. The optional tests check all six tables and feed each matched pair of published plots through the offline monitor after interpolating q to a uniform grid. The repository contains summaries, code and an original comparison graphic. No paper images or raw spectra are included.

## What the publications support

**Shinya Okamoto et al. (2015)**, [Intercalation and Push-Out Process with Spinel-to-Rocksalt Transition on Mg Insertion into Spinel Oxides in Magnesium Batteries](https://scispace.com/papers/intercalation-and-push-out-process-with-spinel-to-rocksalt-420yfbcka6), *Advanced Science*, [DOI](https://doi.org/10.1002/advs.201500072) · [article PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC5115418.1/PMC5115418.1.pdf) · [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC5115418.1/ADVS-2-0d-s001.pdf). The article states [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Our analysis derives contrasts from the plotted signals. The supplement carries its own publisher notice.

Figure 3 and §2.2 report treated electrodes at SPring-8. The MgCo₂O₄ partial discharge analyzed in Table S1 used Mg(TFSA)₂ and CsTFSA in a 1:9 ratio at 150 °C. XRD used capillaries, with silicon added to some samples. XANES used electrode-shaped samples with an aluminum collector. Washing and air exposure differed by treatment. The two channels measure corresponding states and can have shared preparation errors. Do not interpret their agreement as independent cell replication or simultaneous operando timing. The article reports a 120 mAh/g discharge followed by charge for the MgCo₂O₄ recovery control. Its separate MgMn₂O₄ charge label does not establish a return from the 140 mAh/g discharge.

The supplement's Table S1 fits MgCo₂O₄ at 8.1378 Å initially, then spinel at 8.156 Å and rocksalt on a doubled cell at 8.5027 Å with respective 27.35 and 72.65 mol%. The model fixes the Mg/Co ratio in spinel and assumes no vacancies in rocksalt for the fit. The authors discuss likely vacancies and a structural change disproportionate to charge. The corresponding 400-family positions from 8π/a are about 3.088, 3.082 and 2.956 Å⁻¹. This helps explain the moving maximum in the middle window. The fit and our diffraction readout share the same data. No conversion of area to mole fraction is assumed.

**Bob Jin Kwon et al. (2020)**, *Chemistry of Materials*, [DOI](https://doi.org/10.1021/acs.chemmater.0c01988) · [author manuscript](https://www.osti.gov/servlets/purl/1756770). Figure 2 includes diffraction and microscopy after a MgCrMnO₄ cycle at 95 °C with Mg(TPFA)₂ and a carbon counter. Figures 3b,d show Mn K-edge XANES and Fourier magnitudes. Lines 653–662 report transmission on ex situ electrodes with reference foils. Lines 302–305 describe the roughly 2 nm surface layer. Lines 365–366 describe an anodic edge shift toward lower energy despite the higher charged marker in Fig. 3c. We use the measured location of the **white-line maximum** in 3b. It differs from an onset, formal valence, derivative maximum or calibrated Mg content. The authors already associated 111/311 intensity with site occupancy and EXAFS changes with local distortion. Our test uses different broad windows and an explicit mixture bound.

**Liang Yin et al. (2021)**, *JACS*, [DOI](https://doi.org/10.1021/jacs.1c04098) · [manuscript](https://www.osti.gov/servlets/purl/1839016). We reuse the [edge reader](../extension/source.py) on Fig. 3. See [prior audit](../extension/sources.md) for geometry, refinement choices and the different sample conditions. Yin and Kwon have authors in common. Their specimens, preparation, probes and current histories cannot be treated as interchangeable. None of these reports supplies a measured set of blinded endpoint mixtures.

| Local file | SHA-256 |
|---|---|
| PMC5115418.pdf | `83d4aeef8b1069fd7ee97fa4df559d9e8ddf4d1cf0a1a8cd37926082d2acb2fe` |
| okSI.pdf | `668fb22482975005036447a052ad2c820185abe5b3a3316555e19fc0873dfb3b` |
| crmn.pdf | `6cb7b2f8d7ef39525f1ac27578843732cf0e7fe22103781f1b3dad15e337f555` |
| xrd.pdf | `1e339d8b4483392efd0e149ab7cc5312576c98332b1ee37b645fbb28de0a5c44` |

## From figures to scalar observations

**Operando width.** For each Yin scan use the same two wing crossings as the earlier peak rule. Subtract their positions for span and average for midpoint. Reference the median within two hours. After a five-pixel excursion during charge use the first midpoint back at or below reference in the 25–42.5 h discharge. Repeat with 2.5, 2.8 or 3.1 pixel rises and opacity thresholds of 135, 165 and 195. The 5% span alarm is exploratory. This width has no direct conversion to FWHM or to variance.

**Four-host comparison.** On Okamoto PDF page 4, extract Fig. 3 XRD and XANES vector vertices, concatenate contiguous segments and average repeated abscissae. The `SERIES` dictionary identifies each drawing, trace order and tick calibration. For example, panel a uses XRD paths 52, 53, 55 and 54 and absorption paths 243, 244, 245–246 and 247. Use momentum transfer q = 4π sin θ/λ, in inverse ångströms. We selected windows to avoid major Si peaks near 2.00, 3.27 and 3.84 Å⁻¹. The upper band at 4.08–4.56 Å⁻¹ is omitted for MgMn₂O₄ because its pattern and coverage differ. The broad labels lower, middle and upper do not assert a unique peak assignment across structures.

Sample each band at 601 linearly interpolated abscissae. Subtract a straight baseline between median intensities in 0.025 Å⁻¹ edge strips, assigning each median to the middle of its strip. Keep positive residuals. Compute the trapezoidal area, first maximum and moments. Perturb both ends inward and outward by 0.01 Å⁻¹ and vary the edge strips from 0.020 to 0.035 Å⁻¹. Use matched settings on both states. This tests graphic sensitivity. It cannot exclude background bias from broad peaks, texture, absorption or a changing substrate. Graphics use a looser gap tolerance of 0.055 Å⁻¹ because vector paths can skip flat regions. No additional resolution is gained by interpolation.

For the held-out comparison let p and d be starting and deeply discharged profiles. The score of sample s is `(s−p)·(d−p)/||d−p||²`, with relative residual `||s−p−score(d−p)||/||s||`. Each diffraction window is normalized to unit area. The plotted Co absorption is shifted to its pre-edge median over 7690–7700 eV. Fit over 7690–7760 eV and repeat over 7710–7750 and 7718–7730 eV. There is no constraint that scores sum to one between phases. Changing the individual normalizations changes the score.

**Kwon transfer.** In image object 7 use the largest connected component of each line color from Fig. 2b, top panel. Its 4–18° axis runs from columns 821 to 1737 at λ = 0.412834 Å. In the enlarged panels take the 311, 400 and 440 columns specified by `enlarged` and use 9, 12 and 15 pixel edge strips. These zoom windows exclude much of the background and nearby reflections. They cannot yield exactly the same integrated areas as the broad windows. The ratio of ratios removes fixed inter-window display scales only if those scales are unchanged between states. The [zoom table](zoom.csv) reports a stress across three stroke quantiles and three color thresholds. The central setting is the median at threshold 90 and strip 12. For two measured 440 components with centers c and d and pristine center p, mix **unit-area** profiles with charged weight w = (p−d)/(c−d). The resulting variance is the weighted sum of within-profile variances plus w(1−w)(c−d)². These are finite-window moments of plotted curves. The earlier [lattice-based share](../extension/mixture.csv) comes from Bragg shifts, so disagreement is expected.

**White-line measurement.** Find the plotted maximum in a fixed window, then fit a local quadratic within ±0.8 eV, repeated at 0.5, 1.0 and 1.5 eV. The windows center on Co, Fe or Mn as specified in `ENERGY`. For Kwon use image object 16 and ticks 6540 and 6570 eV. For the mixture test resample that signal to a common grid. A relative response k changes the charged absorption share to kw/(1−w+kw). This assumes linear absorption or normalized absorption steps in a homogeneous or serial transmission path. Parallel paths with unequal attenuation, self-absorption and independent processing can violate that relation. We test three stroke quantiles and color thresholds 50, 70 and 90. Small last-digit differences from the individual scan results come from the common grid. Neither peak energies nor the averaged absorption spectrum determine chemical phase uniquely.

## Why a common transform matters

Let Fᵢ(R) be a complex Fourier transform of EXAFS after **the same linear processing** of absorber-normalized signals. For weights wᵢ ≥ 0 summing to one, linearity and the triangle inequality give

```text
mean |Σ wᵢ Fᵢ| ≤ Σ wᵢ mean |Fᵢ|
S ≤ (1−f) P + f max(C,D)
```

The average uses the same nonnegative window on R for every component. The second inequality assumes only pristine, charged and remagnesiated templates, with f the combined transformed absorber weight. An unmodeled phase with a higher amplitude can defeat the bound. The endpoint magnitudes are enough for this upper bound even without phase. Adding magnitudes directly would give only an upper envelope. The monitor rejects nonpositive calibration gaps and observations incompatible with the model. All terms must be on one common scale, with joint errors bounding both reference and sample.

Kwon Fig. 3d spans R = 0–5 Å across columns 1077–1799. The Fourier axis is an apparent radius, with no bond-length correction here. The extraction uses frame bottom row 1106 and reference display span H = 342 pixels up to the first pristine maximum. The vertical axis lacks numerical ticks. The ordinate offset cancels in a difference or convex comparison, but **only if the curves share a common affine display scale**. The published plots cannot verify identical absorption-step normalization, edge-energy alignment, background subtraction, k weights or Fourier windows. The calculation is therefore a feasibility test. Uniform processing of raw complex data is required before applying it to an unknown electrode.

Vary color thresholds 50, 90, 120 and vertical ink quantiles 25, 50, 75 separately for each state. Use linear interpolation across missing columns and exact trapezoidal integration on the piecewise-linear curves. With independent radial offsets, the mean over the rising flank increases monotonically in the tested range. Its derivative is the right endpoint minus the left endpoint divided by window length. The code checks this condition over the full offset interval and takes the adverse ends. The common-offset case is a 21-point grid only. The 1.05–1.20 Å window is a sensitivity check and 1.35–1.50 Å is the negative control. None of the stress ranges are confidence intervals.

## Offline interface

Pass `monitor.compare(reference, sample, window, area_error, energy_error)` two four-array tuples of ascending q, corrected intensity, ascending photon energy in eV and absorption. The nominal monitor requires gaps ≤0.01 Å⁻¹ and ≤0.5 eV in the respective windows. The caller must independently check calibration, saturation, signal strength, illumination footprint and reference identity. Resampling a sparse graphic for replay does not establish those conditions.

A fractional error a per area changes the normalized ratio by at most a factor `((1+a)/(1−a))²` in either direction. Bound a paired energy shift by twice the per-scan absolute uncertainty. If either channel is outside its trial limits throughout its uncertainty range, return `departure`. If both remain inside, return `check_full_pattern`. Otherwise return `inconclusive`. The 3% and 0.10 eV example values are engineering assumptions. No branch authorizes charging or discharging. The separate `radial_mean` and `fraction_bound` functions take externally calibrated magnitudes, absolute errors and gap limits. They never infer those limits from a new unknown sample.
