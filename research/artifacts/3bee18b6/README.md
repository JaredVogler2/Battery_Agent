# Testing five battery ideas

28 December 2026 · [Illustrated report](Testing-five-battery-ideas.pdf) · [Download the reproduction ZIP](Battery-follow-ups.zip) · [Evidence at the tested revision](https://github.com/JaredVogler2/Battery_Agent/blob/3bee18b6de09e8b0f02dea899260cad8a4a65414/projects/frontiers/round-two.md)

Each report page links to the public methods, assumptions and data. The new claims are F06–F10b. The strongest candidate for a methods paper is [the full recovery proof](https://github.com/JaredVogler2/Battery_Agent/blob/3bee18b6de09e8b0f02dea899260cad8a4a65414/projects/frontiers/adaptive/next/proof.md). All numerical findings depend on their stated models. No physical prototype, safety validation, patent search or filing is asserted.

[Read the prototype review](measurement.md) for a finite measurement window and an example in which both models fail.

## Run the portable studies

Unzip the package and run these commands from the extracted folder. Python 3.11+, NumPy and SciPy are sufficient for the offline study checks.

~~~sh
sha256sum -c SHA256SUMS
python3 -B source/projects/frontiers/verify.py
~~~

For the optional source comparisons, read source/projects/frontiers/README.md and the individual studies. YUCA_SOURCE and LAN_SOURCE are source directories. ION_DATA_DIR contains the original barrier compilation. MARIE_PDF points to the original article. These checks use Pillow, openpyxl and PyMuPDF. Voltage examples use three archive-derived tables already stored in the repository.

The ZIP is a tested subset of the full repository. It includes all ten studies, the shared exponential checker, the three voltage tables, study citations, exploratory calculations, the PDF and verification logs. Links to other repository projects require the [full tree](https://github.com/JaredVogler2/Battery_Agent/tree/3bee18b6de09e8b0f02dea899260cad8a4a65414). Source publications and raw data remain with the providers. Follow the source-specific credits and terms in each study.

## Verification records

- [Source replay](source-verification.txt) runs all ten suites with the optional published inputs available. All 62 tests ran, including 31 follow-up tests.
- [Portable replay](bundle-verification.txt) exercises the extracted code without external data. The source-only checks are skipped.
- [Full repository run](verification.txt) runs the broader offline suite on a detached clean checkout of the pinned revision. Its counts overlap the other logs.
- [Revision](revision.txt) identifies the code tested before adding this report. The [manifest](SHA256SUMS) lists SHA-256 checksums for the release files. The ZIP carries its own internal manifest.

The report uses ReportLab and DejaVu fonts. Run `python3 -B render.py source` in the extracted folder or `python3 -B render.py` here in a repository checkout. Set DEJAVU_DIR if the fonts are outside the default Linux directory. The [packaging script](bundle.py) needs the complete Git history through the pinned revision.

## Working calculations and credits

The exploratory directory preserves intermediate model searches and pixel probes from this round. Several scripts are variants with changed resolutions, seeds or time ranges and may expect external files or old workspace paths. The search programs do not establish global bounds. Use adaptive/next/certify.py and healing/next/rate_return.py in the included studies for the verified results. The exploratory files are preserved for the history of the calculations.

The brief adapts figure readings from Lan et al., Yuca et al. and Marie et al. and filtered computations from Devi et al. under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source links and transformations appear in the study pages and on the relevant charts. The diagnostic chart shows synthetic model limits. No endorsement is implied.
