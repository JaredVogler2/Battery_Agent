# Verifying clocks and step counters

[Question recorded before the scan](PLAN.md) · [Archive index](../../../projects/ageing/results/folds.csv) · [Original methods](../../../projects/ageing/REPRODUCE.md)

## Small offline checks

Run in this directory with Python 3.11+ including the standard IANA time zone database. Neither command writes to the repository.

~~~sh
python3 -B station.py
python3 -B test_station.py
~~~

[records.csv](records.csv) includes a header and elapsed duration, plus counts of samples and transitions per file. [events.csv](events.csv) records **derived transition summaries** satisfying any of the audit flags below, including the routine program boundary. These data contain no raw current, voltage or entire discharge waveform. [station.py](station.py) checks aggregate counts against individual flags and compares times among distinct channels with identical explicit numeric tester prefix and overlapping header intervals. Full precision displayed in [summary.json](summary.json) is computational only.

* `same_step` means an adjacent pair in the same program line and command. `directional` further requires Charge or Discharge. For this subset a rollback in mAh equals 1000 times the prior minus current Ah-Step multiplied by +1 for Charge or −1 for Discharge. `rollback` means strictly greater than 1 mAh. A step-counter reset when the command or line changes is excluded. The primary event also requires exactly equal adjacent DataSet IDs and state 1→4. This is a pattern definition. No status-code documentation was assumed.
* `elapsed_back`, `elapsed_equal`, `repeat`, `id_back`, `id_skip` are counts of negative and zero elapsed-time changes, equal IDs, decreasing IDs and forward jumps larger than one. `step_back` and `timer_mismatch` require the same step and count respectively negative step-time changes or disagreement by over 1 s between the two increments. `one_four` and `state_four` count transitions 1→4 and any adjacent pair ending in state 4. The event reducer emits a row on any of these flags except elapsed equality alone. `row` counts data rows from one, independent of the sample ID. Times use seconds from the elapsed clock. `step_dt_s` spans a reset when the line changes. It then has no physical duration meaning.
* In the summary, `status.available_pairs` counts overlapping file pairs, `checks` counts event pairs. The four proximity counts in each row are at most 1, 10, 30 and 600 s inclusive. Anchors use the archive start plus elapsed time, the end minus remaining elapsed time and an elapsed-time fraction interpolated between header endpoints. `paired_windows` reports all files with any header overlap between the earliest and latest of these six estimates per 1→4 pair. `anomalies` gives filename suffix, raw clock gap in seconds, 1→4 count, rollback count, repeated ID count and skipped ID count, restricted to cases with a primary event or a gap above 120 s in absolute value after the time zone adjustment.
* Header arithmetic is initially naive. For a sensitivity, subtract the change in UTC offset from the gap using Europe/Berlin, the local convention expected for the source laboratory. Actual tester timekeeping and adjustments are unverified. Neither March 7 nor September 13 is a transition date in this convention.

## Optional replay of the 818 raw files

Use an existing complete copy from the [original directions](../../../projects/ageing/REPRODUCE.md), including `checksums.sha3-512` and flat text inputs. The raw replay uses a C compiler for speed. `extract.py` checks the pinned publisher manifest, the full file list, unique digests, channel, serial and test headers (six numeric serials receive the MJBRe prefix), then hashes each raw text file while reducing it. [rows.c](rows.c) is a serial parser run inside the Python process. Create the shared library locally in a private temporary directory. The comparisons below leave the bundled reductions intact.

~~~sh
D=/path/to/flat/ageing-transfer
T=$(mktemp -d)
cc -std=c11 -O2 -Wall -Wextra -fPIC -shared rows.c -o "$T/rows.so"
python3 -B extract.py "$D" "$T/rows.so" "$T"
cmp "$T/records.csv" records.csv
cmp "$T/events.csv" events.csv
python3 -B station.py --folder "$T"
python3 -B shape.py "$D"
~~~

[shape.py](shape.py) uses the [earlier independent reader](../ageing_clock.py) on the three MJBRe021 files. For each adjacent visit pair, evaluate the previous voltage at the first interval covering the new delivered charge plus a candidate displacement. Minimize mean absolute voltage error over integer-mAh targets in the indicated half-open range, varying displacement from −10 to +100 mAh by 0.1 mAh, favoring the smaller displacement in ties. Test each estimate on 500–999 mAh. The windows, comparison and grid are retrospective. [Results](shape.csv) use no total charge or end alignment to choose displacement. All windows have support throughout the grid.

**Credit.** Julius Bahrke et al., Technical University of Munich, [2026 archive](https://doi.org/10.14459/2026mp1840745), [article](https://doi.org/10.1039/D6EB00020G). The derived counts, event summaries and registration results retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes comprise grouping by file and tester, clock arithmetic, state-transition summaries, cross-channel comparisons, integration and interpolation. No endorsement implied.
