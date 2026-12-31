# Replay the single-particle resistance study

## One command

Run in the repository root or the corresponding directory in the extracted review package. Use Python 3.11 or later with assertions enabled. The numerical replay uses the standard library and no network or solver. It reads the saved data and proofs without replacing them.

~~~sh
python3 -B manuscripts/particle-resistance/reproduce.py
~~~

Expect a zero exit status and `PASS. Model and certificate replay complete.` Add `--tests` for six related suites, including checks against intentionally invalid fits and certificates. With the workbook all 30 tests run. Without it two tests skip the original source import. The core calculations still run.

## What gets checked

The main comparison assumes a shared passive spectrum within each two-state model, constant gain within each state and an absolute allowance of 5% of each measured peak. The frequency variable is in Hz, with the same convention in every ratio.

| Step | Evidence and expected result |
|---|---|
| Optical comparison | [The two-frequency construction](../../projects/charging/scripts/contact_matching.py) gives two passive networks. Each fits all 32 normalized amplitudes. The runner also calculates complex impedance directly from the component values and checks exact equality for 5× versus 20× in both states at 0.2 and 0.4 Hz. The phases are predictions. |
| Optical constraint | [Storage calculation](../../projects/charging/scripts/contact_storage.py) excludes every spectrum with $P\le7.2169745$ for a resistance ratio of at least 20. Here $P$ is the ratio of slow to fast limiting effective series capacitance. A separate feasible circuit has $P=7.216974677665$. |
| Electrical constraint | With $J(f)=-f\,\mathrm{Im}\, Z(if)$, define $d=J(10)/J(0.001)$. If every relaxation rate is at most 10 Hz, the [finite-band checker](../../projects/charging/scripts/contact_band.py) requires $d>7.15$ for the same resistance hypothesis. It also checks circuits that challenge a rate limit. |
| Joint constraint without a rate ceiling | [Bernstein subdivision](../contact-band/dispersion/envelope.py) and [Sturm counts](../contact-band/dispersion/audit/sturm.py) verify the same five certificate trees by different arithmetic paths. There are 312 terminal boxes in total. The sharpest $d\le4$ certificate uses 68 of them and gives $P>1519.469$. One [exact example](../contact-band/dispersion/examples.csv) fits with $P<1519.46944$. |
| Meter uncertainty | If measured $d\le4$ with possible ±2% errors on each endpoint, the true ratio can reach $204/49$. The lower bound becomes $P>1402.57$ and an example has $P<1402.571$. The other trees check $d\le5$, a normalization by $J(0.001)$ and a coarser bound at four. |
| Shorter measurements | [Seven additional certificates and nine examples](certificates/cases.csv) are checked by [windows.py](windows.py). At 0.05 and 10 Hz with a true ratio at most four, 5% optical allowance and $r\ge20$, every fit has $P>1383.71$ and one has $P<1383.73$. At least one outside interval must therefore contribute a factor larger than 18.59. |
| Negative controls | [Endpoint tests](test_windows.py) challenge the shared frequency at 0.01 Hz, a changed gain, a switched endpoint, an excessive multiplier and reuse of a certificate with a looser meter bound. The control with a fivefold change passes the separate optical and electrical checks. |

The optical-only and joint bounds use different feasible examples. All examples are conditional on the indicated assumptions. No electrical ratio or limiting capacitance was measured in this comparison. The 5% allowance is a sensitivity assumption. Precision in the calculations does not quantify experimental error. Both proof checkers use the same input data and proposed multipliers. The replay verifies these certificates without redoing the search for them. A separate physical experiment and an independent mathematical review remain open.

## Optional check against the source workbook

