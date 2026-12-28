"""Run here with python3 -B test_comparison.py. Set F18_COMPARISON_SOURCE for raw replay."""
import itertools
import os
from pathlib import Path
import random
import unittest

from balance import elapsed, integrate, collection, required_sheet
from inventory import amounts, bounds, direct, witness, critical, minimum_cost
import study


def range_feasible(q, ce, cq, cd, first, de, k):
    """Forward state propagation with one uncertain leg per pair."""
    lo,hi=0.,k
    for x,p in zip(q,ce):
        branches = [amounts(x,e,cq,cd) for e in (p-de,p+de)]
        pairs = [(d,-c) for d,c in branches]
        if first:
            pairs = [(c,d) for d,c in pairs]
        for v in zip(*pairs):
            lo=max(0,lo+min(v))
            hi=min(k,hi+max(v))
            if lo>hi+1e-9:
                return False
    return True


def brute(pairs, first):
    x = [0.]
    for d,c in pairs:
        for change in ([-c,d] if first else [d,-c]):
            x.append(x[-1]+change)
    changes = [b-a for a,b in itertools.combinations(x,2)]
    return [-min(changes),max(changes)]


class Inventory(unittest.TestCase):
    def test_deterministic(self):
        # A terminal total can be zero although the required range exceeds capacity.
        self.assertEqual(witness(direct([5,2,1],[1,2,5]))['D'],6.)
        rng = random.Random(311)
        for _ in range(100):
            pairs = [(rng.randint(1,9),rng.randint(1,9)) for _ in range(10)]
            for first in [False,True]:
                w = witness(direct(*zip(*pairs)),first)
                self.assertEqual(brute(pairs,first),[w['C'],w['D']])

    def test_robust(self):
        # Exhaust all uncertainty corners on three cycles and compare each interval.
        q=(5.,3.,7.)
        ce=(1.3,1.5,.7)
        for cq,cd,first in itertools.product((False,True),repeat=3):
            series=[]
            for errors in itertools.product((-1,1),repeat=6):
                path=[0.]
                for j,(x,e) in enumerate(zip(q,ce)):
                    d,c=amounts(x+errors[2*j],e+.05*errors[2*j+1],cq,cd)
                    for change in ([-c,d] if first else [d,-c]):
                        path.append(path[-1]+change)
                series.append([b-a for a,b in itertools.combinations(path,2)])
            v=witness(bounds(q,ce,1,.05,cq,cd),first)
            self.assertAlmostEqual(v['D'],max(map(min,zip(*series))))
            self.assertAlmostEqual(v['C'],-min(map(max,zip(*series))))

    def test_direct_solvent_controls(self):
        y,z=study.evidence()
        rows=list(study.solvent_comparison(y))
        self.assertEqual(len(rows),19)
        g3=[r for r in rows if r['solvent']=='G3']
        g2=[r for r in rows if r['solvent']=='G2']
        cuts=g3[3]
        self.assertAlmostEqual(cuts['charge_window'],
            sum(x['C'] for x in g3[:4])-sum(x['D'] for x in g3[1:4]),6)
        self.assertAlmostEqual(cuts['charge_excess_at_0p6'],864.538,3)
        self.assertGreater(cuts['charge_window_no1'],2386.)
        self.assertLess(cuts['charge_window_limited'],2386.)
        self.assertGreater(cuts['min_cost_Wh_kgS'],cuts['charge_excess_at_0p6']*.4)
        self.assertLess(abs(g2[4]['out_Wh_kgS']/g3[4]['out_Wh_kgS']-1),.01)
        self.assertGreater(g3[3]['in_Wh_kgS']/g2[3]['in_Wh_kgS'],1.54)
        for v in y['vector']:
            subset=g2 if v['solvent']=='G2' else g3
            match=subset[3]['input_through_1200'] if v['leg']=='C4' else subset[4]['out_Wh_kgS']
            self.assertLess(abs(match-v['energy']),.6)
        self.assertGreater(cuts['input_beyond_1200']/
                         (cuts['in_Wh_kgS']-g2[3]['in_Wh_kgS']),.92)
        for r in rows:
            if r['solvent']!='G3':
                self.assertLess(r['charge_window'],1675)
        primary=[r for r in study.reserve(y) if r['CE']=='C/D'
                 and r['q_label']==r['starts']=='D']
        self.assertAlmostEqual(primary[0]['iodine_equiv'],1.60078,5)
        self.assertAlmostEqual(primary[0]['excess'],281.614,3)
        self.assertEqual(primary[0]['first_seen_at_zero'],101)
        self.assertGreater(primary[1]['excess'],79.)
        self.assertEqual(primary[2]['excess'],0.)

    def test_cheapest_charge(self):
        blocks=[(1.7,2),(.8,3),(1.2,2),(1.5,1)]
        for q in range(9):
            target=min(sum(n*b[0] for n,b in zip(draws,blocks))
                       for draws in itertools.product(*[range(1+b[1]) for b in blocks])
                       if sum(draws)==q)
            self.assertAlmostEqual(minimum_cost(blocks,q),target)
        self.assertAlmostEqual(minimum_cost(blocks,3.5),3.)
        with self.assertRaises(ValueError):
            minimum_cost(blocks,9.)

    def test_exact_uncertainty_with_fixed_q(self):
        rng=random.Random(411)
        for cq,cd,first in itertools.product((False,True),repeat=3):
            for _ in range(15):
                q=[rng.uniform(200,600) for i in range(22)]
                e=[rng.uniform(.8,1.2) for i in q]
                k=800.
                de=critical(q,e,k,cq,cd,first)
                self.assertTrue(range_feasible(q,e,cq,cd,first,de+1e-5,k))
                if de>1e-5:
                    self.assertFalse(range_feasible(q,e,cq,cd,first,de-1e-5,k))

    def test_numbers_and_control(self):
        y,z=study.evidence()
        self.assertAlmostEqual(y['coins']['rate']['C'],1182.559)
        rows=list(study.sulfur(y,z))
        self.assertEqual(len(rows),44)
        measures=[r for r in rows if r['n']==120 and r['de']==.005]
        self.assertAlmostEqual(min(r['capacity_min'] for r in measures),1844.666,3)
        self.assertEqual(max(r['first_seen'] for r in measures),106)
        reg=[r for r in rows if r['CE']=='C/D' and r['n']==120 and
             r['q_label']==r['starts']=='D' and not r['de']][0]
        self.assertEqual((reg['C_from'],reg['C_to'],reg['first_seen']),(3,119,68))
        self.assertAlmostEqual(reg['unexplained_min'],750.3596,4)
        self.assertTrue(any(r['capacity_min']<1675 for r in rows if r['n']==120 and r['de']==.01))
        self.assertEqual(z['sulfur']['ends'][-1]['cycle'],27)
        self.assertLess(max(abs(r['D']-r['D_tip']) for r in z['sulfur']['ends']),3.)
        self.assertGreater(z['sulfur']['ends'][2]['C_tip']-z['sulfur']['ends'][2]['C_if_dc'],250.)


