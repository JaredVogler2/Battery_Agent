# Publication assessment

**Develop a methods paper on residual polarization in pulse comparisons.** The practical contribution is the ability to test a specified linear circuit family without fitting its relaxation spectrum. Under the assumed model and uncertainty bounds, the long-rest experiment is stronger than the short-rest one. The best mathematical candidate is the optimal estimate of a future free voltage change from one earlier free change. The exact example on page 8 is a numerical cross-check of that theorem.

## Why the conclusions changed

The earlier C89–90 analysis assumed relaxed starts. In the actual records the small discharge follows a short charge by about 5 s, and larger discharges generally follow much longer rests. The previous 43 of 44 count is conditional. It does not establish a chemical cause. C91–94 use different readouts and test how much one common passive linear response could explain while allowing initial polarization. The allowance bounds a sum of absolute internal mode voltages. Its value cannot be inferred from the cell's terminal voltage alone.

1. The direct long-rest count under the larger allowances is 18 of 20 at 10 °C. A 7762 s interval with no readings makes one assumed rest doubtful. Excluding all rest intervals longer than 61 s leaves 17 of 19. The interrupted record is retained in the tables. Rest currents between samples remain uncertain.
2. The same 18 settings across five sodium cells available at both 10 °C and 20 °C give 16 exclusions versus zero. Multiple charge levels per cell and multiple temperatures do not constitute independent batteries. A zero result is inconclusive. At the smaller error allowance, some 20 °C comparisons also separate.
3. The short-rest correction is a secondary finding. With 1 mV per voltage change and 1 V initial budget it gives 42 of 44, falling to 29 of 44 with 1 mA extra current error, and zero with 5 mA. These tolerances are hypothetical. Its mathematical optimum concerns free decay under ideal observation. The test is conservative with real currents and uncertain measurements.

## Attribution and novelty

Mathias Rehm, Marco Fischer, Manuel Rubio Gomez, Moritz Schütte, Dirk Uwe Sauer and Andreas Jossen conducted the original experiment. See their [paper](https://doi.org/10.1016/j.jpowsour.2025.236290), section 2.2 and figures 3 and A.3, and [CC BY 4.0 archive](https://doi.org/10.14459/2024mp1762675). The new analysis derives current and voltage envelopes, margins and counts from their data. It does not constitute a new laboratory replication.

[Ludwig et al.](https://doi.org/10.1016/j.jpowsour.2021.229523), section 3.1.2 and figure 3c, reported lower resistance at higher current in lithium-ion cells. The [pulse-resistance-scaling code](https://github.com/noktaven/pulse-resistance-scaling/blob/ef215690e8534f839597fc6a37dee9bb461fdab1/code/bv.py#L20-L35) uses the static single-reaction composition in C89. The repository records other prior-work leads and their limitations in research/prior-work.md. Linear optimal recovery and comparisons using positive kernels are established mathematics. Review the specific extremizers, error propagation and application against the literature before claiming novelty.

## Next independent experiment

Use different serials and a second test system. Randomize which current runs first. Record synchronized current and voltage, the entire rest and a separate current monitor. Keep temperature, charge level and starting history matched. Use a known resistor and passive RC reference to test whether the acquisition setup itself generates false exclusions. Compare long and short rests in the same cells. Set actual error budgets from calibration and fix the analysis before seeing the results. Report exclusions at the level of individual cells as well as conditions.

This AI-assisted review has not been submitted or peer reviewed. No patent determination, safety recommendation or improvement in energy storage or life follows from these tests.
