"""Independent checks for the finite clock problem and the failed transfer."""
import csv
from fractions import Fraction as F
from itertools import combinations,product
import os
from pathlib import Path
import random
import unittest

from archive import HERE,T,M,curves,save,jitter,extract
import budget
import coin
import external
import figure
import geometry
import prefix
import report
import selector
from sparse import Game, cover


def read(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class Clock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=curves()
        cls.end={i:s[-1][0] for i,s in cls.data.items()}

    def test_integer_clock(self):
        save('jitter',jitter(self.data),False)
        self.assertEqual(sum(map(len,self.data.values())),10424)
        self.assertEqual(max(F(r['max_offset_s']) for r in read('jitter')),F(126,1000))
        self.assertEqual(len(read('pairs')),570)

    def test_compatibility(self):
        # Enumerate offset differences explicitly on a small integer grid.
        for u,v,e,b in product(range(-6,7),range(-6,7),range(3),range(3)):
            l,h=sorted((u,v))
            shared=any(abs(u-x)<=2*e and abs(v-x)<=2*e for x in range(-2*b,2*b+1))
            self.assertEqual(prefix.compatible(l,h,e,b),shared)
            self.assertEqual(prefix.noise_required(l,h,b)<=e,shared)
        with self.assertRaises(ValueError):
            prefix.compatible(1,-1,2,0)

    def test_inclusive_deadline(self):
        continuous=prefix.Pair(1,2,10,15,[(0,0),(10,10)],True)
        digital=prefix.Pair(1,2,10,15,[(0,0),(10,10)],False)
        self.assertEqual(prefix.horizon([continuous],2,0,2),(6,False,continuous))
        self.assertEqual(prefix.horizon([digital],2,0,2),(0,True,digital))
        self.assertEqual(prefix.worst([continuous],6,2,0)[0],F(5,2))
        self.assertEqual(prefix.worst([continuous],F(5999,1000),2,0)[0],0)
        self.assertEqual(prefix.horizon([digital],5,0,2),(None,False,digital))
        self.assertEqual(prefix.horizon([continuous],5,0,3)[:2],(10,True))
        # A finite bias limits the total swing even with large pointwise range.
        r=prefix.Pair(1,2,10,15,[(0,-3),(10,7)],True)
        self.assertEqual(r.split(1,10),(4,False))
        self.assertEqual(r.split(1,0),(0,True))

    def test_witness_history(self):
        ps=list(prefix.pairs(self.data,'index'))
        library={i:prefix.grid(s,'index') for i,s in self.data.items()}
        for e,b,error,expected in [(20,0,513414,(10,11)),(50,0,2094930,(8,11)),
                                   (20,5,1159884,(2,4)),(20,30,1159884,(2,4))]:
            worst,p=prefix.worst(ps,5460*T,e,b)
            self.assertEqual((worst,p.ids),(error,expected))
            i,j=p.ids
            values=[F(x+y,2) for x,y in zip(library[i],library[j])]
            it=iter(values)
            # A shared transcript must allow the two targets at decision.
            t,z,lo,hi,ids=prefix.forecast(self.end,library,it,5460*T,e,b)
            self.assertTrue({i,j}<=set(ids))
            self.assertEqual(hi-lo,2*error)
            self.assertEqual(z-lo,error)
            self.assertEqual(t,lo-5460*T)
            self.assertEqual(len(values)-len(list(it)),1+t//(30*T))
        with self.assertRaisesRegex(ValueError,'missing'):
            prefix.forecast(self.end,library,[],5460*T,20,0)
        with self.assertRaisesRegex(ValueError,'dictionary'):
            prefix.forecast(self.end,library,[0],5460*T,20,0)

    def test_no_illegal_peek(self):
        readings={1:[1,2,3],2:[1,10,3]}
        self.assertEqual(prefix.forecast({1:6,2:12},readings,[1],3,0,0,4),
                         (3,9,6,12,(1,2)))
        self.assertEqual(prefix.forecast({1:6,2:12},readings,[1,10,3],2,0,0,4),
                         (10,12,12,12,(2,)))
        self.assertEqual(prefix.forecast({1:6,2:12},readings,[1,2],2,0,0,4),
                         (4,6,6,6,(1,)))

    def test_obligation_intersections(self):
        geometry.run()
        fixed={r['quantity']:F(r['exact']) for r in read('fixed')}
        self.assertLess(fixed['fixed_fails_mV'],F(21,10))
        self.assertGreater(fixed['adaptive_fails_mV'],F(24,10))
        self.assertEqual(fixed['jitter_fails_s'],F(275451,320000))
        # Index proof without the solver. Any fixed plan must hit each set.
        need=[]
        for i,j in geometry.WITNESSES:
            legal=min(self.end[i],self.end[j])-5460*T
            need.append({k for k,(x,y) in enumerate(zip(self.data[i],self.data[j]))
                         if k*30*T<=legal and abs(x[1]-y[1])>40})
        self.assertEqual([len(q) for q in need],[1,26,5,189])
        self.assertTrue(all(x.isdisjoint(y) for x,y in combinations(need,2)))

    def test_three_queries(self):
        for mode in ('grid','index'):
            b=selector.boxes(self.data,mode)
            self.assertEqual(selector.ambiguity(b,self.end,20),513414)
            for i in self.data:
                for signs in product((-1,0,1),repeat=3):
                    changes=iter(signs)
                    calls=[]
                    def observe(t):
                        calls.append(t)
                        return b[i][t][0]+20*next(changes)
                    slots,ids,guess=selector.observe(b,self.end,20,observe)
                    self.assertEqual(slots,tuple(calls))
                    self.assertEqual(len(calls),3)
                    self.assertIn(i,ids)
                    self.assertLessEqual(abs(guess-self.end[i]),513414)
            self.assertEqual(selector.observe(b,self.end,20,lambda k:0),((0,),(),None))
            with self.assertRaises(ValueError):
                selector.observe(b,self.end,20,lambda k:float('nan'))
        # Index case exactly 2.4 mV. Present one transcript shared by 2 and 4.
        def obs(k):
            return F(b[2][k][0]+b[4][k][0],2)
        slots,ids,estimate=selector.observe(b,self.end,24,obs)
        self.assertEqual(slots[-1],selector.EARLY)
        self.assertTrue({2,4}<=set(ids))
        self.assertIsNone(estimate)

    def test_cover_independent(self):
        rng=random.Random(3121)
        for _ in range(60):
            masks=[rng.randrange(256) for j in range(rng.randrange(15))]
            brute=min((sub.bit_count() for sub in range(256) if all(x&sub for x in masks)),
                      default=None)
            found=cover(masks)
            self.assertEqual(brute,None if found is None else len(found))
            if found is not None:
                self.assertTrue(all(any(x & (1<<k) for k in found) for x in masks))

    def test_adaptation(self):
        g=Game(self.data,'index',20)
        self.assertEqual((len(g.fixed()),g.adaptive(),g.latest(g.ids,3)),(4,3,0))
        for i in self.data:
            for signs in product((-1,1),repeat=3):
                shifts=iter(signs)
                slots,ids,pred=g.run(lambda k:g.sampled[i][k]+20*next(shifts),3)
                self.assertIn(i,ids)
                self.assertLessEqual(slots[-1],g.deadline[i])
                self.assertLessEqual(abs(pred-self.end[i]),60*T)
        self.assertIsNone(Game(self.data,'index',20,start=T).adaptive())

    def test_replay(self):
        self.assertEqual((HERE/'transfer.svg').read_text(),figure.draw())
        save('drift',budget.drift(),False)
        self.assertEqual(len(read('protocol')),44)
        self.assertEqual(sum(map(len,coin.load().values())),44)
        self.assertEqual(sum(int(x['offscale_samples']) for x in read('protocol')),10)
        self.assertEqual(len(read('outside')),284)
        for row in read('scores'):
            if row['policy']=='three' and '_omit' not in row['series']:
                self.assertEqual(row['issued'],'0')
        for row in read('drift'):
            if row['series'].startswith('coin'):
                self.assertGreater(F(row['train_lo_s'])-F(row['later_hi_s']),60)
        # Pre-interruption samples alone give a common compatible record.
        rows=coin.load()[10]
        y=[external.samples(rows[i],'interrupt') for i in [14,15]]
        last=min(rows[i][-1][0] for i in [14,15])-5460*coin.U
        self.assertTrue(all(abs(y[0][t]-y[1][t])<=40 for t in y[0] if t<=last))
        self.assertGreater(rows[14][-1][0]-rows[15][-1][0],174*coin.U)

    @unittest.skipUnless(os.getenv('F20_EXTENSIVE'),'optional complete tables')
    def test_tables(self):
        external.run()
        budget.run()
        report.run()

    @unittest.skipUnless(os.getenv('F20_PILOT_DATA'),'optional pouch source')
    def test_source(self):
        save('windows',extract(Path(os.environ['F20_PILOT_DATA'])),False)

    @unittest.skipUnless(os.getenv('F20_COIN'),'optional coin source')
    def test_books(self):
        coin.run(Path(os.environ['F20_COIN']))


if __name__=='__main__':
    unittest.main()
