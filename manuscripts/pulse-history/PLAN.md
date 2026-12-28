# C91–94 · Can unequal rest explain the cold pulse comparison?

28 December 2026. Exploratory follow-up to [C89–90](../pulse-kinetics/). Before scoring the long discharges we know the earlier 44-case result, the source paper's design and some example traces. Small discharges follow short charge pulses after about 5 s. The larger discharges in the examples follow roughly one hour of rest. Compare the long discharges with one another and explicitly allow residual polarization. The same archive and some of the same cells are reused.

## Planned mathematical test

Consider a passive linear resistance, any positive sum or distribution of parallel RC modes in series, and optional ideal blocking storage. Keep parameters fixed within a pair. Bound the sum of absolute mode voltages at each rest start and the rest current using its recorded magnitude. Bound the active current between samples, including the unknown start gap. Compare cumulative charges backwards from two target times. Derive a conservative response ratio over nonnegative decreasing memory kernels and the largest possible change from an initial RC mode. Report the error per voltage difference that erases strict separation. Check with exponential modes and irregular sample times.

## Planned archive check

Use [Rehm et al.](https://doi.org/10.1016/j.jpowsour.2025.236290), section 2.2, and the same [original files](../impedance-pulses/) at 10, 20, 25, 30, 35 and 45 °C. Examine nominal 15, 30, 45, 60 and 75% charge. Identify three long discharges in order and check that median currents approximate 1:2:3. Require ≥3000 s recorded rest before each pulse, allowing background currents up to 0.03 A. Use the last recorded rest voltage as baseline. Account for missing and rejected cases.

- Primary test at nominal 100 ms between 0.5 C and 1.5 C. Use samples nearest 100 ms after each first active sample. Compare neighboring current pairs and repeat at 1 and 5 s. Separately read the smaller pull by the target time after the last resting sample, and the larger at or after the target time after the first active sample.
- Use independent voltage-change uncertainty of 1 mV with 0, 0.5, 2 and 5 mV sensitivity. Assume 1000 mV total absolute polarization at each rest start and examine zero and 5000 mV. Vary absolute current uncertainty from 0 to 1 and 5 mA. Treat all as scenarios. Check opposite-direction failures. Report by model, serial, charge and temperature. Compare 10 and 20 °C on shared settings.
- Stress-test the earlier small-versus-large comparison with short rest, using the small discharge nearest the prior median and the same 1 C step when eligible. Record changes to the plan.

Order, initial state, hysteresis, temperature drift, current measurement and state dependence can confound the result. Do not assign a rejection to a chemical reaction or infer a power, safety or lifetime advantage.

## Extraction decisions after inspecting current and time only

At the planned charge labels 184 of 270 records contain three long discharges above 0.3 A. No triple appears at 15%. The three medians differ from 1:2:3 scaling by less than 0.15%. Require a 2% match and an 8–12 s pulse duration. Use the shortest recorded pre-window covering at least 3000 s (4 s for the short-pulse sensitivity) and check its current bound. Use a 10 ms sampling tolerance for both clocks. The second clock earlier and later readings can use different actual durations. Analyze the short-rest sensitivity for the 44 sodium comparisons at 10 °C in C90. The main long-rest test uses nominal timing and zero added current error, retaining measured current excursions. Both additional current-error cases are in mA per current reading.

## Additional short-rest test after the initial comparison

With a 1 V initial polarization budget, none of the 44 short-rest comparisons exclude the passive model in the first test. In contrast, the primary long-rest comparison excludes it in 18 of 20 cold sodium cases. Check whether one additional pre-pulse voltage difference can constrain the unknown memory. This is motivated by those outcomes.

Use the rest reading closest to 250 ms before the last baseline sample, checking 100, 500 and 1000 ms separately. For the shorter-rest pulse only, subtract a multiple of the earlier voltage change. Choose the coefficient in advance from times alone to minimize the worst error for recovering the free decay increment under bounded total absolute mode voltage and exact observation of one earlier decay increment. Prove optimality including comparison to nonlinear estimators. Cost the two independent voltage-change errors, measured rest current, possible current errors and differing actual times in the archive test. Also compare a simple slope correction. Use the original 44 retained short-pulse settings, primary nearest clock and identical uncertainty scenarios. This is an adjustment of the test, not new physical data.

## Clock audit following the primary comparison

One CY record (PJ008 at 10 °C and 60% charge) has an apparent rest exceeding 7700 s. A single 7762 s gap makes an assumption of uninterrupted rest questionable. Keep the prespecified calculation and add a check excluding any pair with a gap above 61 s inside either pre-window. Ordinary sparse rest samples can be about a minute apart. This screen cannot detect all unobserved currents.
