"""Offline tests. Python 3.10+ and a C99 compiler for the counterexample."""
import csv
from itertools import product
from random import Random
import unittest

import balance
from bench import (Bin, GATES, HERE, MAP, at_load, classify, first_count, integrated,
                   line_curve, loss, rating, screen, solve)
import metrology
from replay_bench import table
from witness import demonstrate, traces


def rows(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


class Hardware(unittest.TestCase):
    def test_map_monotonicity_and_report(self):
        for line in MAP:
            for index, (a,b) in enumerate(zip(line,line[1:]), start=1):
                self.assertGreater(a-index*(b-a), 0.)
        self.assertAlmostEqual(at_load(line_curve(48), 12), .8958)
        self.assertAlmostEqual(at_load(line_curve(48, True), 12), .8925)
        self.assertAlmostEqual(max(abs(a-b) for a,b in zip(MAP[1], MAP[3])), .0321)
        for v in (32., 36., 40., 48., 48.64):
            for i in (11.7, 13.497):
                for n in range(first_count(i), 5):
                    j = solve(v,i,n)
                    self.assertAlmostEqual(j*(1+5*n/(v*at_load(line_curve(v),j))), i, 8)
        self.assertIsNone(solve(48, 13.497, 1))
        self.assertIsNone(solve(44, .7, 4))

    def test_ratings(self):
        self.assertEqual(first_count(11.7), 1)
        self.assertEqual(first_count(13.497), 2)
        self.assertAlmostEqual(13.497 - (12+1.399), .098)
        self.assertAlmostEqual(rating(32), .95555555555)
        self.assertAlmostEqual(rating(36), 1.)
        self.assertGreater(metrology.control_min(), 48)
        for k in range(1665):
            v = 32 + .01*k
            self.assertLess(v*13.497, metrology.control_rating(v))
        self.assertLess(70*13.497, 1200)
        self.assertLess(70*13.497, 1500)

    def test_latch_and_rebound(self):
        trace = [(0, 50.), (1, 47.), (2, 50.), (3, 33.), (4, 52.)]
        self.assertIn((4, False), classify(trace, 1))
        self.assertGreater(screen(trace, 1, 11.7)["max_bus_V"], 70)
        self.assertAlmostEqual(GATES[-1], 34.04)

    def test_caps(self):
        energy = (.001/2)*(48.24**2-48**2)
        self.assertAlmostEqual(1e6*energy/560, 20.622857, 5)
        self.assertAlmostEqual(.001*560*.038/energy, 1.842616, 6)
        self.assertAlmostEqual(.001/2*(68.24**2-48.24**2), 1.1648)


class Meters(unittest.TestCase):
    def test_indistinguishable(self):
        a,b = demonstrate()
        self.assertEqual(a["fields"], 23)
        self.assertAlmostEqual(a["tail_Wh"], b["tail_Wh"])
        self.assertLess(a["upper_pct"], 95)
        self.assertGreater(b["lower_pct"], 95)
        self.assertLess(a["mapped_pct"], 96)
        self.assertGreater(b["mapped_pct"], 96)
        for row in (a,b):
            self.assertLess(row["lower_pct"], row["flat_pct"])
            self.assertGreater(row["upper_pct"], row["flat_pct"])

    def test_charge_bins(self):
        rng = Random(19)
        for n in range(1,5):
            for eta in (.84,.86,.91):
                s = Bin(n)
                exact = 0.
                for _ in range(100):
                    v, dq = rng.uniform(32.,48.), rng.random()
                    s.add(dq, v, v)
                    exact += dq*loss(v,n,eta,5.16,.24)
                lo, hi = s.bounds(eta,5.16,.24)
                self.assertLessEqual(lo,exact)
                self.assertLessEqual(exact,hi)

    def test_quadrature(self):
        for _,_,trace in traces():
            coarse = integrated(trace,11.7,1)[0]
            fine = integrated(trace,11.7,1,
                              quadrature=tuple(((j+.5)/16-1,1/32) for j in range(32)))[0]
            self.assertLess(abs(coarse-fine), .0001)

    def test_four_channel_worst_case(self):
        rng = Random(29)
        for _ in range(200):
            v, j, a = rng.uniform(34,50), rng.uniform(6,12), rng.uniform(1,6)
            b, r = 16., rng.uniform(.5,1.)
            lo, hi = balance.watts(v,j,a,b,r)
            vl, vh = balance.BOX.span(v, True)
            vnodes = (vl, vh)
            if vl < 48 <= vh:
                vnodes += (48., 48.-1e-10)
            direct = [(x+w)*y - (r if x < 48 else 1.)*x*(y+z)
                      for x,y,z,w in product(vnodes, balance.BOX.span(j,False),
                                             balance.BOX.span(a,False),balance.BOX.span(b,True))]
            self.assertAlmostEqual(lo, min(direct), 7)
            self.assertAlmostEqual(hi, max(direct), 7)
            if not vl < 48 <= vh:
                s = r if vh < 48 else 1.
                l,h = balance.watts(v,j,a+j,b+v,r,False)
                box = balance.BOX
                margin = (8*box.gain*s*v*j + 2*(2*s-1)*box.volts*j + 2*s*box.amps*v)
                self.assertGreaterEqual((h-l)-(hi-lo)+1e-9, margin)

    def test_integrator(self):
        points = [(120., 45., 10., 1.25, 5.)]
        d = (50*10-.95*45*11.25)*.98/30
        lo,hi = balance.integrate(points,.95,0.,error=balance.ErrorBox(0,0,0))
        self.assertAlmostEqual(d, lo)
        self.assertAlmostEqual(d, hi)
        with self.assertRaises(ValueError):
            balance.watts(42., 10., 1.25, 5., .95)
        with self.assertRaises(ValueError):
            balance.integrate([], .95, 0.)
        with self.assertRaises(ValueError):
            balance.integrate([(1, 44, float("nan"), 1.25, 5)], .95, 0.)

    def test_archives(self):
        reference = {(r["cycle"],r["protocol"]):float(r["tail_Wh"])
                     for r in rows("../converter/reference.csv")}
        cases = rows("results.csv")
        self.assertEqual(len(cases), 20)
        for r in cases:
            t = float(r["tail_Wh"])
            self.assertAlmostEqual(sum(float(r[f"tap{n}_Wh"]) for n in range(1,5)), t, 5)
            self.assertAlmostEqual(t, reference[r["cycle"], r["arm"]],5)
            if r["study"] == "Zheng14":
                self.assertGreater(float(r["unmapped_active_Wh"]),t)
                self.assertFalse(r["curve_pct"])
                continue
            self.assertLess(float(r["max_util_pct"]),100)
            self.assertGreaterEqual(float(r["min_bus_V"]),48)
            self.assertLess(float(r["max_bus_V"]),70)
            self.assertGreater(float(r["min_load_pct"]),50)
            self.assertLess(float(r["floor_pct"]),float(r["curve_pct"]))
            self.assertGreater(float(r["ceiling_pct"]),float(r["curve_pct"]))
            self.assertEqual(float(r["floor_pct"])>95, r["first"]!="4")
        self.assertEqual((HERE/"readback.csv").read_text(),table(list(metrology.comparisons())))
        for file, expected in [("readback.csv", {"full":0,"active":6,"normalized":0}),
                               ("balance.csv", {"branch":16,"terminal":14})]:
            for key,count in expected.items():
                passed = 0
                for r in rows(file):
                    lo,hi = float(r[key+"_lo_Wh"]),float(r[key+"_hi_Wh"])
                    self.assertTrue(lo <= float(r["delta_Wh"]) <= hi)
                    passed += int(lo*hi > 0)
                self.assertEqual(count,passed)


if __name__ == "__main__":
    unittest.main()
