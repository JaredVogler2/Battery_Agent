"""Offline numerical and source-integrity checks. Optional original-source verification."""
import csv
from hashlib import sha256
import os
from pathlib import Path
import unittest

from evidence import HERE, DOCS, check_sources, check_records, identifier
from challenge import PHI, normalized, run, coatings, blends
from screen_claims import tags


def rows(name):
    with (HERE / (name+".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


class TestClaims(unittest.TestCase):
    def test_ledger(self):
        docs = rows("documents")
        index = rows("claims")
        self.assertEqual([r["patgr"] for r in docs],list(DOCS))
        self.assertEqual(len(index),sum(d[0] for d in DOCS.values()))
        self.assertEqual([r["publication"] for r in rows("scans")],
                         [r["publication"] for r in docs if int(r["scan_pages"])])
        for r in docs:
            id_, number = identifier(r["patgr"])
            self.assertEqual(id_,r["publication"])
            self.assertTrue(r["url"].endswith("/"+number))
            self.assertLessEqual(r["priority"],r["filed"])
            self.assertLessEqual(r["filed"],r["published"])
            self.assertEqual(r["granted"],r["published"] if id_.endswith("B2") else "")
            body = [v for v in index if v["publication"]==id_]
            self.assertEqual([int(v["n"]) for v in body],list(range(1,DOCS[r["patgr"]][0]+1)))
            for v in body:
                self.assertEqual(sha256(v["index_text"].encode()).hexdigest(),v["sha256"])
            self.assertEqual(tags([r["patgr"],r["title"]," ".join(v["index_text"] for v in body)]),
                             r["tags"])
        screen = rows("counts")
        self.assertEqual(len(screen),13)
        for k,n in zip("us_claims hits structures solid high blend energy".split(),
                       (470163,2361,1044,1197,239,247,92)):
            self.assertEqual(sum(int(v[k]) for v in screen),n)

    def test_limits(self):
        c = {(r["publication"],int(r["n"])):r["index_text"] for r in rows("claims")}
        for n,v in ((1,"3.76V"),(5,"2.76V")):
            self.assertIn(v,c["US12015153B2",n])
        self.assertNotIn("potential",c["US12525610B2",1])
        self.assertIn("single particle",c["US12525610B2",1])
        self.assertNotIn("single particle",c["US20210119207A1",1])
        self.assertIn("single particle",c["US20210119207A1",4])
        self.assertIn("single particle",c["US11728467B2",1])
        self.assertNotIn("single particle",c["US20210119199A1",1])
        self.assertIn("lower than 165",c["US20250174628A1",6])
        self.assertIn("tabular",c["US20260103394A1",1])

    def test_contrasts(self):
        run()
        self.assertEqual(list(coatings())[-1][-3:],(-1,-10,-18))
        self.assertAlmostEqual(next(blends())[5],5.88)
        self.assertAlmostEqual(next(blends())[6],5.21)
        for r in rows("interval"):
            diff = float(r["mean_delta_mV"])
            self.assertAlmostEqual(float(r["excess_Wh_kg_active"])*1000,
                                   diff*(float(r["qend_mAh_g"])-10),places=5)
            self.assertEqual(float(r["adverse_low_mV"])>0, r["rate"]=="3C")

    def test_mass_and_energy(self):
        self.assertEqual(normalized([1,0],[10,22]),[1,0])
        for f,x in [([1.1,-.1],[1,1]),([.3],[1]),([1],[0]),([1],[1,1])]:
            with self.assertRaises(ValueError):
                normalized(f,x)
        q = [v for v in rows("headroom") if float(v["cutoff_V"]) == 3]
        self.assertEqual(sum(float(v["Al_Wh_kg"])>300 for v in q),2)
        self.assertAlmostEqual(float(q[1]["dry_margin_mg_cm2"]),.135008,places=6)
        self.assertAlmostEqual(float(q[1]["mean_V_margin_mV_at_fixed_q"]),12.54,places=2)
        values = rows("breakpoints")
        self.assertEqual(len(values),96)
        fixed = 42.52646340 - 22.34519594/(PHI*.9)
        for r in values:
            p = float(r["oxide_mg_cm2"])
            m = float(r["stack_mg_cm2"])
            u = float(r["upper_mWh_cm2"])
            self.assertAlmostEqual(m, fixed+p/(.9*float(r["active_fraction"])),places=6)
            self.assertGreater(float(r["gap_vs_Al_mWh_cm2"]),0)
            for key,g in [("Al",float(r["Al_Wh_kg"])),("300",300)]:
                mass = fixed + p/(.9*float(r["phi_needed_vs_"+key]))
                self.assertAlmostEqual(1000*u/mass,g,places=5)
            # Independently recover each active mass from its electrical contribution.
            for h,p0 in zip(("Al","Mo","O2"),(22.34519594,27.44439351,25.12284023)):
                self.assertAlmostEqual(p*float(r["mass_"+h]),p0*float(r["weight_"+h]),places=6)

    @unittest.skipUnless(os.environ.get("F17_CLAIMS_SOURCE"),"Needs external source cache")
    def test_paper_and_scan_replay(self):
        folder = Path(os.environ["F17_CLAIMS_SOURCE"])
        check_sources(folder)
        run(folder)

    @unittest.skipUnless(os.environ.get("F17_CLAIMS_HITS"),"Needs corpus selections")
    def test_corpus_replay(self):
        check_records(Path(os.environ["F17_CLAIMS_HITS"]))


if __name__ == "__main__":
    unittest.main()
