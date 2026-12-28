"""Independent floating point stress tests alongside the rational checker."""
import unittest
import numpy as np
from scipy.integrate import quad
from scipy.optimize import linprog
from scipy.special import gammainc
import certify as c


class Recovery(unittest.TestCase):
    def test_replay(self):
        c.run()

    def test_reject_corruption(self):
        row = c.read('dual.csv')[0]
        for patch in ({'fee':'0'}, {'roots':''}, {'roots':'0.01 0.1 1'}):
            with self.assertRaises(ArithmeticError):
                c.dual(row | patch)
        with self.assertRaises(ArithmeticError):
            c.path(c.read('paths.csv')[0] | {'baseline_pct':'20'})

    def test_independent_convolution(self):
        k = np.array([.222,.723,3.335])
        a = np.array([9,40.5,50.5])
        def serial(t):
            return a @ gammainc(5,k*t)
        def density(t):
            return a @ (k**5*np.exp(-k*t)*t**3*(4+t*(4-k))/96)
        mass = quad(density,0,1)[0]
        self.assertGreater(100-69.035-mass,0)
        for t in list(np.linspace(0,1,61))+[2,4,6,12,24]:
            p = quad(lambda u: density(u)*(-np.expm1(-4*(t-u))),0,min(1,t))[0]
            if t<=1:
                self.assertAlmostEqual(p,serial(t),places=10)
            else:
                p += 69.035*(-np.expm1(-.15815*(t-1)))
                p += (100-mass-69.035)*(-np.expm1(-10*(t-1)))
                self.assertLess(abs(p-float(c.Y[t])),1)

    def test_grid(self):
        # Independent finite LP is a sanity check. The proof covers all rates.
        g = np.geomspace(.04,30,1100)
        y = np.array(list(c.Y.values()),float)
        for row in c.read('dual.csv'):
            j = int(row['order'])
            sign = 1 if j==1 else -1
            tol = float(row['tolerance'])
            times = np.r_[c.HOURS,int(row['minute'])/60]
            ts = np.maximum(times-float(row['deadline'])/60,0)
            A = np.column_stack((gammainc(j,np.outer(ts,g)),np.ones(len(ts))))
            B = np.vstack((A[:-1],-A[:-1],np.ones(A.shape[1])))
            r = linprog(sign*A[-1],B,np.r_[y+tol,tol-y,100])
            self.assertTrue(r.success)
            self.assertLess(abs(r.fun-sign*float(c.dual(row))),.01)

    def test_all_integer_competitors(self):
        best = {}
        for row in c.read('paths.csv')[:2]:
            j = int(row['order'])
            k = np.fromstring(row['rates_per_hour'],sep=' ')
            w = np.fromstring(row['weights_pct'],sep=' ')
            t = np.arange(60,2161)/60-(j==1)
            best[j] = gammainc(j,np.outer(t,k))@w+float(row['baseline_pct'])
        margin = abs(best[1]-best[5])
        self.assertEqual(60+margin.argmax(),81)
        self.assertLess(np.sort(margin)[-2],4.128)

    def test_thresholds(self):
        x = c.limits()
        self.assertGreater(x[1][-2],.47)
        self.assertLess(x[2][-1],-.13)
        self.assertGreater(x[3][-2],.68)
        self.assertLess(x[4][-1],-.0017)
        v = c.bounds()
        self.assertGreater(v[3][-2],.8)
        self.assertLess(v[4][-1],-.34)


if __name__=='__main__':
    unittest.main()
