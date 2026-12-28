# Pairing positive and negative voltage records

[Summary](README.md) · [Sources](sources.md) · [Data model](pair.py) · [Multiple positives](proof.md) · [Full-cell challenge](cycling.md)

## Voltage and mass accounting

Use a square centimeter of positive face as the unit. Let $P(x)$ be a measured positive discharge potential at $x$ mAh per gram of active oxide. Let $N(q)$ denote a measured negative delithiation potential at $q$ mAh/cm². Both use the Li scale. For positive loading $m$ mg/cm², profile shifts $d_p,d_n$, negative charge scale $s$ and additional loss $\ell\ge0$ compute

$$
V(q;m)=P(1000q/m)+d_p-N(q/s)-d_n-\ell.
$$

Start each profile at the onset of discharge. Stop at the **first** cutoff or the end of either measured trace. For a charge budget, stop even earlier if necessary. A constant loss affects both the integral and the first cutoff. No extrapolation supplies missing positive charge. The model grants that charging to the separate source states was possible in the paired device. Terminal and electrode-specific charge limits are crucial unknowns.

[Digitized inputs](profiles.csv) use linear interpolation. Positive traces are monotone as reconstructed in the [source study](../positive/). Two negative plots have small local reversals. For readings $v_i$, use a lower nondecreasing sequence $\min_{j\ge i}v_j$ and upper sequence $\max_{j\le i}v_j$. Take their average for the baseline. The widest difference is 42 mV. Vary the choice in [perturb.csv](perturb.csv). A uniform shift of −59.86 mV on undoped O2 brings its integrated mean to the printed 3.56 V, changing its endpoints. We also use the unshifted line. Al and Mo retain their digitized potentials.

Integrate the piecewise affine voltage by exact segment trapezoids to the stop, in floating point. Energy $E=\int V\,dq$ is in mWh/cm². Model dry stack mass in mg/cm² as

$$
M=m/\phi+C+A(B+S+1000\gamma L/k).
$$

Here $\phi$ is active oxide fraction, $B$ is negative composite mass per negative area, $S$ separator mass per separator area, $L$ external dose in mAh per negative cm², and $\gamma$ grams carried per stoichiometric gram of Li. Use $\gamma=1$ and $k=3861.885$ mAh/g Li. Charge transferred from the positive contributes no additional initial mass. A consumable donor with a retained carrier or side products can cost more. Assume the entire negative including overhang is treated. Only overlap contributes capacity. [Mass references](../sources.md)

* $A=1.0608$ for the extended negative and separator, $C=5.0052$ mg/cm² for half a 15 µm Al foil and 23/44 of the extended 6 µm Cu foil. The model counts 44 positive faces with shared foils.
* $S=3.28$ for 20 µm Li₆PS₅Cl at 1.64 g/cm³. Alternatives include a **measured** 7.9 mg/cm² membrane from another chemistry. $\phi=1.5/1.762$ uses the original dry positive recipe as an optimistic reference. Test the inactive share independently.
* If hardware takes share $h$ of final mass, predicted specific energy is $1000(1-h)E/M$. Use $h=0.1$ unless stated. [A separate pressure calculation](pressure/) reserves the packaging allowance first, then asks whether pressure hardware can also fit in the remaining mass.

## Preserving both measured inputs

