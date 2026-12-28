import csv
import unittest
import numpy as np
from scipy.special import gammainc
from scipy.optimize import brentq
from readout import HERE, Y, cases, results, check_path, exclude
from paired import rows


class ReadoutTest(unittest.TestCase):
    def test_certificates(self):
        with (HERE/'certificate.csv').open() as f:
            self.assertEqual(list(csv.reader(f)), [list(map(str,row)) for row in results()])
        self.assertEqual(len(cases()),9)

    def test_counterexamples(self):
        for (r,e,j,kind),path in cases().items():
            if kind!='path':
                continue
            for h,y in Y.items():
                def f(q,rate=r):
                    t = h+q/rate-int(j==1)
                    return sum(float(m)*(gammainc(j,t*float(k)) if k else 1)
                               for _,k,m in path)-q
                q = brentq(f,0,float(y+e))
                self.assertLess(abs(q-float(y)),float(e))
                self.assertGreater(min(f(a) for a in np.linspace(0,.999*q,200)),0)
                if r==50:
                    self.assertLess(brentq(lambda a:f(a,100),0,q),q)

    def test_fail_closed(self):
        for (r,e,j,kind),data in cases().items():
            if kind=='dual':
                with self.assertRaises(ArithmeticError):
                    exclude(r,e,data[1:],0)
            else:
                with self.assertRaises(ArithmeticError):
                    check_path(r,e,j,data+[(0,0,100)])

    def test_predictions(self):
        with (HERE/'paired.csv').open() as f:
            self.assertEqual(list(csv.reader(f)),[list(map(str,row)) for row in rows()])


if __name__=='__main__':
    unittest.main()
