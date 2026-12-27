# Reproduction

From this folder, with network access to raw.githubusercontent.com, run

```sh
python -m pip install numpy==2.3.5
python scripts/run.py
python scripts/noise.py
python -m unittest discover -s scripts
```

Tested on Python 3.12.14. Both scripts verify [five input hashes](inputs.sha256) in memory. The first regenerates the protocol and matched comparison tables and prints the permutation results (seed 281). Expect two single-reading mismatches, none for longer runs and 86 correct transfer pairs. The second regenerates expected accuracy under added error. Group indices are zero-based, in source order for discovery and lexicographic profile order for transfer.
