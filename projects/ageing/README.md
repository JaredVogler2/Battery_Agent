# Ageing and usable energy across battery histories

[Voltage gaps in 33 sodium-ion cells](../../manuscripts/sodium-rates/) tests the Samsung finding in a second chemistry. Fourteen increases and one decrease survive the meter allowances. The decrease occurs on the only trace with a repeated sample number. [Reproduction](REPRODUCE.md#sodium-rate-and-registration-tests)

[Local voltage tests](../../manuscripts/shared-windows/) show that the two apparent contradictions at ±0.5 °C each depend on a single visit containing abrupt temperature changes. Allowing a separate temperature coefficient up to 10 mV/K per visit still leaves 27 contradictions after the sensitivity screen. [Reproduce](REPRODUCE.md#shared-windows-and-temperature-audit)

[Rate comparisons](../../manuscripts/rate-visits/) pair 287 visits at 0.5C, 1C and 2C. Energy and capacity diverge differently with load. The [temperature study](../../manuscripts/rate-visits/thermal.md) checks a common voltage model across the three currents. [Reproduce](REPRODUCE.md#matched-discharge-rates)

[Energy and capacity](../../manuscripts/window-transfer/) compares 818 sodium-ion check-ups and 289 Samsung 30T tests. The six Samsung cases reached 80% of reference energy before 80% of charge. [A joint error test](../../manuscripts/window-transfer/order.md) establishes a strict lead in four cases. [LFP cutoff sensitivity](../../manuscripts/cutoff-sensitivity/) shows why recorded endpoints and perturbed first crossings need separate comparisons. [Reproduction](REPRODUCE.md#discharge-windows-and-threshold-order)

[Voltage timing](../../manuscripts/rest-information/) compares 1,355 readings at seven times during each original rest. On HAIDI the early estimate usually reproduced the pulse-position baseline. The [A123 follow-up](../../manuscripts/a123-ageing/) tested a different laboratory and three driving histories. Both timing comparisons failed the planned improvement criterion there. [A123 audit and license](A123_DATA.md) · [Reproduction](REPRODUCE.md#voltage-during-rest)

The [paired A123 study](../../manuscripts/capacity-energy/) checks 241 capacity exports. First confirmed 80% energy and capacity crossings agreed. A shorter discharge can raise mean voltage even as voltage over equal delivered charge falls. [Source audit](A123_DATA.md#paired-1c-discharge-checks) · [Replay](REPRODUCE.md#paired-capacity-tests)

## Sodium-ion life benchmark

**Decision on 2026-12-27** — Use the complete cycle-ageing collection and keep each serial in one fold. The [28 December follow-up](../../manuscripts/window-transfer/) reports observed threshold visits and censoring. [Methods note](../../manuscripts/archive-audit/README.md) · [Evidence register](../../research/claims.csv)

## Discharge rate and forecast timing

[Pulse comparison](../../manuscripts/intermittent-energy/) · [Two-rate test](../../manuscripts/rate-change/) · [818 cycling checks](../../manuscripts/forecast-timing/) · [Verification](REPRODUCE.md#forecast-timing-and-pulse-tests)

The 1C result failed on [two other cell models](../../manuscripts/chemistry-transfer/). Repeated LFP voltages can hide large changes in energy. [Reproduce the transfer and history comparison](REPRODUCE.md#additional-cell-models). Keep the original full energy checks. A quality flag set after discharge can hide a large miss in a forecast issued at rest.

## Energy available after storage

[Which cells disappear from a rested-voltage test?](../../manuscripts/energy-transfer/) · [525-export verification](REPRODUCE.md#transfer-and-follow-up)

Six large overestimates in 164 calendar checks came from two cells with incomplete follow-up. In two separate samples of cycling measurements the previous prediction error helped on average but did not protect against individual overestimates. The second sample used the same archive and many of the same cells. Retain complete measurements and investigate discontinuities before interpreting unusually low readings.

[Calendar manuscript, A05–A06](../../manuscripts/calendar-checks/) · [Rested voltage test, A07](VOLTAGE.md) · [Intervening visits, A08](SEQUENCE_PLAN.md)

In 35 cells, comparing energy before recharging gave a different answer depending on whether two brief rests were included. Record that energy separately from capacity after recharging. In 22 cells a rested voltage lookup reduced mean error relative to the assigned charge level, but a later measurement exceeded the overestimate limit. Retain full checks.

[Calibration sensitivity and voltage limits](VOLTAGE_LIMITS.md) · [Cycling transfer protocol, A09–A10](CYCLING_ENERGY_PLAN.md) · [Previous energy and prediction error, A11](HISTORY.md)

A cell's last prediction error helped correct the voltage lookup on 18 of 22 later visits. It won only eight comparisons against carrying forward the last energy measurement, with one tie. The comparison needs independent cells with varied changes in charge.

## Diagnostic benchmark

[A02–A03 results](BENCHMARK.md) · [A04 transient voltage comparison](POLARIZATION.md) · [Raw and offline reproduction](REPRODUCE.md)

The 15-minute estimate passed its internal mean-error test. It underestimated all 24 reference capacities in a second study and missed the cold comparison target. Keep full reference discharges for now. The models estimate the current discharge only. The lifetime question below remains open.

## Use the A01 index

[folds.csv](results/folds.csv) maps each unique MATLAB file to its source path, checksum, normalized cell identifier, protocol, multiplicity and test fold. For each outer run select one fold for evaluation and the other two for training. Fit preprocessing and any model selection within the training cells only. Preserve the test cells as unseen units. Use an additional protocol holdout to evaluate new schedules. An outer fold contains all nine protocols, so this index alone cannot test that claim.

[coverage.csv](results/coverage.csv) counts paths and identifiers. Read expected overlap as probabilities under independent file-level assignment. [sample.csv](results/sample.csv) records one downloaded triplet. The duplicate paths reflect the source's multiple ways to organize the same records. No issue with the source study is alleged.

## Reproduce

With Python 3.11+ from the repository root, run

```sh
python projects/ageing/scripts/audit.py --verify-sample
python -m unittest discover -s projects/ageing/scripts
git diff -- projects/ageing/results
```

The first command downloads the public TUM checksum manifest and three sample files (~8.5 MB total). A changed manifest fails closed. Omit --verify-sample for a manifest-only refresh. The tests work offline. No MATLAB objects are executed. A01 index results use the cycle_ageing branch only and exclude text exports, calendar data and degradation mode fits.

## Next scientific question

Can protocol-matched early measurements improve prediction of later usable energy over a simple initial capacity baseline? Before estimating performance, verify sequence order, check-up definitions, temperature, cumulative throughput and reasons for missing records against the source documentation. File counts cannot stand in for cycles survived. Audit whether protocols have follow-up at a common horizon. If they do, freeze that horizon, metric, censoring treatment and a cell-level comparison before scoring. Stop if there is no comparable endpoint. Do not treat the nine curated serials as independent replication.

## Source

Julius Bahrke et al., [Ageing data for commercial sodium-ion batteries, including Check-ups and degradation mode analysis](https://doi.org/10.14459/2026mp1840745), Technical University of Munich, 2026. [Associated article](https://doi.org/10.1039/D6EB00020G). The index and calculations are derived from the supplied file inventory. The source retains its own terms.