[Wang's pretreated Si](art/) has 2.3 mg Si/cm² at 99.9 wt% Si. Grant a 4 mAh/cm² initial dose and set positive loading by $m=1000I/a$, with observed electrical input $I=3.81538$ mAh/cm² and measured positive extraction $a$ in mAh/g. The untreated comparison uses zero dose and $I=7.42574$ mAh/cm². This avoids changing the total input to the negative when selecting the positive. Treatments differ physically. Using the same transferred curves at new current density and pressure, or at a substantially different loading, requires a test.

For Al, with $a=170.7474$, the positive weighs 22.3452 mg active/cm², several times the nominal 6 mg/cm² in the source. At 2 V return with $q\le I$, the integral is 13.7660 mWh/cm². Total mass including 10% hardware is 42.5265 mg/cm². Positive potential $P(a)=2.9290$ V vs Li and negative potential $N(I)=0.4687$ leave about 2.4604 V at that point. A 2.4 V cutoff would still permit all of $I$ on these traces. The [untreated comparison](matched.csv) requires 43.49 mg active/cm² and delivers only 298.04 Wh/kg on the same assumptions. This comparison confounds preparation history, electrode loading and composition.

Let $G$ be both coatings, including external lithium and overhang, $F$ the other dry layers. A deliberately favorable rescaling multiplies both coatings and both charge profiles by $\tau$ and leaves the other layers unchanged. At target $J$,

$$
J\le \frac{1000(1-h)\tau E}{F+\tau G}
\quad\Rightarrow\quad
\tau\ge \frac{F}{1000(1-h)E/J-G}.
$$

A nonpositive denominator rules out any finite loading for $F>0$. [loadings.csv](loadings.csv) gives 16.47 mg/cm² minimum oxide in the Al case at 2 V and 85.13 wt%, with **201.82 Wh/kg** at 6 mg/cm². At 75 wt% the minimum rises to 23.81 mg/cm². The scaling grants invariant utilization, voltage and kinetics. The [loading comparison](loading/) uses actual high-loading positives.

## What if formation uses two sources?

Switch to [Kitaba's measured Si profiles](cycling.md) and Sugiyama's **undoped** oxide. Let $I=ma/1000$ with $a=151.869$ mAh/g and $L=6-I\ge0$. Split one lithiation into external preparation $L$ and charge from the positive $I$. This makes $m$ a free design variable without extrapolating the total input to Si. The source used a single input. Equal totals need not give equivalent states, as the [history controls](art/) illustrate. All results below are conditional on this transfer.

| Negative | First Wh/kg at 15.3235 mg/cm² | At 22.93 mg/cm² | Best first Wh/kg | One loading near the best |
|---|---:|---:|---:|---:|
| Plain Si | **309.34** | 300.93 | 316.34 | 17.93 |
| Si and sulfide | 300.69 | **331.96** | **332.49** | 22.63 |
| Si, sulfide and FG | 295.68 | 318.74 | 320.02 | 21.47 |

The simpler negative wins at the smaller loading because less inactive mass is paid. The additional return from sulfide becomes useful at higher loading. The [optimized table](optimized.csv) uses 2 V, the shifted positive and a 3.28 mg/cm² membrane for this comparison. Substituting a measured membrane mass of 7.9 gives a best Si–sulfide first discharge of only **296.13 Wh/kg**. The [sensitivity table](perturb.csv) shows a decline to 291.80 at 22.93 if negative return capacity is scaled to 90%, negative potential raised by 50 mV and 100 mV extra drop imposed.

At $m=22.93$ the Si–sulfide cell uses $L=2.518$ and $I=3.482$. It could give back 4.483 mAh/cm² and 14.694 mWh/cm² in a stack of total mass 44.266 mg/cm². Raising the stop from 2 to 2.4 or 3 V drops 331.96 to 288.11 or 264.43 Wh/kg. A hypothetical bypassed converter drawing only on the low-voltage tail would have 2.989 mWh/cm² to work with below 3 V. At 95% conversion efficiency at most 4.218 additional mg/cm² fit a 300 target. [converter.csv](converter.csv) grants lossless direct delivery on the upper segment and the exact same battery current profile. [F19](../../../../oxygen/validation/transition/) explains why this is difficult to realize.

### Repetition

Suppose each subsequent cycle has the same upper voltage versus return as the first and no greater accessible discharge extent. Give the first input $I$, later inputs at most $bI$ with $b\ge1$. Credit all spare Li and up to one Li per undoped positive formula unit after cycling. In a closed cell with no additional sources, cumulative excess output over input is bounded by $R=\min(L,85.77054m/1000)$. Use only the active overlap. Then

$$
\bar q_n \le \frac{I+(n-1)bI+R}{n},\qquad
\bar E_n\le E(\min(q_{\rm stop},\bar q_{\rm bound})).
$$

The energy primitive is concave because terminal voltage decreases. The second inequality follows by Jensen's inequality and monotonicity up to cutoff. It is an upper bound even if the average cannot be realized and even if the actual first return spends more of the reserve. Net supply from sacrificial constituents, a different end occupancy, more subsequent input or a higher later discharge envelope can invalidate these assumptions.

At 22.93 mg/cm², 300 Wh/kg requires a mean return of at least 3.82247. At $b=1$, $R=1.96672$ permits **at most five** such discharges, even measured as an average. At 100 discharges the bound drops to 282.85 and ultimately to 281.70 Wh/kg. The required later inputs for 100 cycles are at least 1.093 times the initial positive supply on average. Letting them rise 10% avoids this particular rejection. [service.csv](service.csv) · [ceilings.csv](ceilings.csv) uses zero for the infinite horizon. The factor column in the service table is an algebraic minimum before imposing $b\ge1$.

### Continuous loading search

[Model.optimize](pair.py) maximizes energy divided by mass. At fixed delivered $q$ increasing $m$ raises or preserves positive potential and supplies at least the previous available quantity. The extra restriction in the repeated case also grows or stays constant, since its two branches have nonnegative slopes for $b\ge1$. Energy is therefore nondecreasing. Mass is affine in $m$, including the falling dose. For each interval use right-end energy and the smaller endpoint mass as an upper bound. Evaluate the midpoint of the most promising interval and bisect until no upper bound exceeds the best computed value by 0.02 Wh/kg. Numerical comparisons use double precision. A near-best loading need not be unique.

Optimizing the 100-discharge ceiling with $b=1$ gives 307.34 Wh/kg near 32.47 mg/cm². A 100 mV loss brings even the optimized upper bound below **298.35 Wh/kg**. Those high loadings are extrapolations. The 22.93 mg/cm² comparison uses a real NMC loading with a substituted oxide, with no claim that this oxide can reach the implied utilization.
