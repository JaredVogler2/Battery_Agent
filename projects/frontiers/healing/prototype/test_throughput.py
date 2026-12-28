"""F12 tests for Foss et al. discharge-curve digitization and tradeoff."""
import csv
from itertools import product
import os
import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import throughput as th
from fractions import Fraction as F


class ThroughputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (th.HERE/'throughput_pixels.csv').open() as f:
            cls.rows=list(csv.DictReader(f))
        cls.data=th.curves(cls.rows)

    def test_axes_and_bounds(self):
        for row in self.rows:
            b=th.bounds(row)
            edges=[tuple(map(int,p.split(':'))) for p in row['red_y'].split()]
            corners=[F(4000*(y0-y),y0-y4)
                     for (a,z),y0,y4 in product(edges,[185,186],[6,7])
                     for y in [a,z]]
            self.assertEqual((min(corners),max(corners)),(b['lower'],b['upper']))
            self.assertTrue(b['lower']<=b['center']<=b['upper'])
        with self.assertRaises(ValueError):
            th.curves(self.rows[:-1])

    def test_order(self):
        g,s=self.data.values()
        self.assertEqual(len(s),96)
        for n,a,b in zip(th.CYCLES,g,s):
            self.assertEqual(a['center']>b['center'],n<60)
            if n<=56:
                self.assertGreater(a['lower'],b['upper'])
            if n>=63:
                self.assertGreater(b['lower'],a['upper'])
            if n>=65:
                self.assertGreater(b['wide_lower'],a['wide_upper'])
        main=[a['lower']-b['upper'] for a,b in zip(g,s)]
        self.assertEqual(sum(main),F(52000,179))
        self.assertTrue(all(sum(main[:k])>0 for k in range(1,len(main)+1)))
        self.assertTrue(all(sum(a['upper']-b['lower'] for a,b in zip(g[i:],s[i:]))<0
                            for i in range(36-5,len(main))))
        self.assertEqual(sum(a['wide_lower']-b['wide_upper'] for a,b in zip(g,s)),-4000)

    def test_rebound(self):
        s=self.data['S1']
        result=th.rebound(th.column(s,'center'),'S1')
        self.assertEqual(result['recovery_pct'],F(450,19))
        self.assertLess(result['peak_based_pct'],20)
        self.assertGreater(min(a['lower'] for a in s[26:56]),0)

    def test_pair_budget(self):
        g,s=self.data.values()
        low,sl,su=th.column(g,'lower'),th.column(s,'lower'),th.column(s,'upper')
        for h in [0,F(1,1000),F(1,20)]:
            a=th.portfolio(low,sl,su,650,h)
            x=a['s_fraction']
            self.assertEqual(a['pair_end'],650)
            for i in range(101):
                y=F(i,100)
                meets=((1-y)*low[-1]+y*sl[-1])>=650*(1+h)
                self.assertEqual(meets,y>=x)
                if meets:
                    self.assertLessEqual(((1-y)*sum(low)+y*sum(sl))/(1000*(1+h)),a['pair_Ah_g'])
            corners=[(((1-x)*sum(t)+x*sum(u))/(1+h)-sum(u))/1000
                     for t,u in product([low,th.column(g,'upper')],[sl,su])]
            self.assertEqual(a['pair_minus_s_same_Ah_g'],min(corners))
            self.assertLess(a['pair_minus_s_separate_Ah_g'],0)
            limit=a['breakeven_burden_pct']/100
            zero=th.portfolio(low,sl,su,650,limit)
            self.assertEqual(zero['pair_minus_s_same_Ah_g'],0)

    def test_discount(self):
        for field in ['red_y','red_y_60','red_y_120']:
            g,s=th.curves([dict(row,red_y=row[field]) for row in self.rows]).values()
            self.assertTrue(all(a['wide_upper']<b['wide_lower']
                                for a,b in zip(g[65-5:],s[65-5:])))
            for l,u in [('lower','upper'),('wide_lower','wide_upper')]:
                a,b=th.column(g,l),th.column(s,u)
                self.assertEqual(a[-1],min(a))
                state,p,q=th.discount(a,b)
                def total(r):
                    return sum((x-y)*r**n for n,(x,y) in enumerate(zip(a,b)))
                if state=='all':
                    self.assertGreater(total(1),0)
                else:
                    self.assertGreater(total(p),0)
                    self.assertLessEqual(total(q),0)
                    self.assertEqual(q-p,F(1,10**9))
                self.assertGreater(total(F(996,1000)),0)

    def test_offline(self):
        th.replay()

    @unittest.skipUnless(os.getenv('FOSS_SOURCE'),'FOSS_SOURCE enables image replay')
    def test_source(self):
        th.replay(os.environ['FOSS_SOURCE'])


if __name__=='__main__':
    unittest.main()
