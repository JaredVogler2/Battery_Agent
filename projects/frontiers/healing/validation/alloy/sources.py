"""Optional checks on originals. All external files stay outside the repository."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import xml.etree.ElementTree as ET
from urllib.request import urlopen
from alloy import read

PMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
NIST = "https://physics.nist.gov/cgi-bin/Star/compos.pl?matno="
FIG = "https://ndownloader.figshare.com/files/"

# For dynamic pages recheck the facts instead of relying only on the wrapper.
FILES = {
    "allot/pub.html": ("https://patents.justia.com/patent/20220173431",
        "f1ad210fa0fc5ecd2f632a8243b70ba4088cb1373a63959718f2d84f748685cf"),
    "allot/cm400612k_si_001.pdf": (FIG + "4055827",
        "a8a788ff49c58eb97bc937e28cc1b5bb577bcd2ab5e1528159e671693c033aae"),
    "allot/nishiw.xml": (PMC + "PMC4308695/fullTextXML",
        "68eb5bbb18415e4dd206623d5f0b1f9f43809cf1e4f514a0f6901d7af889ee64"),
    "allot/kim.xml": (PMC + "PMC10460900/fullTextXML",
        "1e68196a68fd7e8a835ab168afbcc963001fa2bbe80fbacecf777259ddacac59"),
    "thin/chen.pdf": (FIG + "32389789",
        "66cb39c867ffbf8db966dd9bb50cf28c32768ddad75fb7799e8f600123ee1a8d"),
    "thin/cao.pdf": ("https://www.osti.gov/servlets/purl/1837859",
        "dba9538a0b7600c85ff574cf3abb770fdd3a4fc010dae81df73ced7b666be717"),
    "thin/dusi.pdf": (FIG + "36704245",
        "cab9b10d6d07b8dcb005874305c72af21f81277ae0f30f473e681108017d342b"),
    "thin/al.html": (NIST + "013",
        "f99e18bb0e3134c22dd308c8debaed4479c749d35fe500d164bbe5bdcf0124de"),
    "thin/cu.html": (NIST + "029",
        "234fabf68d41c2d68424da4e914ac83edd2ca9ae496442bce4da1ac813d3e5ad"),
}
ABSTRACTS = {
    "thin/jing.xml": (39188191, "10.1002/adma.202312305",
        "6ef602509b1e0c01db623986f6bc9b0685eaf1e3af88c33effc18d1fbed0f4cb"),
    "thin/hu.xml": (38703350, "10.1002/adma.202401909",
        "9b276189d8940fc2751cfde5df4316432004d26cd8de71266c4665bec3a73fb7"),
}


def acquire(path, url, fetch):
    if fetch and not path.exists():
        with urlopen(url, timeout=60) as response:
            data = response.read(16_000_000)
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    return path.read_bytes()


def check(folder, fetch=False):
    import fitz
    from lxml import html

    def require(s, *facts):
        text = " ".join(s.split())
        for fact in facts:
            if fact not in text:
                raise ValueError("Missing fact " + fact)

    items = {}
    for name, (url, digest) in FILES.items():
        data = acquire(folder/name, url, fetch)
        if sha256(data).hexdigest() != digest:
            if name.endswith(".pdf"):
                raise ValueError("Different original " + name)
            print("Changed XML or HTML. Rechecking selected facts only", name)
        if name.endswith(".pdf"):
            with fitz.open(stream=data, filetype="pdf") as doc:
                items[name] = " ".join(p.get_text() for p in doc)
        elif name.endswith(".xml"):
            items[name] = "".join(ET.fromstring(data).itertext())
        else:
            items[name] = " ".join(html.fromstring(data).xpath("//body//text()"))
    rows = " ".join(f"{i.label} {float(i.f*100):.1f} {int(i.d)}" for i in read())
    require(items["allot/pub.html"], rows.replace("1A 0.0 149","1A 0 149"),
            "0.44 g of the metallic Li and 0.375 g of the elemental Si", "Li 15 Si 4",
            "1.5 g of the positive electrode", "0.023 g of VGCF", "0.239 g", "0.8 g of butyl",
            "1.0 g of a negative", "0.04 g of VGCF", "0.776 g", "1.7 g of n-heptane",
            "0.065 g of the solid", "0.018 g of the positive", "0.0054 g of the negative",
            "Li 0.7 Mn 0.5 Ni 0.2 Co 0.3 O 2", "4.8 V at 0.105 mA", "2.0 V at 0.105 mA")
    require(items["allot/cm400612k_si_001.pdf"], "Li17Si4", "6576.3(2)", "Z 20", "1.163")
    require(items["allot/nishiw.xml"], "10.1038/srep08085", "1007 mAh", "1219 mAh", "Cu pellet")
    require(items["allot/kim.xml"], "10.1002/advs.202301381", "TOF‐SIMS", "Li–Si alloy")
    require(items["thin/cao.pdf"], "7.9 mg", "47 μm", "15.87 mg", "175 Wh", "325 Wh")
    require(items["thin/chen.pdf"], "15 µm", "6 µm", "1.64", "10.2 ×5.2", "Anode layer 23")
    require(items["thin/dusi.pdf"], "2 wt% LiNbO3", "425 mg", "75 mg", "60:35:5",
            "10 mg of the composite cathode", "1.38-4.18 V", "1000 cycles")
    require(items["thin/al.html"], "2.69890E+00")
    require(items["thin/cu.html"], "8.96000E+00")
    for name, (key, doi, digest) in ABSTRACTS.items():
        url = PMC+f"search?query=EXT_ID:{key}&format=json&resultType=core"
        records = json.loads(acquire(folder/name, url, fetch))["resultList"]["result"]
        record = next(x for x in records if x.get("doi") == doi)
        if sha256(record["abstractText"].encode()).hexdigest() != digest:
            raise ValueError("Abstract changed " + doi)
    print("Checked all seven patent rows, recipes, material and inventory facts, two abstracts.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    ap.add_argument("--fetch", action="store_true")
    args = ap.parse_args()
    check(args.folder, args.fetch)
