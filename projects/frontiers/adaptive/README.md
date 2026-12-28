# What controls recovery after an electrolyte switches off?

[Read the F10 follow-up](next/) · [All five follow-ups](../round-two.md)

F05 · Adaptive electrolytes and electrode interfaces · 28 December 2026

**Question.** Does the early recovery of a battery after thermal protection reflect a delay before transport resumes, or several processes that must finish in sequence? These mechanisms lead to different experiments. A clock discrepancy could mimic either.

**Conditional result.** Six markers digitized from one published figure can distinguish limited families of recovery curves. At a tolerance of one percentage point per reading, immediate independent first-order recovery fails. Even mixtures of paths with up to four consecutive exponential waiting times fail. A mixture of three five-stage paths fits. A different model, with two parallel processes beginning after 51 minutes, fits too. The examples differ by **7.55 percentage points at 50 minutes**. This time is a candidate for a new measurement.

This is a mathematical test on a digitized graph. We have no evidence that five physical steps or a particular delay occur in the cell. The 51-minute example clears the one-point limit by only 0.00264 points. One image pixel is about 0.23 points. No physical switching threshold, safe restart time or improved cell is established.

## Source and clock audit

[Lan et al.](https://doi.org/10.1002/advs.202400953) studied a lithium-metal half-cell with a lithium iron phosphate cathode and a temperature-responsive polymer electrolyte. The authors describe recovery at 50 °C following an hour at 110 °C. Their interpretation involves phase separation, particle deposition and subsequent recovery of ion transport. Capacity can also depend on temperature gradients, impedance, cutoff, prior cycles and the measurement itself.

We use discharge-specific capacity recovery ratio from supplemental Fig. S11 as labeled. A separate check uses the article paragraph about Fig. 5e. It refers first to discharge and later to charge. Figure 5e displays discharge curves. We cannot verify whether the same cells, capacity definitions and reference values apply. We omit the hot measurement from the recovery model.

| Recovery hours | S11, percent | Article, mAh/g | Implied reference, mAh/g |
|---:|---:|---:|---:|
| 1 | 11.46 | — | — |
| 2 | 41.67 | 57 | 136.8 |
| 4 | 56.25 | — | — |
| 6 | 69.21 | 88 | 127.1 |
| 12 | 88.66 | 125 | 141.0 |
| 24 | 97.45 | 135 | 138.5 |

A common denominator would need to fall in every [reference interval](reference.csv). Even allowing two points and 1 mAh/g independently leaves the six-hour upper limit at 132.41 and twelve-hour lower limit at 136.78 mAh/g. Four points and 2 mAh/g permit overlap. The text also says approximately 93% at 12 hours. These differences warrant checking raw files and normalization before physical interpretation. We analyze the two summaries separately.

**Clock sensitivity.** If the plotted one-hour mark actually represented the start of recovery, setting $s=t-1$ would allow the immediate curve $99.993445-69.229890(0.85322489)^s-19.305222 e^{-6s}$ to match all six values within 0.8 points. The figure labels support the original clock. This alternate origin is a sensitivity test only. The source does not identify a clock synchronized to internal temperature, the duration of each capacity measurement or whether these time points refer to separate specimens.

## Which mechanisms can reproduce the graph?

Use an additive response with nonnegative components, each representing an increasing fraction returned. The uniform error is the largest absolute discrepancy across all retained times. No random error model is inferred. All tolerances were selected in exploratory analysis after inspection. With unlimited instantaneous rates, a free nonnegative baseline and no upper cap on total recovery, the smallest discrepancy for a parallel mixture is

| Measurements | Minimum error | Units |
|---|---:|---|
| All S11 markers | 7.36674 | percentage points |
| S11 from hour 2 onward | 0.74189 | percentage points |
| S11 at 2, 6, 12 and 24 h | 0.32529 | percentage points |
| Article at 2, 6, 12 and 24 h | 3.91104 | mAh/g |

These are [narrow brackets](certificates.csv) on model error for the coordinates. Removing the first marker changes the inference. Independently, any such curve obeys $Q(2)\le2Q(1)$ by concavity and $Q(0)\ge0$, a large violation here.

We next allow time shifts and cap eventual recovery at 100%. Each first-order component can have its own start, at or before a specified time. For any start at or before minute 50 the best possible error is about **1.109 points**. Allow starts up to minute 51 and the best error falls to **0.99736**. Thus for these exact coordinates the smallest sufficient upper limit on start times is above 50 and at most 51 minutes at one-point error. This does not require every component to start late. Even a common start at 51 works. Relaxing the tolerance to 1.2 points admits the 50-minute design too. See [onset bounds](onset.csv) and a [separate delayed example](delay.csv).

A competing model assumes immediate start but a required sequence of independent waits, each exponentially distributed with a fixed positive rate. An arbitrary nonnegative mixture of paths of length at most four needs a tolerance of at least **1.73028 points** (rounded), even without a 100% cap. Three branches with five stages each suffice within 0.924 points and sum to 100%. This statement is restricted to the model. Nonlinear readout, time-dependent rates, correlated waits, transport geometry or irreversible damage can change it. [Proof and numerical certificates](proof.md) · [Example predictions](serial.csv)

## A decisive follow-up

Confirm how time zero and the denominator were determined. At a qualified battery laboratory, use separate matched specimens per measurement with unheated controls, calibrated cell temperature traces and a fixed temperature and voltage window for evaluating recoverable capacity. Record exposure history, cooling time, measurement start and finish, and individual reference capacities. Separate cell effects from electrolyte behavior with independent measurements of optical clearing, ion transport and interface impedance.

Reserve the first hour for independent tests. At 50 minutes the specific delayed fit predicts zero recovered percentage, while the five-stage example predicts 7.55. A total error below 3.77 points per prediction would separate **these two fixed examples** at that time. Replicate at nearby times and check the original six times. Refit each family only on the original times and bound its prediction range before claiming discrimination of whole mechanisms. Use separate instrumented samples where the capacity test would disturb the process. The quoted one-point scenario is demanding and needs validation.

## Data and reproduction

Yueyang Lan and colleagues, [Thermal Warning and Shut-down of Lithium Metal Batteries Based on Thermoresponsive Electrolytes](https://pmc.ncbi.nlm.nih.gov/articles/PMC11337062/), Advanced Science (2024), Fig. 5e, text and supplemental Fig. S11. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for adapted points, comparisons and plots. We extracted marker centers, converted axes, transcribed four capacities and computed bounds. No endorsement implied.

[Markers](markers.csv) are zero-indexed pixels from the original TIFF in the supplement. Select red markers with a seven-pixel square erosion to remove line segments, then read the center of each bounding box. Map rows 551.5 and 119.5 to 0 and 100%. Map columns 203.5 and 695 to 0 and 25 h, requiring each point within 0.05 h of its assigned time. This checks figure geometry only. See [recovery.py](recovery.py) for thresholds and hashes.

From this directory use Python 3.11+ with NumPy and SciPy, adding Pillow for raw replay.

~~~sh
python3 -B test_adaptive.py -v
export LAN_SOURCE=$(mktemp -d)
for f in PMC11337062.1.xml ADVS-11-2400953-s001.docx; do
  curl -fsSL "https://pmc-oa-opendata.s3.amazonaws.com/PMC11337062.1/$f" -o "$LAN_SOURCE/$f" || exit 1
done
python3 -B test_adaptive.py -v
~~~

The optional replay checks the XML and embedded figure hashes. The whole supporting file used had SHA-256 a99dfa17226bf2a56cd05ca109f3771c0f07eb5eff4534dcf5aa68ffb9c993b1. Run recovery.py with --source pointing to LAN_SOURCE, then onset.py and stages.py. Add --write on each only to rebuild tables.
