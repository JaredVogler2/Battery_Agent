# F19 methods, assumptions and reproduction

[Interpretation](README.md) · [Credit, licenses and comparator studies](sources.md)

## Offline and source-backed checks

From this directory, Python 3.11+ and the standard library suffice for all calculations on the committed pixel tables.

~~~sh
python3 -B validation.py
python3 -B test_validation.py -v
~~~

For source replay, install NumPy, Pillow and Poppler's `pdfimages`. Tested with NumPy 2.3.5 and Pillow 13.0.0. [extract.py](extract.py) contains the four public object paths and SHA-256 digests. Downloads go into a separate cache. A changed source fails validation.

~~~sh
export F19_SOURCE="$(mktemp -d)"
python3 -B extract.py "$F19_SOURCE" --download
python3 -B test_validation.py -v
~~~

Both commands check the committed evidence. To intentionally regenerate, use `python3 -B extract.py "$F19_SOURCE" --write`, then `python3 -B validation.py --write` and `python3 -B figure.py`. [Tests](test_validation.py) include explicit corner enumeration, spherical volume inversion, independent discharge quadrature and counterexamples. [The figure generator](figure.py) uses only the data and standard Python.

## Pixel evidence

All coordinates are zero-based from the top left in original embedded JPEGs. Use `pdfimages -j` on the stated page or read the specified image in the supplement DOCX archive. Tables store coordinates to allow reanalysis without the original images. A color gate distinguishes signals. The cutoff and crop rectangles are in [extract.py](extract.py). Pixel ranges quantify choices in reading a raster. They provide **no statistical confidence intervals**, assume no plotted-data error and give no information about between-cell variance. Extra decimal places support replay.

* [SEM](sem_pixels.csv) uses Li p. 4 Fig. 3b and Zhang supplement p. 6 Fig. 5c,d. The bright ends of scale marks span 102, 227 and 159 pixels for 2, 5 and 1 µm. Horizontal spans through the larger features use recorded row and intensity threshold. Five visible widths in Zhang S5d were selected by hand and transcribed in the script. The endpoints can be independently inspected. Those choices are illustrative and favor distinct boundaries. Perturb each whole-object edge by 10 px or each S5d edge by 5 px and scale lengths by 2 px. Different projections, segmentation or selected grains could yield other sizes. No area distribution is inferred.
* [Paired capacities](matched_pixels.csv) use Chen pp. 5 and 7 Figs. 2d and 3g and Li p. 7 Fig. 9. At selected common cycle labels, read the first and last colored rows over ±3 columns, clipping at axes and excluding annotations. The point estimate uses the midpoint. Bounds extend the entire visible span by 2 px, independently shifting capacity ticks by 1 px. Adjacent open markers can overlap. These are local trace readings, not recoveries of individual raw measurements. Exclude ambiguous early crossings. Li's first-cycle neighborhood may hide part of the black pristine symbol. A retention ratio here divides end by start on the same trace with independent adverse endpoints.
* [Pouch](pouch_pixels.csv) uses Chen p. 7 Fig. 3h, 2050 × 1632. At each cycle the center lies halfway between the vertical extrema of the red open capacity or filled efficiency marker. Keep only the visible left segment at cycle 50, and exclude an arrow at 46. The 0 and 6 Ah ticks are at y = 1543.5 and 1142.5. The 0% and 100% ticks are at y = 1543.5 and 1179. The plotted first point lies above 100%. Primary allowances are ±2 px per center and ±1.5 px per tick. [Additional windows](windows.csv) include 40–49 to omit the last clipped marker, as well as 4/2 and 7/2 px stresses.
* [Profile](profile_pixels.csv) uses Chen S19 in `word/media/image20.jpeg`. The red discharge line is the upper trace before x = 1270 and the lower one after. At the crossing we include both strokes for the outer stress. Integrate the midline over x = 550–2505 with linear extensions to (540, 4.5 V) and (2513, 2 V). The x tick for 5 Ah is 2735. The 1.5 and 5 V ticks are y = 1976.5 and 210. Vary both x and y ticks by ±4 px and end x by ±7 px. Use the full stroke plus 2, 4 or 8 px in y. The mass is 57.50 ± 0.05 g. For a nonincreasing discharge, every lower bound propagates to earlier capacities and every upper bound to later ones. Use right and left Riemann sums on the resulting envelopes, with 2.0–4.6 V for the unseen ends subject to monotonicity. The worst averages over the endpoint ranges occur at corners because each is linear-fractional with positive denominator. Bounds for the mean, halfway voltage, capacity and energy need not occur simultaneously. S19 is labeled typical. It has no specified cycle mapping to Fig. 3h.
* [Floating current](hold_pixels.csv) uses Chen S7 in `word/media/image7.jpeg`. Analyze hours 4–23 within each 24-hour step to avoid the startup, transitions, clipping and axes. Map the nearest sample columns to those endpoints. Use y = 1976.5 to 210 for 0 to 100 µA and x = 540 to 2735 for 0 to 72 h. Integrate piecewise-linearly over the 19-hour interval. Stress each stroke to the extreme plus 6 px for combined line and tick error. No estimate is made for the omitted 15 hours.
* [Outlet CO₂](co2_pixels.csv) uses Chen p. 3 Fig. 1d and S3 in `word/media/image3.jpg`. The yellow signal and independently traced colored voltage use their respective axes. The control 0–8 h axis is x = 540–2455, 0–15 nmol/min is y = 1866–210. The C-BP coordinates are x = 1490.5–1902.5 and y = 990.5–610.5. The central integral linearly bridges missing columns, stored as −1. The stress permits 0–15 nmol/min at every missing column, each visible stroke plus 2 px, a ±0.5 nmol/min baseline, and nonnegative physical flux. Shift the two time endpoints independently by 0.02 h, or the selected first voltage crossings by 10 and 20 mV. Piecewise-linear integration converts hours to minutes. Windows were selected after viewing the common activation region. Different gas transport delays, backgrounds, sample masses or yield factors are outside the stress. O₂ and ethylene overlap near baseline, so no quantitative O₂ balance follows.

