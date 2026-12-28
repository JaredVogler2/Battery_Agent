# Five probes need at least 215 minutes between the first and last recovery origins

F20 · 28 December 2026 · [Experiment and earlier bound](../README.md) · [Proof](proof.md) · [Exact calculation](chain.py) · [Case ledger](bounds.csv)

**[Stronger result using two competing pairs](../clock/general/)** · The updated necessary time is 220.243053 minutes. The proof here supplies its starting lemmas.

**Any five-assay guarantee in the stated model requires an origin span of at least 215.2425519705 minutes**, about 215 min 14.55 s. This improves the previous 196.828034 minute obstruction by 18.41 minutes. The result allows continuous nominal start times, exact end timestamps, overlapping assays and decisions that exploit which results are still pending. It gives no schedule attaining this number. The earliest sufficient time and the earliest necessary time can differ.

The physical question is whether five independently prepared lithium–sulfur specimens could measure recovery to a 100 mAh **diameter** at 330 min. Each fresh specimen starts recovering when its first discharge stops. An assay then draws at an unknown constant rate until the first equality of demand and accessible inventory. These probes destroy the state they are measuring. We ask how close together the five initial cutoffs can be, allowing arbitrary choices of when to assay each specimen. The end of the campaign is later than the last origin.

The key is that partially overlapping assays can have **less flexibility than the number of feedback rounds suggests**. Suppose three remaining trials are spaced so only the first can inform the last. Even if that last trial sees the full first report, the middle trial has to work for either of two different remaining inventory intervals. We exhibit two disjoint measurement requirements on each interval, all four mutually disjoint. The middle trial cannot help in both cases. This argument supplements an independent constraint on the order and spacing of the same physical specimens under a different history.

## Inputs and scope

The inputs are unchanged from the [Zhang figure audit](../../../variation/evidence.md) and [prior calculation](../necessity.md). [Zhang et al., Electrochimica Acta 219 (2016), 502–508](https://doi.org/10.1016/j.electacta.2016.10.032) reported results on 3.4 Ah Li–S cells. We reuse six [digitized experimental rows](../../../physical/zhang.csv) conditional on the stated reading sensitivities. The 300-minute value uses the difference of total and first discharge. Readout rate is confounded with rest length. The calculation keeps the 0.5 Ah/h speed bound, ±32 mAh uniform specimen discrepancy, demand in 0.6732–0.6868 A, ±60 s start error, ±10 mAh charge error and up to 60 s packet lag. Any combination is permissible. No current, true start, live state, fault signal or true stop is visible before the packet.

This is a necessary condition for a deterministic guarantee. The speed limit, agreement between specimens, independence from the readout load, access to prepared specimens and timing assumptions need experimental tests. Neither the new bound nor the archive establishes a physical improvement in capacity. Extra telemetry or known coupling of errors changes the information problem. The [earlier literature review](../../../review/sources.md) covers sequential search methods. No priority claim is made for the proof.

## Reproduction

Run here with Python 3.10+ and the standard library.

~~~sh
python3 -B chain.py
python3 -B test_lower.py -v
~~~

The checker verifies [bounds.csv](bounds.csv) without writing. Pass `--write` to regenerate it. The [tests](test_lower.py) independently cover backward over all fixed batch partitions through four probes, verify four incompatible intervals at each endpoint of the strengthened calculations, and test common physical stops against the historical anchor constraints. A new physical validation should independently record every actual start, end, delivery time and available signal. A live side channel would invalidate the silence argument even with perfect repeatability.
