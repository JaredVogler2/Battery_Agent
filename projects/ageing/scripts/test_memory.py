"""A28–32. Precision, causal cutoffs, exclusions and offline replay."""
from copy import deepcopy
from itertools import product
from statistics import mean
import unittest

import a123
import pause_times
import rest_bounds as b
import rest_transfer as t
from voltage import table


class RestTests(unittest.TestCase):
    def test_clock_restart(self):
        parts = [[(1,'3.7',0.), (10,'3.6',0.)],
                 [(s-10,str(3+s/10000),0.) for s in (60,300,900,1800,3600)]]
        self.assertEqual(pause_times.samples(parts)['s_300'],300)
        parts[1][1] = (291,'3.6',0.)
        with self.assertRaises(ValueError):
            pause_times.samples(parts)
        parts[1][1] = (290,'3.6',.01)
        with self.assertRaises(ValueError):
            pause_times.samples(parts)

    def test_exact_offset_geometry(self):
        for d in product(range(-5,6),repeat=3):
            for a,h in product(range(2),repeat=2):
                feasible = any(all(abs(v-u)<=2*a for v in d) for u in range(-2*h,2*h+1))
                self.assertEqual(feasible,b.overlap(d,a,h))
        self.assertFalse(b.overlap([-2,2],0,1))
        self.assertTrue(b.overlap([-2,2],1,0))

    def test_completed_energy_only(self):
        rows = [dict(last_V='3',pulse=i+2,pulse_Wh=str(w),actual=str(9-i))
                for i,w in enumerate((99,101,999))]
        pair, = b.pairs(rows,2)
        self.assertEqual(b.certificate([pair],3,0,percent=1)['bound_Wh'],.5)
        self.assertEqual(b.certificate([pair],3,0,percent=.999)['bound_Wh'],0)
        rows[-1]['pulse_Wh'] = 'excluded'
        self.assertEqual(list(b.pairs(rows,2)),[pair])
        self.assertEqual(b.certificate([pair],4,0)['bound_Wh'],0)

    def test_donor_weights_and_ties(self):
        knots = [[((0,),1),((2,),3),((2,),8)], [((1,),6)]]
        self.assertEqual(t.neighbors(knots,(1,)),5)
        self.assertEqual(t.nearest([((2,0),1),((1,2),3)],(0,0)),2)
        r = dict(cell='x',model='X',chamber=10)
        with self.assertRaises(ValueError):
            t.estimate(r,[[r]],'mean')

    def test_interior_extreme(self):
        # Simultaneous opposing jumps and unequal multiplicities at x=1.
        ds = [[((0,),0),((2,),6),((2,),6)], [((0,),6),((0,),6),((2,),0)]]
        self.assertEqual(t.scalar_extrema(ds,0,2),(3,4))
        for x in range(-2,5):
            for radius in range(4):
                vals = [t.neighbors(ds,(v/4,)) for v in range(4*(x-radius),4*(x+radius)+1)]
                self.assertEqual(t.scalar_extrema(ds,x,radius),(min(vals),max(vals)))

    def test_ambiguity_and_transfer(self):
        b.run()
        t.run()
        rows = table('rest_transfer_predictions')
        for r in rows:
            self.assertNotIn(r['cell'],r['donors'].split('|'))
            for method,mv in product(('early','last'),('1','5')):
                for side,sign in [('min',-1),('max',1)]:
                    key = method+'_'+side+'_'
                    self.assertGreaterEqual(sign*float(r[key+'interval_'+mv]),sign*float(r[key+mv]))


class VisitTests(unittest.TestCase):
    def test_audit(self):
        checks,visits = a123.load()
        self.assertEqual(len(checks),114)
        self.assertEqual(sum(map(len,visits.values())),1066)
        self.assertEqual(sum(r['meter_ok']=='False' for r in checks.values()),30)
        self.assertEqual(checks['SN1140_1180']['archive'],'652693')
        for seq in visits.values():
            for r in seq:
                self.assertAlmostEqual(float(r['actual']), float(r['counter_Wh'])-
                                       float(checks[r['record']]['end_Wh']),places=8)

    def test_time_and_meter_exclusions(self):
        checks,_ = a123.load()
        count = 0
        for group,tst,refs in a123.matches(checks):
            if group=='initial':
                self.assertEqual(len({r['cell'] for r in [tst,*refs]}),3)
                continue
            ref, = refs
            self.assertLess(ref['end'],tst['start'])
            self.assertEqual(ref['cell'],tst['cell'])
            if group!='inclusive':
                for r in (tst,ref):
                    self.assertEqual((r['messages'],r['complete']),('','True'))
            if group=='meter':
                self.assertEqual(tst['meter_ok'],ref['meter_ok'])
                self.assertEqual(ref['meter_ok'],'True')
            count += group=='latest'
        self.assertEqual(count,106)

    def test_future_and_index(self):
        _,visits = a123.load()
        rows = deepcopy(visits['SN0756_948'])
        donor = visits['SN1140_951'][:4]
        preds = list(a123.compare(rows,[donor],'actual'))
        rows[0]['actual'] = '-500'
        first, = a123.compare(rows[:1],[donor],'actual')
        self.assertEqual({**first,'truth':preds[0]['truth']},preds[0])
        self.assertEqual(preds[-1]['index'],0)
        self.assertEqual(first['mean'],mean(float(r['actual']) for r in donor))
        with self.assertRaises(ValueError):
            list(a123.compare(rows,[rows],'actual'))

    def test_visits(self):
        a123.run()
        summaries = table('a123_summary')
        early = next(r for r in summaries if r['scenario']=='latest' and
                     r['outcome']=='actual' and r['method']=='early' and r['subset']=='all')
        self.assertEqual((early['rests'],early['above_025'],early['passes']),('992','47','False'))


if __name__=='__main__':
    unittest.main()
