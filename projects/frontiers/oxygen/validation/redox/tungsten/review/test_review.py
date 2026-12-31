"""Low-cost offline tests of geometry, source inventory, shift nulls and arithmetic."""
from collections import Counter
from decimal import Decimal as Dec
import hashlib
from itertools import combinations
import os
from pathlib import Path
import subprocess
import sys
import unittest

import periodic as p
import quartet as q


class Checks(unittest.TestCase):
    def test_replay(self):
        for script in ['periodic.py', 'quartet.py']:
            subprocess.run([sys.executable, '-B', str(p.ROOT/'review'/script)], check=True,
                           stdout=subprocess.PIPE, text=True)

    def test_field(self):
        g = p.kernel(2,.30,4,9)
        h = p.kernel(2,.38,5,11)
        a = p.expand()
        for i,j in [(1,19),(17,33),(19,28),(28,19),(44,34)]:
            self.assertAlmostEqual(g(i,j)[0],q.distance(a[i-1],a[j-1]),places=10)
            self.assertAlmostEqual(g(i,j)[1],h(j,i)[1],places=10)
        # All compared orientations and ordered site types recur exactly.
        def key(i,j):
            a1,b1=a[i-1],a[j-1]
            v=tuple(round((x-y)*20000)%20000 for x,y in zip(a1.frac,b1.frac))
            return a1.site, b1.site, v
        for moved in (q.B,q.C,q.E):
            self.assertEqual([key(*pair) for pair in q.pairing(q.A)],
                             [key(*pair) for pair in q.pairing(moved)])
        self.assertEqual(Counter(a[i-1].site for i in q.A),Counter(Li1=2,Li2=1,Li3=1))
        # Twofold axis through site 1 at fixed coordinates.
        def around(i):
            x,y,z=a[i-1].frac
            return tuple(round(t*20000)%20000 for t in (0.5-x-y,y,-z))
        for i,j in [(1,1),(19,23),(34,44)]:
            self.assertEqual(around(i),tuple(round(x*20000)%20000 for x in a[j-1].frac))

    def test_cancellations(self):
        a = p.expand()
        near = {i:int(q.distance(a[0],a[i-1])<3) for i in range(17,49)}
        simple, count = {}, {}
        for i,j in combinations(near,2):
            delta = tuple(round((x-y)*20000)%20000 for x,y in zip(a[i-1].frac,a[j-1].frac))
            kernel = delta[0]**2+13*delta[2]-delta[1]**3
            simple[i,j] = kernel + (i*i-2)**4 + (j*j-2)**4
            count[i,j] = simple[i,j]+(near[i]+near[j])*kernel
        self.assertEqual(q.difference(simple),0)
        self.assertNotEqual(q.difference(count),0)
        self.assertEqual(q.difference(count,q.C,q.E),0)
        count[19,37] += 3
        self.assertEqual(q.difference(count,q.C,q.E),3)
        with self.assertRaises(ValueError):
            q.read_pairs(p.read('mp.csv')[:-1],('Li_1','Li_2'))

    def test_direct(self):
        # Independent manual expansion on parent pair summaries.
        for name,d,j in [('0.3.0','75.88483','56.38695'),('r2scan','55.31120','26.44537')]:
            r={(int(row['i']),int(row['j'])):Dec(row['closed_pair_eV'])*1000
               for row in p.read('fixed_pairs.csv') if row['weights']==name and row['stage']=='fixed'}
            self.assertEqual(len(r),496)
            A=r[17,33]+r[19,28]-r[17,28]-r[19,33]
            B=r[22,43]+r[24,31]-r[22,31]-r[24,43]
            C=r[19,37]+r[17,26]-r[19,26]-r[17,37]
            E=r[18,35]+r[20,27]-r[18,27]-r[20,35]
            self.assertLess(abs(A-B-Dec(d)),Dec('0.0001'))
            self.assertLess(abs(C-E-Dec(j)),Dec('0.0001'))

    def test_source_inventory(self):
        rows=p.read('review/references.csv')
        self.assertEqual(len(set(r['key'] for r in rows)),21)
        for row in rows:
            self.assertTrue(row['url'].startswith('https://'))
            self.assertEqual(len(bytes.fromhex(row['sha256'])),32)
            if path:=os.environ.get('F19_REVIEW_SOURCES'):
                data=(Path(path)/row['key']).read_bytes()
                self.assertEqual(len(data),int(row['response_bytes']))
                self.assertEqual(hashlib.sha256(data).hexdigest(),row['sha256'])


if __name__=='__main__':
    unittest.main()
