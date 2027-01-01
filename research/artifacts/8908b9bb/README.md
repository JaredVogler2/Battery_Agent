# Two battery studies for independent review

**1 January 2027 · [Download the ZIP](Battery-F21-F22.zip) · [Read the four-page brief](../../../projects/frontiers/advances/brief.pdf) · [Browse studies](../../../projects/frontiers/advances/) · [Archive checksum](SHA256SUMS) · [Raw-source and package verification log](verification.txt)**

- **F21.** A repeated split in published cold lithium-electrolyte readings, five salt comparisons, competing controls, fitted-curve replay and a proposed blinded experiment.
- **F22.** A small flow-cell design, joint limits for its liquid and solid runs, and a worked example in which the two measured oxidation fractions together rule out a discharge that each simpler test leaves open. Includes a standalone [interactive worksheet](../../../projects/frontiers/flow-inventory/ASSAY.md).

The measurements come from published sources. The experiments and measurement rules remain unvalidated in hardware. See [source notices for conductivity](../../../projects/frontiers/cold-electrolyte/data/), [flow-battery data including CC BY-NC terms](../../../projects/frontiers/flow-inventory/SOURCES.md) and [patent comparisons](../../patents/solutions/).

## Verify the extracted folder

Read [START-HERE.txt](START-HERE.txt), then run from the extracted directory with Python 3.11 or later. The first command uses only the standard library. Both run offline.

```sh
python3 -B -S review.py
python3 -B review.py --extended
```

On the release copy, [review.py](review.py) checked 88 file hashes, 14 claims, 27 tests, three summary charts and the 216 selected grant records. The extended mode uses NumPy, SciPy and Node.js. It verified the liquid inventories, reversal thresholds, 572 two-assay cases and 1,012 comparisons between JavaScript and Python. The two modes end with `PASS. F21 and F22 package verified.`

## Rebuild the ZIP

[The source revision](https://github.com/JaredVogler2/Battery_Agent/commit/8908b9bbca782cfdcb51722b9d90ace321b2e7de) pins the study folders, their tests and the grant files. The package preserves those files byte for byte. It includes the 14 new entries from the larger claim register and small standalone guides linking back to the complete disclosures and patent instructions. The four-page PDF and live worksheet are inside the archive. Raw source deposits can be checked separately using the included instructions.

From this folder in a Git checkout containing the pinned revision, run `python3 -B bundle.py`. The [builder](bundle.py) compares a freshly compressed archive and its SHA-256 with the release copies. Python 3.12.14 was used for this release. Compression library differences can affect the ZIP bytes. Use `--write` only to regenerate the package deliberately.
