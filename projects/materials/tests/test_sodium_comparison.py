"""M05. Offline arithmetic checks. The source replay checks the original workbook."""
import csv
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import sodium_comparison as m


def saved(name):
    with (m.OUT/f'comparison_{name}.csv').open() as f:
        return list(csv.DictReader(f))


class Comparison(unittest.TestCase):
    def test_source_and_branches(self):
        with self.assertRaises(ValueError):
            m.sheet(Path(__file__))
        q = dict(enumerate(map(D,('0','2','0','1','2')),4))
        v = dict(enumerate(map(D,('2','4','4','3','2')),4))
        charge, discharge = m.split(q,v)
        self.assertEqual(m.work(charge,2),6)
        self.assertEqual(m.work(discharge,D('1.5')),D('4.875'))
        q.pop(5)
        with self.assertRaises(ValueError):
            m.split(q,v)

    def test_cumulative_identity(self):
        # Independent replication of the 4F cycle-one summary using floats.
        charge0,charge1 = 107.8518/.65410,141.4522/.60767
        rows = saved('cycles')
        self.assertEqual(len(rows),200)
        self.assertAlmostEqual(float(rows[0]['difference_mAh_g']),charge1-charge0)
        previous = 0.
        over = []
        for n,r in enumerate(rows,1):
            self.assertEqual(int(r['cycle']),n)
            peak = float(r['difference_mAh_g'])
            self.assertAlmostEqual(peak,previous+float(r['delta_charge_mAh_g']),places=7)
            previous += float(r['delta_charge_mAh_g'])-float(r['delta_discharge_mAh_g'])
            self.assertAlmostEqual(previous,float(r['cumulative_net_NFO_mAh_g'])-
                                   float(r['cumulative_net_control_mAh_g']),places=7)
            if peak>89.32335:
                over.append(n)
        self.assertEqual(over,list(range(83,201)))
        self.assertAlmostEqual(float(m.budget()),89.32334951)

    def test_extreme_ce_including_above_100(self):
        # Enumerate independent endpoint choices for both arms at two cycles.
        data = [(D(81),D(86),D(100),D(80)),(D(84),D('100.1'),D(97),D(97))]
        b = D('.1')
        candidates = []
        for a,c,d,e in product((-b,b),repeat=4):
            first = 10000/(80+c)-8100/(86+a)
            second = first-19+9700/(97+e)-8400/(D('100.1')+d)
            candidates.append((first,second))
        for row,values in zip(m.curve(data,b),zip(*candidates)):
            self.assertAlmostEqual(row['difference_mAh_g'],min(values),places=20)
        with self.assertRaises(ValueError):
            list(m.curve(data,D(86)))

    def test_common_scale(self):
        rows = saved('cycles')
        bound = D(saved('sensitivity')[0]['required_scale_fraction'])
        def maximum(t):
            return max((1-t)*D(r['through_charge_NFO_mAh_g'])-
                       (1+t)*D(r['through_charge_control_mAh_g']) for r in rows)
        self.assertGreater(maximum(bound-D('.000000001')),m.budget())
        self.assertLess(maximum(bound+D('.000000001')),m.budget())

    def test_sign_and_dose(self):
        rows = saved('sensitivity')
        positive = [D(r['CE_shift_pp']) for r in rows if int(r['cycles_over'])]
        negative = [D(r['CE_shift_pp']) for r in rows if not int(r['cycles_over'])]
        self.assertEqual(max(positive),D('.050094'))
        self.assertEqual(min(negative),D('.050095'))
        profiles = saved('profiles')
        a,b = [r for r in profiles if r['panel']=='4D']
        self.assertEqual(D(b['discharge_mAh_g'])-D(a['discharge_mAh_g']),D('28.9031'))
        self.assertAlmostEqual(D(b['work_mWh_g']),D(b['common_mWh_g'])+D(b['tail_mWh_g']))
        self.assertGreater(D(b['tail_mWh_g']),D('.80')*(D(b['work_mWh_g'])-D(a['work_mWh_g'])))


if __name__=='__main__':
    unittest.main()
