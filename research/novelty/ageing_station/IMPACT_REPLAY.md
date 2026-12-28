# Replaying the check-up to DMA crosswalk

[Findings](IMPACT.md) · [Question recorded before reconstruction](IMPACT_PLAN.md) · [Prior timing audit](REPLAY.md)

Run in this directory with Python 3.11+ in normal mode. These offline checks use the standard library, read the bundled tables and leave all files intact.

~~~sh
python3 -B impact.py
python3 -B impact_figure.py
python3 -B test_impact.py
~~~

## Optional reconstruction from publisher sources

Use the [original download instructions](../../../projects/ageing/REPRODUCE.md) and [station verification](REPLAY.md) to assemble a flat directory containing `checksums.sha3-512` and the 818 cycling text files from `Sib_Aging_Data/ii_Checkups/cycle_ageing/All_Cells`. Also obtain [Cyc_DMA_reduced.mat](https://dataserv.ub.tum.de/public.php/dav/files/m1840745/Sib_Aging_Data/iii_DMA_results/Cyc_DMA_reduced.mat) under `Sib_Aging_Data/iii_DMA_results` from [the same release](https://doi.org/10.14459/2026mp1840745). Its 384,575,533 bytes are streamed and checked against the SHA3-512 on manifest line 2. For the figure comparison obtain the [TUM article PDF](https://mediatum.ub.tum.de/doc/1861435/1861435.pdf). Both readers pin the exact versions.

~~~sh
D=/path/to/flat/ageing-transfer
M=/path/to/Cyc_DMA_reduced.mat
P=/path/to/1861435.pdf
T=$(mktemp -d)
python3 -B impact_extract.py "$D" "$T/visits.csv"
python3 -B impact_dma.py "$M" "$T/dma.csv"
cmp "$T/visits.csv" impact_visits.csv
cmp "$T/dma.csv" impact_dma.csv
python3 -B impact_figure.py "$P"
~~~

* [impact_extract.py](impact_extract.py) verifies the entire text file digests against the pinned manifest. It also verifies that curated membership by duplicate MATLAB digest in [folds.csv](../../../projects/ageing/results/folds.csv) agrees with actual `Good_Cells` paths. The curated directory contains MATLAB copies. We analyze the corresponding `All_Cells` text exports and directly check the independent published table. All visits contain the ordered blocks 14, 15, 17, 18 twice before line 21. Endpoint Ah is the sum of the two final Ah-Step counters per direction with signs oriented positive. The alternate integral sums signed current at each right endpoint times the increment of step hours, from zero within each block. [Visit data](impact_visits.csv) include final voltages, constant-current durations, both totals and the inherited timing flags. `state4_1` and `state4_2` identify a state-4 row within each pass. Only 8981 has one, also satisfying the prior primary event rule.
* [impact_dma.py](impact_dma.py) reads a few arrays from the compressed MATLAB v5 MCOS structure. It checks the table name in the first stream, then reads serial strings and the 56-column data/name arrays at the documented byte offsets in the second stream. No MATLAB code is executed. For an independent MATLAB replay load `all_good_cell_cyc_DMA` and take `Battery_serial` and the nine named numeric fields in [impact_dma.csv](impact_dma.csv), one-based rows, retaining NaNs and rounding at 12 decimals. The reader checks that rounding does not create equality between the paired efficiencies.
* [impact.py](impact.py) joins by serial and the magnitude of `MaxAhStep` within 10⁻⁹ Ah of exactly one first or second line-17 `step_Ah` from [sodium_rate_audit.csv](../../../projects/ageing/results/sodium_rate_audit.csv). Verify `tStep` within 10⁻⁸ h using the new reader, `MaxAhStepAtEFC0` against initial pass II, and `SOH` against their capacity ratio. Match each `EffAhNew` field separately against both reconstructed efficiencies within 10⁻⁸ in ratio units. These tolerances test the stored digits, without implying instrument accuracy. Rows are unique, one per matched visit. One of 251 curated visits is unmatched. EFC refers only to values observed in the reduction. The two repeated EFC pairs for serial 029 have separate measured discharges. Keep both.
* [Cell results](impact_cells.csv) and [rankings](impact_ranks.csv) use arithmetic means. Pool every available cycle equally for `both`. `pass` omits only the affected phase's cycle. `state4` and `gap` withhold entire visits having a state-4 row or an absolute adjusted discrepancy over 120 seconds respectively. `common` truncates all serials in a group to its shortest count in date order, while `no_initial` omits each initial check. These last two are separate sensitivity checks on the unscreened data. Neither enforces equal cumulative cycling. For the 0.50 Ah voltage result select the last unflagged supported visit in [sodium_rate_visits.csv](../../../projects/ageing/results/sodium_rate_visits.csv) and average `G_mV` and `G_lo` across serials. No baseline is affected.
* [impact_figure.py](impact_figure.py) reads the PDF's Fig. 11 on p. 1173, object 105, 1630 × 1077 RGB. Pixel coordinates start at zero in the upper left. Locate colored ring centroids in 25 × 25 boxes, using the specified RGB component tolerances. Black horizontal strokes center on y = 363 and 584 for 100% and 70%. Thus CE = 100 − 30(y − 363)/221 in percent. Two pixels correspond to about 0.27 percentage points. Compare the sorted means with the sorted markers. Positive affine x scaling cancels in Pearson correlation. Holding reconstructed CE fixed, perturb each plotted x by ±2 pixels and evaluate all eight corners. For first-cycle means with the event withheld, the corner values span −0.9908 to −0.9873. Keeping the event gives −0.9874 to −0.9834. These are sensitivity cases, without confidence coverage or a claim of serial identification from color.

## Post hoc checks on the 18 duplicated entries

Let $r$ be measured second CE divided by first CE. Four independent multipliers from $[1-g,1+g]$ on the four cycle totals give a smallest ratio $r[(1-g)/(1+g)]^2$. This is attained by lowering discharge II and charge I, raising charge II and discharge I. The first possible tie is at $g=(\sqrt{r}-1)/(\sqrt{r}+1)$ for the smallest observed ratio. This accounts only for errors in the four totals. It does not model shifted cutoffs, correlated drift, interruption or actual device specifications. The 18 visits are successive measurements of one serial.

The 70% brackets use published EFC in row order and always divide by the matched initial measurement of the same type. They identify changes between recorded check-ups and do not interpolate a continuous lifetime. The pass substitution, 70% brackets, matching against plotted points and gain stress test followed examination of the authors' table and are exploratory.

**Credit.** Julius Bahrke, Mathias Rehm, Johannes Natterer, Caroline Wendlandt and Andreas Jossen, Technical University of Munich, 2026, [article](https://doi.org/10.1039/D6EB00020G) and [archive](https://doi.org/10.14459/2026mp1840745). These adapted data and figure measurements retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include scalar selection, rounding, aggregation, phase matching, integration and digitization. No endorsement is implied.
