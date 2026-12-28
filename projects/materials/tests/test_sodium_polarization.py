"""M13–14 offline tests of passage bounds and paired branch comparisons."""
import csv
from itertools import product
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import sodium_polarization as m


def saved(name):
    with (ROOT/'results'/f'profiles_polarization_{name}.csv').open() as stream:
        return list(csv.DictReader(stream))


def artificial(loss):
    q = list(range(301))
    ideal = [40000-5*i-i*i//4 for i in q]
    v = [u-loss(i) for i,u in enumerate(ideal)]
    w = [u+loss(i) for i,u in enumerate(ideal)]
    return m.Branch((q,v)),m.Branch((q,list(reversed(w))),True)


class Polarization(unittest.TestCase):
    def test_first_passage_with_reversal(self):
        q = [0,1,1,2,3,4]
        v = [111,104,98,110,100,89]
        branch = m.Branch((q,v))
        lower,upper = branch.bracket(194,206)
        for corrections in product((-3,3),repeat=len(v)):
            w = [u+e for u,e in zip(v,corrections)]
            i = next(i for i,z in enumerate(w) if z<=100)
            actual = 2*(q[i-1]+(q[i]-q[i-1])*(w[i-1]-100)/(w[i-1]-w[i]))
            self.assertTrue(lower<=actual<=upper)
        self.assertIsNone(branch.bracket(150,180))
        with self.assertRaises(ValueError):
            branch.bracket(222,180)
        with self.assertRaises(ValueError):
            m.Branch(([0,2],[100,90]))

    def test_branch_orientation(self):
        pair = artificial(lambda i:300)
        d,c = pair
        self.assertEqual(m.jump(pair),1200)
        self.assertEqual(c.q,d.q)
        self.assertTrue(all(x-y==1200 for x,y in zip(c.v,d.v)))
        self.assertLessEqual(m.gap(pair,200),1200)
        self.assertEqual(m.width([(1,5),(7,9),(3,4)]),(3,3))

    def test_constant_resistance_positive_control(self):
        pair = [artificial(lambda i:800),artificial(lambda i:200)]
        # The true curves coincide. A 60 mV higher treated threshold
        # cancels the difference between discharge drops.
        self.assertGreater(m.shifted(pair,0,0,0)[0],0)
        self.assertEqual(m.shifted(pair,0,1200,1200),(0,15))
        self.assertEqual(m.cover(pair,0),(0,15))
        self.assertEqual(m.passive(pair,0),(0,15))
        with self.assertRaises(ValueError):
            m.cover_interval(pair,0,1,0)

    def test_interval_encloses_offset_sweep(self):
        pair = [artificial(lambda i:350),artificial(lambda i:100+i)]
        for lo,hi in [(-300,50),(71,230),(231,431)]:
            outer,_ = m.shifted(pair,10,lo,hi)
            for shift in range(lo,hi+1,7):
                point,_ = m.shifted(pair,10,shift,shift)
                self.assertLessEqual(outer,point)
        self.assertEqual(m.passive(pair,0),(0,15))
        self.assertEqual(m.passive(pair,0,True),(0,15))

    def test_wide_cover_with_known_nonconstant_losses(self):
        # The same equilibrium curve from two unequal midranges with
        # opposite state-dependent errors spanning 90 mV in each arm.
        a = artificial(lambda i:900+(3*i-450))
        b = artificial(lambda i:500-(3*i-450))
        self.assertEqual(m.cover_interval((a,b),1000,-5000,5000,40)[0],0)
        rows = [r for r in saved('variation') if r['band']=='all']
        self.assertEqual(len(rows),10)
        for r in rows:
            span = float(r['required_span_mV'])
            self.assertEqual(span,2*(float(r['voltage_error_mV'])-5))
        self.assertEqual([int(r['excluded']) for r in rows],[97]*6+[94,68,59,0])
        self.assertAlmostEqual(float(rows[5]['min_margin_mAh_g']),.87990236)

    def test_saved_gaps_and_bands(self):
        rows = saved('gaps')
        self.assertEqual(len(rows),6)
        for r in rows:
            self.assertEqual(int(r['repeated_initial']),97)
            self.assertAlmostEqual(float(r['jump_min_mV'])/(2*float(r['implied_mA'])),
                                   float(r['apparent_min_ohm']))
            if r['from_reversal_mAh_g'] in ('1','5'):
                self.assertGreater(float(r['min_gap_increase_mV']),80)
                self.assertEqual(int(r['above_20mV']),97)
        checks = saved('bounds')
        self.assertEqual(len(checks),84)
        for r in checks:
            if r['band']!='all':
                continue
            sub = [v for v in checks if v['band']!='all' and v['model']==r['model']
                   and v['voltage_error_mV']==r['voltage_error_mV']]
            self.assertEqual(sum(int(x['excluded']) for x in sub),int(r['excluded']))
            self.assertEqual(min(float(x['min_margin_mAh_g']) for x in sub),
                             float(r['min_margin_mAh_g']))
        stress = {r['model']:r for r in checks if r['band']=='all' and float(r['voltage_error_mV'])==20}
        self.assertEqual(int(stress['constant']['excluded']),97)
        self.assertAlmostEqual(float(stress['constant']['min_margin_mAh_g']),5.29990236)
        self.assertEqual(int(stress['passive']['excluded']),45)
        self.assertEqual(int(stress['slip']['excluded']),43)
        for coarse in ('passive','slip'):
            self.assertGreaterEqual(int(stress[coarse+'_fine']['excluded']),int(stress[coarse]['excluded']))


if __name__=='__main__':
    unittest.main()
