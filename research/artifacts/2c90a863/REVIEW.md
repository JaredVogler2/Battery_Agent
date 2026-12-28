# Research checkpoint · 27 December 2026

Revision **2c90a863fc4a29786882c1b3e035ac3536e44e90** of [Battery Agent](https://github.com/JaredVogler2/Battery_Agent/tree/2c90a863fc4a29786882c1b3e035ac3536e44e90) contains 81 registered findings. See the root README for the dated log and research/claims.csv for evidence and next decisions. Public research only.

## New findings

- **A28–A30.** In 24 HAIDI LFP files the 10-second voltage reduced mean absolute error from 0.12201 to 0.01546 Wh. A known-position baseline gave 0.01430 Wh. All tests retained the original one-hour pauses. Vary load timing independently of measurement time before claiming a practical benefit.
- **A31–A32.** On three A123 cells the timing benefit failed the planned tests, both at cycle zero and over 106 later visits. The MATLAB Wh channel was zero in all three initial records. Reproduction uses the original CSV counters, with independent step-clock integration and record exclusions documented.
- **C39.** An assumed 5% diffusivity difference can reverse a spherical-model ranking of two NMC811 powders at intermediate times. For fixed size labels the all-duration critical ratio lies between 0.95265564319 and 0.95265564320. The bracket concerns mathematical accuracy, with no inference of those diffusivities from particle sizes.

No physical cell or manufacturing test was performed by this project. These working papers and models support research decisions. Human review, attribution, disclosure status, novelty, funding and conflicts require further review before a submission.

## Verify

1. Run `sha256sum --check SHA256SUMS` in the extracted review directory. Unpack the enclosed Battery_Agent archive in a separate folder.
2. From that repository root run `OPENBLAS_NUM_THREADS=1 python3 tools/verify.py --all`. The clean worktree log is verification.txt. It records 110 Python tests, 26 JavaScript analyses, the claim and link checks and 8 regenerated SVG figures. The test environment used Python 3.12, NumPy 2.3.5, SciPy 1.17.0, openpyxl 3.1.5 and Node.js 24.
3. To repeat the independent scoring, run `python3 independent.py /path/to/extracted/repository` from the review directory. It uses only standard-library code with the checked-in measurement extracts, recomputes voltage interval overlaps for HAIDI, reselects A123 donors chronologically and compares both timing forecasts individually. independent.txt records the outcome. This verifies calculations using the same data, with no claim of an independent experiment.
4. Prior source checks are in prior-raw-verification.txt. The new raw replays are in raw-verification.txt. Follow projects/ageing/REPRODUCE.md and projects/charging/REPRODUCE.md for external data. See projects/ageing/A123_DATA.md for CC BY-SA 4.0 adaptations. Raw files and the NMC811 workbook are excluded.
