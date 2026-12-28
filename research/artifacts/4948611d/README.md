# Five battery experiments

28 December 2026 · [Illustrated report](Five-battery-experiments.pdf) · [Downloadable study package](Battery-experiments.zip) · [Research decisions](../../../projects/frontiers/round-three.md) · [Patent review](../../patents/)

The five projects use published measurements to test proposed instruments and materials. They include a zirconate cathode surface treatment, magnesium and calcium inventory controls, two-current thermal recovery, silicon contact tests and cold-cell voltage checks. The analysis found new questions and limits. No cell was built, patentability established or application filed.

## Reproduce the studies

Use Python 3.11+, NumPy and SciPy. After extracting the ZIP, run these commands from the extracted top level.

~~~sh
sha256sum -c SHA256SUMS
python3 -B source/projects/frontiers/verify.py
~~~

The ZIP includes all fifteen investigations, the supporting voltage tables and exponential checker, the U.S. patent screen, review documents, a PDF and verification logs. It is a subset of the [pinned source tree](https://github.com/JaredVogler2/Battery_Agent/tree/4948611d68193448f73eb705e9507069507bae4e). Links outside this subset require the full repository. The source papers, unmodified data archives, grant images and bulk Parquet files stay with their providers. The individual studies link to their sources and explain attribution, retrieval and optional replay.

- [Offline suite](verification.txt) checks the pinned full repository including its figures, claims and Node.js calculations. [Portable check](bundle-verification.txt) covers the extracted studies and patent tests. The ZIP runs 93 tests offline and skips ten optional checks that use external source material.
- [Source verification](source-verification.txt) covers all 103 tests with the optional source inputs enabled, followed by an independent replay of the three original Rehm data files. The 958 candidate discharges yielded 881 matched pairs. See [the methods](../../../projects/frontiers/diagnosis/prototype/) for exclusions.
- [Grant search replay](search-verification.txt) records annual counts and digests from both bulk queries. See [search instructions](../../patents/) for the filter definitions and selected claims.
- [Figure code](render.py) uses Python, ReportLab and DejaVu fonts. Run `python3 -B render.py source` in the extracted folder. [Packaging code](bundle.py) runs inside a full Git checkout containing the [tested revision](revision.txt).
- [Exploratory calculations](exploratory/) preserve early tests of the recovery fit and digitized traces. Run check.py and fit.py from the extracted root with the source folder present. The two pixel probes require Foss Fig. 4 as foss.jpg in the working directory. These drafts predate the obscured-stroke sensitivity and analytical proof. The checked versions in the studies supersede them.

The external [checksum list](SHA256SUMS) covers this release. The ZIP has a separate internal checksum list. The report was regenerated from the extracted package and matched byte for byte. Public disclosure can affect filing rights. Review the [scope of the search](../../patents/) before interpreting any technical comparison.
