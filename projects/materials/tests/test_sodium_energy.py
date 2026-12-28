"""M07–08. Offline consistency checks independent of source access."""
import csv
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import sodium_energy as m


def saved(name):
    path = Path(__file__).resolve().parents[1]/'results'/f'comparison_energy_{name}.csv'
    with path.open() as f:
        return list(csv.DictReader(f))


class Energy(unittest.TestCase):
    def test_rounding_threshold(self):
        pairs = [(D(11),D(10)),(D(13),D(11))]
        b = m.minimum_allowance(pairs)
        self.assertEqual(b,D(9)/45)
        lo,hi = m.mass_interval(pairs,b)
        self.assertEqual(lo,hi)
        self.assertAlmostEqual(lo,D(1)/7,places=24)
        with self.assertRaises(ValueError):
            m.mass_interval(pairs,b-D('0.00001'))
        with self.assertRaises(ValueError):
            m.mass_interval(pairs,D(10))
        self.assertEqual(m.minimum_allowance([(D(3),D(2)),(D(6),D(4))]),0)

    def test_extrema_by_enumeration(self):
        # Shared middle anchor, rising then falling factors. Enumerate every
        # capacity and energy endpoint and both choices at each missing cycle.
        q = dict(enumerate(map(D,[6,8,7,10,8]),1))
        w = {1:D(9),3:D(15),5:D(13)}
        dc,de = D('.2'),D('.1')
        totals = []
        for signs in product((-1,1),repeat=8):
            c = {i:v+dc*s for (i,v),s in zip(q.items(),signs)}
            a = {i:v+de*s for (i,v),s in zip(w.items(),signs[5:])}
            for j,k in product((1,3),(3,5)):
                totals.append(sum(a.values())+c[2]*a[j]/c[j]+c[4]*a[k]/c[k])
        for upper,expected in [(True,max(totals)),(False,min(totals))]:
            self.assertLess(abs(sum(m.parts(q,w,upper,dc,de))-expected),D('1e-23'))
        with self.assertRaises(ValueError):
            m.parts(q,w,True,D(6))

    def test_mass_accounting(self):
        rows = {r['host']:r for r in saved('mass')}
        self.assertEqual(set(rows),set(m.PANELS))
        self.assertLess(D(rows['NMT']['fraction_all_hi']),D(rows['NVP']['fraction_all_lo']))
        for host,r in rows.items():
            self.assertTrue(0<D(r['min_allowance_Wh_kg'])<m.HALF_CENT)
            for side,inv in [('lo','hi'),('hi','lo')]:
                ratio = D(r['ratio_'+side])
                self.assertAlmostEqual(ratio/(1+ratio),D(r['fraction_all_'+side]),places=8)
                dose = D(m.PANELS[host][0])/100
                self.assertAlmostEqual(dose/ratio-1,D(r['inferred_anode_to_base_cathode_'+inv]))

    def test_checkpoint_alignment(self):
        rows = saved('anchors')
        self.assertEqual(len(rows),15)
        for host in m.PANELS:
            a = [r for r in rows if r['host']==host]
            self.assertEqual(tuple(int(r['cycle']) for r in a),m.CHECKS)
            for arm in ('control','NFO'):
                self.assertLessEqual(max(abs(D(r[arm+'_bar_minus_series_mAh_g'])) for r in a),
                                     D('.04'))
            for name in ('control_factor','included_factor','excluded_factor'):
                f = [D(r[name]) for r in a[1:]]
                self.assertTrue(f[0]>f[1]>f[2]>f[3])

    def test_tie_and_sensitivity(self):
        rows = {(r['host'],r['count_NFO'],D(r['capacity_allowance_mAh_g'])):r
                for r in saved('totals')}
        self.assertEqual(len(rows),12)
        for host,threshold in [('NFM','12.20312'),('NVP','5.07709'),('NMT','10.64767')]:
            primary = rows[host,'True',0]
            self.assertAlmostEqual(D(primary['excursion_to_tie_pct']),D(threshold),places=5)
            for dc in (0,D('.05')):
                r = rows[host,'True',dc]
                p = D(r['treated_low_Wh_kg'])-D(r['control_high_Wh_kg'])
                s = D(r['sensitivity_Wh_kg'])
                self.assertAlmostEqual(100*p/s,D(r['excursion_to_tie_pct']))
                self.assertEqual(p-s/10<0,host=='NVP')
                self.assertLess(D(r['gain_high_pct']),D(rows[host,'False',dc]['gain_low_pct']))
                self.assertLessEqual(p,D(primary['margin_Wh_kg'])+D('1e-8'))


if __name__=='__main__':
    unittest.main()
