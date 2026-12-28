# Converter evidence and reproduction

[Conclusions](README.md) · [Report reader](boards.py) · [Analysis](converter.py) · [Independent checks](test_converter.py) · [Report audit](audit.csv)

## Reproduce

Run from this directory with Python 3.10 or later. The saved-data, synthetic and analytic tests need only the standard library. Source verification also uses openpyxl and PyMuPDF, tested with PyMuPDF 1.26.6. Keep the source caches outside the repository. Use the existing cell cache if available. The optional fetch verifies SHA-256 before writing. A subsequent replay verifies the cached files before use. The scripts have no hardware interface.

```bash
python3 -B test_converter.py -v
export F19X_SOURCE="$(mktemp -d)"
export F19_CONVERTER_SOURCE="$(mktemp -d)"
python3 -B converter.py "$F19X_SOURCE" "$F19_CONVERTER_SOURCE" --fetch
python3 -B test_converter.py -v
```

Without `--fetch`, replay is offline. The default compares seven CSV files to fresh calculations. For intentional regeneration add `--write`, then run `python3 -B plot_limits.py` to rebuild the figure. The tests also check the SVG against the tables and the new parity calculation against the [earlier fixed-point meter](../instrument/). Saved digits permit software comparison. They convey no measurement precision. Source documents, original curves and vendor drawings are excluded.

## Evidence and extraction

