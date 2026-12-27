# Source, license and audit of the A123 HPPC data

Pier Giuseppe Anselma, Phillip Kollmeyer, Jeremy Lempert and Ziyu Zhao, [Battery Aging Dataset for HEV Drive Cycles applied to 2.5Ah A123 LFP Cells](https://doi.org/10.5683/SP3/23MFNE), Borealis, 2023, version 1.1. The [source README](https://borealisdata.ca/api/access/datafile/652728) calls this *2.5Ah A123 LFP Battery Cell Aging Data for Hybrid Electric Vehicle Drive Cycles*. [Associated study](https://doi.org/10.1016/j.apenergy.2021.116440) · [Version metadata](https://borealisdata.ca/api/datasets/:persistentId/?persistentId=doi:10.5683/SP3/23MFNE) · [Reproduction](REPRODUCE.md#a123-checks)

The README states CC BY 4.0. We use the catalog's [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) for the adaptations in **a123.tsv**, **a123_formats.tsv**, **results/a123_*.csv** and the adapted data tables in the [A31–A32 paper](../../manuscripts/a123-ageing/). Changes on 27 December 2026 include file indexing, checksums, duplicate identification, time and pause selection, energy calculation, diagnostic flags, forecasts and summaries. Preserve attribution, the license link, notices and indications of changes when sharing these adaptations. No endorsement by the source team is implied. This notice concerns this dataset and its adaptations. Raw files remain external.

## Inventory and exclusions

The [CSV manifest](a123.tsv) pins archive IDs, paths, byte offsets, lengths, CRC32 and SHA-256. [Range retrieval](scripts/borealis.py) checks ZIP directories and local members. [Audit](results/a123_audit.csv) covers all 118 HPPC CSV entries. Hash the bytes starting at the Time Stamp header. There are 114 distinct measurement tables with 4,785,606 non-message rows.

- Each archive contains two copies of its cycle-300 table. Use one. The 300k and 95k cycle-6000 exports numbered 1180 also have identical tables and identify SN1140. Assign that test once to SN1140 in the 95k archive.
- The 95k, 206k and 300k cases yield 29, 42 and 43 distinct HPPC tables for SN1140, SN0756 and SN0030. The folder cycle counts represent repeated vehicle profiles. Relative to a 300-cycle grid through the latest file per serial, SN0756 lacks 8700 and SN0030 lacks 600, 900 and 5100. Do not fabricate missing visits or infer their causes.
- Use actual first and last data timestamps. Some metadata end dates are unreliable. There are 27,565 consecutive repeated program times and no negative clock increments on the audited scales. Step times restart with each procedure/step group.
- Exclude SN1140_1048 (partial beginning), SN0756_1047 (power and memory messages), SN0756_1161 (memory warning and partial end), and SN0030_1240 (power and memory messages and partial end). SN1140_1230 has only two eligible rests. The primary cohort has 109 tests, three initial and 106 subsequent. The inclusive sensitivity restores the first four, on either side of a forecast.
- Require HPPC_4pulse_Return step 1 at the start and HPPC_Multi_Pulse_A12 step 25 at the end for the complete-file flag. This checks structure at the endpoints. It does not establish that every intervening datapoint is present.

## Energy and units

Select approximately 1800 s zero-current pauses at main steps 7, 13 and 19 after the preceding discharge. Check program and step clocks for both readings. The [input table](results/a123_inputs.csv) retains 1,066 pauses across all 114 tests, with V, °C, elapsed s, counters and three Wh outcomes. The pulse column numbers eligible pauses within the observed record. The [analysis](scripts/a123.py) checks the chronology and recomputes which tests may serve as prior visits.

For each remaining suffix compare signed net Wh and Ah counter differences with right-endpoint sums of −VIΔt/3600 and −IΔt/3600, including the first interval from zero on each step clock. Ignore instrument message rows for integration and retain their text in the audit. The alternate main-only outcome integrates only discharge steps of the main procedure. Short pulses with a single sample and boundary recording can contribute to disagreement. Neither measurement is a calibrated reference.

Flag a file if any suffix difference exceeds 0.040 Wh or 0.0125 Ah (0.5% of 8 Wh or 2.5 Ah). **30 of 114** files are flagged, with the largest discrepancy 1.45433 Wh on SN0756_1047. At cycle zero the Wh criterion flags SN0756 rests 1 and 2 and SN0030 rest 1. Maximum initial discrepancy is 0.04377 Wh. The strict subset applies the test to both evaluation files and potential donors. This changes membership and the age gap between tests.

## Format check

For the [three initial MATLAB files](a123_formats.tsv), the [paired replay](scripts/a123_formats.py) finds 15 fewer measurements than in each matching CSV. After omitting those initial CSV rows, voltage, current, temperature and Ah agree exactly. MATLAB power equals voltage times current, yet **all three MATLAB meas.Wh arrays contain only zeros**. The CSV WhAccu columns change and end at −6.7750, −6.7075 and −6.7775 Wh in files 951, 948 and 950. We use the original CSV throughout. The comparison covers only those three pairs.
