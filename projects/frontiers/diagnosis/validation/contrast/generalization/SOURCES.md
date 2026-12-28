# Data sources and replay

[Study](README.md) · [First declaration](PLAN.md) · [Second declaration](RESERVE.md) · [Order and digests](SEAL.md)

## Archive and changes

Joaquín de la Vega Hernández, Juan Antonio Ortega Redondo and Jordi Roger Riba, [Lithium-Ion Battery Pack Cycling Dataset with CC-CV Charging and WLTP/Constant Discharge Profiles](https://doi.org/10.34810/data2395), Universitat Politècnica de Catalunya, CORA.RDR V3.0, released 15 October 2025, internal version id 6066. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected episodes, transformed signs and units, combined channels, interpolated and integrated measurements and computed new diagnostics. No author endorsement implied. Refer to the [first](sources.csv) and [reserve](reserve/sources.csv) file manifests for file ids, download URLs, original MD5 and verified SHA-256 digests. These tables include the text README and the driving reference in original CSV format despite the Dataverse `.tab` label. The two development cycles 183 and 185 are unnecessary for replay. The raw time series remain outside this repository.

* [Primary article](https://doi.org/10.1038/s41597-025-06229-5) in *Scientific Data* 12, 1942 (2025), [open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC12706042/), [SciSpace search record](https://scispace.com/papers/lithium-ion-battery-pack-cycling-dataset-with-cc-cv-charging-52mde8cd9gmo). The cell specification table gives Panasonic NCR18650B, NCA, 3200 mAh rated at 20 °C. See Methods, Figure 6, Technical Validation and the archive `Readme.txt` for string arrangement, timing, transducers and current profiles. The test bench applies an adapted driving demand from a vehicle simulation to a physical pack. Each string contains twelve series cells and has its own LEM HASS-50S Hall transducer and BMS. The paper describes a transducer accuracy of ≤±1%, power-source current accuracy ±1% + 0.3 A, CAN latency and early buffering problems. These statements cannot validate low-current offsets or certify the accuracy of differences of integrated readings. The pack column is described as a total-current measurement. Independence from the branch channels and any internal processing are unresolved.
* From each selected parquet use only the named contiguous discharge stage, timestamps, cycle label, `Voltage_Cell_P{1..3}S{1..12} [V]` and, after the prediction pass, `Current_Actual_Battery [A]` and `Current_Actual_P{1..3} [A]`. No sensor channel alignment corrections, gap filling, diagnosis from prior labels or fitted scale factors. The driving reference's negative mean `Current Adapted [A]` across 1,801 entries sets the current scale. The README describes a 1,800-step sequence, 38.4 V pack cutoff and 0.64 A per active branch for capacity checks. The article notes that total demand can be scaled by the active branch count. Our fixed comparators use all three strings. A transition in branch status could change the interpretation. The article describes a separate balancing stage and possible intervention on imbalances. Future validation needs contemporaneous status, switching and calibration logs.
* Predecessor benchmark [Cui, Wang, Li et al.](https://doi.org/10.1016/j.patter.2023.100732), [Zenodo](https://doi.org/10.5281/zenodo.7703318) and [our earlier sources](../SOURCES.md) including prior material on paired voltage landmarks, coulomb counting and bounded state comparison. See also [Movassagh et al.](https://doi.org/10.3390/en14144074) on integration errors. Kirchhoff balance, offset cancellation, interpolation of residuals and the scalar linear optimization used here are elementary controls. This study does not establish invention or compare every relevant algorithm.

## Search boundary

We sought independent recorded discharges and controlled resistor changes using SciSpace and a selective DataCite dataset metadata search. The latter included “internal short circuit”, “soft short”, “parallel resistor”, “battery fault”, “self-discharge”, “resistive” and discharge profiles with battery or lithium terms. We also checked prior repository studies to avoid scoring another subset of Cui as new evidence. Examples screened on metadata or access include the following.

* [Series-connected resistive discharge series](https://doi.org/10.21227/f7ax-s197) ([search record](https://scispace.com/papers/experimental-dataset-of-series-connected-inr18650-30q-7zfsl0db9mdq)). We could read its IEEE DataPort description but did not obtain the restricted archive. Resistive service load alone would still differ from a measured local bypass.
* [EV battery fault diagnosis](https://doi.org/10.17632/t42ynjk936.3) describes simulation. [Needle penetration](https://doi.org/10.5281/zenodo.15852706) and [Li-polymer storage self-discharge](https://doi.org/10.25447/sit.21391377.v1) address different experimental regimes.
* No independent graded shunt series suitable for the original paired test was verified in this search. The CORA result only tests transport to observed current redistribution and changing service loads.

## Replay

From this directory run the standard-library offline tests, including every archived score, algebraic sensitivity and fixed input digest. No network is used.

~~~sh
python3 -B test_generalization.py
~~~

For a full independent raw replay, place the files from both manifests plus the [Dataverse metadata](https://dataverse.csuc.cat/api/datasets/:persistentId/?persistentId=doi:10.34810/data2395) as `pack.json` in an external cache. The optional serial fetcher does this and skips files already verified. It expects version 3.0. If the live catalogue changes, recover the pinned version's metadata and files before rerunning. Raw replay used Python 3.12.14, NumPy 2.3.5 and DuckDB 1.4.3. The cache requires about 395 MB of downloads. SQL runs with one thread. A network-free replay is available once the cache is populated.

~~~sh
export F16_PACK=/path/to/external/cache
python3 -B fetch.py "$F16_PACK"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B test_generalization.py
~~~

These are the individual stages. Their default is verification against the repository. To regenerate, append `--write` in sequence on a separate copy of the study. A regenerated output cannot replace the historical order-of-access record.

~~~sh
python3 -B raw.py "$F16_PACK" --pass voltage
python3 -B raw.py "$F16_PACK" --pass meters
python3 -B score.py
python3 -B mask.py "$F16_PACK" --pass voltage
python3 -B mask.py "$F16_PACK" --pass meters
python3 -B reserve_analysis.py
python3 -B pulse_check.py --cache "$F16_PACK"
python3 -B integrity.py
python3 -B common.py
python3 -B figure.py
~~~
