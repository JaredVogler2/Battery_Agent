"""Offline unit and cross-source checks. Set PRESSURE_XLSX to replay source data."""
import os
from pathlib import Path
import sys
import unittest

import pressure as p
import fixture


class PressureChecks(unittest.TestCase):
    def test_parent_values(self):
        # Reproduce the unrounded Al/pre run. Zero the parent's hardware fraction first.
        sys.path.insert(0, str(p.HERE.parent))
        try:
            import materials
            from limits import truncate
            materials.setup()
            model, load = materials.exact_pair("pre", "Al", hardware=0)
            trial = model.run(load)
            cap = truncate(model, load, trial, trial.charge_mAh)
            self.assertAlmostEqual(load, p.LOADING)
            self.assertAlmostEqual(cap.mass_mg, p.DENSITY)
            self.assertAlmostEqual(cap.net_mWh, p.NET)
            self.assertAlmostEqual(p.ENERGY*1000*.9/(p.DRY + p.ROOM), 300)
        finally:
            sys.path.pop(0)

    def test_area_and_force_SI(self):
        f = 5e6 * .052 * .102
        self.assertAlmostEqual(f, 26520)
        t, ends, tie, total = p.static(5, 20)
        self.assertAlmostEqual(tie, 1000*2810*f*0.0058/275e6)
        self.assertAlmostEqual(total, ends+1.45*tie)
        self.assertAlmostEqual(.25*5e6*(.052/(t/1000))**2, 700e6, places=5)
        self.assertAlmostEqual(p.static(5, 40)[1], ends/2)
        self.assertLess(p.static(5, 20)[-1], p.ROOM)
        self.assertGreater(p.rods(50, p.AA, 4), p.ROOM)
        self.assertGreater(p.static(1, 1)[-1]+p.FILM+p.DRY, p.LIMIT)

    def test_end_cut_bound(self):
        # Integrate the area of every interior inset rectangle.
        for a, b in ((50, 100), (27, 27), (52, 102)):
            n = 20000
            dx = a/(2*n)
            d = sum((a-(2*i+1)*dx)*(b-(2*i+1)*dx)*dx for i in range(n))
            self.assertAlmostEqual(p.cut_mass(5,a,b,1), 10*d*p.RHO_C/p.TAU, places=6)

    def test_linear_storage(self):
        f, dx = 26520., .05699515
        for r in (.008, .06, .2, 1.):
            u = p.min_energy(f, dx, r)
            for n in (1, 20, 80):
                for scale in (.1, .5, 1):
                    gain = r*scale
                    k = f*gain/(n*dx/1000)
                    actual = k*(f/k+n*dx/1000)**2/(2*n)
                    self.assertGreaterEqual(actual+1e-9, u)
                    if scale == 1:
                        self.assertAlmostEqual(actual, u)
        with self.assertRaises(ValueError):
            p.min_energy(f, dx, 1.5)
        # A uniformly stressed straight coupon in SI units.
        u = .5*600e6*(600e6/171.42e9)/1590
        self.assertAlmostEqual(u, p.specific(p.SIG, p.E, p.RHO_C))
        for r, peak in ((.2,46.02234), (.06,17.6946)):
            self.assertAlmostEqual(p.min_energy(f, peak/1000, r), p.ROOM*u/1000, places=4)

    def test_bow_virtual_work(self):
        # Integrate M M* / EI and V V* / kGA under a unit centre point force.
        for peak in (1.2, 6.):
            t, w, sigma, tau = p.strip(peak)
            n = 20000
            dx = p.A/(2*n)
            def work(x):
                m = peak*x*(p.A-x)/2
                v = peak*(p.A/2-x)
                return m*(x/2)/(p.E*t**3/12) + v*.5/((5/6)*p.G*t)
            predicted = 2*dx*sum(work(dx*(i+.5)) for i in range(n))
            self.assertAlmostEqual(w, predicted, places=9)
            self.assertLessEqual(w, .05)
            self.assertLessEqual(sigma, p.SIG)
            self.assertLessEqual(tau, p.TAU)

    def test_gas(self):
        for n in (1,20,40):
            for low in (1., 5.):
                gap, grams = p.gas(low, .057)
                v = gap*n*p.OUT*1e-9
                initial_pa = (n*grams/28.0134)*8.314462618*298.15/v
                final_pa = initial_pa*(v/(v-.057*n*p.OUT*1e-9))**1.4
                self.assertAlmostEqual(initial_pa - 101325, low*1e6)
                self.assertAlmostEqual(final_pa - 101325, 1.2*low*1e6)

    def test_fixture(self):
        fixture.check()
        _, t, v, rho, _, grams, e = list(fixture.rows())[3]
        self.assertAlmostEqual(grams, 1550 * .22 * .115 * (t/1000) * 1000)
        self.assertAlmostEqual(rho*v, 4*p.ROOM)
        self.assertAlmostEqual(e, 4*p.ENERGY/(.22*.115*.10*1000))

    @unittest.skipUnless(os.getenv("PRESSURE_SI"), "optional fixture replay")
    def test_image(self):
        fixture.check(Path(os.environ["PRESSURE_SI"]))

    def test_tables(self):
        p.check()

    @unittest.skipUnless(os.getenv("PRESSURE_XLSX"), "optional raw motion replay")
    def test_raw(self):
        p.check(Path(os.environ["PRESSURE_XLSX"]))


if __name__ == "__main__":
    unittest.main()
