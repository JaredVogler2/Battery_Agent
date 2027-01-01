"""Check the cold-electrolyte review package. The default run is offline."""
from argparse import ArgumentParser
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
F21 = HERE.parents[1] / 'projects/frontiers/cold-electrolyte'
NOTEBOOKS = ('20748573', 'TibMont/active-machine-learning-for-sodium-based-batteries-v0.1.2.zip',
             4529498, '5c0fbca63edfcf4b50aba498daf0029297d429179d60b4437288236e62516166')


def run(directory, *args, numpy=False):
    flags = ['-B'] if numpy else ['-B','-S']
    env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
               MKL_NUM_THREADS='1', PYTHONUTF8='1')
    env.pop('F21_CURVES', None)
    print('\nChecking',args[0] if args[0]!='-m' else 'article tests',flush=True)
    subprocess.run([sys.executable,*flags,*args],cwd=directory,check=True,env=env)


def originals(directory, download):
    sys.path.insert(0,str(F21))
    import extract
    files = []
    for item in (*extract.DEPOSITS, NOTEBOOKS):
        if download:
            (directory/item[1]).parent.mkdir(exist_ok=True)
            path = extract.download(directory,item)
        else:
            path = directory/('v0.1.2.zip' if item == NOTEBOOKS else item[1])
        extract.pin(path,item)
        files.append(path)
        print('Verified',item[1],item[3],flush=True)
    archive, comparison, code = files
    run(F21,'extract.py','--archives',archive,comparison)
    run(F21,'independent.py',archive,comparison)
    run(F21,'replay.py',archive,numpy=True)
    run(HERE,'d3.py','--archive',code,numpy=True)
    run(HERE,'checkfits.py',archive,numpy=True)
    return ['--source',code]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--tests',action='store_true',help='add 12 source and 27 manuscript tests')
    parser.add_argument('--fits',action='store_true',help='add NumPy reconstructions and sensitivities')
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument('--originals',type=Path,metavar='DIRECTORY',
                        help='also verify three original files locally, implies --fits')
    inputs.add_argument('--download',action='store_true',
                        help='also fetch, pin and verify the three Zenodo files (~182 MB), implies --fits')
    options = parser.parse_args()
    if sys.version_info < (3,11):
        parser.error('Python 3.11 or newer required')
    if sys.flags.no_site and (options.fits or options.download or options.originals):
        parser.error('Run without -S for the NumPy checks')
    for name in ('audit','grouping','planning','factorial'):
        run(HERE,name+'.py')
    if options.tests:
        run(F21,'test_electrolyte.py','-v')
        run(HERE,'-m','unittest','-v','test_audit','test_grouping','test_sources','test_holdout')
    with TemporaryDirectory(prefix='electrolyte-') as tmp:
        extra = []
        if options.download or options.originals:
            directory = Path(tmp) if options.download else options.originals.resolve()
            extra = originals(directory,options.download)
        if extra or options.fits:
            run(HERE,'priority.py',F21,*extra,numpy=True)
            for name in ('support','setpoint','averaged'):
                run(HERE,name+'.py',numpy=True)
    print('\nAll requested checks passed.')


if __name__ == '__main__':
    main()
