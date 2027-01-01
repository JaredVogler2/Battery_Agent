"""Build both PDFs with pdfLaTeX. Pass --figures to rebuild the four vector plots."""
from argparse import ArgumentParser
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def build(figures):
    with TemporaryDirectory(prefix='electrolyte-paper-') as stage:
        env = dict(os.environ, SOURCE_DATE_EPOCH='1798761600', FORCE_SOURCE_DATE='1',
                   MPLCONFIGDIR=stage, XDG_CACHE_HOME=stage)
        if figures:
            subprocess.run([sys.executable, '-B', 'figures.py'], cwd=HERE, env=env, check=True)
            subprocess.run(['pdftoppm', '-singlefile', '-png', '-scale-to', '1350',
                            'figures/reversal.pdf', 'figures/reversal'], cwd=HERE, check=True)
        for stem in ('article', 'supplement'):
            for _ in range(2):
                res = subprocess.run(['pdflatex', '-no-shell-escape', '-halt-on-error',
                                      '-interaction=nonstopmode', '-file-line-error',
                                      '-output-directory='+stage, stem+'.tex'],
                                     cwd=HERE, env=env, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, encoding='utf8', errors='replace')
                if res.returncode:
                    print(res.stdout[-2000:])
                    res.check_returncode()
            for line in res.stdout.splitlines():
                if any(word in line for word in ('Overfull', 'Underfull', 'Warning')):
                    print(line)
            print('Built', stem+'.pdf')
        for name in ('article.pdf', 'supplement.pdf'):
            shutil.copyfile(Path(stage)/name, HERE/name)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--figures', action='store_true')
    build(parser.parse_args().figures)
