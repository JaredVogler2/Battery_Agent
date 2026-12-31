# Can a finite electrical test reject a twentyfold change in particle resistance?

C103–105, C107 · 28 December 2026 · [Proof](proof.md) · [Exact calculations](../../projects/charging/scripts/contact_band.py) · [Checks](../../projects/charging/tests/test_contact_band.py) · [Earlier optical ambiguity](../contact-identification/)

**A particle could appear to charge differently after drying because the series resistance changed or because other electrical processes hide part of the resistance.** The published optical amplitudes alone permit both possibilities. We derived a way to challenge a large resistance change using the imaginary component of impedance at two finite frequencies. This result was developed after reading the earlier studies. No new particle was measured.

**[Sharper result for any finite total strength](dispersion/)** · At a true $J(10)/J(0.001)$ no larger than four, the smallest compatible slow-to-fast capacitance ratio is between **1519.469 and 1519.46944**. With the measured ratio at most four and 2% errors the interval becomes 1402.57 to 1402.571. These are conditional predictions. The new proof uses four intervals of unknown response direction and no frequency grid.

**[31 December manuscript and supplement](../particle-resistance/)** · For the 0.05 to 10 Hz window, the corresponding bounds on the infimum are 1383.71 to 1383.73 with exact readings and 1285.38 to 1285.40 with 2% endpoint errors. [Examples and proof files](../particle-resistance/certificates/)

## What to measure

