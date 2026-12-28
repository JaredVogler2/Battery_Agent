"""Hosted C99 build, negative cases, independent arithmetic and optional raw replay."""
import csv
from fractions import Fraction as F
from itertools import pairwise
import os
from pathlib import Path
from random import Random
import subprocess
from tempfile import TemporaryDirectory
import unittest

import replay as p


def exact(records):
    """Rational integration of the linear voltage segments, in pJ."""
    total = tail = moment = low_us = i2 = F(0)
    for (t, _, v, q), (t1, _, w, q1) in pairwise(records):
        a, b = sorted([v, w])
        dq, dt = q1-q, t1-t
        total += F(dq * (a+b), 2)
        i2 += F(dq*dq, dt)
        if a >= 3000000:
            continue
        upper = min(3000000, b)
        f = F(upper-a, b-a) if b != a else F(1)
        e = f * dq * F(a+upper, 2)
        tail += e
        moment += e - f*dq*F(a*a+a*upper+upper*upper, 9000000)
        low_us += dt * 1000 * f
    return total, tail, moment, low_us, i2


def float_reference(records):
    pts = [(q / p.UAS_PER_AH, v / 1e6) for _, _, v, q in records]
    r = p.reference.reduce_profile(pts)
    series = .98 * (r["high"] + r["tail"] - .15 * r["stage_in"])
    boost = .98 * (r["high"] + .95 * r["tail"])
    return 1e6*series, 1e6*boost


