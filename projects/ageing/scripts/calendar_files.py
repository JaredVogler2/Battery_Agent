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


def main(folder):
    folder.mkdir(exist_ok=True,parents=True)
    files=sources(folder)
    assert len(files)==len({Path(p).name for p,h in files})==35
    def fetch(pair):
        path,digest=pair
        dst=folder/Path(path).name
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
    main(Path(sys.argv[1]))
