# Verification record

[Reproduction guide](REPRODUCE.md) · [Review package](review-package.zip) · [Original-source replay output](verification.txt)

**31 December 2026** · Checked in a new directory extracted from the archive, with no Python search path override. All 39 files recorded in the SHA-256 inventory matched before and after rebuilding. The inventory is the fortieth ZIP entry. Rebuilding the calculated bounds, frontier, plots, both PDFs and the ZIP in that directory yielded a byte-identical archive.

| Check | Result |
|---|---|
| Offline replay | All 19 tests passed with Python 3.12.14, site packages disabled. Four input tables matched their digests and seven earlier analysis tables were regenerated in memory. |
| External source replay | All 19 tests passed with the published PDF, XML and supplement available locally. File digests, selected protocol statements, all three rows of Table S2 and all 111 visible graph positions matched. |
| Second extraction | The 15 measurements at three depths differed from the rendered readings by at most 0.220 mAh/g. These are repeat readings of the same five curves. |
| Chemistry and errors | Nine tests include separate enumeration of stoichiometric mixtures, composition and graph corners, threshold signs, precursor arithmetic and the 101-row sensitivity table. |
| Energy and tracers | Four tests cover independent integration of voltage intervals, yield thresholds, interactions and the change in lithium residual with the normalization tracer. |
| Trial decision | Six tests include all 64 combinations of interval endpoints in the paired calculation. Trial records are synthetic. |
| PDF review | Rendered and inspected the article and supplement. The build disables shell escape. The EPS conversion warning does not affect the two PDF plots. |

## SHA-256 checksums

~~~text
cd5a549a016cb378d5c17372d9431ae016461fd6aa6b1ca7a2ddc485daaae805  article.pdf
79c48866ff1f0aa9f53ad8e48e2985f51a47924dbd1adbe33c080b8558c130f2  supplement.pdf
82dd58e533e0e6217a98a7287298f58d0b146dcba19fc8ff0dc277cc66e5cb06  review-package.zip
~~~

The [related model archive](../../projects/frontiers/oxygen/validation/redox/tungsten/models.md) was checked separately. Four tests on archived predictions and five tests on comparison models passed. The model audit checked 72 selected optimizations and 992 fixed pair records across two sets of weights. No new learned-potential calculation was needed. A complete relaxed ranking remains open and has no role in this article.

These are software, source and consistency checks. Independent human scientific judgment, the true sampling uncertainties, matching of powder lots and dry yield require additional evidence.
