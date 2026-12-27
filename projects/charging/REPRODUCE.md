# Reproduction

From this folder, with network access to raw.githubusercontent.com, run

```sh
python -m pip install numpy==2.3.5
python scripts/run.py
python scripts/noise.py
python -m unittest discover -s scripts
```

Tested on Python 3.12.14. Both scripts verify [five input hashes](inputs.sha256) in memory. The first regenerates the protocol and matched comparison tables and prints the permutation results (seed 281). Expect two single-reading mismatches, none for longer runs and 86 correct transfer pairs. The second regenerates expected accuracy under added error. Group indices are zero-based, in source order for discovery and lexicographic profile order for transfer.

## Second transfer and design

Run these additional commands in the same environment.

```sh
python scripts/replicate.py
python scripts/baselines.py
python scripts/design.py
```

The first uses replication.sha256, the second reuses inputs.sha256 and the last runs offline. Expect 19/31 and 26/31, then 86/120 for the test2 change rule and 93 pairs for the 65% design. Exact enumeration is intended for these small groups (maximum eight cells).
