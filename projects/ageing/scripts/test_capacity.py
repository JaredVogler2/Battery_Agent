"""Independent controls and replay of A34–A38."""
import csv
import unittest

import capacity_extract as e
import capacity_pairs as p
import capacity_window as w
from voltage import table


class CapacityTests(unittest.TestCase):
    def test_export_identity(self):
        with e.MANIFEST.open() as stream:
            rows = list(csv.DictReader(stream,delimiter='\t'))
        self.assertEqual(len(rows),241)
        self.assertEqual(len({r['sha256'] for r in rows}),239)
        audit = table('a123_capacity_audit')
        self.assertEqual([r['name'] for r in rows],[r['name'] for r in audit])
        self.assertEqual(sum(bool(r['warnings']) for r in audit),3)
        self.assertTrue(all(r['meter_ok']=='True' for r in audit))
        self.assertTrue(all(2.4995<=float(r['cutoff_V'])<=2.5 for r in audit))
        self.assertEqual(sum(float(r['wall_spread_s'])>3 for r in audit),2)

    def test_selection_and_chronology(self):
        visits = list(p.inventory())
        self.assertEqual(len(visits),115)
        self.assertEqual(sum(r['clean'] for r in visits),113)
        self.assertEqual(sum(r['order']=='capacity_first' for r in visits),114)
        self.assertFalse(any(r['order']=='pulse_first' for r in visits))
        rows = list(p.predictions([p.measured(r,'counter') for r in visits]))
        self.assertEqual(sum(r['cohort']=='clean' for r in rows),105)
        self.assertTrue(all(r['prior']!=r['record'] for r in rows))

    def test_no_current_target_use(self):
        rows = [p.measured(r,'counter') for r in p.inventory() if r['cell']=='SN1140']
        a,b = rows[:2]
        reference = p.forecast(a,a,b)
        self.assertEqual(p.forecast(a,a,dict(b,hppc_Wh=10000)),reference)
        self.assertAlmostEqual(reference['prior_Wh'],a['hppc_Wh']*b['Wh']/a['Wh'])
        for changes in (dict(cell='other'),dict(order='pulse_first'),dict(start=a['start'])):
            with self.assertRaises(ValueError):
                p.forecast(a,a,dict(b,**changes))

    def test_confirmation(self):
        rows = [dict(cycle=j*300,w=x) for j,x in enumerate((10,8,7,9,7,6))]
        hit = p.crossing(rows,'w')
        self.assertEqual((hit['first'],hit['confirmed'],hit['known_at']),(600,1200,1500))
        self.assertTrue(p.crossing(rows[:-1],'w')['censored'])

    def test_prefix_extreme_at_interior_knot(self):
        curve = [(0,0,4),(1,4,4),(2,6,2),(3,10,4)]
        self.assertAlmostEqual(e.prefix(curve,1.5),5.)
        self.assertEqual(e.uncertain_prefix(curve,1.9,10),(3.,2))
        self.assertIsNone(e.uncertain_prefix(curve,2.9,5))
        with self.assertRaises(ValueError):
            e.prefix(curve,3.1)

    def test_window_sign(self):
        # A 4 V first Ah and a 2 V tail become a shorter 3.5 V discharge.
        old = dict(integral_Ah=2,integral_Wh=6)
        new = dict(integral_Ah=1,integral_Wh=3.5,common_Ah=1,
                   common_initial_Wh=4,common_now_Wh=3.5)
        r = w.decompose(old,new)
        self.assertEqual((r['full_mV'],r['common_mV'],r['truncation_mV']),(500,-500,1000))
        self.assertEqual(r['margin_mV'],250)

    def test_replay(self):
        p.run()
        w.run()
        rows = [r for r in table('a123_capacity_window_robustness') if r['cell']=='all']
        for key in ('0','1','5'):
            counts = [int(r['reversal']) for r in rows if r['mV']==key]
            self.assertEqual(counts,sorted(counts,reverse=True))
        for r in table('a123_capacity_changes'):
            if r['meter']=='integral':
                self.assertAlmostEqual(float(r['common_Wh'])+float(r['outer_Wh']),
                                       float(r['delta_Wh']),places=7)


if __name__=='__main__':
    unittest.main()
