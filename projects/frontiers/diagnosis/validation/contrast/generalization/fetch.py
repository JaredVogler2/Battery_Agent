"""Optional, single-stream download of the named CC BY 4.0 CORA archive subset."""
from argparse import ArgumentParser
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256
from time import sleep
import json
from study import read,HERE,digest

CORA="https://dataverse.csuc.cat/api/"
INDEX=CORA+"datasets/:persistentId/?persistentId=doi:10.34810/data2395"


def fetch(cache,tables=(HERE,HERE/"reserve")):
    if cache.resolve().is_relative_to(HERE.resolve()):
        raise ValueError("Keep external data outside this analysis folder")
    cache.mkdir(parents=True,exist_ok=True)
    info=cache/"pack.json"
    if not info.exists():
        with urlopen(INDEX,timeout=100) as f:
            metadata=f.read()
        if json.loads(metadata)["data"]["latestVersion"]["id"]!=6066:
            raise ValueError("Check CORA metadata for V3.0")
        info.write_bytes(metadata)
    for table in tables:
        for r in read("sources",table):
            dst=cache/r["filename"]
            if dst.parent!=cache or not r["url"].startswith(CORA+"access/datafile/"):
                raise ValueError("Unexpected download entry")
            if dst.exists():
                if digest(dst)!=r["sha256"]:
                    raise ValueError("Inconsistent local file "+str(dst))
                continue
            sleep(1.5)
            print(dst.name,flush=True)
            with urlopen(r["url"],timeout=100) as f:
                content=f.read()
            if sha256(content).hexdigest()!=r["sha256"]:
                raise ValueError("Check CORA file "+dst.name)
            dst.write_bytes(content)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("cache",type=Path)
    fetch(cli.parse_args().cache)
