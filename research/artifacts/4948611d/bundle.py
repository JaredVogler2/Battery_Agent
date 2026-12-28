"""Build a stand-alone subset from the pinned Git commit plus its release files."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import subprocess

base = Path(__file__).resolve().parent
root = base.parents[2]
sha = (base/'revision.txt').read_text().strip()
out = base/'Battery-experiments.zip'
paths = ['projects/frontiers','projects/charging/scripts/rest_certificate.py',
         'projects/charging/SOURCES.md','projects/charging/REPRODUCE.md',
         'research/patents','research/disclosures.md','research/claims.csv','research/prior-work.md','research/publication-review.md']
paths += ['projects/charging/results/'+f+'.csv' for f in
          ('ambiguity_samples','timing_samples','compatibility_cases')]

def git(*args):
    return subprocess.check_output(['git',*args],cwd=root)

def add(pack,name,value):
    entry = ZipInfo(name,(2026,12,28,0,0,0))
    entry.compress_type = ZIP_DEFLATED
    pack.writestr(entry,value)

def main(final):
    # Keep raw downloads and transient rendering previews out of the bundle.
    files = ['revision.txt','Five-battery-experiments.pdf','render.py','source-verification.txt',
             'README.md','bundle.py','search-verification.txt']
    if final:
        files += ['verification.txt','bundle-verification.txt']
    files += ['exploratory/'+p.name for p in sorted((base/'exploratory').glob('*.py'))]
    content = {name:(base/name).read_bytes() for name in files}
    for name in git('ls-tree','-r','--name-only',sha,'--',*paths).decode().splitlines():
        content['source/'+name] = git('show',sha+':'+name)
    manifest = ''.join(f'{sha256(val).hexdigest()}  {key}\n'
                       for key,val in sorted(content.items()))
    with ZipFile(out,'w') as pack:
        pack.comment = sha.encode()
        for key,val in sorted(content.items()):
            add(pack,key,val)
        add(pack,'SHA256SUMS',manifest.encode())
    with ZipFile(out) as pack:
        assert pack.testzip() is None
        assert pack.comment.decode()==sha and len(pack.namelist())==len(content)+1
        for key,val in content.items():
            assert pack.read(key)==val
    if final:
        names = sorted(files+[out.name])
        (base/'SHA256SUMS').write_text(''.join(
            f'{sha256((base/f).read_bytes()).hexdigest()}  {f}\n' for f in names))
    print(len(content),'verified payload files at',sha)

if __name__=='__main__':
    import sys
    main('--trial' not in sys.argv)
