# Can silicon regain charge without restoring electrical contacts?

F12 · Silicon recovery and usable throughput · [Cycle comparison](throughput.md) · [Spectrum extraction](contrast.py) · [Sensitivity](contrast.csv) · [Tests](test_prototype.py)

**A bigger rebound is a poor way to select a repairable electrode.** In two electrolyte formulations from an independent study, S1 has the larger relative rebound and more than twice G1's capacity at cycle 100. But it trails G1 in estimated cumulative discharge from cycles 5–100. Its reaction curve also has a different shape around cycle 20. Just scaling the amount of an otherwise unchanged reacting population cannot explain those two spectra under the assumptions below.

## What would we build?

Use separately instrumented silicon witness electrodes as part of a binder screening fixture. Track the same particle neighborhoods with registered microscopy and a four-terminal contact measurement. Include an inert current-path blank, a permanently connected electrode, deliberately isolated contacts and an otherwise matched binder with reversible bonding disabled. The [earlier proposal](../../../../research/artifacts/8eb7f62c/PRIVATE-REVIEW.md) and [access bounds](../next/) explain why monitoring capacity alone is ambiguous.

Add two measurements. First integrate charge in fixed low and high voltage windows. Second track cumulative delivered charge and energy over a predeclared service horizon. A rebound accompanied by a shift in the fraction of charge in the two windows flags altered utilization or a changed reacting population. It does not establish the cause. Require loss and return of the **same** electrical path, recovered reversible charge beyond the disabled-bond control and a net energy gain after added mass before advancing the binder. Reject the repair interpretation if the contact controls fail or comparable gains occur without reconnection.

The [separated G1/S1 design study](throughput.md) also asks whether a higher-throughput and a longer-lived population should be combined. The apparent gain can be lost with very small added mass or cell variability. Prioritize the diagnostic fixture over physical segmentation.

## Evidence from a different electrode system

[Foss et al.](https://doi.org/10.1038/s41598-020-70001-5) describe temporary recovery and reappearance of a low-voltage feature in high-loading microcrystalline silicon. They propose interphase-mediated self-limitation and subsequent deeper lithiation. We compare their PAA, pH 3 half-cell series G1 and S1, independently of the SHC data in [F07](../next/). Salt, solvents and other additives differ alongside FEC concentration. The original study did not use the proposed fixture.

| Result from published figures | S1 | G1 |
|---|---:|---:|
| Relative rebound, minimum to later peak | 23.7% | 14.0% |
| Discharge at cycle 100, mAh/g Si | 916 | 402 |
| Discharge summed over 5–100, Ah/g Si | 135.11 | 146.21 |
| Cycle 20 low/high window charge ratio | 0.148 | 0.434 |
| Ratio with ±8 horizontal pixels and row stress | 0.092–0.273 | 0.334–0.501 |

The cumulative ranking is sensitive to normalization and wider tracing errors. See [thresholds](throughput_thresholds.csv). Comparing spectra across two formulations on one cycle cannot attribute the later rebound to a specific process.

## A bound on common spectral shape

In Fig. 4b, use the magnitude of negative differential capacity. Integrate by equal-width rectangular sums over approximately 0.13–0.17 V and 0.206–0.245 V vs Li/Li⁺. If all that differs is a positive multiplier on a common curve, the ratio $R=A/B$ of those two areas must agree. Mass, vertical scale and common spacing cancel. A population changing selectively, e.g. preferential recovery of smaller particles, need not obey this rule.

Convert to low-window share $p=R/(1+R)$. If both normalized two-bin spectra contain at least $1-f$ of a shared distribution, then their share difference is at most $f$. Conversely a shared component obtained by taking the binwise minima has mass $1-|p_1-p_2|$. Hence the smallest nonshared fraction allowed by the ranges here is $\max(0,p_{G1,\min}-p_{S1,\max})$. At ±8 pixels it is **3.62%** of the charge normalized within these windows. At ±9 it is 1.64%. At ±10 the interval test is inconclusive. This quantity is neither an electrode mass fraction nor the fraction of silicon repaired.

## Reproducible extraction and limits

In the 708 × 492 image, zero-based coordinates from the upper left, panel b spans about 277 pixels per 0.5 V with 0 V near column 403. Use [median trace rows](spectra.csv) relative to row 86, columns 476–497 and 517–538 inclusive. In rows 87–187 the black mask requires R < 125, G < 115, B < 120 and R−G < 70. The red mask requires R−G > 90 and R > 130. S1 is obscured at columns 530–532. Use central row 169 there and allow rows 150–186 in the stress analysis. For all other columns allow ±2 rows independently on the median centers, truncating negative magnitudes at zero. Each trace may shift rigidly and independently by up to the listed integer columns. The shift is common to both windows of a trace. At fractional shifts via linear interpolation of the two sums, ratios stay between adjacent ratios because both denominators are positive.

The windows and stress ranges were chosen after seeing the curves. They do not quantify cell-to-cell variation, an arbitrary baseline correction, peak broadening, nonlinear voltage shifts or the original differentiation noise. In a new study lock windows, reference electrode calibration, temperature, current and derivative processing before unblinding. Direct coulomb counting across the windows avoids numerical differentiation. Test for comparable effects across lots and at multiple cycle ages. Preserve all exclusions and validate masked regions from raw data.

## Source and replay

C. E. L. Foss et al., [Scientific Reports (2020)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7413325/), Figs. 2a, 3a and 4b. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adapted by digitizing, integrating and comparing profiles. No endorsement implied. Use Python 3.11+, NumPy and Pillow for optional source replay.

~~~sh
python3 -B test_prototype.py -v
export FOSS_SOURCE=$(mktemp -d)
base=https://pmc-oa-opendata.s3.amazonaws.com/PMC7413325.1
curl -fsSL "$base/PMC7413325.1.xml" -o "$FOSS_SOURCE/foss.xml"
for i in 2 3 4; do
  name=foss$i
  if [ "$i" = 4 ]; then name=foss; fi
  curl -fsSL "$base/41598_2020_70001_Fig$i""_HTML.jpg" -o "$FOSS_SOURCE/$name.jpg" || exit 1
done
python3 -B test_prototype.py -v
~~~

To regenerate from verified source files in this folder run the following.

~~~sh
python3 -B contrast.py --source "$FOSS_SOURCE"
python3 -B throughput.py --source "$FOSS_SOURCE" --write
~~~
