"""Offline checks with the standard library. Run here with python3 -B test_art.py."""
import csv
from io import StringIO
from itertools import product
from fractions import Fraction as Q
import unittest

import offset as o


def brute(x,y,e,b,branch):
    """Tiny offsets by direct enumeration, without the projection formula.

    Bounds are integer multiples of 1/2. Interval/difference constraints
    have half-integral vertices. The late branch is strictly downward in
    both offsets and contains the componentwise minimum if feasible.
    """
    vals = [Q(z,2) for z in range(-int(2*b),int(2*b)+1)]
    for p,q in product(vals,repeat=2):
        if branch=='ge' and min(x[0]+p,y[0]+q)+e < 0:
            continue
        if branch=='lt' and max(x[0]+p,y[0]+q)-e >= 0:
            continue
        if all(abs(z+p-v-q)<=2*e for z,v in zip(x,y)):
            return True
    return False


class OffsetTests(unittest.TestCase):
    def test_projection(self):
        traces = list(product([-1,0,1],repeat=2))
        for x,y,e,gate in product(traces,traces,(Q(0),Q(1,2)),(None,'ge','lt')):
            start = o.overlap(x,y,e,gate,0)
            for b in [Q(0),Q(1,2),Q(1)]:
                self.assertEqual(start is not None and start<=o.Edge(b,False),
                                 brute(x,y,e,b,gate),(x,y,e,gate,b))

    def test_late_strict(self):
        self.assertEqual(o.overlap([0],[0],0,'lt',0),o.Edge(0,True))
        self.assertEqual(o.overlap([0],[0],0,'ge',0),o.Edge(0,False))
        self.assertIsNone(o.overlap([0,5],[0,0],1))

    def test_published_table_sensitivity(self):
        # US6211654B1, Tables 12 and 13. Printed centers at 1,2,3 h.
        x,y = [1928,1908,1880],[1960,1940,1905]
        self.assertEqual(o.overlap(x,y,2),o.Edge(14,False))
        common = [Q(a+b,2) for a,b in zip(x,y)]
        for profile,bias in [(x,14),(y,-14)]:
            self.assertLessEqual(max(abs(v-u-bias) for v,u in zip(common,profile)),2)
        self.assertEqual((Q('5.23')-Q('5.05'))*1800,324)
        self.assertGreater((Q('5.05')-3)*3600,o.LEAD)

    def test_archive(self):
        out = StringIO()
        csv.writer(out,lineterminator='\n').writerows(o.rows())
        self.assertEqual(out.getvalue(),(o.ROOT/'bias.csv').read_text())
        curves = o.load()
        for clock in ('index','grid'):
            edge,missed = o.certificate(curves,clock)
            self.assertGreater(edge,Q('1.25'))
            self.assertEqual(missed,[(t,4830,10,13) for t in (60,90,180)] +
                                    [(t,4830,2,4) for t in (3240,3300,3360)])
            s,d = o.observations(curves,clock)
            trials = list(o.events(s,d))
            self.assertLessEqual(o.radius(trials,Q('0.399')),60)
            self.assertGreater(o.radius(trials,Q('0.402')),60)
            # A decoder using the original gate, even after accounting
            # for offset, fails at the other proposed error regime.
            self.assertGreater(o.radius(list(o.events(s,d,e=o.TEST_E)),
                                        o.TEST_B),60)


if __name__ == '__main__':
    unittest.main()