class Comparisons(unittest.TestCase):
    def test_energy(self):
        self.assertEqual(integrate([0,1,2],[1.,2.,3.])['energy'],4)
        with self.assertRaises(ValueError):
            integrate([0,2,1],[1,1,1])
        y,z=study.evidence()
        self.assertEqual([r['table_cycle'] for r in y['courses'][::2]],[1,2,5,17])
        self.assertEqual(y['courses'][-1]['reset_row'],2224)
        self.assertEqual(y['table']['match_881_9'],12)
        v=[r for r in study.audit(y) if r['label']==10 and r['ledger']=='reported']
        self.assertAlmostEqual(v[1]['Wh_kg'],24.80381,5)
        self.assertGreater(v[0]['low_Wh_kg'],v[1]['high_Wh_kg'])
        self.assertLess(abs(y['art'][2]['energy']-y['art'][6]['energy']),.1)
        for i in range(0,18,6):
            a,b,c,d,e,f=y['half'][i:i+6]
            self.assertAlmostEqual(a['energy']-b['energy'],c['energy'])
            self.assertAlmostEqual(d['energy']-e['energy'],f['energy'])
        result=[r for r in study.polarization(y) if r['scope']=='window']
        self.assertTrue(all(r['needed_capacity_ratio_at_ideal']>1 for r in result))

    def test_elapsed(self):
        self.assertEqual(elapsed([100,50],[1,.5],50,0,4.5)['delivery'],125)
        self.assertEqual(elapsed([100,50],[.5,1],50,1,4.5)['delivery'],150)
        y,z=study.evidence()
        self.assertTrue(all(x['expected']==48 and x['swapped']<2 for x in z['ink']))
        a=[x for x in study.clocks(z) if x['horizon']==400 and x['charge_rate']==50
           and x['idle']==0]
        self.assertAlmostEqual(a[0]['ratio'],1.139416,6)
        self.assertAlmostEqual(a[1]['ratio'],1.1490495,7)
        self.assertAlmostEqual(a[0]['extras_for_equalV_t50'],31.76332,5)
        self.assertFalse(any(x['horizon']==400 and x['charge_rate']==100 for x in study.clocks(z)))

    def test_sheet_flow(self):
        # Numerical quadrature of the piecewise planar trial currents.
        w,l,n,f,R,rho,j=.03,.04,6,.02,420.,.0001,1.6
        p=w/n
        m=5000
        xs=[(i+.5)*p/(2*m) for i in range(m)]
        ys=[(i+.5)*l/m for i in range(m)]
        film=[j*(x/f-x if x<f*p/2 else p/2-x) for x in xs]
        stripe=[j*y/f for y in ys]
        cost=(R*sum(k*k for k in film)/m+.0015*f*sum(k*k for k in stripe)/m+rho*j*j/f)/j
        self.assertAlmostEqual(cost,collection(w,l,n,f,R,rho,j),8)
        self.assertAlmostEqual(required_sheet(w,l,n,f,rho,j,cost),R,2)
        self.assertAlmostEqual(collection(w,l,0,0,R,rho,j),j*R*l*l/3)
        with self.assertRaises(ValueError):
            collection(w,l,n,0,R,rho,j)
        y,_=study.evidence()
        d=[r for r in study.designs(y) if r['stripes']==6 and r['film_mg_cm2']<1
           and r['rho_ohm_m2']==1e-5 and r['penalty_V']==.02 and r['case']=='thin25'][0]
        self.assertAlmostEqual(d['certified_sheet_max'],3940.05,2)
        self.assertAlmostEqual(d['spare_mg_at_proxy'],4.44782,4)

    def test_tables(self):
        import figure
        study.run()
        self.assertEqual(figure.render(),(study.HERE/"comparison.svg").read_text())

    @unittest.skipUnless(os.getenv('F18_COMPARISON_SOURCE'),'optional pinned original evidence')
    def test_replay(self):
        import replay
        replay.verify([Path(s) for s in os.environ['F18_COMPARISON_SOURCE'].split(os.pathsep)])


if __name__=='__main__':
    unittest.main()
