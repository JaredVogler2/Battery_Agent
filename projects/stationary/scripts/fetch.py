"""Retrieve the selected efficiency traces."""
import hashlib
from pathlib import Path
import shutil
import sys
import urllib.request

BASE = 'https://dataserv.ub.tum.de/public.php/dav/files/m1762675/Corresponding%20Data%20for%20Rehm%20(2025)/EfficiencyMeasurements/'


def traces(folder, download=False, cold=False, mild=False, warm=False):
    if sum([cold,mild,warm])>1:
        raise ValueError("select one manifest")
    prefix = "warm_" if warm else "mild_" if mild else "cold_" if cold else ""
    hashes = {name: digest for digest, name in
              (line.split() for line in Path(prefix+'inputs.sha256').read_text().splitlines())}
    for line in Path(prefix+'sizes.txt').read_text().splitlines():
        name, size = line.split()
        file = Path(folder) / name
        if download and not file.exists():
            file.parent.mkdir(parents=True, exist_ok=True)
            request = urllib.request.Request(BASE + name, headers={'X-Requested-With': 'XMLHttpRequest'})
            tmp = file.with_suffix('.part')
            with urllib.request.urlopen(request, timeout=180) as response, tmp.open('wb') as f:
                shutil.copyfileobj(response, f)
            if tmp.stat().st_size != int(size):
                raise ValueError(name)
            tmp.rename(file)
        with file.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != hashes[name]:
                raise ValueError(name)
        yield file


if __name__ == '__main__':
    for file in traces(sys.argv[1], True, cold="--cold" in sys.argv[2:], mild="--mild" in sys.argv[2:],
                       warm="--warm" in sys.argv[2:]):
        print(file)
