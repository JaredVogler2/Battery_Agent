# Verification record

31 December 2026 · [Review package](review-package.zip) · [Replay instructions](REPRODUCE.md) · [Recorded output](verification.txt)

## Checks on the extracted archive

The ZIP was extracted to an empty directory. Python 3.12.14 on Linux ran the offline command with `-B -S`, with the Python search path override removed and site packages disabled. A second run enabled PyMuPDF 1.26.6 and supplied the 2016 source PDF. Both runs passed **28 tests in five suites**. The recorded output is from the second run.

| Check | Outcome |
|---|---|
| Integrity | All 77 files listed in the ZIP manifest passed SHA-256 checks before and after rebuilding. The manifest itself is entry 78. |
| Reconstruction | Regenerating both count tables, both plots, their CSV data, both PDFs and the archive produced a byte-identical ZIP in this environment. |
| Source PDF | The original Zhang et al. manuscript fingerprint and the extracted figure table matched. The program selected six experimental readings at the specified first discharge rate. |
| Timing series | The archived table fingerprint matched. The raw Zenodo download returned HTTP 403 during this review. Its independent re-extraction remains pending. These data enter the timing illustration only. |
| Count calculations | Both directions of the common-origin coverage calculation agree. The whole-second sequential thresholds were checked with rational arithmetic, including an alternative backward scan and perturbations near the first four limits. The last limit uses an explicit pair indistinguishable at every permitted command. |
| Schedule | Checked 2,592 policy rows, 19,656 candidate lead pairs for the restricted optimum, 276 synthetic histories on each of two clocks and 3,040 timing combinations on selected whole-second paths. |
| Pilot checker | The historical readings alone are compatible with zero mismatch without concavity. The included synthetic pair requires at least 35.8333 mAh and rejects the assumed 32 mAh limit. |

All eight article pages and six supplement pages were rendered and checked for layout. The two plots use calculated data. The offline build disables shell escape. The TeX package warning about disabled EPS conversion is expected because the figures use PDF directly.

## SHA-256 digests

~~~text
b663abaf0483658efdd31f9ad3dc67551db02585350cae737fafdfae6cd3ef8f  article.pdf
e664b257af69ab84320293039b54d4d2df87d3b421ce3ad35943a64420abefd0  supplement.pdf
f47669c1fb3796f42d99fc63824dc1ac6445dba7f9eb2769861dcda83c239bd7  review-package.zip
~~~

The checks establish internal reproducibility for the stated inputs. Additional AI-assisted checks do not supply independent human peer review. The empirical error limits, independence of recovery from readout, experimental utility and mathematical priority are unresolved. See the [scientific handoff](submission.md) for specific challenges.
