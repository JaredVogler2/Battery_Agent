# Prototype review · a test that can reject both explanations

This is an experimental design proposal for the [F10 result](https://github.com/JaredVogler2/Battery_Agent/tree/3bee18b6de09e8b0f02dea899260cad8a4a65414/projects/frontiers/adaptive/next). It has no connection to a charger or to safety controls. No physical prototype has been built.

## Why a separate timing channel matters

A capacity test takes time. A laboratory might instead use a short, calibrated observation on one specimen while a matched specimen supplies the longer reference test. Before using such an observation, demonstrate on separate cells that the reported value is within a known error of a nonnegative weighted average of the **same capacity ratio** over a logged interval. Include systematic calibration error, transfer between specimens and perturbation by the measurement. An uncalibrated impedance or optical signal does not meet this definition. A long discharge cannot be treated as an instantaneous observation on the strength of its start time.

Record the temperatures and exposure histories of both specimens and an untreated control against a common clock. Track the thermal trigger, sample start and sample end. Widen the interval by synchronization uncertainty on both sides. Measure the latest plausible onset independently. Reject the timing comparison if the original normalization, one-hour onset limit or fitted response classes cannot be defended.

## A finite window rule

Suppose the entire effective interval is inside minutes 80–82. A nondecreasing curve and nonnegative averaging weights summing to one imply that the average lies between the two endpoint values. The same statement applies if the weights vary between models. The [clock bounds](https://github.com/JaredVogler2/Battery_Agent/blob/3bee18b6de09e8b0f02dea899260cad8a4a65414/projects/frontiers/adaptive/next/bounds.csv) therefore apply to this window without knowing the shape of the averaging kernel.

At one point of source tolerance, every P response has average above 27.5645%, and every E response has average below 24.5245%. Allow **one additional point** of total readout error. A report strictly between 25.5245% and 26.5645% rejects **both** model families under these assumptions. For example, 26% would prompt a check of timing, conversion and missing mechanisms. A value outside the gap can exclude a family without proving its competitor. A window spanning minutes 79–83 already permits overlapping reported values at this error. Timing precision must be part of the design.

## Validation and stopping conditions

Keep validation cells separate from calibration cells and record failed or censored measurements. Freeze the conversion and uncertainty budget before scoring the held-out values. Use multiple cell lots to estimate between-cell error at a predeclared coverage level. A statistical interval provides only a corresponding conditional guarantee. If the error budget or timing requirement fails, report that failure. Do not make a forced two-way classification.

Thermal switching, reference cells, synchronized readouts, confidence bounds and experimental design all have precedents. A potentially useful engineering contribution is the combination of independent onset verification, a calibrated time window and explicit rejection of both model families. Further review would need to compare this combination to prior devices, demonstrate a practical advantage with genuine observations and establish human contribution. No search establishes that these features are novel or patentable.
