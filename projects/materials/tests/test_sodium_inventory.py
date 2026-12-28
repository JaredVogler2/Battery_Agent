"""Independent M11–12 accounting and first-crossing checks. No workbook needed."""
import csv
from decimal import Decimal as D
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import sodium_inventory as m


def saved(name):
    with (ROOT/'results'/f'profiles_inventory_{name}.csv').open() as f:
        return list(csv.DictReader(f))


class Inventory(unittest.TestCase):
    def test_formula_and_ratio(self):
        p,allowance = m.budget(D(0))
        self.assertAlmostEqual(float(p),400.02945046*6.83/61.43)
        self.assertAlmostEqual(float(allowance),(1-32.30*59.49/(31.94*61.43))*176.41776784)
        upper,extra = m.budget(D('.005'))
        for a,b,c,d,e in product((-.005,.005),repeat=5):
            self.assertLessEqual(float(p)*(6.83+a)/6.83*61.43/(61.43+b),float(upper)+1e-12)
            ratio = ((32.30+c)/(61.43+b))/((31.94+d)/(59.49+e))
            self.assertLess((1-ratio)*176.41776784,float(extra)+1e-9)
        with self.assertRaises(ValueError):
            m.budget(D(1))

    def test_efficiency_extrema(self):
        data = [(60,91,95,115),(70,101,80,99)]
        hist = m.ledger([tuple(map(D,row)) for row in data],D('.005'),D('.1'))
        outcomes = []
        for signs in product((-1,1),repeat=8):
            net = 0
            for j,(q,e,t,h) in enumerate(data):
                a,b,c,d = signs[4*j:4*j+4]
                u,v = q+.005*a,t+.005*c
                delta = 100*v/(h+.1*d)-100*u/(e+.1*b)
                at_charge = net+delta
                net = at_charge-v+u
            outcomes.append((at_charge,net))
        self.assertAlmostEqual(float(hist[2]['charged']),min(x for x,y in outcomes))
        self.assertAlmostEqual(float(hist[2]['net']),min(y for x,y in outcomes))
        self.assertLess(hist[1]['net'],0)

    def test_direct_endpoint_uncertainty_accumulation(self):
        inputs = [(D(70),D(100),D(90),D(100))]*103
        hist = m.ledger(inputs,D(0),D(0))
        charges = [{n:D(70) for n in range(7,104)},{n:D(91) for n in range(7,104)}]
        lower = m.with_endpoints(hist,inputs,charges,D('.005'))
        self.assertEqual(lower[7]['prior'],0)
        self.assertEqual(lower[103]['net'],D('.98')*97)
        self.assertEqual(lower[103]['charged'],D('.98')*96+D('20.99'))

    def test_first_crossing_with_reversal_and_repeated_tick(self):
        q,v = [0,1,1,2,3,4],[110,102,99,106,100,90]
        nominal = m.crossings((q,v),0,(100,))[0][1]
        self.assertEqual(nominal,F(1,100))
        l,_,u = m.crossings((q,v),3,(100,))[0]
        for signs in product((-3,3),repeat=len(v)):
            vi = [x+y for x,y in zip(v,signs)]
            i = next(k for k,x in enumerate(vi) if x<=100)
            first = (q[i-1]+(q[i]-q[i-1])*(vi[i-1]-100)/(vi[i-1]-vi[i]))/100
            self.assertLessEqual(float(l),first)
            self.assertGreaterEqual(float(u),first)
        with self.assertRaises(ValueError):
            m.crossings((q,v),11,(100,))

    def test_translation_and_two_electrode_limit(self):
        a = [(F(x),F(x),F(x)) for x in (5,10,40)]
        b = [tuple(z+7 for z in x) for x in a]
        self.assertEqual(m.spread(a,b),(0,0,0))
        # At equal voltage, p_t-p_c and a_t-a_c must share a sign.
        # Test the bound for all matching states in a small linear model.
        r0,r1 = F(3,5),F(1,2)
        gaps = []
        for pc,ac,pt,at in product(range(9),repeat=4):
            if pc+r0*ac>8 or -pc+ac!=-pt+at:
                continue
            delta = pt+r1*at-pc-r0*ac
            if delta<0:
                continue
            self.assertGreaterEqual(pt-pc,0)
            self.assertLessEqual(pt-pc,delta+(1-r1/r0)*8)
            gaps.append(pt-pc-delta)
        self.assertGreater(max(gaps),0)  # the mass correction matters

    def test_saved_evidence(self):
        charges = {r['scenario']:r for r in saved('charge') if r['band']=='through_103'}
        self.assertAlmostEqual(float(charges['nominal']['first_delta_charge']),92.8/.517-67.65/.6132)
        self.assertEqual(int(charges['stress']['charged_above_P']),81)
        self.assertEqual(int(charges['profiles_stress']['charged_above_P']),103)
        for r in saved('shape'):
            self.assertEqual(r['count'],r['translation_rejections'])
        cases = {r['scenario']:r for r in saved('joint') if float(r['mV'])==20 and r['band']=='all'}
        self.assertEqual(int(cases['stress']['joint_rejections']),72)
        self.assertEqual(int(cases['profiles_stress']['joint_rejections']),97)
        self.assertAlmostEqual(float(cases['profiles_stress']['min_shortfall']),7.82990236)
        self.assertEqual(int(cases['profiles_stress']['limiting_k']),99)
        self.assertAlmostEqual(float(cases['profiles_stress']['additional_endpoint_allowance']),.02060501)
        self.assertTrue(all(r['shape_alone_rejections']=='0' for r in saved('joint')))
        self.assertTrue(all(float(r['max_abs_gap'])<.013 for r in saved('crosscheck')))
        self.assertTrue(all(float(r['two_e_excess'])>17 and float(r['three_e_excess'])<0
                            for r in saved('redox')))


if __name__=='__main__':
    unittest.main()
