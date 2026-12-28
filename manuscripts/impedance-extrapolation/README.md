# What do two complex impedance readings imply at a higher frequency?

**C85–86 · 28 December 2026 · Theory and within-sweep checks**

[Plan and post hoc addendum](PLAN.md) · [Code](../../projects/charging/scripts/impedance_extrapolation.py) · [Checks](../../projects/charging/tests/test_impedance_extrapolation.py)

**In every one of 196 HAKADI sweeps, a real-only extrapolation bound fails while the measured real part is still positive**, even allowing ±0.1 mΩ per reading. Two imaginary inputs can tighten the admissible range at lower frequencies. We derive both sharp endpoints without imposing a fastest relaxation or a known lead inductance. The frequency scan was added after inspecting the primary 100 kHz failure.

## C85 · A finite-frequency target

At frequencies $f_1<f_2<F$, given the two lower complex readings, find the sharp range of $\Re Z(F)$. High-frequency resistance is difficult to identify because arbitrarily fast relaxation can mimic a resistor on a finite band. A finite target avoids prescribing an inaccessible high-frequency limit.

Rescale frequency to $s=f/F$. Consider a nonnegative distribution of parallel RC relaxations in series with a resistor, a lead inductance and a blocking capacitance,

$$
Z(s)=R+i s L+D/(i s)+\int_{t>0}\frac{d\mu(t)}{t+i s}.
$$

