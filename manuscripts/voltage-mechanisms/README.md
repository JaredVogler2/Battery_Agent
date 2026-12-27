# Can temperature and past current explain four anomalous battery rests?

**Working paper · C17–C19 · 27 December 2026**

[Retrospective plan](../../projects/charging/MECHANISMS_PLAN.md) · [Original discrepancies](../voltage-compatibility/) · [Reproduce](../../projects/charging/REPRODUCE.md#temperature-and-current-history) · [Source history](../../projects/charging/SOURCES.md)

## Abstract

Four of 248 historical rests resisted a model of battery voltage as a constant plus nonnegative exponential decays at an assumed ±0.1 mV reading error. We asked whether a linear temperature correction or the order of preceding currents could explain them. **A constant coefficient multiplying the logged temperature fails on all four**, even if the coefficient can take any real value and differ between rests. Two failures are sensitive to small independent changes in temperature readings. Two January records still require more than 0.15 mV per reading when temperatures may shift by ±0.1 °C and the absolute coefficient is at most 1 mV/°C.

In a linear model starting unpolarized, each recorded current history produces a nonnegative response at rest onset for every positive time constant in these four cases. Earlier discharges alone therefore cannot supply the opposite sign needed to evade the original bound. That sign property does not hold throughout the archive. Our results concern specified signal models and recorded inputs. They do not establish the cause of the discrepancies.

![Minimum voltage tolerance before and after linear temperature adjustment and sensitivity by assumed temperature error and coefficient limit](../../projects/charging/results/temperature.svg)

**Figure 1.** Left, lower bounds on the smallest uniform voltage error required by each model. Right, whether an admissible fit exists when temperature can shift separately at each sample. The offset and slope limits are hypothetical. See [all 52 checks](../../projects/charging/results/temperature_limits.csv).

## 1. Observations and comparisons

We reused the seven [January and April files](../../projects/charging/SOURCES.md#april-pulse-records) and the 248 records from C14. Each of 7,438 voltage samples has a temperature at the same logged instant. We knew which rests failed, their voltage curves and the earlier charge audits. The [plan](../../projects/charging/MECHANISMS_PLAN.md) preceded the temperature fits and current sign tests. The combined initial-state and temperature calculation in Section 5 is exploratory.

| ID | File | Position | Mean pulse current (A) | Temperature at 2 min (°C) | Change by hour (°C) | Range (°C) |
|---:|---|---:|---:|---:|---:|---:|
| 18 | January CH15 | 1 | 3.961 | 30.098 | −0.342 | 0.383 |
| 52 | January CH16 | 1 | 3.959 | 30.267 | −0.639 | 0.690 |
| 59 | January CH16 | 9 | 8.799 | 31.138 | −1.145 | 1.527 |
| 230 | April CH33 | 1 | 3.961 | 30.976 | −0.313 | 0.373 |

**Table 1.** Range spans the available two-minute readings through one hour. Change is final minus first temperature. Each preceding charge pulse delivered about 220 mAh. In the first-position cases a separate charge step of about 220 mAh also occurred between the previous discharge and that pulse. Simply associating the preceding discharge with the last pulse misses this extra input. See [pulse and temperature data](../../projects/charging/results/history_context.csv).

All four records belong to the 60-point bin of reconstructed net input. Actual starting inventory and state of charge are uncertain. Among seven rests at the first position in this bin, IDs 52, 18 and 230 had the three largest temperature ranges. At position nine, ID 59 had the largest range of seven. The comparison changes across charge levels. IDs 18, 52 and 230 each had a smaller range than at least one other rest at the same position in their own file. ID 230 fell below all three such peers. The [peer comparisons](../../projects/charging/results/history_peers.csv) include the different pulse rates and histories. CH33 was archived under unused. These selected, dependent observations cannot establish a thermal cause.

The current channel logged zero throughout 7,745 rest rows. Two zero-current records in the preceding rests, IDs 17 and 51, have invalid internal times. They are outside the selected time windows. We use the elapsed time at step end for zero-current intervals. A roughly −90 s step transition discrepancy occurs in a later omitted rest in CH15. The selected samples of the four cases deviate by at most 0.0175 s from the time grid. These checks cannot detect unlogged currents, clock drift shared by channels or sensor offsets. See the [timing audit](../../projects/charging/results/history_issues.csv).

## 2. Temperature as a measured input · C17

At each logged time in seconds consider, in mV,

$$
y_i=b+\sum_j m_j e^{-t_i/\tau_j}+\alpha(T_i-30)+e_i,\quad
m_j\ge0,\quad\tau_j>0,\quad |e_i|\le\delta .
$$

The baseline is free. We impose no total amplitude cap. The temperature reference in °C cancels with the baseline. All observations enter the fit, including the hour. The other 244 records already had feasible curves at $\alpha=0$. We test only the four exceptions. This is a compatibility check using measured temperatures, with no independent forecast validation.

| ID | C14 lower bound (mV) | Minimum error after temperature term (mV) | Example slope (mV/°C) |
|---:|---:|---:|---:|
| 18 | 0.25549 | 0.24916–0.24940 | −1.745 |
| 52 | 0.28486 | 0.27622–0.27632 | −2.656 |
| 59 | 0.11174 | 0.10229–0.10250 | +0.593 |
| 230 | 0.12756 | 0.11105–0.11112 | +1.527 |

**Table 2.** Bounds rounded outward. The slopes belong to example fits and are rounded for display. Uniqueness is unknown. These fits cannot establish an equilibrium entropic coefficient. The fit for ID 59 misses the criterion by only about 0.0024 mV. We cannot establish that voltage or temperature uncertainty was small enough to make that discrepancy physically important.

**Sensitivity.** With an allowed slope magnitude of 1 mV/°C and independent temperature changes up to 0.01 °C at each time, ID 59 becomes compatible. At 0.05 °C, ID 230 also becomes compatible. Even at 0.1 °C the January first-position cases require at least 0.1516 and 0.1802 mV. At 5 mV/°C and 0.05 °C all four admit fits. The larger limits give the model more freedom to absorb errors in either direction. A common temperature offset can always be absorbed into the baseline and has no such effect.

## 3. How the temperature bounds are verified

The [C14 polynomial proof](../voltage-compatibility/) provides contrasts $d$ that vanish on constants and are nonnegative on every positive mixture evaluated at the **actual** times. We use the weights after the timing correction. Apply the contrast to the voltage after subtracting the temperature term. If recorded temperatures are $z_i$ and each true input can differ by at most $\eta$, a necessary condition is

$$
\delta \|d\|_1\ge -d^\top y+\alpha d^\top z-|\alpha|\eta\|d\|_1 .
$$

The right side divided by the norm is a straight line in $|\alpha|$ on each sign branch. Over a finite interval its minimum is at an endpoint. On an infinite branch an increasing line still gives a lower bound at zero. Two lines of opposite slope can be combined with nonnegative weights summing to one so that the slopes cancel. That combination gives a constant lower bound throughout the branch. We use the strongest of these checks and take the weaker of the two sign branches. This proves an exclusion over all real slopes even though the numerical search proposed candidates only within ±5 mV/°C.

Explicit curves supply upper bounds. We subtract a proposed temperature contribution and enclose the fitted curve at each time using integer interval arithmetic. If the largest residual is $R$, independent temperature offsets can reduce the maximum required voltage error to at most $\max(0,R-|\alpha|\eta)$. This is an existence statement about some offsets. We inflate both checks for rounding the recorded input by at most $10^{-7}$ °C. All classifications use the original errors in mV before display rounding.

## 4. Could earlier discharges supply a negative decay? · C18

A positive charge pulse can be preceded by a discharge. In a linear model the discharge can leave residual polarization of the opposite sign. Let $I(u)$ be current, positive on charge, at age $u$ seconds before rest onset. Let $A$ be the time since the start of the file. For a mode with inverse time constant $\lambda>0$ and nonnegative gain, its voltage contribution at rest onset from the recorded current is proportional to

$$
H(\lambda)=\int_0^A e^{-\lambda u}I(u)\,du .
$$

During the rest this contribution decays as $e^{-\lambda t}$. We first assume no initial polarization. With $F(u)=\int_0^u I(v)\,dv$ and $G(u)=\int_0^u F(v)\,dv$, two integrations by parts give

$$
H(\lambda)=e^{-\lambda A}\left[F(A)+\lambda G(A)\right]
+\lambda^2\int_0^A e^{-\lambda u}G(u)\,du .
$$

Nonnegative $F$ suffices. Even if $F$ dips below zero, $G\ge0$ everywhere and $F(A)\ge0$ suffice. If $F(A)<0$, continuity at zero gives a negative response for sufficiently long time constants. This does not establish that such a mode exists in the cell.

**Discrete check.** We start at the beginning of the first logged step, including the initial discharge. This origin differs from the prior net input labels, which start at the first charge pulse. We integrate step times in 0.0001 s ticks. For each interval in a step we use its right current, its left current or the lesser of the two. The first current covers the interval from step start to its timestamp. The last construction is a pointwise lower bound for every interpolation staying between adjacent currents. It covers choices more general than either rectangular convention. Rest duration comes from the final step time. We separately insert positive gaps between steps at zero current.

Current has one sign in each step, so $F$ is monotone there. If a step of duration $D$ starts at backward cumulative value $F_0$, then

$$
2\Delta G=2F_0 D+2\int_0^D t I_{\rm forward}(t)\,dt .
$$

We evaluate the charge and this first moment by exact integer sums on the assumed intervals. We check both endpoints of $G$. When $F$ crosses from negative to positive during the backward traversal, the additional bound $G_{\rm start}+F_0D$ covers an interior minimum. Checking endpoints alone can miss a violation.

| Current representation | Nonnegative by $F$ | Additional cases by $G$ | Negative for long time constants | Open |
|---|---:|---:|---:|---:|
| Right sample | 137 | 49 | 62 | 0 |
| Left sample | 131 | 46 | 71 | 0 |
| All bounded interpolations | 30 | 147 | — | 71 |

**Table 3.** Counts out of 248 rests. The last row certifies a nonnegative response for every interpolation within the assumed envelope. If its lower current fails, the sign for an unknown interpolation is left open. Inserting positive transition gaps does not change any category. See the [history results](../../projects/charging/results/history_signs.csv).

All four C14 exceptions pass the nonnegative sign check for both rectangular conventions **and** the interpolation envelope. For ID 59 the lower envelope has a small negative cumulative minimum of −0.03451 mAh, but its second integral stays nonnegative. Thus every initially unpolarized fixed linear mode with nonnegative gain driven by this current contributes a nonnegative decay. Under the stated assumptions, an earlier discharge cannot explain any of these four exclusions. The result leaves room for changes in parameters, a nonlinear voltage response or unmeasured inputs.

## 5. How much initial polarization would be needed?

Earlier history before the recorded current is unknown. Suppose initial states can have either sign but follow the same fixed exponential law from the file origin. Let $B$ be the sum of magnitudes of all **negative** voltage contributions at that origin. Positive initial contributions cannot reduce a valid C14 contrast. Since recorded current also gives nonnegative contributions in the four cases, a necessary condition for an initial-state explanation alone is

$$
B\sup_{\lambda>0} e^{-A\lambda}\sum_i d_i e^{-\lambda t_i}
\ge -d^\top y-\delta\|d\|_1 .
$$

We bound the supremum from above. For each positive weight use the degree-12 Taylor upper bound on the exponential, and for a negative weight use the degree-11 lower bound before multiplying by that weight. The sign of the Taylor remainder holds for every nonnegative argument. The constant vanishes because the weights sum to zero. Retain only terms with positive coefficients. For a remaining term $c_j\lambda^j$, the maximum after multiplying by $e^{-A\lambda}$ is $c_j[j/(eA)]^j$. Summing these separate maxima, rounding upward and using $2.718<e$ gives a conservative denominator. Time in ticks cancels when forming the ratios. We round elapsed time down to whole seconds and omit gaps.

| ID | Elapsed hours | Minimum negative initial sum (mV) | Using only one quarter of elapsed time (mV) |
|---|---:|---:|---:|
| 18 | 23.16 | 73,121 | 4,476 |
| 52 | 23.15 | 69,492 | 4,204 |
| 59 | 35.74 | 480 | 116 |
| 230 | 24.21 | 4,760 | 1,137 |

**Table 4.** Lower bounds at ±0.1 mV, rounded down to whole mV. The [time sensitivity table](../../projects/charging/results/history_initial.csv) also includes half the elapsed time. Shorter ages deliberately weaken the inequality. They do not reconstruct a different protocol. These large numbers describe a sum of hidden components. They cannot be interpreted as measured cell voltages. The model allows large opposing contributions and a free baseline. We have no independent bound on $B$, so the calculation alone cannot exclude every possible initial state.

**C19 · Joint check, exploratory.** We next allowed both unknown initial modes and an arbitrary constant coefficient on the logged temperature. On each sign branch, take the winning contrast in Section 3 or the nonnegative combination that cancels the slope. Its temperature term, after rounding allowance, cannot weaken the resulting constant lower bound. Use the same combination of contrasts in the initial-state calculation and the weighted sum of norms for the error allowance. Take the smaller required initial sum across the two branches. The [joint results](../../projects/charging/results/temperature_joint.csv) retain the bounds in Table 4 at the displayed precision. This check covers logged temperatures only. Independent temperature deviations, gradients or a lagging response can change that conclusion.

## 6. Relation to prior work and next decisions

[Hentunen et al.](https://doi.org/10.1109/TEC.2014.2318205) use battery pulse relaxation to estimate circuit parameters. The present sign check concerns one restriction of a fixed linear representation. [Giammichele et al.](https://doi.org/10.18280/TI-IJES.652-412) measured an entropic coefficient at different charge levels in a different cylindrical LFP/graphite cell. [Hales and Bulman](https://doi.org/10.1149/1945-7111/ad4918) discuss relaxation following thermal and current changes. [Lin et al.](https://doi.org/10.1109/TCST.2012.2217143) distinguish core and surface temperature. We consulted indexed abstracts and indexed passages for Giammichele et al. We did not transfer a numerical coefficient from these sources. A regression on simultaneous post-pulse voltage and temperature changes cannot by itself measure equilibrium entropy.

**Decisions.** Reject the simple additive temperature explanation on the recorded inputs and the explanation based solely on signed currents in the specified initially unpolarized model. Retain the two first-position January cases for independent review. Use ID 59 and CH33 as sensitivity cases because modest changes to the assumed error model affect them. Check instrument repeatability and thermal lag before attributing discrepancies to material behavior. Test whether a nonlinear relation between an internal state and terminal voltage can explain the early shape across different histories, using separate cells for validation.

This retrospective analysis includes no operating intervention, cell improvement or safety determination. The archive includes [high pulse voltages](../../projects/charging/AGED.md). Never use the records as operating instructions. This AI-assisted working draft requires independent reproduction, human review, source-rights clearance and bibliographic verification before submission. No assessment of patentability or priority has been made.