Take the same two states of one Prussian blue particle as [Niu et al.](https://doi.org/10.1038/s41467-022-30058-4), Supplementary Figure 19. Use the [common passive storage model](../contact-identification/) with an independent optical gain in each condition. The published data are 16 **amplitudes** per condition. Allow error up to 5% of each condition's measured peak. This allowance is a sensitivity assumption. It has no measured confidence level.

Define $J(f)=-f\,\operatorname{Im} Z(if)$ with frequency in Hz. This is the negative imaginary part of electrical impedance multiplied by frequency. The same scale must be used throughout. It cancels from the ratios. First check that $J$ agrees between conditions and that linear response, background subtraction and particle isolation are credible. Different $J$ values beyond uncertainty would challenge this whole model.

**C103.** Suppose the weak-contact resistance is at least twenty times the enhanced-contact resistance. If all additional passive relaxation rates are at most 10 Hz, the ratio $J(10)/J(0.001)$ must exceed **7.15**. There is no minimum rate. A feasible model gives **7.19238** rounded up. The [previous limit](../contact-identification/#c75--what-do-the-amplitudes-alone-require) referred to zero and infinite frequency. Its subsequent finite test needed a lower rate limit as well.

| Low frequency L | High frequency H | Maximum mode rate | Required $J(H)/J(L)$ | Measured ratio below this excludes the hypothesis at ±2% per reading |
|---:|---:|---:|---:|---:|
| 0.01 Hz | 10 Hz | 10 Hz | >5.40 | 5.188 |
| 0.005 Hz | 10 Hz | 10 Hz | >6.70 | 6.437 |
| 0.001 Hz | 10 Hz | 10 Hz | >7.15 | 6.869 |
| 0.001 Hz | 10 Hz | 100 Hz | >3.60 | 3.458 |

For bounded relative error the measured floor is the true floor times $0.98/1.02$. Displayed decision thresholds are rounded down. A low frequency of 0.001 Hz costs 1,000 s per cycle and extends beyond the optical study. Particle drift, measurement duration and incomplete access to modes above the instrument band can defeat this comparison. Neither the 10 Hz nor the 100 Hz rate ceiling has been measured. A scan ending at 10 Hz does not establish a 10 Hz material ceiling.

**C104.** A second test permits arbitrarily fast and slow modes. Let $G(10)$ be the real impedance at 10 Hz from the common relaxation processes alone. In either state this equals the real part of the impedance less that state's limiting series resistance. Then at a ratio of twenty or more,

$$
 \frac{J(10)+3\,\mathrm{Hz}\,G(10)}{J(0.001)}>7.25 .
$$

This holds even for positive spectra of infinite total mass with finite impedance. Thus if $J(10)/J(0.001)\le4$, the hidden real contribution $G(10)/J(0.001)$ must exceed $3.25/3$ seconds. If an independent measurement instead establishes $G(10)/J(0.001)\le0.05$ seconds, the required $J$ ratio exceeds **7.10**. Account for errors in both bounds before comparison. This version needs an independent constraint on the fast contribution. Reading the terminal real part as the intrinsic resistance silently assumes away the uncertainty. [All eight exact tests](../../projects/charging/results/contact_band.csv)

**C105.** Without either type of control a large change can hide in the fast response. A twentyfold explanation fits all 32 optical amplitudes and gives a ratio of only **1.001295**. With faster modes it can approach one. A much simpler 3.6-fold explanation with no extra modes gives exactly one. The [examples](../../projects/charging/results/contact_band_examples.csv) use idealized circuits. There is no measurement of the proposed fast mode. The impossibility uses finite-band errors and the absence of a rate or strength cap.

**C107.** Instead of limiting rates, suppose there is a finite total amount of relaxation strength. Let $P=C_s(0^+)/C_s(\infty)$ be the ratio of slow to fast effective series capacitance and $d=J(10)/J(0.001)$. Under the twentyfold interpretation the following two inequalities hold simultaneously.

$$
 d+0.015(P-1)>7.265,\qquad d+0.010(P-1)>6.35.
$$

If an independent constraint gives $P\le11$, then $d>7.115$ even when modes can be arbitrarily fast or slow. A verified upper bound $d\le4$ would require **$P>236$** by the second inequality. A finite sweep cannot by itself justify an upper bound on $P$. These are ratios of effective series capacitance for one circuit. They say nothing about an increase in cell capacity or stored energy. [Derivation](proof.md#6-trade-a-finite-strength-budget-against-dispersion) · [Four sign checks](../../projects/charging/results/contact_band_strength.csv)

**[C108 · Independent check and additional tests](../../research/novelty/contact.md)**. Exact rational interpolation on different coordinates confirms all of the earlier bounds. At $d\le4$, modes above 40 Hz alone require more than 240 units of strength per $J(0.001)$, which implies $P>241$. The added tests also treat what 100 and 500 Hz measurements can tell us and why an independent constraint on unobserved modes matters.

## What is potentially new?

The authors supplied the experimental system and interpretation. [Passive impedance interpolation](https://arxiv.org/abs/2101.02775), [distributions of diffusion times](https://scispace.com/papers/electrochemical-impedance-imaging-via-the-distribution-of-2etwfaef8o?utm_source=chatgpt&utm_medium=tool) and the [classical rational derivative inequality](../contact-identification/bounds.md#relation-to-a-classical-derivative-inequality) are prior work. The research candidate here is a quantitative implication from **amplitude intervals to measured finite-frequency dispersion** with no slow-rate cutoff, and an alternative bound trading it against unresolved real impedance. We use an explicit nonnegative function to enforce the tested inequality on a continuous spectrum. The method can be checked without recovering that spectrum. The bounds are sufficient and have no optimality or priority claim.

The next experiment should freeze the expected optical and electrical errors on independent calibration data. Repeat on particles from separate preparations. Record amplitude, phase, impedance, instrument limits and the high-frequency reference. Report failures of the shared-storage assumption and all exclusions. A ratio above a bound does not establish a twentyfold change. If two physically distinct particles give the same readings, this single-particle argument does not transfer automatically.

## Source and replay

Ben Niu et al., *Nature Communications* **13**, 2316 (2022), [source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls), Supplementary Figure19, C2:D17 and F2:G17. [Normalized data](../../projects/charging/results/contact_band_amplitudes.csv) adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We took the shortest decimal representations of the decoded numbers, divided amplitudes by each arm's maximum and expressed the results as fractions. The source hash and sheet checks are in the [shared reader](../../projects/charging/scripts/optical_controls.py). These rational values support reproducible calculations. Their digits do not represent laboratory precision.

From the repository root, Python 3.11+ with the standard library. The last command additionally uses xlrd 2.0.1 and the original workbook.

~~~sh
python3 -B projects/charging/scripts/contact_band.py
python3 -B projects/charging/tests/test_contact_band.py -v
python3 -B projects/charging/scripts/contact_band.py --source niu.xls
~~~
