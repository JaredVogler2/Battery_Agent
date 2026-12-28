# Extra charge or higher voltage in a pulsed battery?

F20 · 28 December 2026 · [Question and timing](plan.md) · [Envelopes](envelopes.csv) · [Intervals](ranges.csv) · [Energy partition](tail.csv) · [Time-order tests](inversions.csv)

**An alkaline cell at steady 8 mW delivered roughly 110–118 mWh more energy than three 40 mW pulse schedules with the same 8 mW time average.** On the published voltage traces, at least 58.5% of that advantage appears after the continuous discharge had already delivered as much *charge* as the entire pulsed discharge. Increasing the plot uncertainty can bring this lower limit below half.

The **order of the stops** gives a separate test. The 13.3 mW steady curve reaches cutoff over 69 hours earlier than every 20%-duty pulse curve, yet supplies more charge. A single nondecreasing amount available as a function of elapsed time cannot explain even these endpoints under the primary reading assumptions. Small specimen differences could change that conclusion.

![Reconstructed charge ranges and a lower bound on the fraction of extra energy delivered beyond the pulsed charge](charge.svg)

## What was measured

[Narayanaswamy, Schlueter, Steinhorst, Lukasiewycz, Chakraborty and Hoster (2016)](https://scispace.com/papers/on-battery-recovery-effect-in-wireless-sensor-nodes-z3o7b4x0f8?utm_source=chatgpt&utm_medium=tool), [ACM article](https://doi.org/10.1145/2890501), [Lancaster manuscript](https://eprints.lancs.ac.uk/id/eprint/79841/1/HH084_2016_TODAES_On_Battery_Recovery_Effect_in_Wireless_Sensor_Nodes.pdf). See Tables I–II, Fig. 9 and §§5.2–5.3, pp. 13–16. The authors measured AAA Varta powerone alkaline cells to 0.9 V at fixed power and periodic loads. Two cells of the same batch per pattern are mentioned, with maximum detected variation in the range of 1.5%. The article already identifies an energy advantage for continuous power. Its Fig. 16 and §7.2 discuss a battery, converter and supercapacitor architecture. Both that circuit concept and the raw energy ordering are prior work.

We reanalyze their plots in the charge coordinate. The original [data address](https://bitbucket.org/recoveryeffect/experimental-results) returned HTTP 410 during review. We cannot tell which replicate or averaging procedure produced each curve. All reported ranges describe a deterministic reading model, without measured population coverage. This is a separate check on the [common-history assumption](../). The alkaline clock begins at the first application of power. It provides no numerical calibration for Li–S recovery after a cutoff.

For each ratio of on to idle time, 1 to 1, 1 to 2 and 1 to 4, compare 40 mW on for 50, 5 or 0.5 s with the relevant steady power. Use 20, 13.3 and 8 mW as printed. The middle value differs slightly from 40/3. Trace names give the idle-to-on multiplier and pulse duration. The [endpoint audit](endpoint.csv) compares all twelve plotted totals with Table II. The differences reach 6.77 mWh, beyond half of the 0.01 Wh last digit in that row. Keep both readings.

## What the pulse missed

| Fig. 9c on-time | Plotted mWh | Charge at cutoff under primary stress, mAh | Lower limit on extra charge, mAh | Minimum extra energy past pulsed charge, mWh |
|---|---:|---:|---:|---:|
| 50 s | 1,483.0 | 1,126.7–1,180.1 | 74.30 | 70.20 |
| 5 s | 1,491.3 | 1,138.1–1,183.0 | 71.42 | 67.37 |
| 0.5 s | 1,488.6 | 1,135.6–1,179.8 | 74.60 | 70.50 |
| Steady | 1,600.9 | 1,254.4–1,276.0 | — | — |

The primary allowance is ±5 mV and ±1 mWh in addition to the full visible voltage bands in 5 mWh intervals. The charge advantage is resolved. The sign of the difference in **whole-discharge average voltage** is unresolved under that allowance. A cell could stay usable longer because of reduced polarization while still giving lower average voltage over its longer discharge. This partition identifies where useful energy occurs. It cannot identify the internal mechanism.

* Using plotted geometry alone, the smallest extra-energy fraction bound across panel c is 72.78% at 5 mWh binning, 71.00% at 10 and 67.27% at 20. With the primary stress it is 58.53%. With ±10 mV, ±3 mWh and 10 mWh bins the limit falls to 44.04%. Allowing the printed digits in Table II to define additional rounding, including ±50 mWh for 1.6 Wh, reduces the guaranteed share to 8.81%. The charge ordering survives all these calculations.
* The same primary treatment gives lower fractions of 28–36% in the middle panel and zero for the 0.5 s pulse in panel a. An inference from panel c alone would be unsafe to generalize.
* At these profiles a steady-power path needs efficiency exceeding 1,492.35/1,599.93 or about **93.28%** to beat the strongest Fig. 9c pulsed energy with an ideal direct path under primary stress. This is an integrated energy check. At exactly 8 mW input and 8 mW required on average, any positive loss creates a service deficit unless there is another supply, lower demand or a finite store of initial energy. A higher battery power would require a different trace.

## When the later stop supplies less

Under primary stress the 13.3 mW curve delivers at least 1,197.64 mAh by 115.21 h. A pulse of 0.5 s on and 2 s off gives at most 1,179.83 mAh after at least 185.94 h. For a monotone reference with individual curves within ±u in absolute charge this pair alone requires u of at least **8.91 mAh**. Under the broader graph stress the lower limit falls below 0.89 mAh. Relative excursions of ±0.750% of the two primary endpoints already erase the pairwise exclusion. The reported two-cell spread has a different definition and does not justify an allowance below that threshold.

The test requires only that cumulative charge at cutoff equals the accessible amount there. Pulse voltage cutoff, irreversible losses, history, specimen variation or measurement bias can all break the common-clock reading. The result neither disproves diffusion nor licenses transferring these error budgets to other experiments.

[Extraction, equations and tests](methods.md)