**Cells.** [Song et al.](https://doi.org/10.1038/s41467-026-76366-x), Supplementary Fig. 33, supply the 40 Ah graphite-pouch 4320 and 4330 arms at cycles 5, 50, 150 and 400 plus their published specific energies across 400 cycles. [Zheng et al.](https://doi.org/10.1038/s41467-026-72531-4), Fig. 4f,g, give two first discharges of 14 Ah full cells at 0.7 A. See [workbooks, authors, licenses, columns, hashes and protocol caveats](../extension/sources.md). Protocol 4320 spans 4.30–2.00 V and 4330 spans 4.30–3.00 V. Song reports about 11.7 A, while 0.33 × 40.9 Ah implies 13.497 A for the stated C-rate. We retain the former and test the latter with the same voltage versus charge as a sensitivity only. No current sensor data are available in these columns.

**Analog Devices DC2519A.** [UG-1355 Rev 0, LTC3777 board](https://www.analog.com/media/en/technical-documentation/user-guides/DC2519A_UG-1355.pdf), pp. 1–3, performance summary, derating and Fig. 3. The stated output is 48 V ±2%, 10 A maximum over 21–120 V input at the specified conditions. Typical ripple is 480 mV at 48 V input and 10 A. The manual reports full load without forced airflow at 36–72 V, and discusses 200 LFM over 21–120 V. The 32–36 V part of the proposed duty needs thermal validation. A nominal 48 V output cannot guarantee a hard 48 V minimum under tolerance and ripple. The 12 µA description concerns the bias supply and cannot stand in for complete board idle current.

The Fig. 3 horizontal label says load current. Its 12–132 scale would exceed the stated 10 A maximum. The caption and p. 2 explicitly identify an input-voltage sweep at 10 A output. We use that interpretation for the full-load loss diagnostic only. In PDF page 3 drawing order, take frame 39, efficiency path 49 and loss path 50. Map the frame to 12–132 V, 96–100% and 0–20 W. Use the Bézier endpoints and linear interpolation between them. The nominal 48 V input efficiency reads 98.75%, close to the tabulated 98.7%. Over plotted knots in 32–48 V, the loss curve and 480(1/η − 1) disagree by up to 0.23 W. Plot resolution, smoothing and the nominal output assumption limit precision.

Only near **41.36 V input** does 11.7 A match the reconstructed 480 W plus full-load loss. The [rating table](rating.csv) integrates the full-load loss curve against time at the recorded voltages **as a reference magnitude only**. Its cycle-400 value is 5.90 W. If two channels shared the duty, total measured average conversion loss would need to fall below approximately 1.84 times this single-board reference to beat the assumed series route, before changing any differential expenses. No assumption is made about half-load efficiency, current sharing, parallel wiring or board certification. All clipping bounds depend on the rating alone.

**Texas Instruments LM5176EVM-HP.** [SNVU547, May 2017](https://www.ti.com/lit/ug/snvu547/snvu547.pdf), Table 1, §3 and Figs. 2–3. Table 1 lists 6–36 V in, 12 V nominal out, 12 A maximum. The procedure discusses a regulation check up to 10 A, with a 1 A supply limit mentioned at setup. Treat sustained operation above 10 A as requiring separate confirmation. The plotted curves extend to approximately 12 A. The plotted data give neither a thermal guarantee on this duty nor a guaranteed lower output voltage. The 11.76 V scenario reduces both modeled output and service floor by 2% at unchanged efficiency map. It is an illustrative perturbation.

Page 6 Fig. 2 frame 10 and black/red polylines 20/21 encode 0–12 A output, 80–100% at 8 and 12 V input. Exclude both edge points. Snap the remaining current knots to a 0.2 A grid from 0.4 to 11.8 A, maximum discrepancy 0.00203 A. For each 4-cell module interpolate efficiency linearly over input voltage and output current. With recorded source current I, input voltage v and nominal output u solve

```text
u j = v I η(v,j)
```

for output amperes j. The positive intercept of each linear segment of η versus j makes j/η strictly increasing. Bracket the root by binary search and solve the final linear equation exactly. Integrate delivered power using three-point Gauss quadrature within each linear battery interval, splitting at the service and chart boundaries. A 12-midpoint check on the six original discharges agrees to 0.1 mWh or better on aggregate nominal delivered energy. The reported current and peak-loss extrema are sampled at quadrature nodes. In the nominal slow case the lower supported module input is 8.08015 V. About 0.65–0.81 Wh per 16 cells is unmapped. Assign zero and perfect conversion as extremes. The 13.497 A alternative exceeds the plotted range over much of the tail.

Fig. 3 frame 35 and paths 46/47 use 5–40 V, 90–100%, 0–15 W. Round voltage knots to 0.1 V and interpolate to the shared endpoint. The load is unlabeled. Implied output power ηL/(1−η) is 119.81–120.12 W over 8–12 V, consistent with 10 A nominal. At each voltage subtract the Fig. 2 estimate at 10 A. Apply that residual, −0.026 to +0.433 percentage points, to the heavy-load map as a shape sensitivity. This same-report consistency check is distinct from the separate ±1 percentage point map perturbation. Neither gives confidence limits.

**Texas Instruments PMP21943.** [TIDT133, September 2019](https://www.ti.com/lit/ug/tidt133/tidt133.pdf), §1, Tables 2–4 and thermal and ripple figures. The −36 to −60 V input and positive 48 V nominal output require special referencing. The model uses magnitudes and an independently isolated bypass assumption. A direct common-ground substitution is invalid. Open-bench testing specifies cooling above half load. No service to the original strict 48 V floor is credited.

Read the 39 numeric rows from pages 3–4. Check input and output power against current times voltage. Calculate loss as the difference of the two tabulated powers. The printed loss column disagrees by 0.38–0.57 W at no load and at most 0.01 W elsewhere. At each nominal source voltage interpolate watts lost and output voltage against measured input amperes. Then interpolate along the input voltage axis. Omitting the 48 V branch and reconstructing it from 36 and 60 V changes estimated loss by −0.12 W at 0.7 A and +0.45 W at 11.7 A. The optional no-overshoot envelope replaces current interpolation of loss with the two bounding endpoint losses while retaining voltage interpolation. It can fail if operating modes change. The 47 V comparison counts nothing below 36 V in the stop case and shows a separate ideal extension. There is no measurement of that extension.

All three hardware papers remain subject to their publishers’ terms. [Source checksums and stable URLs](boards.py) identify the versions used. These are manufacturer tests of their own boards, with no assertion of third-party replication.

## Power and energy accounting

Use linear interpolation in discharged Ah, extending the first loaded voltage to zero Ah and skipping zero-Ah intervals. For 16 matched cells, power is P = 16 V I and time in hours is dQ/I. Let H and T be energy above or at the floor and below it. Direct delivery stops on the first crossing or resumes when above the floor, as labeled. Apply the common factor 0.98 to modeled load energy. The tail recovery percentages and power limits precede this factor. The [direct and series rows](reference.csv) retain the [previous electrical model](../extension/), now using the full integral instead of a conservative compressed bound. Differential costs are subtracted at the load after the common reserve. Active conversion losses already present in measured maps must not be counted twice.

For one output with capacity C and no storage, no source other than the battery and no other delivery path below threshold,

```text
tail output ≤ ∫ min(P,C) dt
buffered tail output by deadline ≤ min(T,C × active hours)
```

Split at each voltage and power crossing. Bisect C to obtain the minimum compatible rating for each energy target. Even these ceilings allow a separate sink for excess power. A constant-current cell cannot simply shed unaccepted power. The ideal scheduling example assumes 95% conversion and tracks a lossless queue in equivalent delivered Wh, updated as max(0, previous + (0.95 P − C) dt). Use the mean P on each segment after splitting at the sign change. Serving as soon as possible minimizes the backlog. This buffer sizing is specific to uniform 95% conversion. It grants ideal buffering ahead of the constrained output and permits draining after discharge.

## Why one cumulative charge measurement helps

Suppose a separately validated system can use the entire measured trajectory and deliver at least min(0.90 P,C) on the tail, all P on bypass, before a common 2% deduction. This is a required test condition including any spill path. The hardware reports cannot establish it. With a 3 V floor per cell, the retained fraction on the tail is at least m = min(0.90,C/(48 I)). For cell voltages at most B = 4.3 V and cumulative charge-weighted mean μ = total Wh / total Ah on a consistent per-cell basis, let f be the fraction of energy on bypass. Then

```text
1/μ = ∫(1/V) dE / E ≥ f/B + (1−f)/3
f ≥ max(0, B(μ−3) / ((B−3)μ))
retention ≥ m + (1−m) f
```

For μ ≥ 3 the lower limit can be approached by mixing voltages just below 3 and at 4.3 V. This gives a sharp worst case under only the stated voltage, mean and delivery assumptions. No realistic shape for the discharge is presumed.

Use the published 400-cycle, positive-mass-specific energy ratio R = 270.28555535/225.2907098 from S33a. For a relative installed mass penalty d per equal positive mass and opposing relative scale errors e, require retention times 0.98 R (1−e)/[(1+e)(1+d)] to reach 1.05 against an ideal shallow reference. [Cumulative scenarios](cumulative.csv) solve this sufficient inequality. The actual cumulative charge and verified common masses are unavailable. [Paired examples](paired.csv) separately test the inequality using four absolute discharge curves and never infer a common mass from them. Neither table establishes a gain per installed pack.
