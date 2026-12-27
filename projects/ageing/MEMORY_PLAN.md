# What information survives a loss of discharge history?

A28–A30 · 27 December 2026. Internal exploratory plan. The A20 and A24–A27 one-hour measurements and outcomes are known. We checked an example time grid. Earlier voltages within each rest have not yet been scored here. This is a retrospective study. [Rehm et al.](https://doi.org/10.1016/j.jpowsour.2025.236290) · [TUM data](https://doi.org/10.14459/2024mp1762675) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## A28 · History and confounding by position

For HAIDI LFP and HAKADI sodium-ion files allow only k recent 1C rest voltages including the current reading, k from 1 to 6. Exclude the initial rest. Compare adding the k−1 intervening completed pulse energies. Hide clock, pulse index, starting state and all earlier readings. The target is net energy delivered through the end of the recorded sequence. Extend A26's sharp worst absolute error bound, with illustrative ±1 mV per reading and ±1% per completed pulse energy. Check exact readings, smaller noise and common voltage offsets. Compare all eligible positions for each k with identical targets 7 through the end for every k. Also evaluate one voltage alone on each window's eligible positions. Count files forcing errors above 0.25 Wh and report worst pairs.

## A29 · Does waiting improve a single voltage reading?

Use 48 additional OCV files and the 24 CY series. Use 1C pulses 3 through the last since the first rest follows charging and the second follows a short initial pulse. Verify the clock and select readings near 1, 10, 60, 300, 900 and 1800 seconds into the pause and its last reading. Retain actual times and check the last voltage against A19 and A24–A25. Report exceptions and withhold a positive decision if incomplete.

Compare **10 seconds versus the last reading** in HAIDI at ±1 mV. Require lower median per-file ambiguity bound, strictly smaller bound on more than half of files and fewer files above 0.25 Wh. Compare paired 10 s and final readings against either alone. Other times and models are secondary. Repeat excluding the HAIDI MRe013 file with repeated bytes. The original rest remains part of the protocol. No shorter physical rest is tested.

## A30 · Transfer between records

Withhold each file and use the other three at that chamber setting and model. Use A29 targets. Within each donor select the nearest voltage, averaging outcomes at exact ties. Average the three forecasts equally. For two voltages use maximum absolute voltage distance across the two coordinates. Compare 10 s, last and paired readings along with the unconditional donor mean. Include a separate comparison with known pulse index to show how much information the fixed schedule could supply.

Report MAE within files and then equally across files, bias, maximum absolute errors, overestimates above 0.25 Wh and paired wins. Require at least 20% lower average error than the last reading in HAIDI and wins on more than half the files. Require no overestimate above 0.25 Wh separately. Exclude the same serial within chamber. Repeat excluding the repaired file from both training and testing. Check target voltage perturbations. Donors may be contemporaneous or later. Positive results need earlier calibration, other equipment and changed schedules.
