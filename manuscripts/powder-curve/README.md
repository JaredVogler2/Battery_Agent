# Which powder measurement narrows a diffusion estimate most?

**Exploratory working paper · C37 · 27 December 2026**

[Figure 2c extract](../../projects/charging/data/wolf_fig2c.csv) · [24 model cases](../../projects/charging/results/powder_curve.csv) · [16 line thickness checks](../../projects/charging/results/powder_curve_stroke.csv) · [Analysis](../../projects/charging/scripts/powder_curve.py) · [Tests](../../projects/charging/tests/test_powder_curve.py)

## Finding

We used a published NCM85 powder curve to test how much information is lost when only three particle diameters are reported. At a diffusion length of 0.5 µm, adding the spherical area-to-volume moment gave a tighter range for the minimum possible peak surface rise than adding one optimally chosen percentile. At 1 µm the extra percentile gave the tighter range. **The choice reversed under all three readings of the figure.** A median-only approximation also changed from overestimating to underestimating the reconstructed floor.

The source explicitly reports volume weighting. Its text gives a median of 3.8 µm, while the trace gives 4.21 µm under our primary interpretation. This discrepancy limits the result to a test on reconstructed populations. Recovering a curve and its summary statistics from the same figure cannot independently validate either the measured percentiles or the electrochemical model.

## 1. Measurement and provenance

