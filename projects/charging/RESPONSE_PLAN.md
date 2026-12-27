# C20–C21 · How much nonlinearity is needed, and could a temperature lag suffice?

27 December 2026 · Retrospective plan. We know the [four voltage discrepancies](../../manuscripts/voltage-compatibility/) and the [temperature and history results](../../manuscripts/voltage-mechanisms/). First-position January records 18 and 52 were strongest. IDs 59 and 230 were more sensitive to assumed temperature errors. Reuse all available two-minute readings through 60 minutes, logged times and the same assumed ±0.1 mV voltage tolerance.

## C20 · Nonlinear voltage response

Let an internal variable be a free constant plus decaying exponentials with positive time constants and nonnegative amplitudes. Allow a time-independent increasing voltage function with secant slopes between 1 and R on the observed range. Choice of internal units sets the smaller slope to one. R measures slope variation independent of scale. Compare with C14 at R = 1. Allow each rest its own function. Seek lower bounds ruling out every response in a given range and upper bounds from explicit certified fits, using the actual timestamps. Target bracket width 0.02 in R or report remaining uncertainty. Include the 244 rests already compatible with a linear response at the primary tolerance as controls. Examine ±0.05 and ±0.2 mV as sensitivities for the four selected cases.

## C21 · Temperature lag

Keep the C14 linear model and add a multiple of a smoothed temperature trace. Use a discrete first-order filter of the logged samples initialized to the first reading, updating on each observation with a common retention factor from 0 to 1. Zero retention recovers C17. Check continuous ranges of retention with absolute coefficient limits of 1 and 5 mV/°C, then unrestricted if feasible. Use all four complete traces, allow each its own slope and retention, and retain open cases. Apply timing corrections to the decays. The filter uses sample index. Seek exact inequalities over the range for exclusions and explicit curves for fits.

These checks test compatibility using the same measured endpoints. A flexible static response can absorb other effects. The records cannot establish staging, phase transformation, core temperature, causality or out-of-sample accuracy. Never use archived pulse values as operating instructions.
