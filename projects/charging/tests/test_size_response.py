"""C58–59. Exhaustive binary comparisons on small synthetic histograms."""
import csv
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import size_response as m


class ShapeTests(unittest.TestCase):
    def setUp(self):
        self.a = [Q(1,5),Q(1,2),Q(3,10)]
        self.b = [Q(1,4),Q(2,5),Q(7,20)]

    def assignments(self,split=None):
        for order in product(['AB','BA'],repeat=3):
            if split and order[split[0]]!=split[1]:
                continue
            for bits in product([0,1],repeat=6):
                x = sum(v*bits[2*i+t.index('A')] for i,(v,t) in enumerate(zip(self.a,order)))
                y = sum(v*bits[2*i+t.index('B')] for i,(v,t) in enumerate(zip(self.b,order)))
                yield bits,x,y,sum(a!=b for a,b in zip(bits,bits[1:]))

    def test_transition_program(self):
        for split in [None,(1,'AB'),(1,'BA')]:
            for r,t in [(Q(1),Q(1,10)),(Q(4,5),Q(1,3))]:
                exact = max(y-r*x-t*n for _,x,y,n in self.assignments(split))
                self.assertEqual(m.variation_support(self.a,self.b,r,t,split),exact)

    def test_masks_attain_binary_support(self):
        arms = [[int(20000*v) for v in col] for col in [self.a,self.b]]
        for i,pts in enumerate(m.masks(*arms,False)):
            for slope in [Q(1,5),Q(1),Q(3)]:
                def valid(bits):
                    seq = ''.join(str(v^i) for v in bits)
                    return '0' not in seq.strip('0')
                direct = max(y-slope*x for z,x,y,n in self.assignments() if valid(z))
                self.assertEqual(max(y-slope*x for x,y in pts),direct)

    def test_rounding_intervals(self):
        counts = [0,4500,6500,9000]
        get = m.ranges(counts,True)
        for i in range(4):
            for k in range(i+1,5):
                vals = [Q(sum(z[i:k]),20000) for z in product(
                    *(range(max(c-1,0),c+2) for c in counts)) if sum(z)==20000]
                self.assertEqual((min(vals),max(vals)),get(i,k))

    def test_density(self):
        # Identical law averages, endpoints x=1/4, y=3/4, require factor 3.
        d = m.density_lower([(Q(0),Q(0)),(Q(1),Q(1))],Q(1),Q(3),Q(4))
        self.assertLessEqual(3-d,Q(1,10**8))
        self.assertLessEqual(d,3)

    def test_claims(self):
        with (m.OUT/'size_order.csv').open() as stream:
            ab,ba = list(csv.DictReader(stream))
        self.assertEqual(ab['branch_lower'],ab['attained_variation'])
        self.assertGreater(Q(ba['branch_lower']),Q(ab['branch_lower']))
        with (m.OUT/'size_exclusion.csv').open() as stream:
            for row in csv.DictReader(stream):
                self.assertEqual(int(row['deletion_exclusions']),25 if row['rate']=='10' else 0)


if __name__=='__main__':
    unittest.main()
