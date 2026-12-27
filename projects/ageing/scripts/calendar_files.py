"""Fetch the final-calendar folder, without substituting missing records."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib
import sys
import time
from checkups import manifest
from audit import download


def sources(folder):
    return sorted((p,h) for p,h in manifest(folder).items()
                  if '/calendar_ageing/10_CheckUp/' in p and p.endswith('.txt'))


def initial(folder):
    return sorted((p,h) for p,h in manifest(folder).items()
                  if '/calendar_ageing/00_' in p and p.endswith('.txt'))


def main(folder,include_initial=False):
    folder.mkdir(exist_ok=True,parents=True)
    files=sources(folder)
    assert len(files)==len({Path(p).name for p,h in files})==35
    if include_initial:
        files+=initial(folder)
    def fetch(pair):
        path,digest=pair
        dst=folder/Path(path).name
        if '/00_' in path:
            dst=folder/Path(path).parent.name/Path(path).name
            dst.parent.mkdir(exist_ok=True)
        for attempt in range(4):
            try:
                data=dst.read_bytes() if dst.exists() else download(path)
                if hashlib.sha3_512(data).hexdigest()!=digest:
                    raise ValueError(path)
                if not dst.exists():
                    dst.write_bytes(data)
                return
            except OSError:
                if attempt==3:
                    raise
                time.sleep(2**attempt)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch,files))


if __name__=='__main__':
    main(Path(sys.argv[1]),'--initial' in sys.argv[2:])
