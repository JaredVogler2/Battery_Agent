"""C54–55. Check the sign proofs offline and independent dense stress cases."""
import csv
from fractions import Fraction as Q
import json
from math import exp, pi, sqrt
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import channel_design as m


def uptake(t):
    if t<.017:
        return 6*sqrt(t/pi)-3*t
    return 1-6/pi**2*sum(exp(-pi*pi*n*n*t)/(n*n) for n in range(1,21))


class ChannelDesignTests(unittest.TestCase):
    linear = json.loads(m.INPUT.read_text())
    unknown = json.loads(m.COMMON.read_text())

    def test_all_rival_certificates(self):
        with m.DETAIL.open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows),56)
        for row,free in zip(self.linear,self.unknown,strict=True):
            for k,trial in enumerate(row['designs']+[free],4):
                name = 'unknown' if k==6 else 'linear'
                n = min(k,5)
                checked = [int(r['rival_parts']) for r in rows if r['sample']==row['sample']
                           and r['forcing']==name and int(r['count'])==n]
                self.assertEqual(checked,[v[-1] for v in m.contrasts(trial,n,k==6)])

    def test_independent_rectangle_grid(self):
        trial = self.unknown[1]
        ts = m.times(trial,5)
        for j,_,w,_ in m.contrasts(trial,5,True):
            for a,b in [(Q('.90'),Q('1.15')),(Q(39),Q(53))]:
                low,_ = m.prove(ts,w,a,b,Q('.00001'),True)
                best = min(sum(float(z)*uptake(float(a+(b-a)*i/16)*float(t+(m.H+m.W)*k/32))
                               for z,t in zip(w,ts)) for i in range(17) for k in range(33))
                self.assertLessEqual(float(low),best+1e-12)
                self.assertLess(best-float(low),.0001)

    def test_quadratic_and_edges(self):
        self.assertEqual(m.quadratic(Q(1),Q(1),Q(4)),0)
        self.assertEqual(m.quadratic(Q(2),Q(0),Q(1)),0)
        self.assertEqual(m.channels([5,10,20])[1],(Q(1,2),Q(2)))
        with self.assertRaises(ValueError):
            m.channels([2,1])

    def test_reject_invalid_proof(self):
        design = self.unknown[0]
        rows = design['dual']
        with self.assertRaises(ValueError):
            list(m.contrasts(dict(design,dual=rows[:-1]),5,True))
        with self.assertRaises(ValueError):
            list(m.contrasts(dict(design,dual=[rows[-1]]+rows[1:]),5,True))
        with self.assertRaises(ArithmeticError):
            m.prove((Q(0),Q(1)),(Q(1),Q(-1)),Q(1),Q(2),free=True)

    def test_summary_and_blend(self):
        with m.OUTPUT.open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),7)
        for r in rows:
            if r['count']=='5':
                self.assertLess(Q(r['four_upper']),Q(r['rounded_share_lower']))
        self.assertTrue(Q(rows[-1]['four_upper'])<Q('.00656')<Q(rows[-1]['rounded_share_lower']))


if __name__=='__main__':
    unittest.main()
