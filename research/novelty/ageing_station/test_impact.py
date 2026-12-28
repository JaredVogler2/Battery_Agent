"""Small standard-library checks. Run here with python3 -B test_impact.py."""
import io
import unittest

import impact
import impact_extract
from impact_figure import check


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.visits=impact.inputs()
        cls.matched=list(impact.join(cls.visits))

    def test_replay(self):
        for n,s in impact.render():
            self.assertEqual((impact.HERE/n).read_text(),s,n)

    def test_two_passes(self):
        # Distinct charges in the second cycle and a nonzero first step time.
        rows=[]
        for j,line in enumerate(impact_extract.STEPS):
            sign=1 if line<17 else -1
            value=sign*(2 if j==4 else 1)
            fields=[0,1,.5,line,'Charge' if sign==1 else 'Discharge',2,value,
                    0,0,0,value*.5,0,0,0,0,1,4 if j==1 else 1]
            rows.append(('\t'.join(map(str,fields))+'\n').encode())
        v=impact_extract.measure(io.BytesIO(b''.join(rows)))
        self.assertEqual([v['state4_1'],v['state4_2']],[1,0])
        self.assertEqual(v['charge2_counter_Ah'],1.5)
        self.assertEqual(v['charge2_integral_Ah'],1.5)
        self.assertEqual(v['discharge1_integral_Ah'],1.)
        with self.assertRaises(ValueError):
            impact_extract.measure(io.BytesIO(b''.join(rows[:-1])))

    def test_unique_missing(self):
        self.assertEqual(len(self.matched),250)
        missing=[a for a in self.matched if a['first_CE_source']=='missing']
        self.assertEqual([r['row'] for r in missing],[134])
        v=self.visits[missing[0]['record']]
        self.assertTrue(v['name'].endswith('_8981.txt'))
        self.assertEqual(sum(a[f'state4_{i}'] for a in self.visits.values() for i in (1,2)),1)
        self.assertEqual(v['state4_1'],1)
        self.assertAlmostEqual(v['counter1'],147.18772,4)
        self.assertAlmostEqual(v['integral1'],144.37990,4)
        g=impact.by_cell(self.visits.values())
        floor=impact.means(g['MJBRe049'],'counter','pass')[0]*30/31
        self.assertGreater(floor,max(impact.means(g[c],'counter','all')[0] for c in ['MJBRe050','MJBRe063']))
        self.assertLess(check()['pass']['max_abs_difference_pp'],.2)
        self.assertGreater(check()['all']['max_abs_difference_pp'],1.4)

    def test_substitution(self):
        rows=[r for r in self.matched if r['second_CE_source']=='1']
        self.assertEqual([r['row'] for r in rows],list(range(18,36)))
        for d in rows:
            v=self.visits[d['record']]
            self.assertEqual((v['cell'],v['state4'],v['gap']),('MJBRe001',0,0))
            self.assertGreater(v['integral2']-v['integral1'],2.76)
        for g,possible in ((.0071,False),(.0072,True)):
            self.assertEqual(any(r['raw_second_pct']*(1-g)**2<=r['raw_first_pct']*(1+g)**2
                                 for r in rows),possible)

    def test_screen_does_not_replace_representatives(self):
        rows=impact.ranking(impact.by_cell(self.visits.values()))
        for t in range(1,10):
            selected=[r for r in rows if r['TP']==t and r['cut'] in ('all','pass','gap','state4')]
            self.assertEqual(len({(r['first'],r['second'],r['both']) for r in selected}),1)
        self.assertEqual({r['TP'] for r in rows if r['cut']=='all' and r['both']!=r['curated']},{2,5})


if __name__=='__main__':
    unittest.main()
