"""Offline integrity, traceability and technical regressions. Optional raw hits."""
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
from statistics import mean
import unittest
from urllib.parse import urlparse

import catalog
from compare import generate, key, reorder
from controls import previous
from documents import HOSTS, frames, verify
from extract import HERE, claims, collect, digest, identifier, read, signature
from motifs import normalized, rules


def optional(name):
    value = os.environ.get(name)
    return Path(value).resolve() if value else None


class TestArchive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.idx = {r["patgr_publication"]: r for r in read("index.csv")}

    def test_sources(self):
        self.assertEqual(len(catalog.FILES), 16)
        self.assertEqual(sum(n for n, _ in catalog.FILES.values()), 18_875_400_985)
        for _, h in catalog.FILES.values():
            self.assertRegex(h, "^[a-f0-9]{64}$")
        # Two varint deltas, two kinds and two varint lengths, one >127.
        self.assertEqual(list(catalog.sizes(b"\x00\x81\x01B2A1\x0a\x90\x01", 2)), [10, 144])
        with self.assertRaises(ValueError):
            list(catalog.sizes(b"\x00B2\x00", 1))

    def test_gates_and_shards(self):
        self.assertEqual(len(self.idx), 6831)
        self.assertEqual(len(read("index.csv")), len(self.idx))
        by_file = Counter((r["shard"], pub[:2]) for pub, r in self.idx.items())
        totals = Counter()
        for r in read("counts.csv"):
            self.assertEqual(int(r["hits"]), by_file.pop((r["shard"], r["country"])))
            n, g, t, c, h = (int(r[k]) for k in
                             ("rows", "gate", "triaged", "triaged_with_claims", "hits"))
            self.assertTrue(0 <= h <= t <= g <= n and 0 <= c <= t)
            if r["country"] != "US":
                self.assertEqual(c, 0)
            totals.update({r["country"]: n, "gate": g, "technical": t, "with_claims": c})
            self.assertRegex(r["triage_sha256"], "^[a-f0-9]{64}$")
        self.assertFalse(by_file)
        self.assertEqual(totals, dict(US=22_330_397, EP=9_284_319, WO=6_255_248,
                                      gate=2_698_080, technical=875_636, with_claims=470_163))

    def test_motifs(self):
        counts = defaultdict(Counter)
        total = 0
        for pub, r in self.idx.items():
            self.assertRegex(pub, r"^[A-Za-z0-9-]+$")
            self.assertRegex(r["record_sha256"], r"^[a-f0-9]{64}$")
            matches = r["matches"].split("|")
            self.assertEqual(matches, sorted(set(matches)))
            total += len(matches)
            for group in {m.split(".")[0] for m in matches}:
                counts[group][pub[:2]] += 1
            if pub[:2] in ("EP", "WO"):
                self.assertEqual(sorted(rules(r["title"], None)), matches)
        self.assertEqual(total, 7674)
        self.assertEqual({k: (c["US"], c["EP"], c["WO"]) for k, c in counts.items()},
                         {"F16": (695,147,101), "F17": (1787,115,97), "F18": (934,77,133),
                          "F19": (2222,7,11), "F20": (624,8,7)})
        self.assertEqual(normalized("Li₁₅Si₄ – ION"), "li15si4 ion")
        self.assertIn("F17.silicide", list(rules("silicon battery", "Li₁₅Si₄")))

    def test_previous_screen(self):
        earlier = {r["patent_id"] for n in ("matches", "expanded") for r in read("../"+n+".csv")}
        newer = {n for c,n,k in (p.split("-") for p in self.idx)
                 if c == "US" and k in ("A","B1","B2")}
        self.assertEqual((len(earlier), len(newer), len(earlier & newer)), (1096,2294,286))
        results = read("controls.csv")
        self.assertEqual([r["patgr_publication"].split("-")[1] for r in results], previous())
        self.assertEqual(Counter(r["stage"] for r in results), dict(matched=5, outside_motifs=9))
        for r in results:
            pub = r["patgr_publication"]
            self.assertEqual(pub in self.idx, r["stage"] == "matched")
            if pub in self.idx:
                self.assertEqual(r["record_sha256"], self.idx[pub]["record_sha256"])

    def test_selected(self):
        self.assertEqual(identifier("US-2020017293-A1"), ("US20200017293A1", "20200017293"))
        self.assertEqual(claims("1 - 28 . (canceled)\n 29 . A cell.\n30. The cell."),
                         {29: "A cell.", 30: "The cell."})
        selected = read("selection.csv")
        self.assertEqual(len({r["patgr_publication"] for r in selected}), 47)
        keys = [(r["study"], r["patgr_publication"], n)
                for r in selected for n in r["claims"].split()]
        self.assertEqual(len(keys), len(set(keys)))
        expected = read("selected.csv")
        self.assertEqual(keys, [(r["study"],r["patgr_publication"],r["claim"]) for r in expected])
        for r in expected:
            i = self.idx[r["patgr_publication"]]
            self.assertIn(r["study"], i["matches"])
            self.assertEqual(i["publication"], r["publication_date"])
            self.assertEqual(r["text_sha256"], digest(r["text"]))
            pub, number = identifier(r["patgr_publication"])
            self.assertEqual(pub, r["publication_id"])
            self.assertEqual(r["link"], "https://patents.justia.com/patent/" + number)

    def test_transcriptions(self):
        self.assertTrue(reorder("ab12cd", "abcd12"))
        self.assertFalse(reorder("ab12cd", "abc912"))
        pairs = read("comparison.csv")
        self.assertEqual(Counter(r["status"] for r in pairs),
                         dict(same_key=159,block_order=1,different=2,not_compared=4))
        for r, c in zip(read("selected.csv"), pairs, strict=True):
            for col in ("patgr_publication", "claim"):
                self.assertEqual(r[col], c[col])
            one = key(r["text"])
            self.assertEqual(c["indexed_key_sha256"],digest(one))
            self.assertEqual(int(c["indexed_chars"]),len(one))
            self.assertEqual(c["indexed_key_sha256"] == c["second_key_sha256"],
                             c["status"] == "same_key")
            self.assertEqual(bool(c["second_key_sha256"]), c["status"] != "not_compared")
            if c["status"] == "not_compared":
                self.assertEqual(r["publication_id"], "US12308382B2")

    def test_supplement(self):
        searches = read("queries.csv")
        results = read("supplement.csv")
        self.assertEqual(Counter(r["result"] for r in searches), dict(ok=9,unavailable=27))
        self.assertEqual(len(results),138)
        self.assertEqual(len(set(r["publication"] for r in results)),138)
        for q in searches:
            group = [int(r["position"]) for r in results if r["query_id"] == q["query_id"]]
            self.assertEqual(group, list(range(1, int(q["saved"] or "0") + 1)))
            self.assertEqual(bool(group),q["result"] == "ok")

    def test_scans(self):
        pages = defaultdict(list)
        for row in read("images.csv"):
            self.assertRegex(row["image_sha256"], "^[a-f0-9]{64}$")
            pages[row["publication"]].append(row)
        for doc in read("documents.csv"):
            pub = doc["publication"]
            u = urlparse(doc["url"])
            self.assertEqual(u.scheme, "https")
            self.assertIn(u.hostname, HOSTS)
            self.assertRegex(doc["sha256"], "^[a-f0-9]{64}$")
            if doc["format"] in ("scan", "partial_scan"):
                self.assertEqual([int(r["page"]) for r in pages[pub]],
                                 list(range(1, int(doc["pages_available"]) + 1)))
            else:
                self.assertNotIn(pub, pages)
            if optional("PATGR_DOCUMENTS"):
                path = optional("PATGR_DOCUMENTS") / (pub + ".pdf")
                verify(doc, path.read_bytes(), pages[pub])
        self.assertGreaterEqual(len(pages), 40)
        self.assertGreaterEqual(len(pages["US20230223517A1"]), 9)
        self.assertGreaterEqual(len(pages["US11626591B2"]), 27)
        self.assertEqual(list(frames(b"no images")), [])

    def test_technical_examples(self):
        rows = read("../../../projects/frontiers/diagnosis/validation/features.csv")
        sample = [r for r in rows if r["group"] == "CC811" and r["shunt"] == "1"
                  and 10 <= int(r["slot"]) <= 100]
        self.assertEqual(len(sample), 50)
        def loss(r, v):
            h = float(r["volt_hours"]) if v is None else v * float(r["active_h"])
            return abs(float(r["net_mAh"]) / h - 1000 / int(r["slot"]))
        scores = [round(mean(loss(r,v) for r in sample), 3)
                  for v in (2.75,3.475,4.20,3.79981074,None)]
        self.assertEqual(scores, [17.059,5.161,4.826,2.742,2.588])
        gains = [mean(loss(r,3.79981074)-loss(r,None) for r in sample if r["cell"]==c)
                 for c in {r["cell"] for r in sample}]
        self.assertEqual((len(gains),sum(x>0 for x in gains),round(mean(gains),3)),(10,4,0.155))
        self.assertEqual(round(35.4213/2.75, 2),12.88)
        self.assertEqual(round(35.4213*85.57/1e4, 3),0.303)
        self.assertEqual(round((2*9.6+75*0.21)/3, 2),11.65)

    @unittest.skipUnless(optional("PATGR_HITS"), "set PATGR_HITS to replay 6831 records")
    def test_replay_hits(self):
        cache = optional("PATGR_HITS")
        self.assertEqual(collect(cache), (HERE/"selected.csv").read_text())
        missing = Counter()
        for pub, r in self.idx.items():
            doc = json.loads((cache/(pub+".json")).read_text())
            self.assertEqual(doc[0],pub)
            self.assertEqual(signature(doc),r["record_sha256"])
            self.assertEqual(sorted(rules(doc[1],doc[2])),r["matches"].split("|"))
            if pub.startswith("US-") and not doc[2]:
                missing.update({v.split(".")[0] for v in r["matches"].split("|")})
        self.assertEqual(missing,dict(F16=1,F18=10))

    @unittest.skipUnless(optional("PATGR_COMPARE"), "set PATGR_COMPARE to replay HTML")
    def test_html(self):
        self.assertEqual(generate(optional("PATGR_COMPARE")), (HERE/"comparison.csv").read_text())


if __name__ == "__main__":
    unittest.main()
