# C06 · Can ten minutes of rest predict the one-hour voltage?

27 December 2026 · Retrospective analysis plan. The C03–C05 work raised the question of testing the ideal diffusion model against a more direct measurement. We inspected the upstream analysis script, headers, boundary rows, step timing and current metadata before choosing this comparison. We have not scored any relaxation voltages. The two channels share a test setting. This is a model check on existing data.

## Endpoint and exclusions

Use the [Attia archive](https://github.com/petermattia/battery-parameter-spaces/tree/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/Validation/Overpotential%20analysis) files 2019-01-14-GITT_CH15.csv and CH16. The original gitt.py associates cycles 0–3 with nominal 20%, 40%, 60% and 80% charge and steps 4 to 36 by fours with nine rates. Check the preceding charge pulse and zero current during each rest. There are 72 candidate rests. We saw two shared long gaps and one offset clock series. No observations capture the immediate voltage drop, as the first ordinary rest reading is at about 120 seconds.

For the main endpoint require observations at 120, 240, 360, 480, 600 and 3600 seconds within 0.1 s by Step_Time. Choose the nearest observation, breaking ties by earlier row. No interpolation. Preserve exclusions. Use actual sample times for fitting and the nominal 3600 s for prediction. Observed voltage near 3600 s is the target. It need not be at equilibrium. Use both channels separately, then repeat scoring on common state and rate combinations. Retain all nominal states, including the first rate at higher states omitted from some fits in the original analysis.

## Primary prediction and controls

Fit each rest independently using ordinary least squares with intercept on its first five sampled voltages. The primary regressor is the difference between the square roots of time since pulse onset and time since its end. Use the preceding pulse duration from Step_Time. This follows from the finite-duration constant-flux response of a semi-infinite medium under a locally linear conversion of concentration to voltage. Earlier history, temperature and electrode potentials remain unresolved.

Compare with carrying forward the final available reading, fits to inverse square root of rest time and log time, and an exponential decay with a single time constant selected from 60 to 3600 s in 30 s steps by minimum mean absolute prediction error on the other channel. Use the lower time constant for ties. Also compare adding a median observed voltage change from the same nominal state on the opposite channel, both with and without the target rate in that reference group. Repeat at six and twenty minutes using samples every two minutes. Keep the main eligibility set fixed for these checks and flag any additional missing times.

## Decision

Score signed prediction minus observation, mean absolute error, maximum absolute error and fraction within 1 mV per channel. Report separate nominal states and the effect of omitting any one nominal rate. Evaluate primary performance against the strongest comparator separately in each channel. Advance the ideal predictor to independent replication only if its ten-minute mean absolute error is at most 1 mV and worst error at most 3 mV on both channels, with at least 20% less mean error than the best comparator on each. These are exploratory engineering targets. Treat other model wins as leads only.

This evaluates a voltage estimate from an existing record. Physically ending a rest early would change the next pulse's initial state. No assumption of saved test time, accurate state of charge, improved life or safe control follows from an accurate forecast.