class Meter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.exe = p.build(cls.tmp.name)
        cls.base = (p.HERE / "demo_current.csv").read_bytes()

    def rejected(self, data, why, args=("i", "2", "5")):
        r = subprocess.run([self.exe, *args], capture_output=True, input=data)
        self.assertEqual(r.returncode, 1, (why, r))
        self.assertEqual(r.stdout, b"")
        self.assertTrue(r.stderr.startswith(("rejected " + why + " ").encode()), r.stderr)

    def test_demo_modes_match(self):
        a = subprocess.check_output([self.exe, "i", "2", "5"], input=self.base)
        b = subprocess.check_output([self.exe, "q", "2", "5"],
                                    input=(p.HERE / "demo_charge.csv").read_bytes())
        self.assertEqual(a, b)
        row, = csv.DictReader(a.decode().splitlines())
        self.assertEqual(int(row["crossings"]), 3)
        self.assertEqual(int(row["energy_pJ"]), 1182720000000000)
        self.assertEqual(int(row["series_low_uWh"]), 319426)
        self.assertLess(int(row["adv95_low_uWh"]), 0)

    def test_malformed_or_interrupted(self):
        for bad in (b"NaN", b"-", b"+12", b"9e3", b"123.0", b" 12", b"1,0",
                    b"1\0", b"1\r", b"1"*128, b"9223372036854775808", b""):
            self.rejected(self.base.replace(b"12000", bad), "syntax")
        self.rejected(self.base[:-1], "incomplete")
        self.rejected(self.base, "count", ("i", "2", "6"))
        self.rejected(self.base, "count", ("i", "2", "4"))
        self.rejected(self.base, "mode", ("unknown", "2", "5"))
        for endpoint, count in (("1", "5"), ("2", "1"), ("4", "5"), ("2", "1000001")):
            self.rejected(self.base, "config", ("i", endpoint, count))

    def test_polarity_time_and_limits(self):
        for a, b, issue in [
                (b"12000", b"-12000", "sign"),
                (b"12000", b"100001", "current"),
                (b"4200000,0", b"4200000,1", "origin"),
                (b"4200000", b"5000001", "voltage"),
                (b"2680000", b"1979999", "voltage"),
                (b"2000000,8000", b"2100000,8000", "endpoint"),
                (b"18000,18000", b"18000,18001", "sync"),
                (b"18000,18000", b"10000,10000", "clock"),
                (b"18000,18000", b"9999,9999", "clock"),
                (b"18000,18000", b"70001,70001", "gap"),
                (b"40000,40000", b"86400001,86400001", "clock")]:
            self.rejected(self.base.replace(a, b), issue)
        for value, issue in ((b"0", "sign"), (b"-1", "sign"),
                             (b"9223372036854775807", "current")):
            data = (p.HERE / "demo_charge.csv").read_bytes().replace(b"192000000", value)
            self.rejected(data, issue, ("q", "2", "5"))
        self.rejected(b"0,0,4000000,0\n1,1,2000000,0\n", "empty", ("q", "2", "2"))

    def test_sticky_error_clears_report(self):
        code = """
#include "monitor.h"
int main(void) {
    f19_meter m;
    f19_report r = {0};
    if (f19_init(&m,F19_Q_UAS,2,2) || f19_push(&m,0,0,4000000,0)) return 1;
    if (f19_push(&m,1,1,2000000,-1)!=F19_SIGN) return 2;
    if (f19_push(&m,1,1,2000000,1)!=F19_SIGN) return 3;
    r.series_low_uWh=42;
    if (f19_finish(&m,&r)!=F19_SIGN || r.series_low_uWh) return 4;
    if (f19_init(&m,F19_Q_UAS,2,2) || f19_push(&m,0,0,4000000,0)) return 5;
    if (f19_push(&m,1,1,2000000,1) || f19_finish(&m,&r)) return 6;
    if (f19_finish(&m,&r)!=F19_CLOSED || r.series_high_uWh) return 7;
    return 0;
}
"""
        exe = Path(self.tmp.name) / "sticky"
        subprocess.run([os.environ.get("CC", "cc"), *p.CFLAGS, "monitor.c", "-x", "c", "-",
                        "-o", str(exe)], input=code, cwd=p.HERE, text=True, check=True)
        subprocess.run([exe], check=True)

    def test_extreme_capacity_and_current(self):
        trace = [(0, 0, 5000000, 0)]
        for i in range(1, 61):
            t = 60000*i
            trace.append((t, t, 5000000 if i < 60 else 1980000, 100000))
        status, row = p.transmit(self.exe, trace, "i")
        self.assertEqual(status, "ok")
        self.assertEqual(row["q_uAs"], 100*p.UAS_PER_AH)
        self.assertEqual(row["i2_mA2ms"], 36000000000000000)
        self.assertEqual(row["energy_pJ"], 1790940000000000000)
        trace.append((3600001, 3600001, 2000000, 1))
        self.assertEqual(p.transmit(self.exe, trace, "i")[0], "capacity")

    def test_random_linear_integrals_and_enclosures(self):
        rng = Random(19325)
        for _ in range(55):
            points = [(0, 0, 4100000, 0)]
            for j in range(20):
                dt = rng.randint(100, 60000)
                t = points[-1][0]+dt
                q = points[-1][-1]+rng.randrange(0, 99999*dt)
                v = rng.choice((3000000, 2999999, 3000001, rng.randint(1980000, 5000000)))
                points.append((t, t, v if j < 19 else 2000000, q))
            status, r = p.transmit(self.exe, points)
            self.assertEqual(status, "ok")
            e, tail, moment, low, i2 = exact(points)
            n = len(points)
            err = n+1500000*r["crossings"]
            for key, true, eps in (("energy_pJ", e, n), ("tail_pJ", tail, err),
                                   ("moment_pJ", moment, err), ("tail_us", low, n),
                                   ("i2_mA2ms", i2, n)):
                self.assertLessEqual(abs(r[key]-true), eps)
            a, b = float_reference(points)
            for value, name in [(a, "series"), (b, "boost")]:
                self.assertLessEqual(r[name+"_low_uWh"], value)
                self.assertGreaterEqual(r[name+"_high_uWh"], value)
            for constant in (-5000, 5000, None):
                actual = [(t, s, v+(constant if constant else rng.randint(-5000, 5000)), q)
                          for t, s, v, q in points]
                a, b = float_reference(actual)
                self.assertLessEqual(r["adv95_low_uWh"], a-b)
                self.assertGreaterEqual(r["adv95_high_uWh"], a-b)
                lo = exact(actual)[3] / 1000
                self.assertLessEqual(r["safe_tail_ms"], lo)
                self.assertGreaterEqual(r["possible_tail_ms"], lo)

    def test_sparse_trace_can_hide_tail(self):
        # Same outer samples, 30 s gap within the accepted contract.
        points = [(0, 0, 4100000, 0), (5000, 5000, 3010000, 50000000),
                  (20000, 20000, 2100000, 200000000), (35000, 35000, 3010000, 350000000),
                  (45000, 45000, 2000000, 450000000)]
        _, full = p.transmit(self.exe, points)
        _, sparse = p.transmit(self.exe, points[:2]+points[3:])
        self.assertGreater((full["tail_pJ"]-sparse["tail_pJ"])/p.PJ_PER_WH, .2)
        self.assertEqual(sparse["crossings"], 1)
        self.assertEqual(full["crossings"], 3)

    def test_stored_public_projection(self):
        rows = p.stored()
        self.assertEqual(len(rows), 10)
        x = list(p.overhead(rows))
        self.assertEqual((p.HERE / "overhead.csv").read_text(), p.encoded(x))
        self.assertGreater(min(r["guarded95_lower_Wh"] for r in x[:4]), 3)
        self.assertLess(max(r["guarded95_upper_Wh"] for r in x[4:]), -7)
        self.assertLess(max(r["nominal98_upper_Wh"] for r in x), 0)
        self.assertLess(max(r["off_only95_upper_Wh"] for r in x[4:]), 0)
        self.assertGreater(min(r["base20mW95_lower_Wh"] for r in x), .6)
        with (p.HERE / "stress.csv").open() as f:
            stress = list(csv.DictReader(f))
        self.assertEqual(len(stress), 100)
        self.assertTrue(all(r["status"] == "sync" for r in stress if r["case"] == "timestamp"))
        self.assertTrue(all(r["status"] == "gap" for r in stress if r["case"] == "stride16"))
        with (p.HERE / "precision.csv").open() as f:
            accuracy = list(csv.DictReader(f))
        self.assertLess(max(abs(float(r["T_error_nWh"])) for r in accuracy), 3)

    @unittest.skipUnless(os.getenv("F19X_SOURCE"), "point F19X_SOURCE to the original archives")
    def test_public_sources(self):
        outputs = p.public(self.exe, Path(os.environ["F19X_SOURCE"]))
        for filename, rows in outputs.items():
            self.assertEqual((p.HERE / filename).read_text(), p.encoded(rows))


if __name__ == "__main__":
    unittest.main()
