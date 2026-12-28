# Battery research checkpoint · 27 December 2026

[Revision e5a8b80d](https://github.com/JaredVogler2/Battery_Agent/tree/e5a8b80dfa48e34bfeb7dd5661a5f8a06371feaa) includes 89 registered findings. The public archive contains research analyses and derivative tables only. Read the dated root README and research/claims.csv. No new physical experiments, filing or submission. Independent replication, contributor and disclosure review remain open.

## Key results

- A34–A38. Of 241 original capacity CSVs, 235 distinct discharges yield 115 pairs and five unmatched first tests. Two pairs with instrument messages were excluded from the primary comparison. A shorter discharge can mask a drop in voltage. Mean voltage rose over the complete discharge while declining over equal delivered charge on 117 of 220 later discharges. This persisted on 88 under illustrative 1% current gain and 1 mV voltage errors.
- Test order rules out A36. In A37, resetting a simple ratio at each earlier matched pair reduced MAE versus persistence by 63.12%. Ah or the first discharge alone performed slightly better. Evidence covers only three serials and the original instruments.
- C40–C42. Unknown positions inside particle-size channels can change model comparisons. A distribution of constant diffusion times gives a fitted time that increases strictly with observation duration. The size distributions of two NMC811 samples permit overlapping ranges for a normalized transient moment. No measured charging advantage follows from the theoretical ranking.

## Checks

1. Unpack this review archive and run `sha256sum --check SHA256SUMS` in its directory. Unpack the enclosed repository ZIP separately.
2. In the repository run `OPENBLAS_NUM_THREADS=1 python3 tools/verify.py --all`. The clean checkout log verification.txt covers 133 Python tests, 26 JavaScript analyses, 89 registered records, Markdown paths and 9 regenerated figures. Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, openpyxl 3.1.5, Node.js 24.22.3.
3. raw-verification.txt records the original capacity and pulse CSV replays and two separate proofs on the original workbook. Follow projects/ageing/REPRODUCE.md and projects/charging/REPRODUCE.md. The public data adaptations and terms are described in projects/ageing/A123_DATA.md. No raw instrument exports or workbook included.
4. With the original capacity CSVs arranged by the downloader, run `python3 independent.py /path/to/borealis-capacity /path/to/repository` in the review directory. independent.txt records this separate implementation using integer measurement channels and NumPy interpolation. This verifies processing of the same experimental records.
