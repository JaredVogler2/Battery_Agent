# Evidence, measurement rules and replay

[Decision](README.md) · [Plan](PLAN.md) · [Pins](pins.csv) · [Readout code](retrieve.py) · [Integrals](profiles.py) · [Study](study.py) · [Tests](test_yield.py)

Exploratory secondary analysis selected after viewing the figures. The pouch subset and dose checks were added after inspecting the initial profiles. All experimental credit belongs to the cited authors. Tables here record numerical measurements, axis readings and our own calculations. No source images, article text or supplements are bundled. Follow the respective terms for any reuse of protected material.

* Jiachen Ying et al., [*A unified lattice–surface engineering strategy stabilizing oxygen redox in Li-rich cathodes for all-solid-state batteries*](https://doi.org/10.1126/sciadv.aei9538), *Science Advances* 12 (2026), [PMC13715697](https://pmc.ncbi.nlm.nih.gov/articles/PMC13715697/), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Pinned [XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC13715697.1/PMC13715697.1.xml), [Fig. 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC13715697.1/sciadv.aei9538-f3.webp), [Fig. 5](https://pmc-oa-opendata.s3.amazonaws.com/PMC13715697.1/sciadv.aei9538-f5.webp), [SI](https://pmc-oa-opendata.s3.amazonaws.com/PMC13715697.1/sciadv.aei9538_sm.pdf) S15–17, S29 and Table S2. Prior [first-discharge extraction](../sources.md).
* Wei-Jin Kong et al., [*Bulk/Interfacial Structure Design of Li-Rich Mn-Based Cathodes for All-Solid-State Lithium Batteries*](https://doi.org/10.1021/jacs.4c08115), *JACS* 146 (2024) 28190–28200, [PMC11488500](https://pmc.ncbi.nlm.nih.gov/articles/PMC11488500/), article [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Pinned [XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC11488500.1/PMC11488500.1.xml), [Fig. 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC11488500.1/ja4c08115_0004.jpg), [SI](https://pmc-oa-opendata.s3.amazonaws.com/PMC11488500.1/ja4c08115_si_001.pdf) pp. SI2–4, SI31 Fig. S27, SI40 Table S1. The [SI record](https://doi.org/10.1021/jacs.4c08115.s001) lists [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) and file 49557261. Its MD5 ce6f652ff13af5b7ba8eb160e9dc9854 matches the pinned SI.
* A constant 0.62 V subtraction in sensitivity cases illustrates a conventional In–Li reference adjustment, also used by [Hu et al.](https://doi.org/10.1038/s41467-025-68210-5) in [another study](../../../../healing/validation/alloy/pairing/loading/evidence.md). It is not a measurement on the two pellet series. Neither this approximation nor a positive-vs-Li integration is measured terminal energy. Only the [pouch](pouch.md) uses the displayed full-cell voltage.

## Comparability

Both papers use nominal Li₁.₂Mn₀.₅₄Co₀.₁₃Ni₀.₁₃O₂, 5% excess LiOH, 500 °C for 5 h and 900 °C for 12 h. Ying starts with commercial carbonate and adds nominal 6 wt% ammonium tungstate relative to sintered oxide, with water and ammonia, then heats at 300 °C for 2 h and 700 °C for 10 h, washes and dries. Kong uses an oxalate precursor, adding Li₂WO₄ before the common firings. Their own pristine and KW have matched nominal thermal histories. Ying's pristine lacks the second heat treatment. S16 compares to the reheated coated material before the wash, only initially.

Both use Li–In and 60:37:3 positive powder, Li₃InCl₆ and carbon nanotubes, at nominal 7.64 mg active/cm² in the long 0.5C comparison. Ying uses 80 mg Li₆PS₅Cl and 40 mg Li₃InCl₆, 10 mg cathode composite pressed at 360 MPa for 1 min and ~1.5 mg Li. Kong uses 100 and 30 mg electrolytes, ~10 mg composite at 360 MPa for 3 min and 10 mm diameter, 0.03 mm thick Li. Both have 0.1 mm In. Operating pressure comparability is unproven. The 15.28 mg/cm² Kong case in Fig. 4c–f is a separate experiment. Kong's opening electrochemistry sentence says 2.0–4.6 V. The SI method and S27 itself give 2.2–4.6 V, used here. Neither the exact cycle conditioning nor the active mass treatment of every additive is verified by raw metadata.

## Profile integration

[Profiles](core_profiles.csv) track median colored line positions along manually seeded [guides](guides.csv), with descending voltage. Positions are zero-based at native resolution. GEOM in the code records the two x ticks and voltage ticks. Ying D/E are cropped from y = 1170 of Fig. 3 and omit the crossover region y = 166–188. Kong S27 uses the embedded 1084 × 427 image. An alternate wider search and changed color thresholds are independently replayed in [variant profiles](variant_profiles.csv) and [variant capacity](variant_capacity.csv). They share the manual guides, so agreement cannot exclude branch-selection error.

Take cumulative maxima of Q down the discharge, extend to Q = 0 at the programmed upper limit, and hold the last visible capacity to the lower cutoff. Integrate V dQ by trapezoids at all retained points and exact linear crossings. No unmeasured endpoints are extrapolated along the cycle axis. Endpoint capacities are assumed within the stated horizontal allowances of the final trace readings. For monotone curves, at voltage v use the largest x−dx among readings at w−dv ≥ v as a lower capacity bound and the smallest x+dx among w+dv ≤ v as an upper bound. Include zero and the upper endpoint. Integrate these staircases as

```text
E(cut) = cut × Q(cut) + ∫ from cut to Vmax of Q(v) dv.
```

Capping Q(v) at a fixed service capacity gives work on that prefix. Mean-voltage bounds divide the staircase area by the adverse endpoint and add the lower limit. The upper ratio uses the lowest allowed endpoint and clips the staircase there. The lower uses the largest endpoint. These are outer bounds. We allow ±4 px in x and ±1.5 px in y on the 0.5C profiles. [Integrated values](integrated.csv) include doubled allowances and alternative extraction. Plot stresses do not include within-batch or between-batch variability, mislabeled traces, wrong normalizers or unrecorded failure. They are not confidence intervals.

[Capacity histories](core_capacity.csv) use Fig. 3C from y = 500 and Fig. 4g with axes calibrated separately. Median colored positions by column are sampled at cycle coordinates with linear interpolation and nearest visible edge for clipped endpoints. Kong's 500 cycles span ~285 px. These are samples of a rendered line, not 500 independent measurements. We use ±3.5 mAh/g Ying and ±5 Kong as visual and registration stresses. Fig. 3C yields ~79.2% YW at 500 and ~70.6% YB at 290. Fig. 4g gives 77.9% KW and 61.5% KB at 500, close to the authors' 77.2 and 61.2%. S27 alone gives 76.1 and **74.7%**.

Interpolate E/Q between shown profiles and multiply by each cycle capacity. The alternate interpolates profile E directly. These two choices give 147.93 versus **165.84** kWh/kg for KB cycles 1–500 and 236.32 versus 236.10 for KW. Do not pool these as replicates. [Service table](service.csv) also tests capacity rescaling versus deleting any missing charge from the high or low end of a profile. If the cycling capacity is greater, added charge could lie anywhere in the window. A high cutoff only accounts for usable work on the recorded discharge. It does not predict cycling under a new protocol.

## Dose stress

The authors already prefer 6 wt%. [S15A](dose_curves.csv) uses orange 4W, red 6W, blue 8W. [S15B](dose_track.csv) labels blue 4W and orange 8W. Respect each legend and test both assignments. We extract from the native SI image on PDF page 16, origins (200,100) and (200,900). Discharge profiles use the [guide table](dose_guides.csv) and omit rows 177–205. Cycle columns cover 40–200. All three nominally share thermal program, pressure, loading and temperature within each panel. The red cycling series agrees with Fig. 3C to 0.52 mAh/g mean absolute deviation. This is a registration check, not independent replication.

* [Measured mean capacities](dose_comparison.csv) over cycles 40–200 are 124.94, 154.06, 131.11 mAh/g for printed 4, 6 and 8W. At equal yields 4W and 8W need **4.352 and 4.147 V** average to equal the central reconstructed YW work. Their initial means at the slower 0.2C are 3.795 and 3.779 V.
* Give each rival the best surviving prefix of its initial 0.2C trace every cycle, allowing 4.6 V for all extra charge if present. This assumes no positive change in voltage on the common capacity. Then 4W and 8W can reach at most **78.82 and 80.05** kWh/kg at the central readings. [Bounds](dose_gate.csv) use ±4 x and ±2 y pixels per stress unit for S15A plus the Ying capacity errors for B. They use the smallest permitted initial endpoint for the shared prefix to favor extra charge at 4.6 V.
* At the nominal 6W yield ceiling of 0.9574, 8W can tie at **1.047** recovery on the same pristine input under that favorable ceiling. Swapping the S15A association lowers this to **1.021**. With one reading stress the printed association threshold falls to 0.961. Activation, composition, pressure response or different yield can therefore defeat a broad dose claim. Actual aged 4W and 8W voltage series and dry yields would resolve it.

## Replay

Run with Python 3.12 from this directory. The default test uses the standard library and checked-in numerical readouts. It checks pinned local inputs, exact table regeneration, numerical identities, discrete packet enumeration, dose limits, counterexamples and mass witnesses. For source replay save the seven linked Ying and Kong files in a local directory under their original names, renaming the Kong XML to `kong.xml`. File hashes are in [pins.csv](pins.csv). Tested optional dependencies were Pillow 13.0.0 and PyMuPDF 1.26.6. Rendering or color decoding differences can affect exact reproduction.

```sh
python3 -B test_yield.py
F19_YIELD=/path/to/files python3 -B test_yield.py
python3 -B retrieve.py /path/to/files
python3 -B study.py
python3 -B check_linear.py
```

The two scripts `retrieve.py` and `study.py` compare saved results by default. Use `--write` only to regenerate their respective tables. Inspect changes in pins first. The last command is optional, requiring SciPy (tested 1.17.0). All 88 constrained mass cases agree with independent linear programs to within 10⁻⁸. No network or hardware is used by the scripts.
