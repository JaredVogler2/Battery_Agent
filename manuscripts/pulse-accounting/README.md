# A short discharge shifts a battery pulse series by one charge step

**Working data note · C08 with C07 transfer test · 27 December 2026**

[Analysis plan](https://github.com/JaredVogler2/Battery_Agent/blob/ac6255326d1ea956b0d1b6003977e7599c70b308/projects/charging/PARTICLE_PLAN.md) · [Forecast methods](../../projects/charging/PARTICLES.md) · [Reproduction](../../projects/charging/REPRODUCE.md#pulse-charge-audit) · [Per-rest data](../../projects/charging/results/particle_positions.csv)

## Abstract

An intermittent titration experiment can reach the wrong comparison point if a return step removes less charge than the preceding pulse supplied. We audited five files from a public battery research archive. In three slower-pulse files, the first return lasted approximately 9 milliseconds. Each subsequent rest differed from its nominal position by 19.99–20.06 percentage points on the scale of a 1.1 Ah cell. Current integration and capacity counters agreed within 0.6 mAh. In 78 comparisons with two available reference levels, assigning the rest by cumulative charge reduced the mean absolute one-hour voltage difference from 26.16 to 0.93 mV. All 78 improved. The upper level had no faster-test reference. A finite-particle model calibrated on the faster series predicted one-hour voltage with 0.93 mV mean absolute error inside the covered range and 21.20 mV above it. The findings support checking charge balance before comparing voltage responses across protocols.

**Safety and scope.** The slower files include pulse voltages as high as 4.196 V. These are archival observations. Do not reproduce these operating conditions on the strength of this analysis. We cannot determine the cells' absolute state of charge, applicable operating limits, cause of the short step or whether any damage occurred.

![Net input across pulse positions and absolute one-hour voltage disagreement before and after matching by charge](../../projects/charging/results/particle_charge.svg)

**Figure 1.** Each block has nine pulse positions. Panel A averages net input across two fast or three slow channels at each position. The slow series departs from the label at the second pulse. Panel B holds measured voltages fixed and changes the assigned reference. Bars show means over repeated observations. See [block comparisons](../../projects/charging/results/particle_voltage.csv).

## 1. Provenance and question

The [predecessor archive](https://github.com/petermattia/battery-parameter-spaces/tree/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/Validation/Overpotential%20analysis) to the [Attia et al. fast-charging study](https://doi.org/10.1038/s41586-020-1994-5) contains January 14 and January 18, 2019 intermittent titration records. In [gitt.py](https://github.com/petermattia/battery-parameter-spaces/blob/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/Validation/Overpotential%20analysis/gitt.py) and [gitt_slow.py](https://github.com/petermattia/battery-parameter-spaces/blob/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/Validation/Overpotential%20analysis/slow%20gitt/gitt_slow.py), cycles 0 through 3 correspond to nominal end states of 20%, 40%, 60% and 80%. Each pulse supplies approximately 220 mAh. Keeping the endpoint fixed within a block requires removing approximately that much before the next pulse.

We checked the [publication repository](https://github.com/chueh-ermon/battery-fast-charging-optimization/tree/0068fd0136bcd65884f5cd94b2b967c1ba73a668/figures/SI/cell_char). Its tree contained both January 14 file objects, one in an old subdirectory. We found none of the three January 18 object IDs there. A changed or re-exported file could have another ID. We draw no conclusion about results in the published paper.

## 2. Reconstruction

Start at zero immediately before cycle 0, step 3. Sum signed current through each recorded step, including discharges and transfers between blocks. For current in amperes and within-step elapsed time in seconds we use

$$
Q_k=\frac1{3600}\sum_{j\le k}\sum_i I_{ji}(t_{ji}-t_{j,i-1}),\qquad x_k=100Q_k/1.1 .
$$

Here $t_{j,0}=0$ and $k$ ends at a rest. Negative current subtracts from $Q$. We repeat the integral using left endpoints after the first sample of each step. For a separate estimate, take the charge register at each positive step end, subtracting the small initial carry on the first pulse. Subtract the change of the discharge register between each preceding rest and return end. The registers share instrumentation with the current record. Agreement checks bookkeeping and cannot establish calibration.

The quantity $x$ measures net input in percentage points of nominal capacity. Unknown starting inventory, actual available capacity, side reactions and coulombic losses limit interpretation. A value near 100 does not prove full charge. All record indices were contiguous. Current signs and elapsed time were checked under load. The two fast files have [known rest clock anomalies](../../projects/charging/RELAXATION.md). Recorded rest currents were zero. Slow transition discrepancies between reconstructed and recorded step boundaries stayed below 0.15 s.

The short return emerged during inspection of timing and current. We then recorded the voltage comparison and numerical checks before scoring the January 18 endpoints. The analysis is retrospective. Observations within channels share history, rate order and instruments.

## 3. Where charge diverged

| Series and channel | Discharge counter before first return (mAh) | First return (s) | Removed (mAh) | Later excess over label (points) | Flagged out of 36 |
|---|---:|---:|---:|---:|---:|
| Fast 15 | 11.99 | 749.921 | 207.999 | 1.094–1.172 | 0 |
| Fast 16 | 12.87 | 744.612 | 207.117 | 1.175–1.305 | 0 |
| Slow 14 | 1037.37 | 0.0090 | 0.00252 | 19.998–20.052 | 35 |
| Slow 15 | 856.29 | 0.0089 | 0.00245 | 19.991–20.010 | 35 |
| Slow 16 | 862.57 | 0.0091 | 0.00255 | 20.001–20.032 | 35 |

The first rest agreed with the intended label within 0.004 points in all five records. The next 35 in each slow file met the planned 19–21 point criterion by both integration and capacity counters. Left endpoints changed cumulative input by at most 0.598 mAh. The largest counter difference was 0.568 mAh. Flags use an absolute discrepancy above five points. [Audit counts](../../projects/charging/results/particle_counts.csv) give both checks.

The slow files report just one current sample during the first return. Between the end of the first rest and the inferred start of the next pulse the test clock advances only 0.202–0.204 s. An ordinary return lasting hundreds of seconds could not fit that interval if the clock is correct. The discharge register had already passed 220 mAh before that return in every slow record. In the fast records the first return brings the old register up to about 220 mAh. This pattern is compatible with a carried counter and a cumulative termination criterion. We lack the program settings, controller trace and independent measurements needed to establish causation.

## 4. Does the voltage agree with the charge account?

For each fast channel and nominal label, take the median rest voltage at 3600 s within ±0.1 s, excluding the first rate of each block. Average the two channel medians. These [four references](../../projects/charging/results/particle_refs.csv) are 3268.45, 3311.59, 3316.86 and 3348.46 mV. They are empirical comparisons, with no assumption of equilibrium. The small difference between the middle two levels limits discrimination by voltage alone.

For each slow observation, compare the same one-hour voltage first to the reference at the script label and then to the nearest 20-point bin of net charge. Charge assignment uses no voltage. Three first rests retain the original level. Twenty-seven rests move beyond the available references. The other 78 have both reference values.

| Original label | Charge bin | Paired rests | Mean absolute difference using label | Using charge | Improvement |
|---|---|---:|---:|---:|---:|
| 20% | 40 | 24 | 42.675 mV | 0.687 mV | 98.4% |
| 40% | 60 | 27 | 5.256 mV | 1.180 mV | 77.5% |
| 60% | 80 | 27 | 32.391 mV | 0.893 mV | 97.2% |
| All | | 78 | 26.162 mV | 0.929 mV | 96.4% |

All [78 paired distances](../../projects/charging/results/particle_comparisons.csv) decreased. By channel, means fell from 25.916 to 0.832 mV, 26.141 to 0.949 mV and 26.430 to 1.006 mV for channels 14, 15 and 16. Every channel exceeded the specified 50% improvement with lower disagreement in all three blocks. Restricting both series to the ninth position reduced mean difference from 26.719 to 0.754 mV in nine comparisons. The fast 80% reference in this check comes from only one channel. Matching position leaves rates different.

These are repeated, partly synchronized observations. Counting 78 improvements as independent trials would overstate the evidence. The voltage check corroborates the charge account while leaving pulse history, temperature, hysteresis, cell differences and instrument offsets unresolved.

## 5. Consequence for forecasting

We also asked whether finite particle geometry could repair an earlier [failed voltage forecast](../../projects/charging/RELAXATION.md). A sphere model calibrated on 69 fast rests used the first ten minutes of each slow rest to predict voltage at an hour. Of 108 slow rests, one lacked a scheduled early observation. This left 107 forecasts. The 80 inside the reference range include the three unchanged positions and omit one observation used in the endpoint-only comparison.

| Test subset | Number | Sphere MAE | Including earlier currents | Last observation |
|---|---:|---:|---:|---:|
| Charge bins 20–80 | 80 | 0.927 mV | 0.777 mV | 2.347 mV |
| Charge bin 100 | 27 | 21.200 mV | 17.898 mV | 41.658 mV |
| All | 107 | 6.042 mV | 5.097 mV | 12.267 mV |

All 27 upper-bin sphere predictions were high. The primary model failed the planned requirements in every channel. A simple median correction on the covered observations had lower mean error than either sphere model. [Methods, controls and sensitivity](../../projects/charging/PARTICLES.md) distinguish the forecast errors here from the reference distances in Section 4.

In the upper block, pulse voltages peaked at 4.196, 4.001 and 4.126 V on channels 14–16. The observed one-hour voltages spanned 3.527–3.805 V across that block. [Block ranges](../../projects/charging/results/particle_ranges.csv) document the observations and the lack of comparable fast data. No material failure mode or safe operating point can be inferred.

## 6. Decision and replication

Preserve both the original label and net input for these files. Do not pool the upper block with the fast 80% records. For a new archive check the first reversal, register reset behavior, state of the preceding step, gaps and measured charge balance before fitting a rate effect. Seek the original control program and independent capacity calibration. Repeat the accounting on another experiment with documented baseline inventory and independent current measurement. No change to a physical test or charging controller is recommended.

This AI-assisted working draft needs independent human reproduction, source permission review, a broader literature search and verification of authors, contributions, funding and conflicts before submission. No claim of novelty or filing priority is made.
