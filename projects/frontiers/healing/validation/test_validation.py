"""Run in this directory with python3 -B test_validation.py."""
from dataclasses import replace
from hashlib import sha256
from itertools import product
import json
import math
import os
from pathlib import Path
import unittest

import assay
import budget
import core
import design
import kim
import positive
import run
import source
import stack
import transfer
import figure


class Evidence(unittest.TestCase):
    def setUp(self):
        self.b = budget.Budget(**json.loads((core.HERE / "case.json").read_text()))

    def test_pre_reading_notes(self):
        for name, digest in [
            ("plan.md", "5192328d4a024cfbdf2daeb720ea6f9e7d4ae326e490100553460e9774d8d6f0"),
            ("transfer-plan.md", "200f64d4fb58109cf7ee6e72af90fa6bba1174ad4e745246f4c193e5bdf82cdb")]:
            self.assertEqual(sha256((core.HERE / name).read_bytes()).hexdigest(), digest)

    def test_source_order_and_independent_charge(self):
        self.assertEqual(stack.series("cycle"), tuple(range(1, 101)))
        for q, ce, qi in zip(*(stack.series(k) for k in ("q67", "ce67", "charge67_5f")), strict=True):
            self.assertLess(abs(q * 100 / ce - qi), 0.10)
        self.assertEqual([round(sum(stack.series("q" + a)), 2) for a in stack.NP],
                         [3143.50, 8837.00, 10876.00])

    def test_winners(self):
        v = list(stack.frontier())[1:]
        for r in v:
            self.assertLessEqual(abs((r[8] / r[9]) * r[11] - 1), 1e-12)
            h = stack.HEIGHTS[r[0]]
            w = r[2]
            a, b, c = [n * (x + w) for x, n in zip(h, r[7:10])]
            self.assertAlmostEqual(b / (h[1] + r[5]), c / (h[2] + r[5]))
            self.assertEqual(r[6][-2:], stack.NP[max(range(3), key=lambda i: r[i + 7])])
            self.assertLess(a / h[0], b / h[1])
            self.assertLess(a, b)
            self.assertLess(r[-2], r[10])
            self.assertLess(r[10], r[-1])
            sign = 1 if r[10] < 1 else -1
            dq, dh = sign * r[12], sign * r[13]
            self.assertAlmostEqual(r[10] * (1 + dq) / (1 - dq), 1)
            self.assertAlmostEqual(b / (w + h[1] - dh), c / (w + h[2] + dh))
        self.assertAlmostEqual(v[0][5], 179.97028, places=5)
        self.assertEqual(v[4][6], "1=16|10=67")

    def test_asymmetric_branches(self):
        v = list(core.acceptance())[1:]
        self.assertGreater(min(r[5] for r in v if r[0] == "SiO"), 1)
        self.assertLess(max(r[5] for r in v if r[0] in ("alloy", "SiO2")), 0.24)
        self.assertAlmostEqual(v[4][12], 0.77, delta=0.005)
        self.assertLess(max(r[-1] for r in v if r[0] == "alloy"), 0.053)
        self.assertTrue(all(r[-1] > 1 for r in list(stack.lee_ratio())[1:] if r[0] == 10 and r[3] == 200))

    def test_inventory_is_conserved(self):
        for x in (0, 0.25, 1, 3.75, 4.2):
            self.assertAlmostEqual(core.net(core.hosts(x), x), 0)
        self.assertAlmostEqual(core.net(core.rich(0.25), 4.2), 0.25 * core.F * 4.2 / core.SI)
        self.assertLess(core.net(core.hosts(4.2), 3.75), 0)
        for w in (0, .05, .5, 1):
            f = w * budget.fraction(4.2) + (1 - w) * budget.fraction(0.25)
            for nu in core.ENDPOINTS:
                net = core.net(core.mix(core.hosts(4.2), core.hosts(.25), w), nu)
                self.assertAlmostEqual(net, positive.delivered(1000, f, nu, 1))

    def test_table_r2(self):
        for r in list(design.projections())[1:]:
            if r[2] == 6:
                self.assertGreater(r[6], 5.85)
                self.assertLess(r[9], 353.1)
                self.assertLess(r[5], 1.87)
                self.assertAlmostEqual(r[7] * r[4] / 1000, 19.8)
            if r[0:3] == (10, 33.5, 6):
                self.assertAlmostEqual(r[8], 403.7383, places=4)

    def test_cap_boundary(self):
        for r in list(design.envelopes())[1:]:
            name, nu, u, _, _, m, cap, _, _ = r
            core_material = {"Si": core.hosts(), "Li1Si": core.hosts(1),
                             "50Si50alloy": core.rich(.5)}[name]
            total = cap * core.net(core.hosts(4.2), nu) + (m - cap) * core.net(core_material, nu)
            self.assertAlmostEqual(total * u, 19800)

    def test_stress_rectangles(self):
        g = budget.bounds(self.b)
        self.assertTrue(g["conditional_intersection"])
        self.assertAlmostEqual(g["cap_nominal_mg_min"], 0.494, places=4)
        self.assertAlmostEqual(g["cap_nominal_mg_max"], 0.70142, places=4)
        for r in list(budget.trials())[1:]:
            if not r[10]:
                continue
            for cap, mass, tol in product(r[11:13], [9.9, 10.1], [-0.002, 0.002]):
                f = cap / 10 * budget.fraction(4.2) + (1 - cap / 10) * budget.fraction(r[0]) + tol
                self.assertGreaterEqual(positive.delivered(mass, f, 3.75, r[1]) + 1e-10, 3.3 * 6 / r[2])
                self.assertGreaterEqual(mass * f * core.F / 1000 / core.LI * .5 + 1e-10, 1.5)
                self.assertGreaterEqual(21600 / (mass + r[3]), 400)
        for config in [dict(charge_ce=.80), dict(core_x=1), dict(other_mg=48.5),
                       dict(inward_utilization=.70)]:
            self.assertFalse(budget.bounds(replace(self.b, **config))["conditional_intersection"])

    def test_malformed_inputs(self):
        for config in [dict(inward_utilization=0), dict(mass_error_mg=10), dict(core_x=4.2),
                       dict(other_mg=math.nan), dict(outward_mAh=-1), dict(charge_ce=True)]:
            with self.assertRaises(ValueError):
                replace(self.b, **config)
        with self.assertRaises(ValueError):
            assay.amount(2, 3.75, 4.2, 0.5)
        self.assertIsNone(positive.loading_range(400, 220, 20, 3.3, 400, 20, 0)[0])

    def test_independent_normalizations(self):
        rows = list(transfer.transfer())[1:]
        for a, b in zip(rows[:12], rows[12:24], strict=True):
            self.assertEqual(a[3], b[3])
            self.assertLess(abs(a[9] / b[9] - 1), .02)
            self.assertGreater(a[13], 1.5)
        self.assertTrue(all(r[9] == "" for r in rows if r[4] == "normalized" or r[1] == "NCM"))
        for k in (22, 42, 57):
            a, b, c = transfer.energies(k)
            self.assertLess(a[1], b[1])
            self.assertLess(b[1], c[1])
        self.assertAlmostEqual(list(transfer.integrated())[-2][4], 28.18668, places=4)

    def test_material_and_rate(self):
        rows = list(kim.benchmark())[1:]
        for block in (rows[:3], rows[3:]):
            self.assertLess(block[0][7], block[1][8])
            self.assertGreater(block[2][7], block[1][8])
            self.assertGreater(min(r[12] for r in block), .05)
            self.assertAlmostEqual(block[1][4], block[1][3] / block[1][2])
            self.assertLess(block[0][3] / block[0][2], block[0][4])
            self.assertGreater(block[2][3] / block[2][2], block[2][4])
        self.assertLess(max(r[7] for r in list(kim.operating())[1:] if r[0] == "3b"), 174)
        self.assertAlmostEqual(list(kim.tradeoff())[8][4], 5.9349182, places=6)
        for r in list(kim.reserve())[1:]:
            if r[1] == "stress" and r[3:6] == (3.75, .95, 1.05):
                self.assertLess(r[9], 1)
                self.assertGreater(r[8], .6)

    def test_common_axis_and_dense_recheck(self):
        c25, c50 = list(kim.alternatives())
        self.assertTrue(c25["overlaps"])
        self.assertFalse(c50["overlaps"])
        self.assertGreater(c50["shared_ICE_low"], c50["printed_ICE_high"])
        summary = list(kim.benchmark())[1:]
        dense = list(core.read("kim_dense.csv"))
        self.assertEqual(len(dense), 2)
        for t, a, b, z, r in [(25, 443, 513, 107, c25), (50, 444, 520, 108, c50)]:
            # Exhaust integer errors including the shared span. It cancels exactly.
            ratios = []
            span = kim.SOURCES[t][6]
            for dx, dy, dz, ds in product(range(-3, 4), range(-3, 4), range(-1, 2), range(-2, 3)):
                qi = (b+dx-z-dz)/(span+ds)
                qo = (a+dy-z-dz)/(span+ds)
                ratios.append(qo/qi)
            self.assertAlmostEqual(r["shared_ICE_low"], min(ratios))
            self.assertAlmostEqual(r["shared_ICE_high"], max(ratios))
            check = next(x for x in dense if int(x["temp_C"]) == t)
            self.assertGreaterEqual(int(check["used_columns"]), 300)
            self.assertLess(min(ratios), float(check["ICE"]))
            self.assertGreater(max(ratios), float(check["ICE"]))
            base = next(x for x in summary if x[:2] == (t, 0))
            self.assertLess(abs(float(check["Wh_kg_material"]) / base[7] - 1), .0033)
        self.assertAlmostEqual(c50["implied_CAM_mg_cm2"], 50.64)
        self.assertAlmostEqual(c50["return_from_input_low"], 9.763107296, places=8)

    def test_disc_error_budget(self):
        rows = list(kim.discs())[1:]
        self.assertEqual(len(rows), 4)
        for item, slack in zip(rows, [1.408750, -1.153092, 2.036469, 20.773651], strict=True):
            _, _, q, m, frac, area, uah, ug, limit, extra, drop, margin, margin_zero = item
            self.assertAlmostEqual(extra, slack, places=6)
            self.assertAlmostEqual(uah, q * 1000 * math.pi * (6/20)**2)
            self.assertAlmostEqual(ug, m * 1000 * area)
            self.assertAlmostEqual(margin_zero/uah, frac)
            self.assertAlmostEqual(ug + extra, limit)
            self.assertAlmostEqual(kim.K * limit, .95 * uah)
            self.assertAlmostEqual(kim.K * ug, .95 * (uah - drop))
            self.assertAlmostEqual(margin, kim.K * extra)
            self.assertGreater(margin_zero, 0)
        self.assertLess(rows[1][4], .05)
        for temp, lo, hi in [(25, .5209091, 1.2484409), (50, .8880094, 1.6739985)]:
            data = [r for r in list(kim.benchmark())[1:] if r[0] == temp]
            self.assertAlmostEqual(data[0][15], lo, places=6)
            self.assertAlmostEqual(data[2][15], hi, places=6)
            corners = [q / ce - mass * kim.K
                       for q, ce, mass in product((data[0][3], data[2][3]),
                             (data[1][5]-.0005, data[1][5]+.0005),
                             (kim.SOURCES[temp][1]-.05, kim.SOURCES[temp][1]+.05))]
            self.assertAlmostEqual(min(corners), data[0][15])
            self.assertAlmostEqual(max(corners), data[2][15])

    def test_conditional_rejection(self):
        for r in list(positive.substitution())[1:]:
            self.assertGreater(r[10], r[11])
            self.assertLess(r[12], 400)
        p = list(positive.thin_stack())[1:]
        self.assertTrue(p[0][-1])
        self.assertFalse(p[2][-1])
        self.assertFalse(p[3][-1])
        self.assertLess(p[1][10], 0.2)

    def test_sharp_certificate(self):
        for m, nu, quiet, interference in product((2.8, 3.2), core.ENDPOINTS, (0, .25), (0, .5)):
            q = assay.amount(m, nu, quiet, 0.35) + interference
            self.assertAlmostEqual(assay.threshold(m, nu, quiet, q, interference), .35)
            self.assertGreater(q - interference, assay.amount(m, nu, quiet, .36))
            self.assertLess(q - interference, assay.amount(m, nu, quiet, .34))
        v = [r for r in assay.witness() if r[1] == "stress" and r[4:7] == (4.4, .25, .25)]
        self.assertEqual(len(v), 2)
        self.assertTrue(all(r[11] > 1 for r in v))

    def test_ambiguity_in_returned_charge(self):
        rows = {r[:2]: r for r in assay.witness() if r[4:7] == (4.4, .25, .25)}
        for t, binding in [(25, "stress"), (50, "from_input")]:
            self.assertEqual(rows[t, "either"][2:], rows[t, binding][2:])
            self.assertEqual(rows[t, "either"][3],
                             min(rows[t, "stress"][3], rows[t, "from_input"][3]))
        self.assertAlmostEqual(rows[50, "either"][7], .321135232, places=8)
        self.assertAlmostEqual(rows[50, "either"][8], .351135232, places=8)
        self.assertAlmostEqual(rows[50, "either"][11], 1.01507669, places=8)

    def test_external_diffraction_control(self):
        v = [r for r in assay.graf() if r[7:9] == (105, 3.75)]
        self.assertEqual(sum(r[10] > 0 for r in v), 3)
        for row in v:
            self.assertLess(abs(row[5] - row[3]), 0.05)
            self.assertEqual(row[-2:], (0, 0))

        original = [r for r in assay.graf() if r[7:9] == (105, 3.5)]
        self.assertEqual([round(r[-2], 2) for r in original], [30.25, 0, 0, 7.17])
        self.assertTrue(all(r[-1] == 0 for r in original))

    def test_graphic(self):
        self.assertEqual((core.HERE / "inventory.svg").read_text(), figure.render())

    def test_outputs(self):
        run.replay()

    @unittest.skipUnless(os.getenv("F17_SOURCE"), "optional original source audit")
    def test_originals(self):
        source.audit(Path(os.environ["F17_SOURCE"]))


if __name__ == "__main__":
    unittest.main()
