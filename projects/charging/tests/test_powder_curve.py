"""Independent C37 checks, with no PDF or scientific packages required."""
import hashlib
import itertools
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import powder_curve as pc


class PowderCurveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = pc.TRACE.read_bytes()
        cls.trace = pc.decode(cls.raw)
        cls.tables = pc.results(cls.raw)

    def test_reviewed_inputs_and_outputs(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(), pc.CSV_SHA)
        ds, low, high = self.trace
        self.assertEqual(len(ds), 1024)
        step = math.log(ds[-1]/ds[0])/(len(ds)-1)
        self.assertLess(max(abs(math.log(y/x)-step) for x, y in zip(ds, ds[1:])), 6e-8)
        self.assertTrue(all(0 <= x <= y < 29 for x, y in zip(low, high)))
        self.assertEqual([len(t) for t in self.tables.values()], [24, 16])
        for name, rows in self.tables.items():
            path = pc.q.BASE / "results" / name
            self.assertEqual(path.read_bytes(), pc.encode(rows))
        with self.assertRaises(ValueError):
            pc.decode(b"header\n1,2,1\n2,1,3\n")

    def test_left_quantiles(self):
        self.assertEqual(pc.quantile([1, 2, 3], [1, 1, 2], .5), 2)
        cases = {mode: (ds, h) for mode, ds, h in pc.cases(*self.trace)}
        for row in self.tables["powder_curve.csv"][:3]:
            ds, h = cases[row["mode"]]
            for label in (10, 50, 90):
                d = row[f"d{label}_um"]
                before = math.fsum(w for size, w in zip(ds, h) if size < d)
                through = before + h[ds.index(d)]
                self.assertTrue(before < label/100*math.fsum(h) <= through)
            # Equivalent number weights should recover the same D32.
            number = [v/d**3 for d, v in zip(ds, h)]
            moment = lambda k: math.fsum(w*d**k for w, d in zip(number, ds))
            self.assertAlmostEqual(moment(3)/moment(2), row["d32_um"], places=13)

    def test_stroke_vs_all_box_vertices(self):
        ds = [1, 2, 3, 4, 6, 9]
        low, high = [1, 2, 2, 3, 1, 0], [2, 4, 6, 5, 3, 2]
        corners = list(itertools.product(*zip(low, high)))
        medians = [pc.quantile(ds, h, .5) for h in corners]
        for ell in (.1, .5, 2.):
            values = [pc.floor(ds, h, ell) for h in corners]
            got = pc.stroke(ds, low, high, ell)
            expected = min(medians), max(medians), min(values), max(values)
            for a, b in zip(got, expected):
                self.assertAlmostEqual(a, b, places=13)

    def test_full_trace_and_compressed_bounds(self):
        # Direct 160-mode expansion, including small-x columns where C35 switches formula.
        for row, (_, ds, h) in zip(self.tables["powder_curve.csv"][:3], pc.cases(*self.trace)):
            u = [1 - 6/math.pi**2 * math.fsum(
                math.exp(-(2*math.pi*n*.1/d)**2)/n**2 for n in range(1, 161))
                for d in ds]
            direct = math.fsum(h)/math.fsum(v*w for v, w in zip(u, h))
            self.assertAlmostEqual(direct, row["reconstructed_floor"], places=12)
        for r in self.tables["powder_curve.csv"]:
            peak = r["reconstructed_floor"]
            for key in ("c35", "c36", "next"):
                self.assertLessEqual(r[key+"_lo"], peak + 1e-12)
                self.assertGreaterEqual(r[key+"_hi"], peak - 1e-12)
            self.assertAlmostEqual(r["c35_hi"], r["c36_hi"], places=12)
            self.assertLessEqual(r["c35_lo"], r["c36_lo"]+1e-12)
            if r["length_um"] <= .5:
                self.assertLess(r["c36_factor"], r["next_factor"])
                self.assertGreater(r["d50_floor"], peak)
            if r["length_um"] == 1:
                self.assertLess(r["d50_floor"], peak)
            if r["length_um"] >= 1:
                self.assertGreater(r["c36_factor"], r["next_factor"])

    def test_median_discrepancy(self):
        mid = self.tables["powder_curve.csv"][:3]
        self.assertEqual([round(r["d50_um"], 1) for r in mid], [4.2, 4.5, 3.8])
        for r in self.tables["powder_curve_stroke.csv"]:
            self.assertGreater(r["d50_min_um"], 3.85)
            case = next(row for row in self.tables["powder_curve.csv"]
                        if row["mode"] == r["basis"]+"_mid" and row["length_um"] == r["length_um"])
            self.assertLessEqual(r["floor_min"], case["reconstructed_floor"]+1e-13)
            self.assertGreaterEqual(r["floor_max"], case["reconstructed_floor"]-1e-13)


if __name__ == "__main__":
    unittest.main()
