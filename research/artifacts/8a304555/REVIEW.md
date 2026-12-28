# Battery Agent research checkpoint · 27 December 2026

The source archive at 8a304555 includes the A16–A27 and C36–C38 work. Use the README changelog and research/claims.csv to locate each paper, analysis and next test. Extract the archive and run python3 tools/verify.py --all from its root. Raw measurement files are separate. See projects/ageing/REPRODUCE.md and projects/charging/REPRODUCE.md.

## Main result

The two-rate estimate worked on four CY sodium-ion cells in the initial comparison. It failed to transfer to both additional models. Identical reported voltages in 22 of 24 LFP tests force an absolute error above 0.25 Wh in any lookup based only on that voltage. The largest equal-voltage gap is 1.491 Wh. Under an identified starting state, conventional energy accounting helped on those LFP histories but gave poor cold results with two-rate initialization. Repeat under a new schedule with an independent meter and controlled initial charge.

The powder analysis shows that the unknown distribution of sizes within a measured channel can dominate a small difference between powder populations in a spherical model. Check whether agglomerate diameters reflect the actual transport geometry before inferring any difference in charging performance.

## Verification

- verification.txt gives the full offline suite in a clean worktree.
- raw-verification.txt gives the source replay of the cross-model analysis and original pulse measurement pipeline at this revision.
- prior-raw-verification.txt records the previous checkpoint's source replay for the cycling study, published PDF and channel workbook.
- independent.py and replay.py are stand-alone verification aids. Supply the extracted repository and directory containing the 48 downloaded files in manifest layout with python3 replay.py /path/to/repository /path/to/rehm-ocv. This uses cumulative counters from the same test equipment. It is an independent calculation on shared data.
- SHA256SUMS covers the revision file, public source archive, logs, verification scripts and this note.

No bench test, device recommendation, patentability assessment, paper submission or filing. Human review, authorship, prior-art and distribution review remain separate. The package omits source workbooks, raw tester files and private design records.