Michael Wolf, Aaron Stoeckle, Rebecca Wilhelm, Maximilian A. Plass, Milad Hosseini, Johannes Kriegler, Korbinian Huber and Simon Lux (2026), [Microstructure Evolution in Dry-Coated Sulfidic All-Solid-State Battery Cathodes: Investigating Core–Shell Particle Morphology](https://doi.org/10.1002/advs.78248), *Advanced Science*, e78248, [Figure 2c](https://pmc.ncbi.nlm.nih.gov/articles/PMC13658891/#advs78248-fig-0002), PDF page 6. © 2026 The Authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We traced the plotted curve, changed the sampling grid, normalized the ordinates and computed derived values.

We selected the gray **pristine NCM** trace for polycrystalline $\mathrm{LiNi_{0.85}Co_{0.10}Mn_{0.05}O_2}$ from BASF. The other two curves include additional materials. The authors used laser diffraction with an Anton Paar 1190, ultrasonic dispersion in p-xylene and six measurements on the same sample. The caption and ordinate specify relative distribution in volume percent. No image boundary exclusions enter the instrument measurement. The plotted line gives no raw channel boundaries, per-repeat uncertainty or independent specific area. We cannot tell from this curve whether cracks, aggregation or internal grain boundaries shorten the transport path.

## 2. Reconstructing the figure

The [PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC13658891.1/PMC13658891.1.pdf) represents the trace as filled vector paths. The detector uses the gray legend color and includes the split paths underlying overlaps with the other colors. Fit straight lines to the centers of four horizontal major ticks (0.01 to 10 µm) and six vertical major ticks (0 to 25 vol%). In PDF points from the top left the fitted coordinates are

$$
X=218.844333+43.457686\log_{10}(d/\mathrm{µm}),\qquad
Y=351.627099-4.043074v .
$$

Here $v$ is the numeric ordinate in volume percent. We subdivide each cubic Bézier segment into 32 chords, intersect the stroke with vertical lines at 1,024 equally spaced midpoints in $X$, and retain the lower and upper ordinates clipped at zero. The [CSV](../../projects/charging/data/wolf_fig2c.csv) stores diameters and those two ordinates. The decimal places preserve the numerical calculation. The grid runs from 1.903 to 11.577 µm, including line caps. We assign no weight outside it. **Neither endpoint is a physical size cutoff**, and the 1,024 columns are quadrature points rather than instrument bins.

Let $v_i$ be the midpoint ordinate for column $i$. We keep three interpretations separate.

| Case | Diameter assigned | Volume weight before normalization |
|---|---|---|
| log_mid | Plotted $d_i$ | $v_i$, interpreting the trace per equal log-diameter step |
| linear_mid | Plotted $d_i$ | $d_i v_i$, interpreting it per unit diameter on the same log grid |
| half_bin | $d_i\exp(-h/2)$ | $v_i$, hypothesizing equal logarithmic bins labeled by upper edge |

The last case is a **post hoc sensitivity check**. If the plotted ordinates are percentages per equal log channel, their sum over the original channels would be about 100. Approximating their integral with the plotted curve gives a nominal natural-log width $h=\Delta\log d\sum_i v_i/100=0.184615$. Shifting the diameters by half this width yields a median of 3.839 µm. The closeness to 3.8 µm does not establish how the instrument or authors labeled bins.

| Reading | D10 (µm) | D50 (µm) | D90 (µm) | Spherical D32 (µm) |
|---|---:|---:|---:|---:|
| log_mid | 2.958 | 4.211 | 5.878 | 4.055 |
| linear_mid | 3.180 | 4.511 | 6.275 | 4.346 |
| half_bin | 2.697 | 3.839 | 5.360 | 3.697 |

These are discrete left quantiles of each reconstruction. The ordinate maximum on the unshifted trace occurs near 4.225 µm. The authors describe a primary peak matching the pristine median of 3.8 µm. We retain the disagreement.

### Could line thickness account for the difference?

Let each unnormalized weight vary independently between the lower and upper stroke edges, multiplied by $d_i$ for the linear reading. At a diameter threshold the largest normalized CDF occurs by choosing the upper weights up to the threshold and lower weights above it. The smallest CDF reverses these choices. Locating their first crossings of 0.5 gives a sharp median interval for this discrete error model. The log-grid interval is **3.993–4.432 µm**, and the linear interval is **4.278–4.764 µm**. Neither contains 3.8 µm even allowing rounding to the nearest 0.1 µm.

The same switching principle applies to any decreasing uptake function $f_i$. At the optimal normalized uptake $b$, maximizing $\sum_i v_i(f_i-b)$ selects upper weights where $f_i>b$ and lower weights where $f_i<b$. A single switch suffices. We scan all switches in both directions to bound the floor. At 1 µm this gives 1.0774–1.1116 for the log reading and 1.0977–1.1397 for the linear reading. These ranges concern stroke geometry only. Calibration bias, missing tails, interpolation and the earlier processing of instrument measurements remain outside this model.

## 3. How much information do the summaries retain?

We use the [C28 spherical benchmark](../particle-populations/) as a mathematical test function of the plotted diameter. Under common surface concentration, uniform initial state, constant diffusivity and no imposed rate ceiling, the infimum of peak surface rise normalized by final mean rise is

$$
P_*=\left[\sum_i w_i U(2\ell/d_i)\right]^{-1},\qquad
U(x)=1-\frac6{\pi^2}\sum_{n\ge1}\frac{e^{-n^2\pi^2x^2}}{n^2}.
$$

Weights $w_i$ are the normalized volume shares. The length $\ell=\sqrt{DT}$ is an illustrative model input. Holding total active volume fixed, we first use every sampled column, then keep only D10, D50 and D90 to obtain [C35 bounds](../particle-quantiles/). We repeat with the [C36 moment](../area-moment/) $D_{32}=1/\sum_i(w_i/d_i)$ calculated from the same trace. A third comparison reveals one extra left quantile at the level chosen by C35 using only the initial three quantiles and the length. We recompute that interval directly and compare it with C35’s minimax prediction. Each compressed model allows unknown sizes down to zero and out to infinity in the limiting sense. The plotted range is withheld.

| Reading | Length (µm) | Full trace floor | Median proxy | Three-percentile factor | Add D32 | Add best percentile |
|---|---:|---:|---:|---:|---:|---:|
| log_mid | 0.5 | 1.5637 | 1.5754 | 1.366 | **1.223** | 1.295 |
| linear_mid | 0.5 | 1.6429 | 1.6583 | 1.380 | **1.225** | 1.306 |
| half_bin | 0.5 | 1.4691 | 1.4745 | 1.344 | **1.220** | 1.278 |
| log_mid | 1 | 1.0941 | 1.0702 | 1.197 | 1.175 | **1.143** |
| linear_mid | 1 | 1.1190 | 1.0958 | 1.212 | 1.181 | **1.158** |
| half_bin | 1 | 1.0671 | 1.0436 | 1.177 | 1.164 | **1.123** |

The factor is largest divided by smallest compatible floor, so smaller is better. For log_mid at 1 µm, three percentiles give 1.0509–1.2580. Adding D32 narrows the interval to 1.0710–1.2580. Adding the 94.67th percentile instead gives 1.0533–1.2040. At short lengths $U(2\ell/d)$ is approximately proportional to $1/d$, explaining the value of D32. As small particles approach saturation, the remaining uptake deficit is more sensitive to coarse particles.

All 24 full-trace results lie inside their respective summary bounds to numerical tolerance. The ordering holds at the eight sampled lengths, with D32 favored through 0.5 µm and the extra percentile from 1 µm onward. We did not establish a unique crossover or robustness of the ranking to every allowed distortion of the line. In particular, the marker labeled D32 is a computed moment. It is not an independent physical measurement.

## 4. Verification and decision

From the repository root, Python 3.11+ with the standard library suffices.

~~~sh
python -B projects/charging/scripts/powder_curve.py
python -B projects/charging/tests/test_powder_curve.py
~~~

For extraction, save the linked PDF outside the checkout. With PyMuPDF 1.26.6 and NumPy installed run

~~~sh
python -B projects/charging/scripts/powder_curve.py --pdf /path/to/PMC13658891.1.pdf
~~~

Add `--write` to regenerate the results, including the extract when a PDF is supplied. The PDF SHA-256 is `f699866d57dfbdaf4dbd00b1bc36c35dc139970d7cc03b097531f2d5c64c35c0` and the CSV SHA-256 is `0352f191cd6ce2b5983f3bddc6ec497a707ab280f0957488fc8d4163f18d024b`. The largest log_mid floor spread across 256, 1,024 and 4,096 samples is below 0.000008. Tests include a direct 160-mode calculation at the shortest length, exhaustive corner checks of the switching argument on a small population and verification of both compression methods. Results use floating point and may round to one near saturation.

**Decision.** Retain the measurement-ranking comparison as a conditional consistency test. Obtain instrument channel edges, exported volume shares and the percentile convention before treating the reconstruction as a measured population. A separate comparison with particle-resolved transport would be needed to link optical diameter to diffusion length or draw conclusions about cell charging.