Ben Niu, Wenxuan Jiang, Bo Jiang, Mengqi Lv, Sa Wang and Wei Wang (2022), [Determining the depth of surface charging layer of single Prussian blue nanoparticles with pseudocapacitive behaviors](https://doi.org/10.1038/s41467-022-30058-4), *Nature Communications* **13**, 2316. [Source data](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The researchers supplied the optical data. The transformations and model tests here are a secondary analysis.

Save the original file as `niu.xls` without resaving it through a spreadsheet editor. Install xlrd in a separate environment if necessary. Only this additional check needs xlrd.

~~~sh
python3 -m pip install xlrd==2.0.1
python3 -B manuscripts/particle-resistance/reproduce.py --workbook niu.xls --tests
~~~

Two routines using xlrd check the 16 frequency and amplitude pairs for each condition in sheet `Supplementary Figure19`, enhanced C2:D17 and weak F2:G17. Each decoded number is represented by its shortest round-trip decimal. After conversion to rational numbers each arm is divided by its own peak. Preserve 1.99566085069691 Hz as recorded. The runner rejects a mismatched workbook before parsing and compares all observations with the [archived fractions](../../projects/charging/results/contact_band_amplitudes.csv).

| File | SHA-256 |
|---|---|
| Original workbook, 635,904 bytes | `65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b` |
| Normalized table as UTF-8 with LF line endings | `f8b73662bffcbe979b7ac6e2aad117131530f012aa9f8bbcb77749bdcbbe46a8` |

## Reuse and troubleshooting

- `--files` prints the repo-relative paths needed for the numerical replay and test suites. Preserve their directory layout. This list excludes figures, prose outside this guide, the workbook and optional search software.
- A missing file, stale CSV, failed hash, invalid multiplier or failed sign check stops the run. Retain the error output and check that all files come from the same version. Avoid rounding circuit parameters. The best example has only about $1.7\times10^{-10}$ of peak amplitude to spare.
- The code verifies rational inequalities exactly for the supplied decimal values. Displayed angles and errors use floating point. Report the Python version and operating system if a formatted table differs.


## Additional proof files

In [cases.csv](certificates/cases.csv), L and the optical tolerance are in Hz and fractions of peak, respectively. File names encode both in thousandths. In a name ending in `_meter`, the true ratio cap is 204/49. All examples have $R_Y=20R_X$. Each row gives $R_X$, the two gains, then two (rate, mass) pairs. Seven rows have a matching JSON file. For the other two, the example proves only an upper bound. The tabulated exclusions, examples and conventions are explained in [Supplementary Information, pages S2 to S4](supplement.pdf).

The verifier rebuilds both rational calculations with the endpoint and tolerance fixed in [windows.py](windows.py). At 0.01 Hz the low endpoint is already present in the optical inequalities, so only six distinct frequency factors enter the denominator. At 0.05 Hz there are seven. Both codes traverse the same saved binary partitions and weights. One uses [coefficient subdivision](../contact-band/dispersion/envelope.py), the other [polynomial interpolation and root counting](../contact-band/dispersion/audit/sturm.py). They check 374 boxes in the seven additional exclusions. Each feasible circuit is separately evaluated against all 32 amplitudes. A small residual from a solver cannot certify a lower bound.

## Optional numerical search

From the repository or review archive root, run these commands in a fresh environment with Python 3.12.14. Use a destination that does not exist. [discover.py](discover.py) searches for feasible two-mode fits, prints their parameters and uses [search.py](../contact-band/dispersion/search.py) to seek rational multipliers. Start from the earlier 0.001 Hz solution, solve for six active optical constraints and the electrical constraint, then minimize log total strength including the unit term by constrained optimization. The targets are slightly inside the intervals for rounding. The numbers in the archive were retained only after exact checks.

~~~sh
python3 -m pip install numpy==2.3.5 scipy==1.17.0
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B manuscripts/particle-resistance/discover.py new-proofs --retry-incomplete
~~~

Use `--fits-only` for the circuits alone or `--case L50_e50` to select a row. The optional retry also tests the incomplete exclusions at 1083.90 for 0.10 Hz with 5% allowance and at 335.10 for 0.05 Hz with 7.5% allowance. Both hit the depth budget in the reference environment. A search failure carries no implication of feasibility. The exact archive is the reference because solver choices can vary with platform.

## Figures, documents and review archive

From the same root, the following commands rebuild the plots, plotted tables and both papers in place. Omit `--figures` to reuse the vector plots and skip the Python plotting dependencies. [build.py](build.py) runs pdfLaTeX twice for each document with shell escape disabled. TeX Live 2025/dev on Debian with Palatino, Helvetica, microtype, titlesec, fancyhdr, booktabs, caption and hyperref was used. An epstopdf warning about shell escape is harmless because the figures are PDFs. Font and TeX versions can change layout and PDF bytes.

~~~sh
python3 -m pip install numpy==2.3.5 matplotlib==3.10.8
python3 -B manuscripts/particle-resistance/build.py --figures
python3 -B manuscripts/particle-resistance/bundle.py
~~~

The [bundle script](bundle.py) writes a ZIP with fixed timestamps, a start page and an internal SHA-256 manifest. The archive contains the computational subset, manuscript, supplement, literature notes, figures, sources and optional search code. The publisher workbook stays at its source. Editorial planning and prospective collaborator details stay outside the review archive. To check an extracted copy before rebuilding, run `sha256sum -c SHA256SUMS` from its root. The checksums detect changed files. They do not verify the scientific assumptions.