All coefficients and the measure are nonnegative. They absorb frequency units, including $2\pi F$. Allow arbitrary finite rates and arbitrarily large $L$, assuming the displayed impedances converge. Here $L$ is the scaled coefficient, in impedance units. This class is narrower than all passive circuits. In particular it imposes frequency-independent series resistance and inductance. The calculation uses classical moment bounds by polynomial majorants, as in Bertsimas & Popescu, [*Optimal Inequalities in Probability Theory*](https://doi.org/10.1137/S1052623401399903) (2005). See also the positive relaxation construction in [C65–66](../optical-relaxation/). Priority for the special formulas below has not been assessed.

### Feasibility of the two inputs

Write $u=f_1/F$, $v=f_2/F$, $a=u^2$, $b=v^2$. Put $A_j=\Re Z(s_j)$ and $B_j=-\Im Z(s_j)/s_j$, where $s_1=u,s_2=v,s_3=1$. Define

$$
q=\frac{B_1-B_2}{b-a},\quad p=\frac{A_1-A_2}{b-a},\quad
\ell=\frac{bB_2-aB_1}{b-a},\quad k=A_2-ap .
$$

Divide $\mu+D\delta_0$ by $(t^2+a)(t^2+b)$ to get a measure $\nu$. Its zeroth through third moments are $q,p,\ell+L,k-R$. Thus two exact complex readings are compatible **if and only if**

$$
q,p,k\ge0,\qquad p^3\le q^2 k,\qquad (\ell_+)^2\le p k .
$$

Necessity follows from Jensen and Cauchy–Schwarz. For $p>0$, put mass $p/t_*$ at $t_*=\sqrt{k/p}$ and the remaining mass $q-p/t_*$ at zero. Take $R=0$ and $L=\sqrt{pk}-\ell$. Multiplying back by the two factors recovers the physical spectrum, with any zero atom assigned to $D$. For $p=0$ use only the zero atom, $R=k$, $L=-\ell$, and $A_3=A_2$.

### Lower endpoint, elementary upper bounds and the role of phase

For $p>0$ set $d=(A_2-A_3)/(1-b)$ and $h(t)=t/(1+t^2)$. Then

$$
d=\int t\frac{t^2+a}{t^2+1}\,d\nu=p-(1-a)\int h\,d\nu.
$$

Weighting by $t\,d\nu/p$, the mean of $t^2$ is at most $k/p$. Concavity and monotonicity of $(x+a)/(x+1)$ give $d\le pA_2/(A_2+(1-a)p)$, attained by the previous two-atom construction. Equivalently,

$$
A_3\ \ge\ \frac{(b-a) A_1 A_2}{(1-a)A_1-(1-b)A_2}.
$$

This sharp lower bound uses **only real readings** once the inputs are compatible. Conversely $d\ge ap$, sharp as an infimum with just the real inputs by taking the positive rate toward zero. This gives the real-only upper endpoint. Monotonicity alone gives $0\le A_3\le A_2$.

Now normalize $\nu$ by $q$, and put $m=p/q$, $l=\ell/q$, $K=k/q$. A quick upper bound for $A_3$ uses $E h\le h(\min(m,1))$, by concavity up to one and the global maximum there. This is sharp given just mass and mean, allowing a limiting high rate when $m>1$. It eliminates $L$ completely. The full bound next retains the restrictions from $R,L\ge0$.

### Exact maximum of $E h$, hence of $A_3$

The normalized first moment is $m$, the second at least $l$ and third at most $K$. If $K=m^3$, the distribution is forced to a single point. If $m\le1$ and $l\le m^2$, the point mass at $m$ attains the quick bound. Otherwise choose a second moment $w$ as follows.

1. Start with $w=\max(l,m^2)$. For $w>m^2$ set $S=(K-mw)/(w-m^2)$ and $P=mS-w$. Use the right limit at $m^2$.
2. If $P>1$ and $P(P-1)>S^2$, increase $w$ until equality. There is one such crossing. Indeed $P(P-1)/S^2=(m-w/S)^2(1-1/P)$ decreases to zero as $P$ decreases to one. Its right limit at $m^2$ is $m^2$. Here $S$ decreases and $P$ reaches zero by $w=\sqrt{mK}$.
3. If instead $P\le1$, reset $P=1$, $S=(K+m)/w$ and permit an additional atom at zero.

Without the additional atom use the two roots of $t^2-St+P$ with weights giving mean $m$. They are positive and straddle $m$ since $m^2-Sm+P=m^2-w<0$. The recursion gives second moment $w$ and third $K$. With the additional atom the two roots straddle $w/m$, because $w^2\le mK$. Assign weights proportional to the probabilities giving that mean, divided by their positive rates and multiplied by $m$. Their sum is $mS-w\le1$ by the reset condition. Place the remainder at zero. The repeated-root case uses mass $m$ at one. The resulting expectations are respectively

$$
E h=\frac{SP+(1-P)m}{S^2+(1-P)^2},\qquad E h=m-w/S .
$$

**Certificate.** Put $D_0=S^2-(P-1)^2>0$, $z=2(P-1)S/D_0$, $M=D_0+2z(P-1)S$. The following function is a cubic polynomial, by cancellation at $t=\pm i$.

$$
J(t)=h(t)+\frac{(t+z)(t^2-St+P)^2}{M(1+t^2)}.
$$

It majorizes $h$ on $[0,\infty)$ with equality on the support. Its cubic coefficient is positive and its quadratic coefficient $(z-2S)/M\le0$ by $P(P-1)\le S^2$. When the second-moment constraint is slack the coefficient vanishes. Thus the constructed distribution maximizes $E h$. The upper endpoint is $A_2-(1-b)[p-(1-a)q E h]$. Convex combinations attain every intermediate real target.

The code uses rationals from shortest decimal strings. At an irrational crossing it bisects toward equality on the side with nonpositive quadratic coefficient. An attainable expectation and a majorant bound using $l,K$ differ by at most $10^{-14}$ in normalized expectation. The CSV records the corresponding largest impedance gap. Analysis stops if a target lies inside the unresolved gap.

### Independent absolute errors

Each component $A_1,\Im Z_1,A_2,\Im Z_2,A_3$ can move by up to $e$. For a necessary linear inequality $c\cdot y\ge0$ in these five readings, exclude when $c\cdot y+e\|c\|_1<0$. Combine coefficients **before** taking absolute values. All contrasts are chosen from input readings only. In addition to signs, the input checks use $K$-type moment bounds in unnormalized form,

$$
k-3x^2p+2x^3q\ge0,\qquad k-2x\ell+x^2p\ge0\qquad (x\ge0),
$$

from $(t-x)^2(t+2x)$ and $t(t-x)^2$. For the target, test $ap\le d\le p$, the tangent inequality $d\le(1-s)^2p+s^2 A_2/(1-a)$ for $s\in[0,1]$, and $d\ge p-(1-a)\sum_j J_j(q,p,\ell,k)_j$ from the majorants. Also evaluate the real-only lower endpoint at $A_1+e$ and $\max(0,A_2-e)$, since it decreases in its first argument and increases in its second. Compare against $A_3+e$. These are rigorous exclusions. At nonzero error a pass is inconclusive since different contrasts can favor different perturbations.

## C86 · What happens in the archive?

M. Rehm, M. Fischer, M. Rubio-Gomez, M. Schütte, D. U. Sauer and A. Jossen, [*Comparing the electrical performance of commercial sodium-ion and lithium-iron-phosphate batteries*](https://doi.org/10.1016/j.jpowsour.2025.236290) (2025), [TUM measurements](https://doi.org/10.14459/2024mp1762675), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We extracted the GEIS_RDC spectra, computed new intervals and aggregated the comparisons. These are our model checks. They need not reflect the authors' use of the data.

Use all GEIS_raw sweeps, three recorded serials per model. The main set spans 10, 20, 25, 30, 35 and 45 °C and eleven stated charge levels. HAKADI has 196 available sweeps out of 198, CY and HAIDI 198 each. The high-energy HAKADI and high-power CY models are sodium-ion. HAIDI is lithium iron phosphate. The CY export has 66 additional sweeps under labels x_10_GC and x0_GC, interpreted as likely −10 and 0 °C but absent from the source README's temperature list. We retain them as CY_extra. Seven HAIDI sweeps lack a point near 0.04 Hz, outside the selected bands.

For each nominal target $F_0$ take the closest log-frequency records to $F_0/10,F_0/\sqrt{10},F_0$, all within a factor 1.15. No triplet was skipped. Use actual frequencies and convert Ω to mΩ. Only the two inputs and their frequencies determine the exact interval and all contrast directions. The target imaginary part is unused. These are held-out components of the **same** sweep. The triplets overlap, and each can use a different feasible spectrum.

[Exact intervals and misses](../../projects/charging/results/impedance_extrapolation_exact.csv) · [Robust exclusions](../../projects/charging/results/impedance_extrapolation_robust.csv)

| Nominal target | HAKADI | CY | HAIDI |
|---|---:|---:|---:|
| 1, 10, 100 and 1,000 Hz individually | 0 / 196 | 0 / 198 | 0 / 198 |
| 10 kHz | 0 / 196 | 198 / 198 | 198 / 198 |
| 100 kHz, primary | 196 / 196 | 198 / 198 | 198 / 198 |

Entries are excluded triplets / available triplets. Counts are identical for exact inputs and all three absolute error scenarios, ±0.01, ±0.1 and ±1 mΩ per component. The CY extra subset follows the main CY pattern. The point at which a test fails matters.

* At 100 kHz every CY and HAIDI input pair already has **rising** real impedance, even after allowing ±1 mΩ. In HAKADI the two inputs are compatible but every target is negative. The nominal 100 kHz check therefore fails for elementary reasons across the entire set.
* At 10 kHz all CY pairs are compatible and the higher target rises too far. Of 198 HAIDI input pairs, 33 fail exactly and the remaining 165 miss high. At ±0.1 or ±1 mΩ none of the HAIDI inputs is separately excluded, but every target rise still violates the model.
* At 10 Hz the median admissible width in HAKADI falls from **29.09 to 20.27 mΩ** on including the imaginary inputs. For CY it falls from 28.44 to 18.52 and for HAIDI from 9.30 to 8.97 mΩ. The comparisons use the sharp real-only closure and full interval. These intervals can remain wide. The imaginary channels add no exclusions on the six nominal targets.

### Does the model fail before a negative real reading?

The HAKADI sign result motivated a [retrospective scan](../../projects/charging/results/impedance_extrapolation_transition.csv) fixing the same nominal 10 and 31.6 kHz input pair and testing **every** higher recorded real part in ascending frequency order. Require each observed target to exceed the error allowance. Stop counting before the first one whose lower endpoint reaches zero. CY and HAIDI already fail the input checks.

[First exclusions](../../projects/charging/results/impedance_extrapolation_onset.csv). At ±0.1 mΩ, **all 196 HAKADI sweeps** violate the real-only lower bound while still strictly positive. The median first exclusion is 73.35 kHz, with range 58.78–85.64 kHz. The three serials contribute 66, 64 and 66 such sweeps. No simple decreasing-slope check $0\le d\le p$ alone accounts for these positive-target failures at this allowance. Raising the allowance to ±1 mΩ leaves **74 of 196** with a certified positive-target failure.

## Decision and limits

Separate instrument and fixture effects from cell behavior before using these high bands for series resistance estimates. Frequency-dependent lead losses, non-RC dynamics, shifts in operating point, compensation and calibration all warrant scrutiny. The exclusions cannot identify the cause. They apply to the exported readings under the stated class and budgets. They do not invalidate general passive models. Passing every lower triplet separately does not establish one global spectrum. Error scenarios lack independent calibration, and serial count limits population inference. A next check needs independently calibrated complex uncertainty and transfer to new serials and fixtures.

## Replay

Download the three GEIS_RDC MATLAB files from the linked archive into one directory. The [shared reader](../../projects/charging/scripts/rehm_impedance.py) pins file names, SHA-256 hashes, table structure and labels. Use Python 3.11+, NumPy, SciPy and h5py. Only the standard library is required for the offline tests. With REHM_GEIS set, tests add a full replay and eight independent linear programs over direct complex impedances, using a 5,000-rate grid on four synthetic examples. The gridded LP is a numerical check. The derivation and certified endpoint comparisons do not depend on a rate grid.

~~~sh
python3 -B projects/charging/tests/test_impedance_extrapolation.py
export REHM_GEIS=/path/to/GEIS_RDC
python3 -B projects/charging/scripts/impedance_extrapolation.py --root "$REHM_GEIS"
python3 -B projects/charging/tests/test_impedance_extrapolation.py
~~~

The script checks all four CSVs byte for byte. Add the write flag only to regenerate. The exact table separates input failures and target misses, the robust table lists further exclusions among remaining inputs, and the scan tables record frequency ranges, ordinals and per-sweep counts. The labels in the transition table apply input, negative, slope, stronger real, then full complex tests in that order.
