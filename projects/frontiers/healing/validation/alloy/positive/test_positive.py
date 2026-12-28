"""Offline consistency, independent physical checks, and optional scan replay."""
import csv
import hashlib
import math
import os
from pathlib import Path
import unittest
import positive as m


def read(name):
    with (m.HERE/name).open() as f:
        return list(csv.DictReader(f))


class TestPositive(unittest.TestCase):
    def test_saved_tables(self):
        import plot
        self.assertEqual((m.HERE/"net.svg").read_text(),plot.render())
        for name, data in m.outputs().items():
            self.assertEqual((m.HERE/name).read_text(), data, name)

    def test_scan_checks(self):
        for c, row in zip(m.calibration(), read("endpoint_check.csv"), strict=True):
            self.assertEqual(c.fig, int(row["fig"]))
            self.assertLess(abs(float(row["charge_last_dense_x"])-c.charge), 4)
            self.assertLess(abs(c.voltage(float(row["charge_top_dense_y"]))-4.8), .02)
            self.assertLess(abs(c.q(float(row["discharge_x_intercept"]))-c.d), .65)
        # ±5 pixels on the endpoint and ±3 on both horizontal tick positions.
        c = m.calibration()[-1]
        for dx in (-5,5):
            for l in (-3,3):
                for r in (-3,3):
                    q = (c.charge+dx-c.left-l)*250/(c.right+r-c.left-l)
                    self.assertTrue(150 <= q <= 154)

    def test_interpolation_and_smoothing(self):
        self.assertEqual(m.isotonic([1,5,4,3,7]), [1,4,4,4,7])
        self.assertEqual(m.at_voltage([(0,4),(1,3),(2,3),(3,2)],3), 1)
        with self.assertRaises(ValueError):
            m.at_voltage([(0,4),(1,3)], 2)
        with self.assertRaises(ValueError):
            next(m.interpolate([(0,4),(1,3)], [1.01]))
        with self.assertRaises(ValueError):
            list(m.integrate([(0,4),(0,3)]))

    def test_delivered_csv(self):
        trace = read("profile.csv")
        self.assertEqual(len(trace), 1085)
        v, w = [], []
        for k, row in enumerate(trace):
            q = float(row["discharge_mAh_g"])
            self.assertAlmostEqual(q,k*.2)
            self.assertAlmostEqual(float(row["charge_mAh_g"]),151.8691589)
            self.assertAlmostEqual(q-float(row["charge_mAh_g"]), float(row["aligned_mAh_g"]))
            v.append(float(row["positive_V_vs_Li"]))
            w.append(float(row["integral_Wh_kg"]))
        self.assertAlmostEqual(v[0],4.5753247)
        self.assertEqual(v[-1],2)
        self.assertTrue(all(a >= b for a,b in zip(v,v[1:])))
        self.assertLess(abs(sum(v[1:-1])*0.2 + .1*(v[0]+v[-1])-w[-1]), 1e-5)
        self.assertAlmostEqual(w[-1],784.78657,places=5)
        self.assertTrue(all(abs((a+b)*.1+t-u)<2e-7
                            for a,b,t,u in zip(v,v[1:],w,w[1:])))

    def test_orthogonal_integral(self):
        # Horizontal slices under a monotone V(q), independent of trapezoids in q.
        for axis in m.calibration():
            pts = m.samples(axis)
            low, high = pts[-1][1], pts[0][1]
            n = 3000
            dq_voltage = (high-low)/n
            qs = (m.at_voltage(pts, low+(j+.5)*dq_voltage) for j in range(n))
            w = low*axis.d + math.fsum(qs)*dq_voltage
            direct = list(m.integrate(pts))[-1][-1]
            self.assertLess(abs(w-direct), .02)
            if axis.fig == 7:
                self.assertLess(abs(w/axis.d-3.61986),.0001)
            else:
                self.assertLess(abs(w/axis.d-axis.table_v_hundredths/100),.005)

    def test_voltage_bands(self):
        # Exact step-function integrals, no continuity imposed.
        p = [(0,4),(1,3),(2,2)]
        self.assertEqual(m.voltage_band(p,0,0), (2.5,3.5))
        self.assertEqual(m.voltage_band(p,3,0), (2.,4.8))
        self.assertEqual(m.voltage_band(p,.5,0,2,4), (2.25,3.75))
        with self.assertRaises(ValueError):
            m.voltage_band([(0,2),(1,3)], 1,.01)
        rows = read("bands.csv")
        self.assertEqual([int(r["overlap_table_rounded"]) for r in rows],
                         [1]*8+[0,0,0,1])
        x=m.calibration()[-1]
        self.assertAlmostEqual(m.charge_voltage(x,m.ROOM),4.434836,5)

    def test_inventory_independent_milligram_basis(self):
        # Rebuild in mAh per physical disc before dividing by g positive.
        mp = 18.e-3*1.5/(1.5+.023+.239)
        mn = 5.4e-3/(1+.776+.04)
        li = mn*.74*.44/.815
        si = mn*.26 + mn*.74*.375/.815
        room_cell = (si/28.085*3.75 - li/6.94)*96485.33212/3.6
        self.assertAlmostEqual(room_cell/mp,m.ROOM)
        self.assertAlmostEqual(mp*m.intake(),.3*m.F*mp/m.mass())
        self.assertAlmostEqual(m.D-m.ROOM-m.intake(),33.619827,places=5)
        self.assertAlmostEqual((m.D*mp-room_cell)/mp/m.UNIT+.7,1.1175922,places=6)
        with self.assertRaises(ValueError):
            m.intake(y=.95, na=.06)

    def test_critical(self):
        for row in read("chemistry.csv"):
            z, o, active = (float(row[k]) for k in ("initial_Na","O","oxide_fraction"))
            y,t = m.critical(na=z, oxygen=o, active=active)
            for a,b in [(y,1.),(.7,t)]:
                self.assertAlmostEqual(m.intake(a,b,z,o,active)+m.ROOM,m.D)
                self.assertLess(m.intake(a+.001,b,z,o,active)+m.ROOM,m.D)
                self.assertGreater(m.intake(a,b-.001,z,o,active)+m.ROOM,m.D)

    def test_counterexamples(self):
        rows = read("transfer.csv")
        self.assertGreater(float(rows[4]["x_min_C154"]),1.)
        self.assertLess(float(rows[5]["x_min_C154"]),1.)
        self.assertGreater(float(rows[5]["x_max_C150"]),1.)
        self.assertGreater(float(rows[5]["min_non_Si_for_charge"]),34.)
        first = read("sinks.csv")[0]
        self.assertGreater(float(first["need_mAh_gLPS"]),310.)
        self.assertLess(float(first["eight_e_share"]),.27)
        self.assertGreater(float(first["gap_after_218_mAh_gplus"]),10.)

    def test_xrd_controls(self):
        x = read("xrd.csv")
        self.assertEqual([int(r["count"])>0 for r in x],
                         [True,True,False,True,False,True,True,True])
        for row,box in zip(x,read("xrd_boxes.csv"),strict=True):
            if row["ink_x_px"]:
                t, a, b = (float(box[k]) for k in ("max_angle","axis_left","axis_right"))
                theta = 10+(t-10)*(float(row["ink_x_px"])-a)/(b-a)
                self.assertAlmostEqual(float(row["two_theta_deg"]),theta,delta=.0006)

    @unittest.skipUnless(os.getenv("F17_POSITIVE_SOURCE"),"optional original primary files")
    def test_originals(self):
        import extract
        files = {}
        for row in read("sources.csv"):
            p = Path(os.environ["F17_POSITIVE_SOURCE"])/row["filename"]
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),row["sha256"])
            files[row["source"]] = p
        for k, content in extract.inputs(files["sugiyama"],files["matsuyama"]).items():
            self.assertEqual((m.HERE/k).read_text(),content)


if __name__ == "__main__":
    unittest.main()
