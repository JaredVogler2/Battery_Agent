# Tracing the selected discharge

[Findings](REPEATS.md) · [Scope](REPEATS_PLAN.md) · [Earlier source checks](IMPACT_REPLAY.md)

Run from this directory in normal Python 3.11+ with the standard library. The first two commands are offline.

~~~sh
python3 -B repeats.py
python3 -B test_repeats.py
python3 -B repeats_figure.py /path/to/1861435.pdf
~~~

## Publisher inputs and optional raw replay

Source by Julius Bahrke, Mathias Rehm, Johannes Natterer, Caroline Wendlandt and Andreas Jossen, Technical University of Munich, 2026, [dataset v1.0](https://doi.org/10.14459/2026mp1840745), [article](https://doi.org/10.1039/D6EB00020G), [article PDF](https://mediatum.ub.tum.de/doc/1861435/1861435.pdf). Adapted scalar tables, comparisons and pixel summaries retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include row filtering, selecting numeric columns, rounding, calculating efficiencies, matching by numerical signatures and comparing chart locations. No endorsement implied.

* Use the [station replay](REPLAY.md) directory for `D` and its pinned `checksums.sha3-512`. Calendar exports may be taken from the same directory or another `C`. Keep `00_Init_CUs` and `01_CheckUp` through `09_CheckUp` as subfolders, with `10_CheckUp` files in the root, as in [the repository downloader](../../../projects/ageing/scripts/calendar_files.py). Only 104 calendar text files on 16 selected serials are used. The filenames are in [repeats_source.csv](repeats_source.csv). The code excludes `00_neu` alternate exports. All 355 text inputs are verified against the manifest.
* From [the release](https://dataserv.ub.tum.de/index.php/s/m1840745), obtain `Sib_Aging_Data/iii_DMA_results/` [Cyc_DMA_reduced.mat](https://dataserv.ub.tum.de/public.php/dav/files/m1840745/Sib_Aging_Data/iii_DMA_results/Cyc_DMA_reduced.mat) and [Cal_DMA_reduced.mat](https://dataserv.ub.tum.de/public.php/dav/files/m1840745/Sib_Aging_Data/iii_DMA_results/Cal_DMA_reduced.mat). The two SHA3-512 digests are manifest lines 2 and 1, respectively. For individual files, under `Sib_Aging_Data/ii_Checkups/cycle_ageing/Good_Cells/` use `100_DOD/00_100_1C` for 8604, 8652, 8723, 8750 and 9255, `100_DOD/00_100_2C` for 8161 and 8186 and `20_DOD/20_40_1C` for 8981. Store the local copies as `8604.mat`, etc., under `M`. The code verifies all eight digests and identical hashes in `All_Cells`.
* This is a fixed-release reader. [repeats_mat.py](repeats_mat.py) selects scalars from the compressed MATLAB streams and nested `data`, with no object execution. For a separate check in MATLAB inspect `all_good_cell_cyc_DMA` and `all_good_cell_cal_DMA`, using one-based rows. Consult `Battery_serial`, `data` → `tFirstLine` and the fields named in [repeats_mat.csv](repeats_mat.csv). The creation headers say July 2025 for all eight individual MATLAB files and 2 September 2025 for both summaries. The latter are not proof of the figure generation date.

~~~sh
D=/path/to/flat/cycling
C=/path/to/calendar
M=/path/to/mat_files
T=$(mktemp -d)
python3 -B repeats_source.py "$D" "$C" "$T/repeats_source.csv"
python3 -B repeats_mat.py "$D" "$M" "$M/Cyc_DMA_reduced.mat" "$M/Cal_DMA_reduced.mat" "$T"
for name in repeats_source repeats_mat repeats_good
do
  cmp "$T/$name.csv" "$name.csv"
done
~~~

## Processing details

[repeats_source.py](repeats_source.py) labels the first six active constant-current and hold pairs in order as arrival discharge, first charge, first discharge, second charge, second discharge and charging before intermittent titration. The latter's program number varies. `n` counts constant-current readings. `t0` is the first elapsed hour, `h` the final step duration and `Ah` the magnitude of final Ah-Step. `V0` and `V1` are the first and last recorded voltages and `count` the final cycle counter for that step. The hold totals use the same endpoint convention. For the eight individual MAT files [repeats_good.csv](repeats_good.csv) compares time, DataSet, step time, line, voltage, current, step Ah, cycle count and state as numeric values throughout the file.

[repeats.py](repeats.py) matches each table row by serial, cohort and absolute discharge Ah within 10⁻⁹ Ah. It verifies time, duration, preceding and following charge and the efficiency ratios within 10⁻⁹ in each field's original units. The displayed percentage precision exceeds measurement certainty and serves record matching. The shared threshold sweep counts discharges strictly above each distinct value and also tests the case where all qualify. Ties are processed together. The two override examples use [the earlier voltage table](../../../projects/ageing/results/sodium_rate_audit.csv) and [charge durations](impact_visits.csv) for nonselected serials. The earlier first-voltage measurements agree within 10⁻⁹ V with the separate raw reader on the 251 curated check-ups. The rules are examples of ambiguity, fitted after inspecting both datasets.

[repeats_figure.py](repeats_figure.py) reads Fig. 9h at original resolution on p. 1171, PDF object 97, RGB image 1661 × 2366 with origin at upper left. Black side strokes center on x = 935 and 1620 for 0 and 3000 EFC. The 100% and 50% horizontal grids center on y = 2156.5 and 2242.5. Use nearest integer coordinates and search ±6 pixels horizontally and ±10 vertically, roughly ±26 EFC and ±5.8 percentage points. White requires all RGB components above 245. Orange requires R > 140, R−G > 65 and G−B > 30. For a visible two-level control use B > 85, B−R > 70 and B−G > 40 at x = 1346–1358 near the blue endpoint. Visible blue pixels occupy y = 2152–2164 and 2207–2220. The row 14 blank test needs no color assignment. The 18th row's two positions coincide in the reduction and cannot distinguish markers in this crowded region.

## Documentation checked

Article pp. 1160–61, 1164–65 and 1170 give check-up order, Eq. 3, the selection discussion, degradation fitting and data availability. [TUM](https://mediatum.ub.tum.de/1840745) and [DataCite](https://api.datacite.org/dois/10.14459/2026mp1840745) describe the data, with no field-level definition identified. The inventory lists 1,512 MAT and 1,195 text files and no MATLAB source or standalone test plan. A limited GitHub file search for `EffAhNewFirst`, `all_good_cell_cyc_DMA` and `MaxTincrBefore` returned no matches. The paper cites [Rehm et al.](https://scispace.com/papers/aging-of-commercial-sodium-ion-batteries-with-layered-oxides-lpm8mgdp0jrn?utm_source=chatgpt&utm_medium=tool) in §2.5 for degradation fitting. Only metadata and abstract information were accessible for that reference in this review. Absence of a rule in the materials checked cannot exclude a separate code release or unpublished processing decision.
