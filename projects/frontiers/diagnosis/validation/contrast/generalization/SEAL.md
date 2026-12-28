# F16 · Order of access

28 December 2026, local research log. The CORA archive is public. Anyone could read it, and this log is an internal record of procedure. It has no independent timestamp or third-party blinding.

Before the [plan](PLAN.md) we reviewed protocol metadata and pilot cycles 183 and 185. The first pass over 44 held-out files read all bytes for checksum verification and projected only discharge clocks, stage, cycle and cell voltages for analysis. The separate driving reference supplies nominal current. We recorded the SHA-256 commitments below before the second pass that opens meter columns. [seal.csv](seal.csv) identifies the exact predictions, pulse availability and source pins. Counts of false or missed threshold crossings use the same threshold on both sides, with a separate 7.5 mS screen for a 10 mS target. The post-prediction current audit includes a charge decomposition of signed error. This is a methods transfer test on new instruments and chemistry, with a changed endpoint and marker extraction.

~~~text
a198e00536810ecfd79140729187f0e78367df781874ae8cc12e263289de6872  PLAN.md
4a3cbd27570d66e82ba011af3e0679c314462fc5ebe98de3bc26072ea45241d6  ../instrument.py
49087d17100b9c35161ce00bba66cee4645ba17e0ca03dec6af24c187f55466e  seal.csv
fc9d89f94b6da7b4020b07f6f95e005cc3161687698dcb615f63fd5027dc5383  raw.py
96e0b535f422ccfe18bf4730411b4e4d9a6155f0b25e41ae4e7d6c78fd7ba15d  study.py
fc0d2de1d7e6c0b24062b3b19f051a18018e108f05bd28470e070de647327a3f  score.py
~~~

After opening meters, the first scoring verification stopped on the negative control W_raw, block 215, branch 2. Rounded interval summaries reconstructed 9499.488256 mS against a stored prediction of 9499.488372 mS. We changed the two consistency guards from 0.0001 to 0.001 mS, preserving all values, filters, scoring and cutoffs. Final `score.py` SHA-256 is `81c1425b97e2cb406e73d6a208ad8329877646d4049bb7ac7acc9b9c7403bc2a`. Replacing both guard strings `>1e-3` by `>1e-4` recovers the version above.

## Second half

The additional comparison was chosen after seeing the first 44 files' current outcomes. We wrote the reserve plan before retrieving the 44 reserve files and froze all further methods before opening any reserve current. The pulse detector receives an additional descriptive check against its own matched current intervals. The interval-mean integrity bound was developed after the first comparison and is a sensitivity check. Reserve calculations use the same patched consistency guards. Code for the extra methods, the reserve declaration and predictions before meter access follow.

~~~text
0d9aa738541896f4d48051e3e4a74ffe7f27a8ab0528b53a4fe9b4f8e2d8dd32  RESERVE.md
68bcf630111d9bcee501c68e30fdf5a43da2fdcc9011b1fd0f14421d7445ebe2  reserve/seal.csv
ca962b6d18fbfca8181561a5900c0c999c05fef6826560629f612170e5489080  mask.py
829002c984c96b4dbf1dc8116f1f0424de69f1a1be35dadc0f73dc0183ea1df0  reserve_analysis.py
99eecce11dd9d83eb385366e06e59bb2646d64d1a1a290e3fba44f4e331631dd  integrity.py
ff60d33a03458318a8fd6e947b3f8e57a8fece8d384f84ad72fdb1b5f53a10c5  pulse_check.py
~~~