## Conservation tests

**Coating mass.** [coating.py](coating.py) uses Zhang supplementary Tables 1–2, nominal oxygen stoichiometry, three formula units and a hexagonal volume of √3 a²c/2, with a = 2.8297 Å and c = 14.0885 Å. This estimates a dense solid, with no aggregate porosity. For diameter d in µm, shell thickness t in nm, and densities in g/cm³, the ratio of coating to core mass is

~~~text
w = (ρfilm / ρcore) × [(1 + 0.002 t / d)³ − 1].
~~~

If only a fraction of each sphere is coated in radial sectors, coverage cannot exceed w available divided by w required. For planar or convex outward patches with no overlapping shell volumes, covering fraction f of accessible area A in m²/g to at least t requires w ≥ 0.001 ρfilm f A t. The area result need not apply to filling tiny concave pores or incorporating the host in a mixed layer. The reference density describes a crystalline phase. It was not measured in either coating experiment. At molecular scale thickness is a mass equivalent.

**Energy at a common cycle.** For discharge capacity Q and mean voltage V, specific energy is Q × V in Wh/kg when Q is in mAh/g. The smallest possible test-minus-control gap in the cutoff model is Qtest,low × Vmin − Qcontrol,high × Vmax. A negative lower bound is inconclusive. A sufficient voltage ratio for a gain is Vtest/Vcontrol > Qcontrol,high/Qtest,low. Broadly failing Li controls can make these comparisons large without implying a practical improvement over competitive cells.

**Charge convention.** [validation.py](validation.py) keeps all points, including those above 100%. Assuming paired discharge D and charge C with e = D/C, the [net difference](pouch.csv) is Q(1/e − 1) if Q means discharge, or Q(1 − e) if Q means charge. In the lagged sensitivity eᵢ = Dᵢ₋₁/Cᵢ, so sum Dᵢ₋₁/eᵢ − Dᵢ. Collect each repeated D before taking extrema. Increasing e always reduces the excess, while the adverse capacity endpoint depends on its coefficient. Independently perturbing the ticks per marker conservatively allows errors beyond a single common axis calibration. A reciprocal efficiency definition, a different alignment or smoothing of independent cell averages could invalidate this ledger. Request the unrounded current, capacity, voltage and time logs before attribution.

**Oxalate inventory.** Use 8.1 g / 1.268 g/mL × 0.20 mmol/mL of combined LiBOB and LiDFOP. Every electron per salt formula unit contributes 0.03424 Ah at F = 96485.33212 C/mol. The carbon model allows four electrons, one per +3 oxalate carbon ending as +4. The intentionally extreme comparison adds 16 electrons for eight oxide-state O atoms ending at oxidation state zero, and two more on LiDFOP for its two fluorides ending at zero. This gives 20 and 22 electrons, averaging 21. It is a formal accounting stress with specified endpoints, not a proposed pathway. Both tests exclude reoxidation after regeneration, solvent charge and extra unreported supplies. A uniform additional +1.39 efficiency percentage points on the adverse charge-capacity reading would approximately erase the 21-electron rejection, versus +3.26 points for carbon alone. See [breakpoints](salt_budget.csv). Comparing the required formulation mass with the total pouch mass assumes a representative pouch and original concentration without refill or prior concentration by solvent removal. The nominal 8.1 g fill test does not need that comparison.
