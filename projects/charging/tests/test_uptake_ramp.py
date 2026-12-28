"""Finite ramp uptake checks independent of the rational series."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
import itertools
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import uptake_ramp as m
import ramp_rounding as rr


def sphere(x):
    """Decimal eigenfunction sums. The deficit tail is below exp(-145)."""
    if not x:
        return D(0),D(0)
    z = D('3.141592653589793238462643383279502884197169399375105820974945')**2
    a = c = D(0)
    for n in range(1,2+int((145/(z*x)).sqrt())):
        v = (-n*n*z*x).exp()/(n*n)
        a += v
        c += v/(n*n)
    return 1-6*a/z,x-D(1)/15+6*c/z**2


class RampTests(unittest.TestCase):
    cases = json.loads(m.TRIALS.read_text())

    def test_series_and_derivatives(self):
        with localcontext() as ctx:
            ctx.prec = 61
            for t,w in [('0','0.00001'),('.01562','.00001'),('.015625','.02'),
                        ('0.0001','0.000003'),('0.82','0.00001'),('4','0.01')]:
                t,w = D(t),D(w)
                for r in [D(1),D('1.7')]:
                    a,u = sphere(r*t)
                    b,v = sphere(r*(t+w))
                    val = (v-u)/(r*w)
                    expected = [val,(b-a)/w,((t+w)*b-t*a-w*val)/(w*r)]
                    for (lo,hi),target in zip(m.box(Q(t),Q(r),Q(w)),expected,strict=True):
                        self.assertLessEqual(lo,Q(target))
                        self.assertGreaterEqual(hi,Q(target))
                        self.assertLess(hi-lo,Q('1e-15'))

    def test_replay(self):
        self.assertEqual(m.render({'pair':m.PAIR}),(m.RESULTS/'uptake_ramp.csv').read_text())
        self.assertEqual(len(self.cases),15)
        for name in ['ramp_powder.csv','uptake_ramp.csv']:
            with (m.RESULTS/name).open() as stream:
                for row in csv.DictReader(stream):
                    a,b,c,d = [Q(row[k]) for k in ['four_low','four_high','full_low','full_high']]
                    self.assertTrue(0<a<b and a<=c<d and b<=d)
                    self.assertLessEqual(max(b-a,d-c),Q('1.1e-9'))
                    self.assertEqual(b<c,row['readings_for_full_low']=='5')

    def test_invalid_witnesses(self):
        case = self.cases[1]
        with self.assertRaises(ValueError):
            m.certify(dict(case,edges='0 .1 .1 .2 .3 1'),m.PAIR)
        with self.assertRaises(ValueError):
            m.certify(dict(case,five=case['five'][:2]),m.PAIR)
        with self.assertRaises(ArithmeticError):
            m.certify(dict(case,edges='0 .00000001 .015 .12 .5 1'),m.PAIR)
        with self.assertRaises(ValueError):
            m.box(Q(0),Q(1),Q(0))

    def test_rounded_vertices(self):
        c = [0,10000,9998,2]
        vals = [Q(-1),Q(4),Q(1,3),Q(7)]
        for fixed in (False,True):
            verts = [sum(v*a for v,a in zip(vals,y))/20000 for y in itertools.product(
                range(1 if fixed else 2),range(9999,10002),range(9997,10000),range(1,4))
                if sum(y)==20000]
            self.assertEqual(min(verts),rr.extremum(vals,c,fixed,False))
            self.assertEqual(max(verts),rr.extremum(vals,c,fixed,True))

    def test_synthetic_robust_transfer(self):
        case, = [v for v in self.cases if v['sample']=='pair' and v['h']=='0.001']
        ds = [10*D('.5').sqrt(),10*D('1.5').sqrt()]
        limit = rr.robust(case,ds,[10000,10000],True)
        self.assertTrue(Q('.00499')<limit<Q('.0050030212'))
        with (m.RESULTS/'ramp_rounding.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows),4)
        for fixed,free in (rows[:2],rows[2:]):
            self.assertTrue(Q(free['four_upper'])<Q(free['five_lower'])<Q(fixed['five_lower']))


if __name__=='__main__':
    unittest.main()
