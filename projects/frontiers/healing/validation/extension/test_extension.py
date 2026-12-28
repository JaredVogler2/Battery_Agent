"""Run with python3 -B test_extension.py. Optional F17_EXTENSION points to sources."""
from math import exp
from itertools import product, combinations_with_replacement
from pathlib import Path
import os
import random
import unittest

from common import records
import controls
import energy
import figure
import inventory as inv
from quadrature import integral
import rates
import run
import sequence


class Inventory(unittest.TestCase):
    def test_geometry(self):
        # Independently compute the two volumes after conversion.
        for d, f, alpha in product([.2, 1., 3., 8.], [.001, .01, .5, .99], [1.,inv.ALPHA]):
            t = inv.shell_nm(d, f, alpha)
            core = (1-f)**(1/3)
            self.assertAlmostEqual((core+2*t/(d*1000))**3-core**3, alpha*f)
            self.assertAlmostEqual(inv.fraction_limit(d,t,alpha),f)
        self.assertAlmostEqual(inv.fraction_limit(1., 5., 1.), 1-.99**3)
        self.assertAlmostEqual(10.687**3, inv.VOL, delta=1.3)
        self.assertTrue(3.79 < inv.ALPHA < 3.83)
        self.assertAlmostEqual(inv.fraction_limit(1.,0.,1.), 0., places=12)

    def test_area(self):
        # 60 Li in a crystallographic cell. Cross-check by counting coulombs.
        m2 = inv.area_min(.57, 1.5, 5.)*.0015
        atoms = m2*5e-9/(inv.VOL*1e-30)*60
        self.assertAlmostEqual(atoms*1.602176634e-19/3.6,.57, places=9)
        g = inv.fraction_limit(1.,5.,inv.ALPHA)
        self.assertLess(g*1.5*inv.CS,.043)
        self.assertLess(inv.fraction_limit(1.,10.,1.)*1.65*inv.CS*4.4/3.75,.55)

    def test_min_mass(self):
        rng = random.Random(71)
        for _ in range(80):
            q,d,p,u = rng.uniform(1,10),rng.random(),rng.uniform(.4,1),rng.uniform(.6,1)
            s,l,m,w = inv.dose(q,d,p,u)
            self.assertAlmostEqual(u*(s*inv.CS-l*inv.CL),1.05*q)
            self.assertAlmostEqual(l*inv.CL*p,d)
            self.assertAlmostEqual(s+l,m)
            self.assertGreaterEqual(w,m-1e-12)
            self.assertAlmostEqual(min(p*w*inv.CL/11/d, u*w*(10*inv.CS-inv.CL)/(11*1.05*q)),1)
            # No perturbation of composition can save a slightly lighter total.
            self.assertGreater(d/(p*inv.CL),((m-.00001)*inv.CS-1.05*q/u)/(inv.CL+inv.CS))
        with self.assertRaises(ValueError):
            inv.dose(1,0,0)

    def test_recoverable_store(self):
        for d in product([-1,0,1,2,3], repeat=3):
            for monotone in (True, False):
                space = (combinations_with_replacement(range(5), 3) if monotone
                         else product(range(5), repeat=3))
                brute = min(max(abs(a-b/2) for a,b in zip(d,s)) for s in space)
                self.assertEqual(brute, sequence.discrepancy(d,2,monotone))

    def test_trajectory_bounds(self):
        # Random feasible direct observations with a shared horizontal scale.
        rng = random.Random(890)
        for _ in range(500):
            arms = []
            for name in ("Si","treated"):
                o = rng.uniform(-1,1)
                scale = 250/rng.uniform(453,457)
                a = []
                for row in records("activation_readings"):
                    if row["anode"] != name:
                        continue
                    x = float(row["x_charge"])-float(row["x0"])-o
                    y = float(row["x_discharge"])-float(row["x0"])-o
                    e = float(row["CE_percent"])/100+rng.uniform(-.00005,.00005)
                    lo,hi = max(x-3,(y-3)/e), min(x+3,(y+3)/e)
                    self.assertLess(lo,hi)
                    q = rng.uniform(lo,hi)*scale
                    a.extend((q,-q*e))
                arms.append(a)
            acc = 0
            for (i,lo,low),(j,hi,high) in zip(sequence.path("CE",-1),sequence.path("CE",1)):
                value = arms[0][i-1]-arms[1][i-1]
                acc += value
                self.assertTrue(lo<=value<=hi and low<=acc<=high)
        self.assertLess(list(sequence.path("CE",1))[4][1], -10.)

    def test_robust_window(self):
        r = [x for x in records("recovery") if x["total_mg_cm2"]=="0.935" and
             x["mass_minus_allowance"]=="0.01" and x["release"]=="0.9"]
        self.assertEqual([x["frozen_ratio_pass"] for x in r],["False","False"])
        self.assertEqual(float(r[0]["widest_Li_error_ug_8mm"]),0.)
        self.assertGreater(float(r[1]["widest_Li_error_ug_8mm"]),2.)


class Measurements(unittest.TestCase):
    def test_curve_bounds(self):
        rng = random.Random(56)
        for _ in range(400):
            x = sorted(rng.sample(range(5,190),12)) + [200]
            y = sorted([rng.uniform(2.6,4.2) for _ in x[:-1]],reverse=True)+[2.6]
            e = sum((x[i+1]-x[i])*(y[i]+y[i+1])/2 for i in range(len(x)-1))+x[0]*y[0]
            pts = [(q+rng.uniform(-2,2), min(4.2,max(2.6,v+rng.uniform(-.02,.02))))
                   for q,v in zip(x[:-1],y[:-1])]
            # Sort only if the perturbation did not swap terminal order.
            if any(a[1] < b[1] for a,b in zip(pts,pts[1:])):
                pts = [(q+rng.uniform(-2,2),v) for q,v in zip(x[:-1],y[:-1])]
            pts.append((200+rng.uniform(-2,2),2.6))
            _,lo,hi = integral(pts, 2.6,4.2,2,.02)
            self.assertLessEqual(lo,e)
            self.assertGreaterEqual(hi,e)
            shifted = [(q,v-.1) for q,v in pts]
            a,b,c = integral(shifted,2.6-.1,4.2-.1,2,.02)
            self.assertAlmostEqual(c, hi-.1*(pts[-1][0]+2))
            self.assertAlmostEqual(b, lo-.1*(pts[-1][0]-2))

    def test_rate_bounds_by_enumeration(self):
        # On these integer data tight factor penalties can be found by
        # exhaustive enumeration in original or log units.
        rng = random.Random(468)
        for _ in range(90):
            baseline = sorted([rng.randint(4,10) for i in range(4)],reverse=True)
            order = [0,1,2,0]
            y = [(k,b-k-rng.randint(0,1),b-k+rng.randint(0,1))
                 for k,b in zip(order,baseline)]
            def viable(p):
                upper = 100.
                for i,a,b in y:
                    upper = min(upper,b+p[i])
                    if a+p[i]>upper:
                        return False
                return True
            valid = [(0,a,b) for a,b in combinations_with_replacement(range(14),2)
                     if viable((0,a,b))]
            raw = rates.identified(y,"absolute")
            trans = rates.identified([(k, exp(a),exp(b)) for k,a,b in y],"ratio")
            for k in [1,2]:
                lo, hi = min(x[k] for x in valid), max(x[k] for x in valid)
                self.assertEqual(raw[k],(lo,hi))
                self.assertAlmostEqual(trans[k][0],exp(-hi))
                self.assertAlmostEqual(trans[k][1],exp(-lo))
        with self.assertRaises(rates.Infeasible):
            rates.identified([(1,1,2),(2,5,6),(1,8,9)],"absolute")

    def test_rate_signs(self):
        for method in (rates.bracket, rates.identified):
            low = list(rates.contrasts(3,"ratio",method))
            absolute = list(rates.contrasts(3,"absolute",method))
            self.assertGreater(low[-1][-2],.048)
            self.assertLess(low[-2][-2],0.)
            self.assertTrue(absolute[-1][-2] < 0 < absolute[-1][-1])
        # Explicitly permit up to the symmetric rebound in the slow baselines.
        for row in list(controls.discrimination())[1:]:
            e,a,b,slow_a,slow_b,frac,slack = row
            self.assertAlmostEqual(a/(slow_a-slack),b/(slow_b+slack))
            self.assertAlmostEqual(a/(slow_a*(1-frac)),b/(slow_b*(1+frac)))

    def test_mass_boundary(self):
        for row in list(energy.crossovers())[1:]:
            a,b,c,d,x = row[4:9]
            self.assertAlmostEqual(a/(c+x),b/(d+x))
            self.assertGreater(a/(c+x-.1),b/(d+x-.1))
        si,m = energy.ji_negative(115,2)
        self.assertAlmostEqual(si*3600/(.7*115*150),2)
        self.assertAlmostEqual((m-si/.6)*inv.CL,si*.72)
        for x in records("energy"):
            if x["source"]=="Ji_6F":
                self.assertLess(float(x["electrode_Wh_kg_high"]),300.)
            self.assertLess(float(x["including_pellet_Wh_kg"]),170.)
        last = list(controls.margins())[-1]
        self.assertTrue(5.7<last[2]<5.8)
        self.assertTrue(.703<last[5]<.704)

    def test_timing_fraction(self):
        for x in records("nmr"):
            if not x["fraction_before"]:
                continue
            a,b,c = [float(x[k]) for k in ("CV","late_OCV","post")]
            step = 3/(91 if x["figure"]=="S11c" else 92.5)
            possible = [(p-q)/(p-r) for i,j,k in product([-1,1],repeat=3)
                        for p,q,r in [(a+i*step,b+j*step,c+k*step)]]
            self.assertAlmostEqual(min(possible),float(x["fraction_low_3px"]),places=7)
            self.assertAlmostEqual(max(possible),float(x["fraction_high_3px"]),places=7)
            self.assertGreater(min(possible),.30)

    def test_replay(self):
        result = run.run()
        self.assertEqual(len(result),18)
        self.assertEqual(len(list(records("profiles"))),22)
        figure.verify()

    @unittest.skipUnless(os.getenv("F17_EXTENSION"),"set F17_EXTENSION for raw sources")
    def test_external(self):
        from source import verify
        verify(Path(os.environ["F17_EXTENSION"]))


if __name__ == "__main__":
    unittest.main()
